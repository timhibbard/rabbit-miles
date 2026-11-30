"""Raise trail metrics for activities that cross newly added trail.

Scores every activity since --since whose stored polyline comes within 200 m of
a new stretch (from find_new_trail.py), using the matcher's own code and the
new trail data. Only ever *increases* distance_on_trail: the UPDATE is
conditional, so a concurrent match can't be overwritten with a lower value.
Then recomputes the affected leaderboard buckets. No Strava calls.

Also lists "Strava detail candidates": activities whose recorded points run
along a new stretch for at least 100 m but that the new trail credits with
clearly less (under 80%, and 0.1 mi short). Their stored route is probably a
coarse summary polyline. See docs/trail-rematch-runbook.md ("New trail only")
for refreshing those from Strava.

Dry run by default. Writes a baseline CSV (contains athlete data: keep it out
of the repo) to --out before changing anything.

Usage (needs boto3; AWS_PROFILE with rds-data + lambda:GetFunctionConfiguration):
  python raise_trail_metrics.py --since 2026-10-15 --stretches OUT/new_stretches.geojson \
      --old-main OUT/old_main.geojson --old-spurs OUT/old_spurs.geojson --out OUT [--apply]
  python raise_trail_metrics.py --recompute-from OUT/baseline-<stamp>.csv   # repair an interrupted run
"""
import argparse
import csv
import json
import math
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

import boto3

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backend"))
sys.path.insert(0, os.path.join(REPO, "backend", "match_activity_trail"))
from lambda_function import (decode_polyline, calculate_trail_intersection,  # noqa: E402
                             TRAIL_TOLERANCE_METERS)
import leaderboard_agg  # noqa: E402

NEAR_M = 200        # generous, so coarse summary routes are still considered
MIN_GAIN_M = 1.0
MIN_CORRIDOR_M = 100  # route length along a new stretch before it's worth a Strava call
CORRIDOR_POINT_M = 30  # a recorded point "on" a new stretch (matcher tolerance plus GPS slack)
CREDIT_SHARE = 0.8     # flag a route credited with less than this share of what it ran along new trail
MIN_SHORTFALL_M = 160  # ...and short by at least this much (0.1 mi), so a call is worth it
CELL = 0.002

SELECT_SQL = """
SELECT a.id, a.athlete_id, a.strava_activity_id, a.moving_time, a.start_date_local::text,
       a.timezone, u.timezone, a.distance_on_trail, a.polyline
  FROM activities a LEFT JOIN users u ON u.athlete_id = a.athlete_id
 WHERE a.start_date >= CAST(:since AS TIMESTAMP)
   AND a.polyline IS NOT NULL AND a.polyline <> '' AND a.id > :last
 ORDER BY a.id LIMIT 100
"""
UPDATE_SQL = """
UPDATE activities
   SET distance_on_trail = :d, time_on_trail = :t, last_matched = NOW()
 WHERE id = :id AND COALESCE(distance_on_trail, 0) < :d
"""


def dist_m(a, b):
    """Distance in metres between two (lon, lat) points."""
    x = math.radians(b[0] - a[0]) * math.cos(math.radians((a[1] + b[1]) / 2))
    y = math.radians(b[1] - a[1])
    return 6371000 * math.hypot(x, y)


class Grid:
    def __init__(self, pts):
        self.cells = defaultdict(list)
        for p in pts:
            self.cells[(int(p[0] // CELL), int(p[1] // CELL))].append(p)

    def nearest(self, pts):
        best = 1e9
        for p in pts:
            cx, cy = int(p[0] // CELL), int(p[1] // CELL)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for q in self.cells.get((cx + dx, cy + dy), ()):
                        best = min(best, dist_m(p, q))
        return best


def load_trail(*paths):
    """Trail segments as (lat, lon) lists, as load_trail_data_from_s3 builds them."""
    segs = []
    for p in paths:
        for f in json.load(open(p))["features"]:
            g = f["geometry"]
            lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
            segs += [[(c[1], c[0]) for c in l] for l in lines if len(l) >= 2]
    return segs


def val(cell):
    if cell.get("isNull"):
        return None
    for k in ("longValue", "doubleValue", "stringValue", "booleanValue"):
        if k in cell:
            return cell[k]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", help="first activity date to consider (YYYY-MM-DD)")
    ap.add_argument("--stretches", help="new_stretches.geojson from find_new_trail.py")
    ap.add_argument("--main", default=os.path.join(REPO, "trail", "main.geojson"))
    ap.add_argument("--spurs", default=os.path.join(REPO, "trail", "spurs.geojson"))
    ap.add_argument("--old-main", help="previous main.geojson (e.g. git show HEAD~1:trail/main.geojson)")
    ap.add_argument("--old-spurs", help="previous spurs.geojson")
    ap.add_argument("--out", help="directory for the baseline CSV (outside the repo)")
    ap.add_argument("--apply", action="store_true", help="write changes (default: dry run)")
    ap.add_argument("--recompute-from", metavar="CSV",
                    help="only recompute leaderboard buckets for every row of a baseline CSV "
                         "from an earlier --apply run (repairs an interrupted run); changes no activities")
    args = ap.parse_args()
    if not args.recompute_from:
        missing = [o for o in ("since", "stretches", "old_main", "old_spurs", "out") if not getattr(args, o)]
        if missing:
            ap.error("required: " + ", ".join("--" + o.replace("_", "-") for o in missing))

    env = boto3.client("lambda").get_function_configuration(
        FunctionName="rabbitmiles-match-activity-trail")["Environment"]["Variables"]
    rds = boto3.client("rds-data")
    db = dict(resourceArn=env["DB_CLUSTER_ARN"], secretArn=env["DB_SECRET_ARN"],
              database=env.get("DB_NAME", "postgres"))

    def exec_sql(sql, parameters=None):
        return rds.execute_statement(sql=sql, parameters=parameters or [], **db)

    if args.recompute_from:
        with open(args.recompute_from, newline="") as fh:
            rows = [r for r in csv.DictReader(fh) if r.get("athlete_id")]
        for r in rows:
            r["athlete_id"] = int(r["athlete_id"])
            r["user_timezone"] = r["user_timezone"] or None
            r["activity_timezone"] = r["activity_timezone"] or None
        sys.exit(recompute_buckets(exec_sql, rows, args.recompute_from))

    trail = load_trail(args.main, args.spurs)
    old_trail = load_trail(args.old_main, args.old_spurs)
    stretches = [f["geometry"]["coordinates"] for f in json.load(open(args.stretches))["features"]]
    near_grid = Grid([tuple(p) for s in stretches for p in s])

    gains, detail_candidates, scanned, last = [], [], 0, 0
    while True:
        recs = exec_sql(SELECT_SQL, [{"name": "since", "value": {"stringValue": args.since}},
                                     {"name": "last", "value": {"longValue": last}}])["records"]
        if not recs:
            break
        for r in recs:
            aid, ath, sid, mt, sdl, atz, utz, dot, poly = (val(c) for c in r)
            last = aid
            scanned += 1
            pts = decode_polyline(poly)
            lonlat = [(p[1], p[0]) for p in pts]
            # The matcher scores segment midpoints, so check those too: on a
            # sparse route a midpoint can be on new trail while both ends of
            # its segment are far from it.
            lonlat += [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(lonlat, lonlat[1:])]
            if len(pts) < 2 or near_grid.nearest(lonlat) > NEAR_M:
                continue
            d, ratio = calculate_trail_intersection(pts, trail, TRAIL_TOLERANCE_METERS)
            cur = float(dot or 0)
            if d - cur >= MIN_GAIN_M:
                gains.append(dict(id=aid, athlete_id=ath, start_date_local=sdl,
                                  activity_timezone=atz, user_timezone=utz,
                                  old_dist=cur, new_dist=d, new_time=int((mt or 0) * ratio)))
            # Strava detail candidate: the route's recorded points follow a
            # new stretch for some distance, but the new trail
            # credits it with clearly less than that. That's what a coarse
            # summary polyline does: its points lie on the path actually taken,
            # but the straight segments between them cut corners. Requiring both
            # ends of a segment on the trail excludes a detailed route on a road
            # running beside it. Covers routes that gain nothing and routes that
            # gain only part.
            route = lonlat[:len(pts)]
            # A route that only passes a junction with old trail can't run
            # MIN_CORRIDOR_M along the stretch, so no end trimming is needed.
            on_new = [near_grid.nearest([p]) <= CORRIDOR_POINT_M for p in route]
            corridor = sum(dist_m(a, b) for (a, b), ok_a, ok_b in zip(zip(route, route[1:]), on_new, on_new[1:])
                           if ok_a and ok_b)
            if corridor >= MIN_CORRIDOR_M:
                d_old, _ = calculate_trail_intersection(pts, old_trail, TRAIL_TOLERANCE_METERS)
                credited = d - d_old
                reason = None
                if credited < CREDIT_SHARE * corridor and corridor - credited >= MIN_SHORTFALL_M:
                    reason = (f"{corridor / 1609.34:.2f} mi along new trail, "
                              f"new trail credits {credited / 1609.34:.2f} mi")
                # A stored value above what this route scores on the old trail
                # was kept from a better route (keep-only-higher restores). The
                # increase written is d - cur, so that head start eats into the
                # new trail's credit; a detailed route would recover it. Skip
                # rows already credited with this score (cur == d), e.g. after
                # --apply or a match against the new data.
                elif cur - d_old >= MIN_SHORTFALL_M and abs(d - cur) >= MIN_GAIN_M:
                    reason = (f"stored {cur / 1609.34:.2f} mi is {(cur - d_old) / 1609.34:.2f} mi above "
                              f"this route's old-trail score; credited {max(0.0, d - cur) / 1609.34:.2f} "
                              f"of {credited / 1609.34:.2f} mi new trail")
                if reason:
                    detail_candidates.append((aid, ath, sid, reason))

    print(f"scanned {scanned} activities since {args.since}; {len(gains)} gain "
          f"{sum(g['new_dist'] - g['old_dist'] for g in gains) / 1609.34:.2f} mi "
          f"across {len({g['athlete_id'] for g in gains})} athletes")
    print(f"Strava detail candidates: {len(detail_candidates)}")
    for aid, ath, sid, reason in detail_candidates:
        print(f"  id {aid}: athlete_id {ath}, strava_activity_id {sid}: {reason}")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = os.path.join(args.out, f"baseline-{stamp}{'' if args.apply else '-dryrun'}.csv")
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(gains[0]) if gains else ["id"])
        w.writeheader()
        w.writerows(gains)
    print(f"baseline: {path}")
    if not args.apply:
        print("dry run: nothing written (pass --apply)")
        return

    # Recovery: if an UPDATE fails, the activities after it are not raised.
    # They still gain, so re-running --apply picks them up. Bucket recomputes
    # for already-raised activities are replayed from the baseline CSV above
    # with --recompute-from (a re-run scan would skip those activities).
    updated, update_error, not_raised, uncertain = [], None, 0, []
    for i, g in enumerate(gains):
        try:
            n = exec_sql(UPDATE_SQL, [{"name": "d", "value": {"doubleValue": float(g["new_dist"])}},
                                      {"name": "t", "value": {"longValue": g["new_time"]}},
                                      {"name": "id", "value": {"longValue": g["id"]}}])["numberOfRecordsUpdated"]
        except Exception as e:
            # The UPDATE may have committed with only the response lost (e.g.
            # a timeout). Recompute its buckets anyway: that's idempotent, and
            # if it did commit, a re-run would skip it as no longer gaining.
            update_error = f"UPDATE failed at activity {g['id']}: {e}"
            not_raised = len(gains) - i
            uncertain = [g]
            break
        if n == 1:
            updated.append(g)
    print(f"updated {len(updated)}; skipped {len(gains) - not_raised - len(updated)} (already at or above)")
    rc = recompute_buckets(exec_sql, updated + uncertain, path)
    if update_error:
        print(update_error)
        print(f"NOT DONE: up to {not_raised} activities were not raised. "
              "Re-run this command with --apply to raise them.")
        sys.exit(1)
    sys.exit(rc)


def recompute_buckets(exec_sql, rows, baseline_path):
    """Recompute leaderboard buckets for rows; return a process exit code."""
    done, failed = set(), []
    for g in rows:
        key = (g["athlete_id"], (g["start_date_local"] or "")[:10])
        if key in done or not g["start_date_local"]:
            continue
        done.add(key)
        error = None
        for _ in range(3):
            # leaderboard_agg swallows some SQL errors: is_opted_in() returns
            # False on a failed SELECT, which makes recompute_for_activity
            # return True without touching any bucket. Record every error the
            # callback raises so those still count as a failed attempt.
            sql_errors = []

            def tracked_sql(sql, parameters=None):
                try:
                    return exec_sql(sql, parameters)
                except Exception as e:
                    sql_errors.append(str(e))
                    raise

            try:
                ok = leaderboard_agg.recompute_for_activity(
                    tracked_sql, g["athlete_id"], g["start_date_local"],
                    user_timezone=g["user_timezone"], activity_timezone=g["activity_timezone"])
                if ok and not sql_errors:
                    error = None
                    break
                error = sql_errors[0] if sql_errors else "recompute_for_activity returned False"
            except Exception as e:  # transient Data API errors
                error = str(e)
        if error:
            failed.append((g["id"], error))
    print(f"leaderboard buckets recomputed for {len(done) - len(failed)} athlete-days; failed {len(failed)}")
    for aid, err in failed:
        print(f"  activity {aid}: {err}")
    if failed:
        print(f"REPAIR NEEDED: re-run with --recompute-from {baseline_path}")
        return 1
    return 0


if __name__ == "__main__":
    main()

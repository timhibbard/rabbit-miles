"""Compare two versions of the trail GeoJSON and find genuinely new trail.

A segment that was only redrawn (still within the matcher's tolerance of the
old geometry) is not new. Prints each new stretch and writes:
  <out_dir>/new_stretches.geojson  input for raise_trail_metrics.py
  <out_dir>/new-trail-map.html     open in a browser: new trail in red

No database or Strava access.

Usage:
  python3 find_new_trail.py <old_main> <old_spurs> <new_main> <new_spurs> <out_dir>
"""
import json
import math
import sys
from collections import defaultdict

TOL = 25     # matches TRAIL_TOLERANCE_METERS in match_activity_trail
MIN_RUN = 40  # ignore new runs shorter than this (m)
CELL = 0.002  # grid cell (deg), about 200 m


def dist_m(a, b):
    """Distance in metres between two (lon, lat) points."""
    x = math.radians(b[0] - a[0]) * math.cos(math.radians((a[1] + b[1]) / 2))
    y = math.radians(b[1] - a[1])
    return 6371000 * math.hypot(x, y)


def lines(path):
    out = []
    for f in json.load(open(path))["features"]:
        g = f["geometry"]
        out += [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
    return out


def densify(line, step=10):
    pts = []
    for a, b in zip(line, line[1:]):
        n = max(1, int(dist_m(a, b) / step))
        pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return pts + [tuple(line[-1][:2])]


def point_segment_m(p, a, b):
    """Distance in metres from point p to segment a-b, all (lon, lat).

    Local equirectangular projection around p: accurate at these (sub-km) scales.
    """
    k = math.cos(math.radians(p[1]))
    ax, ay = (a[0] - p[0]) * k, a[1] - p[1]
    bx, by = (b[0] - p[0]) * k, b[1] - p[1]
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / L2))
    return 6371000 * math.radians(math.hypot(ax + t * dx, ay + t * dy))


class SegmentGrid:
    """Nearest distance to a set of polylines, measured to segments, not vertices.

    Comparing against sampled vertices overstates the distance between two
    parallel lines (up to half the sample spacing), so a redraw inside the
    matcher's tolerance could look like new or removed trail.
    """

    def __init__(self, polylines):
        self.cells = defaultdict(list)
        for line in polylines:
            pts = densify(line)  # keeps every segment under ~20 m, far below CELL
            for a, b in zip(pts, pts[1:]):
                for key in {(int(a[0] // CELL), int(a[1] // CELL)), (int(b[0] // CELL), int(b[1] // CELL))}:
                    self.cells[key].append((a, b))

    def nearest(self, p):
        cx, cy = int(p[0] // CELL), int(p[1] // CELL)
        return min((point_segment_m(p, a, b) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                    for a, b in self.cells.get((cx + dx, cy + dy), ())), default=1e9)


def length_mi(line):
    return sum(dist_m(a, b) for a, b in zip(line, line[1:])) / 1609.34


def main(old_main, old_spurs, new_main, new_spurs, out):
    old = lines(old_main) + lines(old_spurs)
    old_grid = SegmentGrid(old)

    runs = []
    for kind, path in (("main", new_main), ("spur", new_spurs)):
        for line in lines(path):
            cur = []
            for p in densify(line):
                if old_grid.nearest(p) > TOL:
                    cur.append(p)
                elif cur:
                    runs.append((kind, cur))
                    cur = []
            if cur:
                runs.append((kind, cur))
    runs = [(k, r) for k, r in runs if length_mi(r) * 1609.34 > MIN_RUN]

    feats = []
    for i, (kind, r) in enumerate(runs, 1):
        mi = length_mi(r)
        print(f"#{i} {kind} {mi:.2f} mi  from {r[0][1]:.5f},{r[0][0]:.5f}  to {r[-1][1]:.5f},{r[-1][0]:.5f}")
        feats.append({"type": "Feature", "properties": {"n": i, "kind": kind, "mi": round(mi, 2)},
                      "geometry": {"type": "LineString", "coordinates": [list(p) for p in r]}})
    if not feats:
        print("No new trail (only redrawn or removed segments). Check removals before publishing.")

    new_grid = SegmentGrid([l for path in (new_main, new_spurs) for l in lines(path)])
    gone = 0.0
    for line in old:
        pts = densify(line)
        gone += sum(dist_m(a, b) for a, b in zip(pts, pts[1:]) if new_grid.nearest(a) > TOL)
    gone /= 1609.34
    print(f"old trail no longer covered by new data: {gone:.2f} mi"
          + ("  <-- trail removed or rerouted: use docs/trail-rematch-runbook.md" if gone > 0.05 else ""))

    new_fc = {"type": "FeatureCollection", "features": feats}
    json.dump(new_fc, open(f"{out}/new_stretches.geojson", "w"))
    all_fc = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {}, "geometry": {"type": "LineString", "coordinates": l}}
        for path in (new_main, new_spurs) for l in lines(path)]}
    open(f"{out}/new-trail-map.html", "w").write(MAP_HTML % (json.dumps(all_fc), json.dumps(new_fc)))
    print(f"wrote {out}/new_stretches.geojson and {out}/new-trail-map.html")


MAP_HTML = """<!doctype html><html><head><meta charset=utf-8><title>New trail</title>
<link rel=stylesheet href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>html,body,#m{height:100%%;margin:0}.k{position:absolute;z-index:999;top:10px;right:10px;
background:#fff;padding:8px 12px;font:14px system-ui;border-radius:6px;box-shadow:0 1px 4px #0004}</style>
</head><body><div id=m></div><div class=k><span style="color:#1565c0">&#9473;&#9473;</span> trail
<br><span style="color:#d32f2f">&#9473;&#9473;</span> new (click for length)</div><script>
const m=L.map('m');L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',
{maxZoom:19,attribution:'&copy; OpenStreetMap'}).addTo(m);
L.geoJSON(%s,{style:{color:'#1565c0',weight:3,opacity:.6}}).addTo(m);
const n=L.geoJSON(%s,{style:{color:'#d32f2f',weight:7},onEachFeature:(f,l)=>
l.bindPopup('#'+f.properties.n+': '+f.properties.mi+' mi new')}).addTo(m);
n.getLayers().length?m.fitBounds(n.getBounds().pad(0.6)):m.setView([34.85,-82.4],12);
</script></body></html>"""

if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    main(*sys.argv[1:6])

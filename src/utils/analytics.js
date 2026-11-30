import ReactGA from 'react-ga4';

const MEASUREMENT_ID = import.meta.env.VITE_GA_MEASUREMENT_ID;
const IS_PRODUCTION = import.meta.env.PROD;

// Initialize GA4
export const initGA = () => {
  if (!MEASUREMENT_ID) {
    console.warn('Google Analytics Measurement ID not found');
    return;
  }

  // Only track in production (optional - can enable in dev for testing)
  if (!IS_PRODUCTION) {
    console.log('GA4 disabled in development mode');
    return;
  }

  ReactGA.initialize(MEASUREMENT_ID, {
    gtagOptions: {
      send_page_view: false, // We'll manually track page views
    },
  });

  console.log('GA4 initialized:', MEASUREMENT_ID);
};

// What GA may see of a URL: the path only, with identifiers replaced. Query
// strings and hashes are dropped (the OAuth callback carries Strava's `code`
// and `state` there), and /activity/<id> becomes /activity/:id.
export const sanitizePath = (path) => {
  const pathname = String(path || '/').split(/[?#]/)[0] || '/';
  return pathname.replace(/^\/activity\/[^/]+/, '/activity/:id');
};

// A referrer without its query string or hash; same-site referrers also get
// their path sanitized.
const sanitizeReferrer = (referrer) => {
  if (!referrer) return '';
  try {
    const url = new URL(referrer);
    return url.origin === window.location.origin
      ? url.origin + sanitizePath(url.pathname)
      : url.origin + url.pathname;
  } catch {
    return '';
  }
};

let lastPageLocation = null;

// Track page views
export const trackPageView = (path, title) => {
  if (!MEASUREMENT_ID || !IS_PRODUCTION) return;

  const page = sanitizePath(path);
  const pageLocation = window.location.origin + page;
  // gtag attaches page_location and page_referrer (by default the full
  // current and previous URLs, query strings included) to every hit, so set
  // sanitized values for this page and every event sent from it.
  const pageReferrer = lastPageLocation ?? sanitizeReferrer(document.referrer);
  lastPageLocation = pageLocation;
  ReactGA.set({ page_location: pageLocation, page_path: page, page_referrer: pageReferrer });
  // gtag ignores a `set` page_referrer on page views and substitutes the
  // previous raw URL, so pass both values on the event itself as well.
  ReactGA.send({
    hitType: 'pageview',
    page,
    title: title,
    page_location: pageLocation,
    page_referrer: pageReferrer,
  });
};

// Track custom events
export const trackEvent = (category, action, label = null, value = null) => {
  if (!MEASUREMENT_ID || !IS_PRODUCTION) return;

  const eventParams = {
    category,
    action,
  };

  if (label) eventParams.label = label;
  if (value !== null) eventParams.value = value;

  // Attribute the event to the page it happened on. A page's mount effect
  // (e.g. trackStaticPageView) runs before the router-level trackPageView, so
  // the sanitized location set there would still be the previous page's.
  const page = sanitizePath(window.location.pathname);
  ReactGA.set({ page_location: window.location.origin + page, page_path: page });
  ReactGA.event(eventParams);
};

// Track specific user actions
export const analytics = {
  // Authentication events
  trackLogin: () => {
    trackEvent('Auth', 'login', 'Strava OAuth Success');
  },

  trackLogout: () => {
    trackEvent('Auth', 'logout', 'User Disconnected');
  },

  // Activity events
  trackActivityView: (activityId) => {
    trackEvent('Activity', 'view', `Activity ${activityId}`);
  },

  trackActivitiesRefresh: () => {
    trackEvent('Activity', 'refresh', 'Manual Refresh');
  },

  trackActivityDetail: (activityId) => {
    trackEvent('Activity', 'view_detail', `Activity ${activityId}`);
  },

  // Leaderboard events
  trackLeaderboardView: (window, activityType) => {
    trackEvent('Leaderboard', 'view', `${window}_${activityType}`);
  },

  trackLeaderboardFilter: (filter) => {
    trackEvent('Leaderboard', 'filter', filter);
  },

  // Settings events
  trackSettingsUpdate: (setting) => {
    trackEvent('Settings', 'update', setting);
  },

  trackEmailVerification: (status) => {
    trackEvent('Settings', 'email_verification', status);
  },

  // Support/donation events
  trackSupportPageView: () => {
    trackEvent('Support', 'page_view', 'Support Page');
  },

  // placement: where the link was clicked (e.g. 'about', 'footer', 'dashboard')
  trackDonationClick: (platform, placement = null) => {
    trackEvent('Support', 'donation_click', placement ? `${platform}:${placement}` : platform);
  },

  trackSupportBannerDismiss: () => {
    trackEvent('Support', 'banner_dismiss', 'Support Banner');
  },

  // Error tracking
  trackError: (errorType, errorMessage) => {
    trackEvent('Error', errorType, errorMessage);
  },

  // Trail matching
  trackTrailMatch: (trailName, distanceMiles) => {
    trackEvent('Trail', 'match', trailName, Math.round(distanceMiles));
  },

  // Admin events
  trackAdminAccess: () => {
    trackEvent('Admin', 'access', 'Admin Page View');
  },

  // About/Privacy/Terms
  trackStaticPageView: (pageName) => {
    trackEvent('StaticPage', 'view', pageName);
  },
};

export default analytics;

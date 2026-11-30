import analytics from '../utils/analytics';

export const BUY_ME_A_COFFEE_URL = 'https://buymeacoffee.com/rabbitmiles';

// A plain link to the tip page. Deliberately not Buy Me a Coffee's embed
// script or widget, so nothing loads from their site until someone clicks.
function BuyMeACoffeeLink({ placement, className, children }) {
  return (
    <a
      href={BUY_ME_A_COFFEE_URL}
      target="_blank"
      rel="noopener noreferrer"
      className={className}
      onClick={() => analytics.trackDonationClick('buymeacoffee', placement)}
    >
      {children}
    </a>
  );
}

export default BuyMeACoffeeLink;

import { useEffect } from 'react';
import { Link } from 'react-router-dom';
import analytics from '../utils/analytics';
import BuyMeACoffeeLink from '../components/BuyMeACoffeeLink';

function About() {
  useEffect(() => {
    analytics.trackStaticPageView('About');
  }, []);
  const originStory = {
    year: 2026,
    challenge: "great burrito challenge",
    lapNumber: "14 or 15",
    conceptCreator: {
      name: "Blake Pratt",
      stravaUrl: "https://www.strava.com/athletes/25516095"
    },
    sherpaTarget: {
      name: "Miles Bryan",
      stravaUrl: "https://www.strava.com/athletes/57681885"
    },
    instagramPost: "https://www.instagram.com/p/DTdzTCZEuzt/"
  };

  const supportInfo = {
    apps: [
      {
        title: "On Pace For",
        description: "See where your steps, exercise minutes and activity rings will land by the end of the day, week, month or year. For iPhone and Apple Watch.",
        url: "https://apps.apple.com/us/app/on-pace-for/id6773984353"
      },
      {
        title: "Cold or Allergy",
        description: "Log how you feel alongside pollen, mold and air quality, and find out whether it's a cold or allergies.",
        url: "https://apps.apple.com/us/app/cold-or-allergy/id6838513617"
      },
      {
        title: "Hour Line",
        description: "A compass that points to the nearest time zone borders and tells you how far away each one is.",
        url: "https://apps.apple.com/us/app/hour-line-zone-compass/id6838770437"
      }
    ],
    creator: {
      name: "Tim Hibbard",
      stravaUrl: "https://www.strava.com/athletes/3519964"
    }
  };

  const trailDataCredits = {
    maintainer: {
      displayName: "Mike Nice",
      websiteUrl: "https://greenvilleopenmap.info/"
    },
    openDataHub: "https://data.openupstate.org/map-layers",
    geoJsonSources: [
      { label: "SRT Main", fileUrl: "https://greenvilleopenmap.info/SwampRabbitWays.geojson" },
      { label: "SRT Spurs", fileUrl: "https://greenvilleopenmap.info/SwampRabbitConnectors.geojson" }
    ]
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="bg-white rounded-lg shadow-md p-8">
          <div className="mb-8">
            <h1 className="text-4xl font-bold text-gray-900 mb-4">
              About RabbitMiles
            </h1>
            <div className="h-1 w-20 bg-orange-600 rounded"></div>
          </div>
          
          <div className="prose prose-lg max-w-none text-gray-700">
            <section className="mb-10">
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <span className="text-3xl mr-3">🌯</span>
                The Origin Story
              </h2>
              <div className="bg-orange-50 border-l-4 border-orange-600 p-6 mb-6">
                <p className="mb-4 leading-relaxed">
                  During the{' '}
                  <a 
                    href={originStory.instagramPost}
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="text-orange-600 hover:text-orange-700 underline font-medium"
                  >
                    {originStory.challenge} of {originStory.year}
                  </a>
                  , a group of runners decided to spend hours running the same .25-mile burrito segment on the Swamp Rabbit Trail. No regrets. Some regrets.
                </p>
                <p className="mb-4 leading-relaxed">
                  We were all running.{' '}
                  <a 
                    href={originStory.sherpaTarget.stravaUrl}
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="text-orange-600 hover:text-orange-700 underline font-medium"
                  >
                    {originStory.sherpaTarget.name}
                  </a>
                  {' '}was on a mission to log the most miles on that segment so he could win free burritos for a year. Stakes were high. The segment was short. The laps were endless.
                </p>
                <p className="mb-4 leading-relaxed">
                  Somewhere around lap {originStory.lapNumber}, after doing the same math wrong multiple times,{' '}
                  <a 
                    href={originStory.conceptCreator.stravaUrl}
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="text-orange-600 hover:text-orange-700 underline font-medium"
                  >
                    {originStory.conceptCreator.name}
                  </a>
                  {' '}finally asked the question that broke us all:
                </p>
                <blockquote className="border-l-4 border-orange-400 pl-4 italic text-gray-800 text-lg">
                  &ldquo;I wish there was an app that showed me how many miles I&apos;ve run on the Swamp Rabbit Trail.&rdquo;
                </blockquote>
                <p className="mt-4 leading-relaxed font-medium text-gray-900">
                  And just like that, RabbitMiles was born. 🐰
                </p>
              </div>
            </section>

            <section className="mb-10">
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <span className="text-3xl mr-3">💡</span>
                What We Do
              </h2>
              <p className="mb-4 leading-relaxed">
                RabbitMiles connects to your Strava account and automatically tracks every mile 
                you run on the Swamp Rabbit Trail. No manual logging, no guesswork—just pure data 
                showing you exactly how much you&apos;ve conquered of this amazing trail.
              </p>
            </section>

            <section className="mb-10">
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <span className="text-3xl mr-3">🤝</span>
                Support This Project
              </h2>
              <div className="space-y-4">
                <p className="leading-relaxed">
                  RabbitMiles is a free passion project built for the running community, with no ads
                  and no paywall. Running it does cost money: the biggest bill is the Strava
                  subscription that API access requires, plus hosting, servers and the domain name.
                  If you find it useful, here&apos;s how you can help, including trying my other apps:
                </p>
                <div className="bg-gray-50 rounded-lg p-6 space-y-4">
                  <div className="flex items-start">
                    <div className="flex-shrink-0">
                      <svg className="h-6 w-6 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 8h12v6a5 5 0 01-5 5H9a5 5 0 01-5-5V8zm12 2h1.5a2.5 2.5 0 010 5H16M7 2v3m4-3v3"></path>
                      </svg>
                    </div>
                    <div className="ml-4">
                      <h3 className="text-lg font-medium text-gray-900">
                        Buy Me a Coffee
                      </h3>
                      <p className="mt-1 text-gray-600">
                        Leave a tip to help cover the Strava subscription and hosting
                      </p>
                      <BuyMeACoffeeLink
                        placement="about"
                        className="mt-2 inline-flex items-center text-orange-600 hover:text-orange-700 font-medium"
                      >
                        Leave a tip
                        <svg className="ml-1 h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5l7 7-7 7"></path>
                        </svg>
                      </BuyMeACoffeeLink>
                    </div>
                  </div>
                  {supportInfo.apps.map((app) => (
                    <div key={app.url} className="flex items-start">
                      <div className="flex-shrink-0">
                        <svg className="h-6 w-6 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z"></path>
                        </svg>
                      </div>
                      <div className="ml-4">
                        <h3 className="text-lg font-medium text-gray-900">
                          {app.title}
                        </h3>
                        <p className="mt-1 text-gray-600">
                          {app.description}
                        </p>
                        <a
                          href={app.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          aria-label={`Get ${app.title} on the App Store`}
                          className="mt-2 inline-flex items-center text-orange-600 hover:text-orange-700 font-medium"
                        >
                          Get it on the App Store
                          <svg className="ml-1 h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5l7 7-7 7"></path>
                          </svg>
                        </a>
                      </div>
                    </div>
                  ))}
                  <div className="flex items-start">
                    <div className="flex-shrink-0">
                      <svg className="h-6 w-6 text-orange-600" fill="currentColor" viewBox="0 0 24 24">
                        <path d="M15.387 17.944l-2.089-4.116h-3.065L15.387 24l5.15-10.172h-3.066m-7.008-5.599l2.836 5.598h4.172L10.463 0l-7 13.828h4.169"></path>
                      </svg>
                    </div>
                    <div className="ml-4">
                      <h3 className="text-lg font-medium text-gray-900">
                        Follow on Strava
                      </h3>
                      <p className="mt-1 text-gray-600">
                        Connect with the creator and stay updated
                      </p>
                      <a 
                        href={supportInfo.creator.stravaUrl}
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="mt-2 inline-flex items-center text-orange-600 hover:text-orange-700 font-medium"
                      >
                        Follow {supportInfo.creator.name}
                        <svg className="ml-1 h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5l7 7-7 7"></path>
                        </svg>
                      </a>
                    </div>
                  </div>
                </div>
              </div>
            </section>

            <section className="mb-10">
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <span className="text-3xl mr-3">🗺️</span>
                Trail Mapping Data
              </h2>
              <div className="bg-blue-50 border-l-4 border-blue-600 p-6">
                <p className="mb-4 leading-relaxed">
                  All trail mapping information powering RabbitMiles is created and maintained by{' '}
                  <a 
                    href={trailDataCredits.maintainer.websiteUrl}
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="text-blue-600 hover:text-blue-700 underline font-medium"
                  >
                    {trailDataCredits.maintainer.displayName}
                  </a>
                  , who generously provides this data at no cost to enable projects like this.
                </p>
                <div className="space-y-3">
                  <div>
                    <p className="text-sm font-semibold text-gray-900 mb-2">GeoJSON Data Files:</p>
                    <ul className="list-disc list-inside space-y-1 ml-2">
                      {trailDataCredits.geoJsonSources.map((sourceItem, idx) => (
                        <li key={idx} className="text-gray-700">
                          <a 
                            href={sourceItem.fileUrl}
                            target="_blank" 
                            rel="noopener noreferrer"
                            className="text-blue-600 hover:text-blue-700 underline"
                          >
                            {sourceItem.label}
                          </a>
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div className="pt-2">
                    <p className="text-sm text-gray-700">
                      Additional open source datasets for the Greenville area can be explored at{' '}
                      <a 
                        href={trailDataCredits.openDataHub}
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="text-blue-600 hover:text-blue-700 underline"
                      >
                        OpenUpstate Map Layers
                      </a>
                      .
                    </p>
                  </div>
                </div>
              </div>
            </section>

            <section className="mb-10">
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <span className="text-3xl mr-3">📊</span>
                How Calculations Work
              </h2>
              <div className="bg-gray-50 rounded-lg p-6 space-y-4">
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Distance on Trail</h3>
                  <p className="text-gray-700 leading-relaxed">
                    RabbitMiles analyzes your activity's GPS path and calculates how much of your run 
                    or ride was within 25 meters of the Swamp Rabbit Trail. This gives you an accurate 
                    count of miles actually spent on the trail, rather than just total activity distance.
                  </p>
                </div>
                
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Projections</h3>
                  <p className="text-gray-700 leading-relaxed">
                    Weekly, monthly, and yearly projections use a simple straight-line extrapolation 
                    based on your progress so far. The formula is: 
                    <code className="mx-1 px-2 py-1 bg-white rounded text-sm font-mono">
                      projected = (current_distance / days_elapsed) × total_days
                    </code>
                    For example, if you've run 10 miles in the first 3 days of a week, you're on track 
                    for approximately 23.3 miles by Sunday. These are estimates and will change as you 
                    log more activities.
                  </p>
                </div>
                
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Trend Indicators</h3>
                  <p className="text-gray-700 leading-relaxed">
                    Trend arrows (↗ up or ↘ down) compare your projected total for the current period 
                    against the actual total from the previous period. An upward trend means you're on 
                    pace to exceed last period's mileage. Trends only appear when there's data from a 
                    previous period to compare against.
                  </p>
                </div>
                
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Time Periods</h3>
                  <p className="text-gray-700 leading-relaxed">
                    Weeks run Monday through Sunday. Months and years follow standard calendar boundaries. 
                    All calculations use your activity's local time to ensure accurate period assignments.
                  </p>
                </div>
              </div>
            </section>

            <section className="mb-8">
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <span className="text-3xl mr-3">🏃</span>
                Built for Runners, By Runners
              </h2>
              <p className="leading-relaxed">
                This app was born out of a real need from real runners hitting real miles. 
                We hope it helps you track your progress and maybe even motivates you to 
                put in a few more laps on the Swamp Rabbit Trail.
              </p>
            </section>
          </div>

          <div className="mt-10 pt-6 border-t border-gray-200">
            <Link 
              to="/" 
              className="text-orange-600 hover:text-orange-700 font-medium inline-flex items-center focus:outline-none focus:underline"
            >
              <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"></path>
              </svg>
              Back to Dashboard
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}

export default About;

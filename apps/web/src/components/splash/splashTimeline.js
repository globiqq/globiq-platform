// ------------------------------------------------------------
// Splash timeline (all values in seconds)
//
// One place controls the whole intro.
// The CSS reads these values through CSS variables,
// and the JS timers (mount the app + exit) read them directly.
//
// Order of the story:
//   1. a soft light opens and the globe spins out of it
//   2. the truck drives in
//   3. the ship sails in
//   4. the plane swoops in, leaving a trail of smoke
//   5. smoke puffs rise around everything and turn into the green / gold line
//   6. "Welcome To Globiq" appears
// ------------------------------------------------------------

export const TIMELINE = {
  atmosphereDuration: 2.2,

  globeStart: 0.25,
  globeDuration: 1.7,

  truckStart: 1.3,
  truckDuration: 1.25,

  shipStart: 1.9,
  shipDuration: 1.5,

  planeStart: 2.55,
  planeDuration: 1.35,

  // The smoke starts when the plane is nearly in place; the coloured line
  // is uncovered behind it, left to right, at the same pace.
  smokeStart: 3.4,
  swooshStart: 3.5,
  swooshDuration: 1.3,

  // "Welcome To" first, then the brand name letter by letter.
  textStart: 4.95,
  brandStart: 5.45,
  brandStagger: 0.085,
  textDuration: 1.1,

  taglineStart: 6.4,

  // The app is mounted quietly while the finished screen holds still,
  // then the splash fades out.
  prepareAfterText: 0.5,
  holdAfterText: 2.3,
  exitDuration: 0.9,
}

// Build the CSS variables used by LogoEmblem.css and SplashScreen.css
export function buildCssVars() {
  const seconds = (value) => `${value}s`

  return {
    '--t-atmos-duration': seconds(TIMELINE.atmosphereDuration),
    '--t-globe-start': seconds(TIMELINE.globeStart),
    '--t-globe-duration': seconds(TIMELINE.globeDuration),
    '--t-truck-start': seconds(TIMELINE.truckStart),
    '--t-truck-duration': seconds(TIMELINE.truckDuration),
    '--t-ship-start': seconds(TIMELINE.shipStart),
    '--t-ship-duration': seconds(TIMELINE.shipDuration),
    '--t-plane-start': seconds(TIMELINE.planeStart),
    '--t-plane-duration': seconds(TIMELINE.planeDuration),
    '--t-smoke-start': seconds(TIMELINE.smokeStart),
    '--t-swoosh-start': seconds(TIMELINE.swooshStart),
    '--t-swoosh-duration': seconds(TIMELINE.swooshDuration),
    '--t-text-start': seconds(TIMELINE.textStart),
    '--t-brand-start': seconds(TIMELINE.brandStart),
    '--t-brand-stagger': seconds(TIMELINE.brandStagger),
    '--t-text-duration': seconds(TIMELINE.textDuration),
    '--t-tagline-start': seconds(TIMELINE.taglineStart),
    '--t-exit-duration': seconds(TIMELINE.exitDuration),
  }
}

// Seconds from the start until the last letter of the brand has arrived.
export function getTextEnd(brandName) {
  return (
    TIMELINE.brandStart +
    Math.max(brandName.length - 1, 0) * TIMELINE.brandStagger +
    TIMELINE.textDuration
  )
}

export function getPrepareAt(brandName) {
  return getTextEnd(brandName) + TIMELINE.prepareAfterText
}

// Time (seconds) when the splash should start leaving.
export function getExitStart(brandName) {
  return getTextEnd(brandName) + TIMELINE.holdAfterText
}

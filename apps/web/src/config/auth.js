// ------------------------------------------------------------
// Auth pages (Sign In, Sign Up, Forgot / Reset password)
// ------------------------------------------------------------

// Sign-in and sign-out do NOT use this: they call the same-origin /auth/ routes
// (services/sessionApi.js). This URL is only for sign up, reset and onboarding.
// Base URL of that auth API, for example 'http://localhost:8000/api/auth'.
// While it is null the forms are fully working on the screen (validation,
// messages, page-to-page animation) but nothing is sent anywhere.
// See src/services/authApi.js for the endpoints the forms will call.
export const AUTH_API_URL = null

// Paths that use the split auth screen. Moving between two of them plays
// the plane animation instead of the normal page loader.
export const AUTH_PATHS = ['/sign-in', '/sign-up', '/forgot-password', '/reset-password']

export function isAuthPath(pathname) {
  return AUTH_PATHS.includes(pathname)
}

// The steps after sign up: verify the e-mail, set up the company, complete the profile.
export const ONBOARDING_PATHS = [
  '/verify-email',
  '/company-setup',
  '/company/create',
  '/company/join',
  '/complete-profile',
  '/all-set',
]

export function isOnboardingPath(pathname) {
  return ONBOARDING_PATHS.includes(pathname)
}

// Moving between any two of these pages never shows the big logo loader.
export function isFlowPath(pathname) {
  return isAuthPath(pathname) || isOnboardingPath(pathname)
}

// Without a Backend, this is the e-mail code that the demo accepts.
// Any other 6 digits are treated as a wrong code (so the "wrong code" animation can be tried).
export const DEMO_VERIFY_CODE = '472961'
export const VERIFY_CODE_LENGTH = 6
export const RESEND_SECONDS = 60

// Rules shown under the password fields.
export const PASSWORD_MIN_LENGTH = 12

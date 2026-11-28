import { AUTH_API_URL, DEMO_VERIFY_CODE } from '../config/auth.js'

// ------------------------------------------------------------
// Auth requests.
//
// Every function returns a Promise. When AUTH_API_URL is null (no
// Backend yet) they wait a moment and resolve with { demo: true },
// so the screens can be built and tested without a server.
//
// Endpoints expected from the Backend (JSON in / JSON out):
//   POST {AUTH_API_URL}/login/            { email, password, remember }
//   POST {AUTH_API_URL}/register/         { full_name, email, password }
//   POST {AUTH_API_URL}/password-reset/   { email }
//   POST {AUTH_API_URL}/password-reset/confirm/   { token, password }
//   POST {AUTH_API_URL}/verify-email/             { email, code }   (wrong code: 400)
//   POST {AUTH_API_URL}/verify-email/resend/      { email }
//   POST {AUTH_API_URL}/company/                  { name, type, country, ... }
//   POST {AUTH_API_URL}/company/join/             { invitation_code, ... }
//   POST {AUTH_API_URL}/profile/                  { full_name, job_title, ... }
// ------------------------------------------------------------

const DEMO_DELAY_MS = 900

function wait(ms) {
  return new Promise((resolve) => window.setTimeout(resolve, ms))
}

async function post(path, body) {
  if (!AUTH_API_URL) {
    await wait(DEMO_DELAY_MS)
    return { demo: true }
  }

  const response = await fetch(`${AUTH_API_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify(body),
  })

  let data = null

  try {
    data = await response.json()
  } catch (error) {
    // The response had no JSON body.
  }

  if (!response.ok) {
    const message = (data && (data.detail || data.message)) || null
    const failure = new Error(message || `Request failed (${response.status})`)
    failure.status = response.status
    failure.hasServerMessage = Boolean(message)
    throw failure
  }

  return data || {}
}

export const signIn = ({ email, password, remember }) =>
  post('/login/', { email, password, remember })

export const signUp = ({ fullName, email, password }) =>
  post('/register/', { full_name: fullName, email, password })

export const requestPasswordReset = ({ email }) => post('/password-reset/', { email })

export const confirmPasswordReset = ({ token, password }) =>
  post('/password-reset/confirm/', { token, password })

// The code check takes a moment on purpose in demo mode, so the "checking" animation can be seen.
export async function verifyEmail({ email, code }) {
  if (!AUTH_API_URL) {
    await wait(1400)

    if (code !== DEMO_VERIFY_CODE) {
      const failure = new Error('Wrong code')
      failure.status = 400
      throw failure
    }

    return { demo: true }
  }

  return post('/verify-email/', { email, code })
}

export const resendVerification = ({ email }) => post('/verify-email/resend/', { email })

export const saveCompany = (data) => post('/company/', data)

export const requestCompanyAccess = (data) => post('/company/join/', data)

export const saveProfile = (data) => post('/profile/', data)

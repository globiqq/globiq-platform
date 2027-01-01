// Where the app may continue after sign-in (AC-001-11, AC-EP05-073-12):
// only a listed local route of App.jsx. Everything else becomes /dashboard.
// Opening a listed route grants nothing: the workspace gate still decides.

const ID = '[A-Za-z0-9_-]+'

const ROUTES = [
  'activity|tasks|insights',
  `search(/results|/compare|/company(/${ID})?)?`,
  'documents(/processing|/validation|/library|/history|/review)?',
  `documents/local-agent(/excel(/${ID})?)?`,
  `workspace(/new|/company(/edit)?|/case(/${ID}(/documents|/activity|/edit)?)?)?`,
  `notifications(/view/${ID}|/messages(/new|/thread(/${ID})?)?|/preferences|/history|/rules)?`,
  `team(/invite|/member(/${ID})?|/requests(/${ID})?|/roles(/${ID}/edit)?|/teams|/audit)?`,
  `settings(/${ID})?`,
  `help(/center|/knowledge|/article(/${ID})?|/tickets(/${ID})?|/contact)?`,
  `sentinelx(/${ID})*`,
]

const ALLOWED = new RegExp(`^/dashboard(/(${ROUTES.join('|')}))?$`)

export function safeDestination(path) {
  return typeof path === 'string' && ALLOWED.test(path) ? path : '/dashboard'
}

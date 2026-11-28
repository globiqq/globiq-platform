import { useMemo } from 'react'

import { useAuth } from '../authContext.jsx'

import { COUNTRY_CODES, LANGUAGE_CODES, ONB_TEXT, namesFor } from './onboardText.js'

// ------------------------------------------------------------
// Items of the drop-down lists, in the language of the page.
// The VALUE of each item is always the English text (what the Backend gets),
// the LABEL is translated.
// ------------------------------------------------------------

export function useOnbOptions() {
  const { t, lang } = useAuth()

  return useMemo(() => {
    const english = ONB_TEXT.en
    const pair = (key) => t.onb[key].map((label, index) => ({ value: english[key][index], label }))

    return {
      types: pair('companyTypes'),
      industries: pair('industries'),
      sizes: pair('sizes'),
      departments: pair('departments'),
      markets: pair('markets'),
      countries: namesFor(lang, 'region', COUNTRY_CODES),
      languages: namesFor(lang, 'language', LANGUAGE_CODES),
    }
  }, [t, lang])
}

// Reads what the visitor typed on the sign-up page (kept for this tab only).
export function readOnboarding() {
  try {
    return JSON.parse(window.sessionStorage.getItem('globiq-onboarding') || '{}')
  } catch (error) {
    return {}
  }
}

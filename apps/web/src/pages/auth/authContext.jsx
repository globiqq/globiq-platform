import { createContext, useContext } from 'react'

// ------------------------------------------------------------
// Shared by the auth layout and the four pages.
//
//   useAuth()  -> { t, lang, setLang, go, variant, flying }
//   <AuthLink> -> a link that plays the plane animation
// ------------------------------------------------------------

export const AuthContext = createContext(null)

export function useAuth() {
  return useContext(AuthContext)
}

// Opens normally with Ctrl / middle click.
export function AuthLink({ to, state, className, children, ...rest }) {
  const { go } = useAuth()

  const onClick = (event) => {
    if (
      event.defaultPrevented ||
      event.button !== 0 ||
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey
    ) {
      return
    }

    event.preventDefault()
    go(to, { state })
  }

  return (
    <a href={to} className={className} onClick={onClick} {...rest}>
      {children}
    </a>
  )
}

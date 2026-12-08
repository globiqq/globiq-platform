import useThemeReveal from './useThemeReveal.js'

export default function ThemeToggle() {
  const { isDark, switchFrom } = useThemeReveal()

  return (
    <button type="button" className="theme-toggle" aria-label="Night mode" aria-pressed={isDark}
      title={isDark ? 'Switch to light mode' : 'Switch to night mode'} onClick={switchFrom}>
      <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">
        <path d="M11.2 2.1a10 10 0 1 0 10.7 13.2A8.2 8.2 0 0 1 11.2 2.1Z" />
      </svg>
    </button>
  )
}

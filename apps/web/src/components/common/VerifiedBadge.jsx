// Green round badge with a white tick (verified supplier).
export default function VerifiedBadge({ size = 22 }) {
  return (
    <svg
      className="verified-badge"
      width={size}
      height={size}
      viewBox="0 0 24 24"
      role="img"
      aria-label="Verified supplier"
    >
      <circle cx="12" cy="12" r="11" fill="var(--green-mid)" />
      <path
        d="M7 12.5l3.2 3.2L17 8.8"
        fill="none"
        stroke="#ffffff"
        strokeWidth="2.4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}

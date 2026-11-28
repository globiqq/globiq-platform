// ------------------------------------------------------------
// Feature flags for public-page elements that go beyond the
// current MVP scope (see Globiq MVP Roadmap v1.0):
//
//   - Marketplace = BROWSE ONLY (no Search, no ranking)
//   - Synthetic suppliers must never look "verified"
//
// The supplied designs DO include these elements, so they are
// ON by default to match the mockups exactly.
// Switch a flag to false to get the MVP-safe version.
// ------------------------------------------------------------

export const FEATURES = {
  // "Ask Globiq..." AI input in the Home / How It Works hero.
  askBar: true,

  // Search box, tabs, filters and sort on the Explore Trade page.
  tradeSearch: true,

  // Green "verified" ticks and the "Verified Supplier" panel.
  // When false, a "Demo / Synthetic supplier" label is shown instead.
  verifiedBadges: true,

  // "Request Contact" / "Request Quote" actions on supplier pages.
  supplierActions: true,
}

// The contact form has no backend endpoint yet.
// Put the real URL here once the Backend contract is agreed.
export const CONTACT_API_URL = null

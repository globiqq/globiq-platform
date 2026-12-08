import { useLocation } from 'react-router-dom'

import Footer from './Footer.jsx'
import Header from './Header.jsx'
import ScrollToTop from './ScrollToTop.jsx'

import '../common/common.css'
import './PageShell.css'

// ------------------------------------------------------------
// Every public page lives inside this shell:
//   header  ->  page content  ->  footer
//
//   offset: true for pages WITHOUT a hero image, so the
//           floating header does not cover the first block.
// ------------------------------------------------------------
export default function PageShell({ offset = false, children }) {
  const { pathname } = useLocation()

  return (
    <div className="page public-site">
      <a href="#main" className="skip-link">
        Skip to content
      </a>

      <ScrollToTop />
      <Header />

      <main
        id="main"
        key={pathname}
        className={`page__main page-enter ${offset ? 'page__main--offset' : ''}`}
      >
        {children}
      </main>

      <Footer />
    </div>
  )
}

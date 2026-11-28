import { Link } from 'react-router-dom'

import { BRAND_NAME, BRAND_TAGLINE } from '../../config/brand.js'
import {
  FOOTER_COLUMNS,
  LEGAL_LINKS,
  SOCIAL_LINKS,
} from '../../data/navigation.js'
import BrandLogo from '../brand/LogoMark.jsx'
import Icon from '../common/Icon.jsx'

import './Footer.css'

export default function Footer() {
  const year = new Date().getFullYear()

  return (
    <footer className="site-footer">
      <div className="container site-footer__inner">
        <div className="site-footer__top">
          {/* ---------- Brand ---------- */}
          <div className="site-footer__brand">
            <BrandLogo size={88} />
            <p>{BRAND_TAGLINE}</p>
          </div>

          {/* ---------- Link columns ---------- */}
          <nav className="site-footer__columns" aria-label="Footer">
            {FOOTER_COLUMNS.map((column) => (
              <div key={column.title} className="site-footer__column">
                <h3>{column.title}</h3>

                <ul>
                  {column.links.map((link) => (
                    <li key={link.label}>
                      <Link to={link.to}>{link.label}</Link>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </nav>

          {/* ---------- Social ---------- */}
          <ul className="site-footer__social" aria-label="Social media">
            {SOCIAL_LINKS.map((item) => (
              <li key={item.label}>
                <a
                  href={item.href}
                  target="_blank"
                  rel="noopener noreferrer"
                  aria-label={item.label}
                >
                  <Icon name={item.icon} size={20} />
                </a>
              </li>
            ))}
          </ul>
        </div>

        {/* ---------- Bottom bar ---------- */}
        <div className="site-footer__bottom">
          <p>
            &copy; {year} {BRAND_NAME}. All rights reserved.
          </p>

          <ul className="site-footer__legal">
            {LEGAL_LINKS.map((link) => (
              <li key={link.label}>
                <Link to={link.to}>{link.label}</Link>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Huge background wordmark: decoration only, never blocks clicks */}
      <div className="site-footer__wordmark" aria-hidden="true">
        <span>{BRAND_NAME.toUpperCase()}</span>
      </div>
    </footer>
  )
}

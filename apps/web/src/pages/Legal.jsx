import { useEffect, useState } from 'react'

import { PolicyLayout, Toggle } from '../components/common/Blocks.jsx'
import Button from '../components/common/Button.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import PageHero from '../components/common/PageHero.jsx'
import PageShell from '../components/layout/PageShell.jsx'

import './Guides.css'

// ------------------------------------------------------------
// Privacy Policy, Terms of Service, Cookie Policy.
// The wording is placeholder text from the design - have it
// reviewed by a lawyer before launch.
// ------------------------------------------------------------

const DATE = 'Nov 20, 2026'

function Items({ items, cols = 4 }) {
  return (
    <div className="policy__grid" style={{ '--cols': cols }}>
      {items.map(([icon, title, text]) => (
        <div key={title} className="policy__item">
          <Icon name={icon} size={34} strokeWidth={1.5} />
          <strong>{title}</strong>
          <span>{text}</span>
        </div>
      ))}
    </div>
  )
}

function Checks({ items, cross = false }) {
  return (
    <ul className={`policy__checks${cross ? ' policy__checks--x' : ''}`}>
      {items.map((item) => (
        <li key={item}>
          <Icon name={cross ? 'x' : 'checkCircle'} size={18} />
          {item}
        </li>
      ))}
    </ul>
  )
}

function Mail({ address }) {
  return (
    <p>
      <a className="tile__link" href={`mailto:${address}`}>
        <Icon name="mail" size={18} /> {address}
      </a>
    </p>
  )
}

function useTitle(title) {
  useEffect(() => {
    const previous = document.title
    document.title = `${title} | Globiq`
    return () => {
      document.title = previous
    }
  }, [title])
}

// ---------------- Privacy ----------------

const PRIVACY = [
  {
    id: 'overview',
    title: 'Overview',
    icon: 'info',
    node: (
      <p>
        At Globiq, we are committed to protecting your privacy and handling your information responsibly. This Privacy Policy
        explains what data we collect, how we use it, how we keep it secure, and your rights when using our website,
        platform, and related services.
      </p>
    ),
  },
  {
    id: 'collect',
    title: 'Information We Collect',
    icon: 'database',
    node: (
      <>
        <p>We collect different types of information to provide and improve our services, including:</p>
        <Items
          items={[
            ['user', 'Account Information', 'Such as your name, email, company details, role, and contact information.'],
            ['document', 'Trade & Document Data', 'Trade documents you upload (e.g., Invoice, Packing List, L/C, etc.).'],
            ['chartUp', 'Usage & Technical Data', 'Such as login activity, platform usage, device information, and logs.'],
            ['cookie', 'Cookies & Similar Data', 'To enhance your experience, remember preferences, and analyze platform performance.'],
          ]}
        />
      </>
    ),
  },
  {
    id: 'use',
    title: 'How We Use Your Data',
    icon: 'settings',
    node: (
      <>
        <p>We use your information to:</p>
        <Checks
          items={[
            "Provide and operate Globiq's services.",
            'Analyze and validate trade documents with AI.',
            'Improve platform performance and user experience.',
            'Communicate with you (e.g., updates, alerts, support).',
            'Ensure security, compliance, and prevent misuse.',
            'Develop new features and services.',
          ]}
        />
      </>
    ),
  },
  {
    id: 'share',
    title: 'How We Share Data',
    icon: 'workflow',
    node: (
      <>
        <p>We do not sell your personal data. We may share information only in the following cases:</p>
        <Items
          items={[
            ['handshake', 'With Service Providers', 'Trusted partners who help us operate the platform (e.g., cloud, AI, analytics).'],
            ['scale', 'For Legal & Compliance', 'When required by law, regulation, or to protect the rights, safety, and security of Globiq and users.'],
            ['users', 'With Your Permission', 'When you explicitly choose to share data (e.g., with your trade partners).'],
            ['building', 'Business Transactions', 'In case of a merger, acquisition, or transfer of assets, with proper safeguards.'],
          ]}
        />
      </>
    ),
  },
  {
    id: 'security',
    title: 'Data Security',
    icon: 'shield',
    node: (
      <>
        <p>We apply industry-standard security measures to protect your data, including:</p>
        <Items
          cols={5}
          items={[
            ['lock', 'Encryption', 'In transit and at rest'],
            ['layers', 'Access Controls', 'And role-based permissions'],
            ['eye', 'Continuous Monitoring', 'And threat detection'],
            ['shield', 'Secure Cloud', 'Infrastructure'],
            ['database', 'Regular Backups', 'And recovery plans'],
          ]}
        />
      </>
    ),
  },
  {
    id: 'rights',
    title: 'Your Rights & Choices',
    icon: 'user',
    node: (
      <>
        <p>You have the right to:</p>
        <Checks
          items={[
            'Access, update, or correct your information.',
            'Request deletion of your data (where applicable).',
            'Manage your communication preferences.',
            'Object to or restrict certain data processing.',
          ]}
        />
      </>
    ),
  },
  {
    id: 'cookies',
    title: 'Cookies & Tracking',
    icon: 'cookie',
    node: (
      <p>
        We use cookies and similar technologies to improve functionality, analyze usage, and personalize your experience.
        You can manage your cookie preferences at any time through our Cookie Preferences page.
      </p>
    ),
  },
  {
    id: 'transfers',
    title: 'International Transfers',
    icon: 'globe',
    node: (
      <p>
        Your data may be processed or stored in countries outside your own. We ensure appropriate safeguards are in place to
        protect your information.
      </p>
    ),
  },
  {
    id: 'changes',
    title: 'Policy Changes',
    icon: 'refresh',
    node: (
      <p>
        We may update this Privacy Policy from time to time. We will notify you of significant changes through the platform or
        by email.
      </p>
    ),
  },
  {
    id: 'contact',
    title: 'Contact Us',
    icon: 'mail',
    node: (
      <>
        <p>If you have any questions about this Privacy Policy or how we handle your data, please contact us at:</p>
        <Mail address="privacy@globiq.ai" />
      </>
    ),
  },
]

export function PrivacyPolicy() {
  useTitle('Privacy Policy')

  return (
    <PageShell>
      <PageHero
        config={{
          photo: '/img/hero-contact.webp',
          ratio: 2048 / 584,
          top: 8,
          titleSize: 4.2,
          align: 'left',
          tag: 'Privacy Policy',
          tagIcon: 'shield',
          title: [
            [
              ['Globiq ', 'm'],
              ['Privacy Policy', 'g'],
            ],
          ],
          text: "How we collect, use, protect, and manage your information when you use Globiq's platform and services.",
          meta: [
            { icon: 'calendar', text: `Last Updated: ${DATE}` },
            { icon: 'calendar', text: `Effective Date: ${DATE}` },
          ],
        }}
      />

      <PolicyLayout sections={PRIVACY} spans={{ rights: 3, cookies: 3, transfers: 2, changes: 2, contact: 2 }} />

      <CtaBanner
        art="ship"
        icon="shield"
        title="Your Data. Our Responsibility."
        text="We are committed to keeping your information safe, private, and under your control."
      >
        <Button to="/contact" variant="light" size="lg" iconRight="arrowRight">
          Contact Our Privacy Team
        </Button>
      </CtaBanner>
    </PageShell>
  )
}

// ---------------- Terms ----------------

const TERMS = [
  {
    id: 'agreement',
    title: 'Agreement Overview',
    icon: 'fileText',
    node: (
      <p>
        These Terms of Service (&quot;Terms&quot;) govern your access to and use of Globiq&apos;s website, platform, and related
        services (&quot;Services&quot;). By creating an account or using our Services, you agree to these Terms.
      </p>
    ),
  },
  {
    id: 'eligibility',
    title: 'Eligibility & Accounts',
    icon: 'user',
    node: (
      <Items
        cols={3}
        items={[
          ['users', 'Who Can Use Globiq', 'Businesses and authorized representatives involved in global trade.'],
          ['clipboardCheck', 'Account Registration', 'Provide accurate and up-to-date information and keep your account secure.'],
          ['lock', 'Account Responsibility', 'You are responsible for all activities that occur under your account.'],
        ]}
      />
    ),
  },
  {
    id: 'services',
    title: 'Platform Services',
    icon: 'layers',
    node: (
      <>
        <p>Globiq provides an AI-powered trade platform, including (but not limited to):</p>
        <Items
          cols={5}
          items={[
            ['search', 'Trade Search & Discovery', ''],
            ['document', 'Document Agent', ''],
            ['chartUp', 'Trade Intelligence', ''],
            ['users', 'Team Collaboration', ''],
            ['shield', 'Security & Compliance', ''],
          ]}
        />
      </>
    ),
  },
  {
    id: 'use',
    title: 'Acceptable Use',
    icon: 'shield',
    node: (
      <>
        <p>You agree to use Globiq only for lawful and legitimate trade purposes, and you must not:</p>
        <Checks
          cross
          items={[
            'Violate any applicable laws or regulations.',
            'Upload false, misleading, or infringing content.',
            'Attempt to gain unauthorized access to the platform.',
            'Use the platform for fraud, illegal trade, or harmful activities.',
          ]}
        />
      </>
    ),
  },
  {
    id: 'data',
    title: 'Data & Content',
    icon: 'database',
    node: (
      <Checks
        items={[
          'You retain ownership of your trade data and documents.',
          'You grant Globiq a limited license to process your data solely to provide and improve the Services (e.g., AI analysis, validation, and insights).',
          'We handle your data in accordance with our Privacy Policy.',
        ]}
      />
    ),
  },
  {
    id: 'fees',
    title: 'Fees & Payments',
    icon: 'briefcase',
    node: <p>Some features may be offered under paid plans. Pricing, billing, and payment terms will be presented to you before purchase.</p>,
  },
  {
    id: 'ip',
    title: 'Intellectual Property',
    icon: 'award',
    node: (
      <p>
        All content, trademarks, logos, designs, and software on Globiq are the property of Globiq or its licensors and are
        protected by applicable intellectual property laws.
      </p>
    ),
  },
  {
    id: 'third',
    title: 'Third-Party Services',
    icon: 'workflow',
    node: (
      <p>
        Globiq may integrate with third-party services (e.g., data providers, cloud services, or logistics tools). Your use of
        such services is subject to their own terms and policies.
      </p>
    ),
  },
  {
    id: 'liability',
    title: 'Limitations of Liability',
    icon: 'scale',
    node: (
      <p>
        Globiq provides the Services &quot;as is&quot; and does not guarantee that they will be error-free, uninterrupted, or
        suitable for all business needs. To the maximum extent permitted by law, Globiq is not liable for any indirect,
        incidental, or consequential damages arising from the use of the platform.
      </p>
    ),
  },
  {
    id: 'termination',
    title: 'Termination',
    icon: 'x',
    node: (
      <p>
        You may stop using the Services at any time. We may suspend or terminate your account if you violate these Terms or
        misuse the platform.
      </p>
    ),
  },
  {
    id: 'changes',
    title: 'Changes to the Terms',
    icon: 'refresh',
    node: (
      <p>
        We may update these Terms from time to time. We will notify you of material changes through the platform or by email.
      </p>
    ),
  },
  {
    id: 'contact',
    title: 'Contact Us',
    icon: 'mail',
    node: (
      <>
        <p>If you have any questions about these Terms, please contact us at:</p>
        <Mail address="legal@globiq.ai" />
      </>
    ),
  },
]

export function TermsOfService() {
  useTitle('Terms of Service')

  return (
    <PageShell>
      <PageHero
        config={{
          photo: '/img/hero-contact.webp',
          ratio: 2048 / 592,
          top: 8.8,
          titleSize: 4.3,
          align: 'left',
          tag: 'Terms of Service',
          tagIcon: 'scale',
          title: [
            [
              ['Globiq ', 'm'],
              ['Terms of Service', 'g'],
            ],
          ],
          text: "The terms and conditions for using Globiq's platform and services.",
          meta: [
            { icon: 'calendar', text: `Effective Date: ${DATE}` },
            { icon: 'calendar', text: `Last Updated: ${DATE}` },
          ],
        }}
      />

      <PolicyLayout
        sections={TERMS}
        spans={{ use: 3, data: 3, fees: 3, ip: 3, third: 3, liability: 3, termination: 2, changes: 2, contact: 2 }}
      />

      <CtaBanner
        art="ship"
        icon="handshake"
        title="Use Globiq with Clarity and Confidence"
        text="A secure, compliant, and transparent platform for your global trade operations."
      >
        <Button to="/contact" variant="light" size="lg" iconRight="arrowRight">
          Contact Legal Team
        </Button>
      </CtaBanner>
    </PageShell>
  )
}

// ---------------- Cookies ----------------

const COOKIE_KEY = 'globiq-cookie-preferences'

const COOKIE_TYPES = [
  { id: 'essential', icon: 'lock', title: 'Essential Cookies', text: 'Required for core platform functions, such as security, login, and navigation.', required: true },
  { id: 'analytics', icon: 'chartUp', title: 'Analytics Cookies', text: 'Help us understand how users interact with Globiq (e.g., page views, usage trends).' },
  { id: 'functional', icon: 'settings', title: 'Functional Cookies', text: 'Remember your preferences (e.g., language, region, and platform settings).' },
  { id: 'marketing', icon: 'megaphone', title: 'Marketing Cookies', text: 'Used to deliver relevant content and measure the effectiveness of our campaigns.' },
]

const DEFAULTS = { essential: true, analytics: true, functional: false, marketing: false }

function readPrefs() {
  try {
    return { ...DEFAULTS, ...JSON.parse(window.localStorage.getItem(COOKIE_KEY) || '{}'), essential: true }
  } catch (error) {
    return { ...DEFAULTS }
  }
}

export function CookiePolicy() {
  useTitle('Cookie Policy & Preferences')

  const [prefs, setPrefs] = useState(readPrefs)
  const [saved, setSaved] = useState(false)

  const update = (id, value) => {
    const next = { ...prefs, [id]: value }
    setPrefs(next)
    setSaved(true)

    try {
      window.localStorage.setItem(COOKIE_KEY, JSON.stringify(next))
    } catch (error) {
      // the choice just stays for this visit
    }
  }

  const reset = () => {
    setPrefs({ ...DEFAULTS })
    setSaved(true)

    try {
      window.localStorage.setItem(COOKIE_KEY, JSON.stringify(DEFAULTS))
    } catch (error) {
      // ignore
    }
  }

  const sections = [
    {
      id: 'overview',
      title: 'Overview',
      icon: 'cookie',
      node: (
        <p>
          This Cookie Policy explains what cookies are, how Globiq uses them, and how you can manage your preferences. It
          applies to our website, platform, and related services.
        </p>
      ),
    },
    {
      id: 'what',
      title: 'What Are Cookies?',
      icon: 'database',
      node: (
        <p>
          Cookies are small text files stored on your device (computer, phone, or tablet) when you visit a website. They help
          the website work properly, remember your settings, and give you a better experience.
        </p>
      ),
    },
    {
      id: 'types',
      title: 'Types of Cookies We Use',
      icon: 'layers',
      node: (
        <div className="policy__grid" style={{ '--cols': 4 }}>
          {COOKIE_TYPES.map((type) => (
            <div key={type.id} className="policy__item">
              <Icon name={type.icon} size={34} strokeWidth={1.5} />
              <strong>{type.title}</strong>
              <span>{type.text}</span>
              <em className={`chip ${type.required ? 'chip--green' : 'chip--gold'}`}>{type.required ? 'Always Active' : 'Optional'}</em>
            </div>
          ))}
        </div>
      ),
    },
    {
      id: 'use',
      title: 'How We Use Cookies',
      icon: 'rocket',
      node: (
        <Checks
          items={[
            'Ensure the security and proper operation of Globiq.',
            'Improve performance and user experience.',
            'Analyze and measure website usage and traffic.',
            'Remember your settings and preferences.',
            'Deliver relevant content and communications (when permitted).',
          ]}
        />
      ),
    },
    {
      id: 'preferences',
      title: 'Your Cookie Preferences',
      icon: 'settings',
      node: (
        <>
          <p>You can choose which types of cookies you allow. You can change your preferences at any time.</p>

          <div className="policy__actions">
            <Button
              size="sm"
              icon="settings"
              onClick={() => document.getElementById('cookie-panel')?.scrollIntoView({ behavior: 'smooth', block: 'center' })}
            >
              Manage Cookie Preferences
            </Button>
          </div>
        </>
      ),
    },
    {
      id: 'cookie-panel',
      panel: true,
      title: 'Cookie Preferences',
      icon: 'shield',
      node: (
        <>
          <p className="policy__panel-sub">Customize how Globiq uses cookies on your device.</p>

          <div className="policy__prefs">
            {COOKIE_TYPES.map((type) => (
              <div key={type.id} className="policy__pref">
                <Icon name={type.icon} size={28} strokeWidth={1.5} />
                <strong>
                  {type.title}
                  {type.required ? ' (Required)' : ''}
                </strong>
                <span>
                  {type.required
                    ? 'These cookies are necessary for the website to function and cannot be disabled.'
                    : type.text}
                </span>
                <Toggle
                  checked={prefs[type.id]}
                  disabled={type.required}
                  label={type.title}
                  onChange={(value) => update(type.id, value)}
                />
              </div>
            ))}
          </div>

          <div className="policy__actions">
            <Button variant="outline" size="sm" icon="refresh" onClick={reset}>
              Reset to Default
            </Button>
            {saved && (
              <span className="policy__saved" role="status">
                <Icon name="checkCircle" size={16} /> Preferences saved
              </span>
            )}
          </div>
        </>
      ),
    },
    {
      id: 'managing',
      title: 'Managing Cookies',
      icon: 'key',
      node: (
        <p>
          You can manage or delete cookies at any time through your browser settings (e.g., Chrome, Edge, Firefox, Safari).
          Please note that disabling some cookies may affect the functionality of the platform.
        </p>
      ),
    },
    {
      id: 'updates',
      title: 'Policy Updates',
      icon: 'refresh',
      node: (
        <p>
          We may update this Cookie Policy from time to time to reflect changes in our practices or legal requirements. The
          latest version will always be available on this page.
        </p>
      ),
    },
    {
      id: 'contact',
      title: 'Contact Us',
      icon: 'mail',
      node: (
        <>
          <p>If you have any questions about our use of cookies, please contact us at:</p>
          <Mail address="privacy@globiq.ai" />
        </>
      ),
    },
  ]

  return (
    <PageShell>
      <PageHero
        config={{
          photo: '/img/hero-contact.webp',
          ratio: 2048 / 692,
          top: 8.4,
          titleSize: 3.7,
          textWidth: 37,
          align: 'left',
          tag: 'Cookie Policy & Preferences',
          tagIcon: 'cookie',
          title: [[['Globiq ', 'm'], ['Cookie Policy', 'g']], [['& Preferences', 'g']]],
          text: 'Learn how we use cookies and similar technologies to improve your experience, analyze usage, and deliver a better global trade platform.',
          primary: { label: 'Manage Preferences', to: '#cookie-panel' },
          secondary: { label: 'Read the Policy', to: '#overview', icon: 'fileText' },
        }}
      />

      <PolicyLayout
        sections={sections}
        spans={{ use: 3, preferences: 3, managing: 2, updates: 2, contact: 2 }}
      />

      <CtaBanner
        art="ship"
        icon="cookie"
        title="Your Choices, Your Control"
        text="Manage your cookie preferences anytime and enjoy a safer, more personalized experience with Globiq."
      >
        <Button to="#cookie-panel" variant="light" size="lg" iconRight="arrowRight">
          Manage My Preferences
        </Button>
      </CtaBanner>
    </PageShell>
  )
}

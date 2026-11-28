import { ArrowRightIcon } from '../AuthIcons.jsx'
import { AuthLink, useAuth } from '../authContext.jsx'
import { Lines } from '../authForm.jsx'

import { ChartIcon, DocCheckIcon, HandshakeIcon, OnbArt } from './OnbArt.jsx'
import { PageHeading } from './onbForm.jsx'

// The last screen: everything is ready.
export default function AllSet() {
  const { t } = useAuth()
  const text = t.onb.done
  const icons = [<HandshakeIcon key="a" />, <DocCheckIcon key="b" />, <ChartIcon key="c" />]

  return (
    <div className="onb-form onb-form--done">
      <PageHeading
        art={<OnbArt kind="done" />}
        titleA={text.titleA}
        titleB={text.titleB}
        subtitle={text.subtitle}
      />

      <ul className="onb-features">
        {text.cards.map((card, index) => (
          <li key={card} className="onb-feature">
            <span className="onb-feature__icon">{icons[index]}</span>
            <strong>
              <Lines text={card} />
            </strong>
          </li>
        ))}
      </ul>

      <AuthLink to="/dashboard" className="onb-btn">
        <span>{text.dashboard}</span>
        <ArrowRightIcon className="onb-arrow" />
      </AuthLink>

      <div className="onb-back onb-back--plain">
        <AuthLink to="/" className="onb-back__link">
          <span>{text.later}</span>
        </AuthLink>
      </div>
    </div>
  )
}

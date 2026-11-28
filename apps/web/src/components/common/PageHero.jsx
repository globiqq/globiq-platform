import Hero, { HeroActions, HeroTag, HeroText, HeroTitle } from '../illustrations/Hero.jsx'

import AskBar from './AskBar.jsx'
import Button from './Button.jsx'
import Icon from './Icon.jsx'

// ------------------------------------------------------------
// The hero of the new public pages, built from a small config:
//
//   image | photo   full-screen picture, or picture on the right (with align: 'left')
//   align       'center' (default) | 'left'
//   tag, tagIcon
//   title       list of lines; a line is a string (maroon) or a list of
//               [text, 'm' | 'g'] parts (m = maroon, g = green)
//   underline   hand-drawn line below the title
//   text, meta  paragraph and a row of small facts [{ icon, text }]
//   primary / secondary   { label, to, icon }
//   search      { placeholder }
// ------------------------------------------------------------
export default function PageHero({ config }) {
  const {
    image,
    photo,
    align = 'center',
    tag,
    tagIcon,
    title = [],
    underline,
    text,
    meta,
    primary,
    secondary,
    search,
    searchNode,
    secondaryNode,
    graphic,
    children,
  } = config

  return (
    <Hero image={image} photo={photo} align={align} tall={Boolean(search || searchNode)}>
      {tag && <HeroTag icon={tagIcon ? <Icon name={tagIcon} size={16} /> : null}>{tag}</HeroTag>}

      {graphic}

      <HeroTitle>
        {title.map((line, index) => (
          <span key={index} style={{ display: 'block' }}>
            {Array.isArray(line)
              ? line.map(([part, tone], i) => (
                  <span key={i} className={tone === 'g' ? 't-green' : 't-maroon'}>
                    {part}
                  </span>
                ))
              : line}
          </span>
        ))}
      </HeroTitle>

      {underline && (
        <svg className="hero__underline" viewBox="0 0 220 14" preserveAspectRatio="none" aria-hidden="true">
          <path d="M3 9C60 2 150 2 217 9" />
        </svg>
      )}

      {text && <HeroText>{text}</HeroText>}

      {meta && (
        <div className="hero__meta">
          {meta.map((item, index) => (
            <span key={item.text}>
              {index > 0 && <i aria-hidden="true" />}
              <Icon name={item.icon} size={16} />
              {item.text}
            </span>
          ))}
        </div>
      )}

      {searchNode}

      {search && <AskBar icon="search" placeholder={search.placeholder} label={search.label || 'Search'} />}

      {(primary || secondary) && (
        <HeroActions>
          {primary && (
            <Button to={primary.to} variant="primary" size="lg" icon={primary.icon} iconRight="arrowRight">
              {primary.label}
            </Button>
          )}

          {secondaryNode}

          {secondary && (
            <Button
              to={secondary.to}
              variant="outline"
              size="lg"
              icon={secondary.icon === undefined ? 'play' : secondary.icon}
              iconRight={secondary.iconRight}
            >
              {secondary.label}
            </Button>
          )}
        </HeroActions>
      )}

      {children}
    </Hero>
  )
}

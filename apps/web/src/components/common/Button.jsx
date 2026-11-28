import { Link } from 'react-router-dom'

import Icon from './Icon.jsx'

// ------------------------------------------------------------
// One button for the whole site.
//
//   variant: primary | green | outline | outlineMaroon | light | ghostLight
//   size:    md | lg | sm
//   icon:       icon shown before the label
//   iconRight:  icon shown after the label (usually arrowRight)
//
// Renders a <Link> when `to` is set, an <a> for `href`,
// and a <button> otherwise.
// ------------------------------------------------------------
export default function Button({
  to,
  href,
  onClick,
  variant = 'primary',
  size = 'md',
  icon,
  iconRight,
  type = 'button',
  className = '',
  children,
  ...rest
}) {
  const classes = ['btn', `btn--${variant}`, `btn--${size}`, className]
    .filter(Boolean)
    .join(' ')

  const content = (
    <>
      {icon && <Icon name={icon} size={18} className="btn__icon" />}
      <span className="btn__label">{children}</span>
      {iconRight && <Icon name={iconRight} size={18} className="btn__icon btn__icon--right" />}
    </>
  )

  if (to) {
    return (
      <Link to={to} className={classes} {...rest}>
        {content}
      </Link>
    )
  }

  if (href) {
    return (
      <a href={href} className={classes} {...rest}>
        {content}
      </a>
    )
  }

  return (
    <button type={type} className={classes} onClick={onClick} {...rest}>
      {content}
    </button>
  )
}

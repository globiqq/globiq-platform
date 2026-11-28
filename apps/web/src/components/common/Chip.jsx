import Icon from './Icon.jsx'

// Small rounded label. variant: green | gold | outline
export default function Chip({ variant = 'green', icon, children, className = '' }) {
  return (
    <span className={`chip chip--${variant} ${className}`}>
      {icon && <Icon name={icon} size={14} />}
      {children}
    </span>
  )
}

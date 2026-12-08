import { useTheme } from '../../context/ThemeContext.jsx'
import { IMAGE_MANIFEST } from '../../data/imageManifest.js'

// ------------------------------------------------------------
// A picture that loads the best file for the screen:
//
//   - AVIF first, then WebP, then the original file
//   - several widths (srcSet + sizes), so a phone does not download a
//     2600px photo and a 4K / Retina screen still gets a sharp one
//   - width/height are known, so nothing jumps while it loads
//   - priority: the first big picture on the page loads at once;
//     everything else loads lazily
//
// The responsive files live in public/img/r/ and are listed in
// src/data/imageManifest.js (both are created by the image script).
// A picture that is not in the list is shown as a normal <img>.
// ------------------------------------------------------------

// The archived night versions are already sized and graded for their individual cards.
const NIGHT_ART = {
  'res-1': 'res-ucp',
  'res-2': 'res-ai',
  'res-3': 'res-trends',
  'res-4': 'res-case',
  't-guide-start': 'guide-start',
  't-guide-doc': 'guide-agent',
  't-guide-comp': 'guide-ucp',
  't-help-1': 'help-quick',
  't-help-2': 'help-doc',
  't-help-3': 'help-search',
  't-ins-1': 'ins-citrus',
  't-ins-2': 'ins-mena',
  't-ins-3': 'ins-ucp',
  't-ins-4': 'ins-outlook',
  't-kb-invoice': 'kb-invoice',
  'fruit-oranges': 'sup-nile',
  'fruit-apples': 'sup-delta',
  'fruit-grapes': 'sup-med',
  'profile-tree': 'profile-photo',
  'prod-oranges': 'prod-oranges',
  'prod-grapes': 'prod-grapes',
  'prod-mangoes': 'prod-mangoes',
  'prod-pomegranates': 'prod-pomegranates',
  't-video-1': 'vid-1',
  't-video-2': 'vid-2',
  't-video-3': 'vid-3',
  't-video-4': 'vid-4',
  't-video-5': 'vid-5',
}

function nameOf(src) {
  const file = src.split('/').pop() || ''
  return file.replace(/\.\w+$/, '')
}

function ladder(name, widths, extension) {
  return widths.map((width) => `/img/r/${name}-${width}.${extension} ${width}w`).join(', ')
}

export default function Picture({
  src,
  alt = '',
  sizes = '100vw',
  priority = false,
  className,
  pictureClassName,
  style,
  ...rest
}) {
  const { isDark } = useTheme()
  const name = nameOf(src)
  const nightName = NIGHT_ART[name]
  const imageSrc = nightName ? `/img/public-night/${nightName}-${isDark ? 'night' : 'day'}.webp` : src
  const entry = IMAGE_MANIFEST[name]

  const image = (
    <img
      className={className}
      src={imageSrc}
      alt={alt}
      width={entry ? entry.width : undefined}
      height={entry ? entry.height : undefined}
      loading={priority ? 'eager' : 'lazy'}
      decoding="async"
      fetchpriority={priority ? 'high' : 'auto'}
      draggable="false"
      style={style}
      {...rest}
    />
  )

  if (!entry) {
    // not in the list: a plain <img>, still inside its wrapper when the page asks for one
    return pictureClassName ? <span className={pictureClassName}>{image}</span> : image
  }

  return (
    <picture className={pictureClassName}>
      {!nightName && (
        <>
          <source type="image/avif" srcSet={ladder(name, entry.widths, 'avif')} sizes={sizes} />
          <source type="image/webp" srcSet={ladder(name, entry.widths, 'webp')} sizes={sizes} />
        </>
      )}
      {image}
    </picture>
  )
}

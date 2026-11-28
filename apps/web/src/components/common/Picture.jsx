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
  const name = nameOf(src)
  const entry = IMAGE_MANIFEST[name]

  const image = (
    <img
      className={className}
      src={src}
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
      <source type="image/avif" srcSet={ladder(name, entry.widths, 'avif')} sizes={sizes} />
      <source type="image/webp" srcSet={ladder(name, entry.widths, 'webp')} sizes={sizes} />
      {image}
    </picture>
  )
}

import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// ------------------------------------------------------------
// "dp" = one pixel of the supplied auth design (1672 x 941).
// In src/pages/auth/*.css, write sizes like `font-size: 22dp`;
// this turns them into `calc(22 * var(--u))`, so the whole screen
// scales together with the window (see the --u variable in auth.css).
// ------------------------------------------------------------
const dpUnit = {
  postcssPlugin: 'globiq-dp-unit',
  Declaration(decl) {
    const file = decl.source && decl.source.input && decl.source.input.file

    if (!file || !/[\\/]auth[\\/]/.test(file) || !decl.value.includes('dp')) {
      return
    }

    decl.value = decl.value.replace(
      /(-?\d*\.?\d+)dp\b/g,
      (_, number) => `calc(${number} * var(--u))`,
    )
  },
}

export default defineConfig({
  plugins: [react()],
  css: {
    postcss: {
      plugins: [dpUnit],
    },
  },
  server: {
    host: true,
    port: 5173,
  },
})

// Loads the app's own ES modules (JSX included) through Vite's SSR loader, so the tests exercise the real source
// without adding a test framework or a transpiler. Node's built-in test runner does the rest.
import { createServer } from 'vite'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..')
let serverPromise = null

export function vite() {
  if (!serverPromise) {
    serverPromise = createServer({
      root,
      configFile: path.join(root, 'vite.config.js'),
      logLevel: 'silent',
      appType: 'custom',
      server: { middlewareMode: true, hmr: false, watch: null },
      optimizeDeps: { noDiscovery: true },
    })
  }
  return serverPromise
}

export async function load(modulePath) {
  const server = await vite()
  return server.ssrLoadModule(modulePath)
}

export async function close() {
  if (serverPromise) {
    const server = await serverPromise
    await server.close()
    serverPromise = null
  }
}

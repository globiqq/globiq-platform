import { useSyncExternalStore } from 'react'

import { createSessionApi } from '../services/sessionApi.js'
import { CHANNEL_NAME, createSessionController } from './sessionController.js'

// The one session controller of this tab.
export const authSession = createSessionController({
  api: createSessionApi(),
  // Web Locks exist only in a secure context (HTTPS). Without them nothing is sent.
  locks: window.isSecureContext ? navigator.locks : undefined,
  channel: typeof BroadcastChannel === 'function' ? new BroadcastChannel(CHANNEL_NAME) : null,
  isHidden: () => document.visibilityState === 'hidden',
})

export function useAuthSession() {
  return useSyncExternalStore(authSession.subscribe, authSession.getSnapshot)
}

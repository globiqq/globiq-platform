import React from 'react'
import ReactDOM from 'react-dom/client'

// Fonts (bundled, no external requests)
import '@fontsource/fraunces/700.css'
import '@fontsource/playfair-display/600.css'
import '@fontsource/playfair-display/700.css'
import '@fontsource/playfair-display/800.css'
import '@fontsource/inter/400.css'
import '@fontsource/inter/500.css'
import '@fontsource/inter/600.css'
import '@fontsource/inter/700.css'

// Global styles
import './styles/tokens.css'
import './styles/global.css'

import App from './App.jsx'
import './styles/overlays.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)

import './styles/appearance.css'

import { StrictMode } from 'react'
import { createRoot, hydrateRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import { resolveApiBase } from './lib/api'

const root = document.getElementById('root')!
const app = (
  <StrictMode>
    <App />
  </StrictMode>
)

// SPEC-017 fallback: start the Mac/ngrok-vs-Render probe right away, in the background.
const ready = resolveApiBase()

// The landing page is prerendered at build time (SPEC-016): hydrate it on "/", render fresh elsewhere.
// The landing page itself makes no live API calls, so it hydrates at once; `ready` keeps resolving
// in the background and finishes well before a visitor clicks into /dashboard.
if (root.dataset.prerendered && location.pathname === '/') hydrateRoot(root, app)
else {
  // Every other route calls the API as soon as it mounts, so wait for the probe first.
  // #app-boot (index.html) shows a spinner for this gap; drop it once the real app takes over.
  void ready.then(() => {
    root.replaceChildren(); delete root.dataset.prerendered
    document.getElementById('app-boot')?.remove()
    createRoot(root).render(app)
  })
}

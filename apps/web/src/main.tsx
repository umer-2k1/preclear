import { StrictMode } from 'react'
import { createRoot, hydrateRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'

const root = document.getElementById('root')!
const app = (
  <StrictMode>
    <App />
  </StrictMode>
)
// The landing page is prerendered at build time (SPEC-016): hydrate it on "/", render fresh elsewhere.
if (root.dataset.prerendered && location.pathname === '/') hydrateRoot(root, app)
else {
  root.replaceChildren(); delete root.dataset.prerendered
  createRoot(root).render(app)
}

// Runs after `vite build` (SPEC-016). Renders the landing page to static HTML in dist/index.html,
// adds JSON-LD, and writes llms.txt, llms-full.txt and (with SITE_URL) sitemap.xml and canonical links.
// Usage: node scripts/prerender.mjs   Optional: SITE_URL=https://example.com
import { readFile, rm, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { build } from 'vite'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const dist = path.join(root, 'dist')
const ssrOut = path.join(root, 'dist-ssr')
const site = (process.env.SITE_URL || '').replace(/\/+$/, '')

await build({ root, logLevel: 'warn', build: { ssr: 'src/entry-server.tsx', outDir: ssrOut, emptyOutDir: true } })
const mod = await import(pathToFileURL(path.join(ssrOut, 'entry-server.js')).href)

const esc = (s) => s.replace(/</g, '\\u003c')
let html = await readFile(path.join(dist, 'index.html'), 'utf8')
const head = [
  ...mod.jsonLd(site).map((j) => `<script type="application/ld+json">${esc(JSON.stringify(j))}</script>`),
  site ? `<link rel="canonical" href="${site}/" />\n    <meta property="og:url" content="${site}/" />` : '',
  site ? `<meta property="og:image" content="${site}/media/preclear-ai-demo-v3-poster.jpg" />` : '',
].filter(Boolean).join('\n    ')
html = html.replace('</head>', `    ${head}\n  </head>`)
html = html.replace('<div id="root"></div>', `<div id="root" data-prerendered="landing">${mod.render()}</div>`)
await writeFile(path.join(dist, 'index.html'), html)

await writeFile(path.join(dist, 'llms.txt'), mod.llmsTxt(site))
await writeFile(path.join(dist, 'llms-full.txt'), mod.llmsFullTxt(site))
if (site) {
  const today = new Date().toISOString().slice(0, 10)
  await writeFile(path.join(dist, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>${site}/</loc><lastmod>${today}</lastmod></url>
  <url><loc>${site}/llms.txt</loc><lastmod>${today}</lastmod></url>
  <url><loc>${site}/llms-full.txt</loc><lastmod>${today}</lastmod></url>
</urlset>
`)
  const robots = await readFile(path.join(dist, 'robots.txt'), 'utf8')
  await writeFile(path.join(dist, 'robots.txt'), `${robots.trimEnd()}\n\nSitemap: ${site}/sitemap.xml\n`)
}
await rm(ssrOut, { recursive: true, force: true })
console.log(`prerendered / (${html.length} bytes), llms.txt, llms-full.txt${site ? ', sitemap.xml' : ' (set SITE_URL for sitemap and canonical)'}`)

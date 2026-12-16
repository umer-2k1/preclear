import { useEffect, useState } from 'react'

import { API_BASE, apiUrl } from './api'

/**
 * Free ngrok shows a warning page to browsers unless a request carries this header (SPEC-017).
 * Native EventSource and <img> cannot send headers, so for a remote API we use fetch instead.
 * A function, not a constant: API_BASE can change once at startup (resolveApiBase), after this
 * module first loads, so the header must be read at call time, not frozen at import time.
 */
export const remoteHeaders = (): Record<string, string> => (API_BASE ? { 'ngrok-skip-browser-warning': '1' } : {})

type Listener = (e: { data: string }) => void

/** EventSource look-alike over fetch, so it can send headers. Reconnects like EventSource does. */
class FetchEventSource {
  private listeners = new Map<string, Listener[]>()
  private ctrl = new AbortController()

  constructor(url: string) {
    void this.loop(url)
  }

  addEventListener(name: string, fn: Listener) {
    this.listeners.set(name, [...(this.listeners.get(name) ?? []), fn])
  }

  close() {
    this.ctrl.abort()
  }

  private async loop(url: string) {
    while (!this.ctrl.signal.aborted) {
      try {
        const r = await fetch(url, { headers: { Accept: 'text/event-stream', ...remoteHeaders() }, signal: this.ctrl.signal })
        const reader = r.body!.pipeThrough(new TextDecoderStream()).getReader()
        let buf = ''
        for (;;) {
          const { value, done } = await reader.read()
          if (done) break
          buf += value
          let cut
          while ((cut = buf.indexOf('\n\n')) >= 0) {
            this.dispatch(buf.slice(0, cut))
            buf = buf.slice(cut + 2)
          }
        }
      } catch {
        if (this.ctrl.signal.aborted) return
      }
      await new Promise((ok) => setTimeout(ok, 2000))
    }
  }

  private dispatch(block: string) {
    let name = 'message'
    const data: string[] = []
    for (const line of block.split('\n')) {
      if (line.startsWith('event:')) name = line.slice(6).trim()
      else if (line.startsWith('data:')) data.push(line.slice(5).replace(/^ /, ''))
    }
    if (data.length) this.listeners.get(name)?.forEach((fn) => fn({ data: data.join('\n') }))
  }
}

/** The live channel for an API path: native EventSource locally, fetch-based for a remote API. */
export function openEvents(path: string): Pick<EventSource, 'close'> & { addEventListener: (name: string, fn: Listener) => void } {
  const url = apiUrl(path)
  return API_BASE ? new FetchEventSource(url) : new EventSource(url)
}

/** An API image URL that also works behind free ngrok: fetched with the header, shown as a blob URL. */
export function useApiImage(path: string): string | undefined {
  const [src, setSrc] = useState<string | undefined>(API_BASE ? undefined : apiUrl(path))
  useEffect(() => {
    if (!API_BASE) return
    let url: string | undefined
    let live = true
    void fetch(apiUrl(path), { headers: remoteHeaders() })
      .then((r) => r.blob())
      .then((b) => {
        url = URL.createObjectURL(b)
        if (live) setSrc(url)
      })
    return () => {
      live = false
      if (url) URL.revokeObjectURL(url)
    }
  }, [path])
  return src
}

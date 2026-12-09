import { Play } from 'lucide-react'
import { useState } from 'react'

const ID = 'Aj8IXH8l5S8'

/** The 3-minute narrated walkthrough on YouTube. The iframe loads only after a click. */
export function YouTubeDemo() {
  const [open, setOpen] = useState(false)
  return (
    <div className="relative mx-auto max-w-4xl overflow-hidden rounded-[20px] bg-black shadow-[0_30px_80px_-20px_rgba(11,23,20,.45)] ring-1 ring-black/10">
      <div className="relative aspect-video">
        {open ? (
          <iframe
            className="absolute inset-0 size-full"
            src={`https://www.youtube-nocookie.com/embed/${ID}?autoplay=1&rel=0`}
            title="Preclear AI full walkthrough, 3 minutes"
            allow="autoplay; encrypted-media; picture-in-picture; fullscreen"
            allowFullScreen
          />
        ) : (
          <button type="button" data-track="play_walkthrough" onClick={() => setOpen(true)} aria-label="Play the 3 minute walkthrough" className="group absolute inset-0">
            <img src={`https://i.ytimg.com/vi/${ID}/maxresdefault.jpg`} alt="" loading="lazy" className="size-full object-cover" />
            <span className="absolute inset-0 flex items-center justify-center bg-black/25">
              <span className="flex items-center gap-3 rounded-full bg-white py-2 pr-6 pl-2 shadow-[0_20px_50px_rgba(0,0,0,.35)] transition duration-300 group-hover:scale-105">
                <span className="grid size-11 place-items-center rounded-full bg-brand text-white sm:size-14"><Play className="ml-0.5 size-5 fill-current sm:size-6" /></span>
                <span className="text-left">
                  <span className="block text-sm font-semibold text-neutral-900 sm:text-base">Full walkthrough</span>
                  <span className="block text-xs text-neutral-500">3 minutes, narrated</span>
                </span>
              </span>
            </span>
          </button>
        )}
      </div>
    </div>
  )
}

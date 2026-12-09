import { Play } from 'lucide-react'
import { useRef, useState } from 'react'

const STAGES = ['Doctor’s order', 'Insurance check', 'Chart reading', 'Insurer portal', 'Approved']

/** The V3 demo film in a framed player. Native controls show only after the first play. */
export function DemoVideo() {
  const ref = useRef<HTMLVideoElement>(null)
  const [started, setStarted] = useState(false)

  function start() {
    setStarted(true)
    void ref.current?.play()
  }

  return (
    <div className="relative">
      <div aria-hidden className="pointer-events-none absolute inset-x-10 -bottom-10 top-16 rounded-[40px] bg-[#14b8a6]/30 blur-[70px]" />
      <div className="relative rounded-[22px] bg-[#0b1714] p-1.5 shadow-[0_40px_100px_-20px_rgba(11,23,20,.55)] ring-1 ring-black/10 sm:rounded-[28px] sm:p-2">
        <div className="flex items-center gap-2 px-3 pt-1.5 pb-2.5 sm:px-4">
          <span className="flex gap-1.5" aria-hidden><i className="size-2.5 rounded-full bg-white/15" /><i className="size-2.5 rounded-full bg-white/15" /><i className="size-2.5 rounded-full bg-white/15" /></span>
          <span className="ml-2 truncate text-xs font-medium text-white/60">Preclear AI · product demo</span>
          <span className="ml-auto text-xs text-white/40 tabular-nums">1:12</span>
        </div>
        <div className="relative aspect-video overflow-hidden rounded-[16px] bg-black sm:rounded-[20px]">
          <video
            ref={ref}
            className="size-full object-cover"
            controls={started}
            preload="none"
            playsInline
            poster="/media/preclear-ai-demo-v3-poster.jpg"
            aria-label="Preclear AI product demo video, 72 seconds"
            onPlay={() => setStarted(true)}
          >
            <source src="/media/preclear-ai-demo-v3.mp4" type="video/mp4" />
            <a href="/media/preclear-ai-demo-v3.mp4">Download the demo video</a>
          </video>
          {!started && (
            <button type="button" data-track="play_demo_film" onClick={start} aria-label="Play the 72 second demo video" className="group absolute inset-0 flex flex-col items-center justify-center bg-gradient-to-t from-black/60 via-black/15 to-black/5">
              <span className="flex items-center gap-3 rounded-full bg-white py-2 pr-6 pl-2 shadow-[0_20px_50px_rgba(0,0,0,.35)] transition duration-300 group-hover:scale-105">
                <span className="grid size-11 place-items-center rounded-full bg-brand text-white sm:size-14"><Play className="ml-0.5 size-5 fill-current sm:size-6" /></span>
                <span className="text-left">
                  <span className="block text-sm font-semibold text-neutral-900 sm:text-base">Watch the demo</span>
                  <span className="block text-xs text-neutral-500">72 seconds, with music</span>
                </span>
              </span>
              <span className="absolute inset-x-0 bottom-0 hidden flex-wrap justify-center gap-2 p-5 sm:flex">
                {STAGES.map((s, i) => (
                  <span key={s} className="rounded-full bg-white/12 px-3 py-1 text-xs font-medium text-white backdrop-blur">{i + 1}. {s}</span>
                ))}
              </span>
            </button>
          )}
        </div>
      </div>
    </div>
  )
}

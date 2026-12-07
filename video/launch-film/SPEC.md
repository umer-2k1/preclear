# Preclear launch film: SPEC

60 s, 1920×1080, 30 fps. No voiceover. Music + SFX only. Style: ImagineArt launch films (off-white ground, soft colour glows, big bold type, crisp rebuilt UI, ticking agent rows, status flips, lockup end card).

## Story (one case through the whole film)

Maria Alvarez needs a lower back MRI. Her insurer, Northwind Health (fictional), must approve it first. Preclear does the paperwork. A person does three things: sign, add one record, approve.

## Ground, colour, type

| Token | Value |
| --- | --- |
| Ground | `#f7f7f5` (app canvas) |
| Old-way ground (0–8 s) | `#ecebe7`, no glow, saturation of UI 60 % |
| Brand | `#0f766e`, `#14b8a6`, tint `#e8f6f4` |
| Glow | 3 blurred discs, teal `#14b8a6` 28 % / sky `#38bdf8` 22 % / mint `#5eead4` 25 %, blur 140 px, drift ≤ 60 px per scene |
| Ink | `#1c1b19`, muted `#86847d`, line `#e8e7e3` |
| Good / bad | `#16a34a` / `#dc2626` |
| Type | Inter 900 titles 110–150 px, tracking -0.04 em; Inter 700 UI 30–40 px; Inter 400 body 28 px min |
| Accent | one teal word per title |

UI cards: white, radius 28 px, 1.5 px `#e8e7e3` border, shadow `0 30px 80px rgba(15,23,42,.10)`. Rebuilt from the app at 1.8× size.

## Timing (music: Rafael Krux "Inspiring Advertising", 120 bpm, media-start 8.04 s, so beats land on every 0.5 s and the drop lands at 8.0 s)

| Time | Scene | Shot | Out transition |
| --- | --- | --- | --- |
| 0–8 | old | MRI order card signed at 0.6 s. Then the old way piles on, one chip per beat (on hold 47:12, fax 11 pages, portal sign-in 4 of 6, missing PT notes). DENIED stamp 5.5 s. Title "One MRI. Weeks of paperwork." 6.0 s. | riser into white flash on the drop |
| 8–12 | intro | Glow blooms. Logo mark scales 0.6→1 (expo.out). "Introducing Preclear". | blur swap |
| 12–22 | agent | Agent card. 4 rows tick, one per 1.5 s. Rules card: 3 green, 1 red ("6 weeks of PT. Chart shows 4."). Title "Caught before it's sent." | card carried left |
| 22–28 | record | Lakeview PT note card flies in, drops on the red rule. Rule flips green, counter 3/4 → 4/4. | zoom out |
| 28–33 | approve | Cursor (110 px) to "Approve and send". Click at 30.0 s. "Reviewed by Sara Khan". Zoom through the button. | zoom through button |
| 33–43 | portal | Browser "provider.northwind.example", LIVE badge. Fields type one per 1.3 s. Submit click 39.8 s. Result "Certified in total". | teal colour flood |
| 43–50 | booked | Big check. Case row flips Waiting → Approved → MRI booked. Calendar card Thu 9:00 AM. | whip left |
| 50–55 | claim | Stacked verbs: Check. Gather. Submit. Book. Then "Prior auth, cleared." | blur swap |
| 55–60 | end | Lockup: mark + Preclear + "Prior auth on autopilot." + "Works with Epic and insurer websites". Music fades from 57.5 s. | hold |

## Motion

Arrivals `expo.out` 0.5–0.7 s. Camera `power2.inOut`. Exits `power3.in` 0.3 s. Titles land, then hold still ≥ 1 s. Every change lands on a 0.5 s beat.

## Sound

Bed at -16 LUFS after mix. SFX only on visible actions, 1 frame after the picture: click on clicks, key ticks on typing, pop on chips and status flips, whoosh on carries, riser 5.8–8.0, impact on the drop, chime on green.

## Banned

Typing into a prompt box as the opener. Tech-stack names. Real company logos. Emoji as icons. Text under 26 px. Gradients except the soft ground glows.

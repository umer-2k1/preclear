# Preclear launch film v2: SPEC

58 s, 1920×1080, 30 fps. No voiceover. Music + soft UI sounds. Model: ImagineArt × Meta launch film.

## What v1 got wrong (user feedback: "not impressive", "music not good")

1. Pale ground everywhere. Fix: vivid teal/blue/violet colour fields at open and close, pure off-white UI in between (the contrast is the look).
2. Heavy 900 type. Fix: Inter 500 headlines, -0.035 em, typed out letter by letter.
3. Separate cards. Fix: one agent chat that streams text, sub-steps shimmer while working, then tick.
4. No moment of scale. Fix: a full day of orders flipping to Approved with a counter (like Ads Manager 0/50 → 50/50).
5. Corporate music. Fix: user's track "Funky" (lnplusmusic), 115.4 bpm, last 58 s (media-start 79.86 s) so the song's own ending is the end card.

## Beat grid

P = 0.5193 s. Every scene edge and key change is a whole beat (n·P). Final song hit: beat 108 = 56.08 s.

| Beats | Time | Scene | Content |
| --- | --- | --- | --- |
| 0–8 | 0–4.15 | open | Vivid colour field. Mark + "Preclear" lockup, "THE PRIOR AUTH AGENT". Order box rises. |
| 8–38 | 4.15–19.73 | chat | Order typed in, sent. Agent streams: coverage, chart, 4 rules (3 met, 1 missing), waits. |
| 38–46 | 19.73–23.89 | headline | "Missing record, caught." |
| 46–58 | 23.89–30.12 | chat2 | Note added. 4 of 4 met. Sara approves. "Opening Northwind's website…" → zoom in. |
| 58–78 | 30.12–40.50 | portal | Insurer website, LIVE. 6 fields typed, submit, "Certified in total". |
| 78–94 | 40.50–48.81 | scale | Today's 24 orders stream to Approved, counter 0/24 → 22/24, toast. |
| 94–102 | 48.81–52.97 | claim | "Prior auth, cleared." |
| 102–end | 52.97–58 | end | Vivid field. Lockup. Tagline on the final hit. |

## Look

| Token | Value |
| --- | --- |
| Ground | `#f5f4f0` |
| Vivid field | teal `#2dd4bf`, sky `#38bdf8`, violet `#a78bfa`, blur 110 px, opacity 0.9 |
| Ink | `#18181b`, body `#3f3f46`, muted `#8a8a92` |
| Brand / accent | `#0f766e`, shimmer `#0f766e → #5eead4` |
| Type | Inter 500 headlines 120–160 px; chat 36–40 px; UI ≥ 28 px |

## Sound

Bed at about -16 LUFS. Soft UI sounds only on visible actions: typing ticks, send click, check ticks, approve click, submit, toast pop, whooshes on blur cuts.

## Banned

Tech-stack names. Real logos. Emoji icons. Heavy 900 weight. Text under 26 px.

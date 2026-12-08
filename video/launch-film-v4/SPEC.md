# Preclear AI launch film v4: SPEC

67 s, 1920x1080, 30 fps. No voiceover. Same funky track as V3 (media start 66.36 s), soft UI sounds.
V2 (`video/launch-film`) and V3 (`video/launch-film-v3`) stay as they are. Build: `python3 tools/v4.py`.

## References studied
| Reference | What we took |
|---|---|
| open-design.ai, "Connected Tools Evidence Chain" | One centered product panel. A question goes through tool calls: tool chip with a spinner, then a result card, then a short serif reply. The camera pans up as the chain grows. Warm off-white canvas. Serif display type. Mark plus wordmark at the end. |
| motionvideo.xyz, "High-end feature teaser" | Dark open with a light streak and short lines of text. Tilted 3D wall of cards. The wall goes soft behind a headline. Logo with a soft glow and a CTA pill. |
| motionvideo.xyz, "Photo print app launch film" | One continuous take: one scene is made out of the last one. A dot grows into a pill, a label rises inside it, a shape floods the frame. Text rises out of a mask line. A cursor drives the changes. Screen-studio zoom into the part that matters. Something happens on every beat. |

## Look
- Canvas: warm off-white `#f4f1ea`. Dark open: `#071412`.
- Accent: teal only (`#0f766e`, `#14b8a6`). Red only for problems and the missing rule.
- Type: EB Garamond for headlines and agent replies. Inter for UI. Type floor 28 px.
- Motion: text rises out of masks. No blur-in titles. Cards pop on the beat. Camera pans and zooms on the panel.

## Scenes (beat = 0.5193 s)
| Scene | Beats | What the viewer sees |
|---|---|---|
| open | 0 to 8 | Dark. Light streak. "The doctor ordered the MRI." then "Now someone has to get it approved." |
| problem | 8 to 34 | Tilted wall of 15 problem cards (hold timer, faxes, portal errors, sticky note, Day 14, DENIED). Wall goes soft. "Prior auth is admin work." Wall collapses to a dot. |
| meet | 34 to 44 | Dot grows into a pill, "Meet Preclear AI" rises inside. On the drop (beat 36) a cream circle floods the frame. Lockup and "Prior auth admin work, automated." |
| chain | 44 to 104 | The evidence chain in one panel: new order, Epic reads the chart, Stedi checks coverage, rules card (3 of 4 met), serif reply, fax inbox finds the PT note (4 of 4), Sara approves with one click, zoom into the insurance portal where the agent cursor fills 6 fields, uploads 3 documents and submits, "Certified in total", serif reply. |
| scale | 104 to 116 | "Every order. Every insurer." Tilted wall of 25 requests flips to Approved in a wave. Toast "22 approved today · zero phone calls". |
| cta | 116 to end | Mark with a soft glow, serif wordmark, "Want to automate your healthcare workflows?", "Book a call" clicked. |

## Rules
- Fictional payers and patients only. Text monograms for Epic and Stedi, no real logos.
- No tech-stack names (no model, framework or database names).
- Banned: blur-in titles, crossfades between scenes, holds over 2 s in the middle of the film.

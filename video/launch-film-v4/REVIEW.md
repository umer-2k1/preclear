# V4 review

Reviewed 34 snapshots, then all 67 one-second frames of the final render.

## Defects found and fixed
1. "Prior auth is admin work." wrapped to two lines. Fixed: 136 px, no wrap.
2. A cream dot showed on the dark frame before the flood. Fixed: flood starts at scale 0.
3. The "Meet Preclear AI" pill showed through the lockup after the flood faded. Fixed: pill hides under the flood.
4. Agent replies rendered at 16 px. Cause: two elements had the same id. Fixed: own ids for the reply text.
5. Stedi card text wrapped. Fixed: no wrap in card rows.
6. Portal zoom aimed above the form. Cause: scroll value read at the end of the chain, not at the portal. Fixed.
7. Riser played its silent tail. Fixed: plays 0.8 s to 3.5 s of the file, peak on the drop.
8. Small fixes: PDF badges marked as texture, "SK" avatar to 28 px, dot tween overlap.

## Check warnings accepted
- Contrast at 18.6 s, 33.5 s and 63.3 s: frames show dark text on white at those times. Measuring quirk during transforms.
- dead_stretch 4.25 to 10.88 s: cards pop every 0.39 s on the tilted wall; the detector does not see 3D-transformed cards.
- Closing lines "line_unread": same quirk as V3. Lines hold 3 s or more.

## Render
67.0 s, 1920x1080, -15.9 LUFS, -1.0 dBFS peak. `renders/preclear-ai-launch-v4.mp4` (git-ignored).

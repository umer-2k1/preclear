# V3 review

Method: render, then extract frames every 0.5 s (144 frames) and read all of them. Fix, re-render, read again.

## Defects found in the first render, now fixed
- Docs: the yellow highlight on quoted lines did not show (CSS specificity bug). Fixed.
- Docs: quote chips appeared on top of the line they quote, so text was garbled. Chips now appear under the highlighted line, then fly to the rule.
- Docs: rule counter stayed at "0 of 4 met" after the first tick. Now steps 1, 2, 3 with each tick.
- Docs: first quoted line wrapped to two lines. Shortened.
- CTA: an empty outline pill showed for about 4 s before the button. Fixed (ring only shows on the click).
- CTA: cursor covered the "Book a call" text. Cursor now rests at the button edge.
- Problem: stacked insurer windows hid their red error lines, and the DENIED stamp covered one window. Windows spaced and moved.
- Scale: the toast covered table rows. Toast now sits under the table.
- Agent: Submit button covered the upload box and showed on the sign-in screen. Fixed.
- Owner feedback: step log says "Opened the insurance portal", header says "Insurance portal".

## Left as is
- Scale table rows flip from "Checking" to "Approved" fast (0.13 s per row). This is on purpose: it shows speed.
- Check warning on the closing lines (1.4 to 1.8 s) is a measuring quirk. The text is still from about 68.5 s to 72 s.

## Numbers
- `npx hyperframes check`: passed, 0 errors.
- Mix: -15.9 LUFS integrated, -1.0 dBFS peak. Length 72.0 s.

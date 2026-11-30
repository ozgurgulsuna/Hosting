# Frame inbox

Put a photo in a frame's folder and it becomes the picture on that Kindle frame. No PC needed.

| Put the photo in | It goes to |
|---|---|
| `frame/inbox/white/` | the frame `white` |
| `frame/inbox/black-two/` | the frame `black-two` |
| `frame/inbox/` | the frame whose picture is oldest |

GitHub runs `frame.py` (a fixed script, no AI): turns landscape photos upright, crops to 600×800,
tunes the tones for E Ink, reduces to 16 greys, and saves it as `/frame/NAME.bmp`
(https://www.ozgurgulsuna.com/frame/white.bmp, …/frame/black-two.bmp). Each frame fetches its own file at
its next wake (every 2–4 h). The photo is then removed from the inbox, a preview goes to `previews/`,
and a line to `history.md`. `frames.txt` shows what each frame has now; `/works.bmp` is a copy of the
newest picture.

**This repo is public:** uploaded photos stay readable in its history, at full size,
with whatever location data the phone put in them.

## From the phone
1. Open github.com/ozgurgulsuna/Hosting/tree/master/frame/inbox in the phone's browser (signed in)
   and tap the frame's folder (`white` or `black-two`).
2. **Add file → Upload files**, pick the photo, **Commit changes**.
3. A few minutes later the picture is online (**Actions** tab: green tick).

## Options: words in the file name
Rename the photo before uploading, e.g. `IMG_7900 left.jpg`.

| Word | Effect |
|---|---|
| `left` / `top` | crop from the left (top) end |
| `right` / `bottom` | crop from the right (bottom) end |
| `at30` | crop position 30 % (0 = left, 100 = right); default is the centre |
| `fit` | whole photo, white bars instead of cropping |
| `noturn` | landscape: crop a tall piece instead of turning the photo |
| `light` / `dark` | lighter or darker mid-greys |
| `paper` | drawing on paper: paper becomes clean white |

Several photos in one folder: only the newest is published, all are removed from the inbox.
One photo in each folder: both frames get theirs in the same run.

`frame.py` and `frames.py` are copies of `frame-ink/scripts/`; copy them again after changing them there.

"""Which frame shows which picture: one picture file per frame Kindle (v1, 30.11.2026).

The list is frames.txt next to the pictures on the website repo (Hosting/frame/frames.txt), one frame per line:

    NAME  YYYY-MM-DD HH:MM  PICTURE        when its picture was published (UTC) and the picture's name

A frame Kindle fetches https://www.ozgurgulsuna.com/frame/NAME.bmp (IMAGE_URL in its frameink_device.conf).
Add a frame: add a line here and a folder frame/inbox/NAME/ with a .keep file in it.

    frames.py list                 the frames, oldest picture first
    frames.py oldest               the frame whose picture is oldest (a photo with no frame chosen goes there)
    frames.py plan                 GitHub inbox: photo -> frame, one "FRAME<TAB>PHOTO" line each
    frames.py set NAME PICTURE     note that NAME now shows PICTURE

Standard library only. This file is copied to Hosting/frame/frames.py; copy it again after changing it.
"""
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIST = HERE / "frames.txt"                       # right when this file sits in Hosting/frame/
if not LIST.exists():                            # on the PC it sits in frame-ink/scripts: use the Hosting clone
    LIST = HERE.parent.parent / "Hosting" / "frame" / "frames.txt"
NAME_RE = re.compile(r"[a-z0-9][a-z0-9-]*")
NEVER = "0000-00-00 00:00"


def read(path=LIST):
    """[(name, 'YYYY-MM-DD HH:MM', picture), ...] in file order."""
    frames = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        p = ln.split()
        if not p or p[0].startswith("#"):
            continue
        if not NAME_RE.fullmatch(p[0]):
            sys.exit(f"{path}: bad frame name {p[0]!r} (small letters, digits, hyphens)")
        stamp = " ".join(p[1:3]) if len(p) >= 3 and re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d", " ".join(p[1:3])) else NEVER
        frames.append((p[0], stamp, " ".join(p[3:]) if stamp != NEVER else "-"))
    if not frames:
        sys.exit(f"{path}: no frames listed")
    return frames


def names(frames):
    return [f[0] for f in frames]


def oldest(frames, skip=()):
    """Name of the frame whose picture is oldest (first in the file wins a tie); None if all are skipped."""
    rest = [f for f in frames if f[0] not in skip]
    return min(rest, key=lambda f: f[1])[0] if rest else None


def set_picture(name, picture, path=LIST, when=None):
    """Rewrite NAME's line: published now (UTC), showing PICTURE. Comments and other lines stay."""
    when = when or time.strftime("%Y-%m-%d %H:%M", time.gmtime())
    path = Path(path)
    out, done = [], False
    for ln in path.read_text(encoding="utf-8").splitlines():
        p = ln.split()
        if p and p[0] == name:
            ln = f"{name:<10} {when}  {picture}"; done = True
        out.append(ln)
    if not done:
        sys.exit(f"{path}: no frame called {name!r} (have: {', '.join(names(read(path)))})")
    path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


def added(repo, rel):
    """When the file was added to the repo (epoch seconds); 0 if git cannot say."""
    try:
        r = subprocess.run(["git", "-C", str(repo), "-c", "core.quotePath=false", "log", "-1", "--format=%ct",
                            "--diff-filter=A", "--", rel], capture_output=True, text=True, timeout=60)
        return int(r.stdout.strip() or 0)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return 0


def plan(repo, frames):
    """[(frame, photo path relative to the repo), ...] for the photos now in frame/inbox/.

    A photo in frame/inbox/NAME/ goes to frame NAME. A photo in frame/inbox/ itself (or in a folder that is
    not a frame) goes to the frame whose picture is oldest among those not getting one in this run.
    Per place only the newest photo counts, as before."""
    repo = Path(repo)
    inbox = repo / "frame" / "inbox"
    per, loose = {n: [] for n in names(frames)}, []
    for p in sorted(inbox.rglob("*")):
        if not p.is_file() or p.name == ".keep":
            continue
        rel = p.relative_to(repo).as_posix()
        top = p.relative_to(inbox).parts[0]
        (per[top] if top in per and len(p.relative_to(inbox).parts) > 1 else loose).append(rel)
    newest = lambda files: max(files, key=lambda r: (added(repo, r), r))
    out = [(n, newest(files)) for n, files in per.items() if files]
    if loose:
        to = oldest(frames, skip=[n for n, _ in out])
        if to:
            out.append((to, newest(loose)))
        else:
            print("every frame already gets a picture in this run: the photo with no frame chosen is skipped",
                  file=sys.stderr)
    return out


def main(argv):
    cmd = argv[0] if argv else "list"
    sys.stdout.reconfigure(newline="\n")         # the same lines on Windows as on GitHub: a shell loop reads them
    frames = read()
    if cmd == "list":
        for n, stamp, pic in sorted(frames, key=lambda f: f[1]):
            print(f"{n:<10} {stamp}  {pic}")
    elif cmd == "oldest":
        print(oldest(frames))
    elif cmd == "plan":
        for n, photo in plan(HERE.parent, frames):
            print(f"{n}\t{photo}")
    elif cmd == "set" and len(argv) == 3:
        set_picture(argv[1], argv[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

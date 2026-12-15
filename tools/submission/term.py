"""Draw REAL captured terminal output as a terminal-window image (screenshots and demo video).
Only ever feed it output that a command actually printed."""
import shlex
import textwrap

from PIL import Image, ImageDraw, ImageFont

MONO = "/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Regular.ttf"
MONO_B = "/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Bold.ttf"
BG, BAR = (30, 33, 41), (44, 48, 58)
PROMPT, CMD, OUT, DIM = (126, 211, 133), (236, 239, 244), (200, 205, 214), (130, 138, 150)
ORANGE, RED, YELLOW = (244, 140, 80), (240, 110, 110), (240, 200, 100)
COLS = 96
PS1 = "~/lead-scorer $ "
NO_LIGATURES = ["-liga", "-calt"]


def wrap_cmd(cmd, cols=None):
    """Split a long command over several lines with shell continuations, keeping '--flag value' together."""
    cols = cols or COLS
    limit = cols - len(PS1) - 2
    if cmd.startswith("echo"):
        return [cmd]
    if cmd.startswith("sqlite3"):
        return textwrap.wrap(cmd, limit, break_long_words=False)
    groups = []
    for t in shlex.split(cmd):
        q = shlex.quote(t) if " " in t else t
        if groups and groups[-1].startswith("--") and " " not in groups[-1] and not t.startswith("--"):
            groups[-1] += " " + q
        else:
            groups.append(q)
    parts, cur = [], ""
    for g in groups:
        if cur and len(cur) + 1 + len(g) > limit:
            parts.append(cur)
            cur = g
        else:
            cur = f"{cur} {g}" if cur else g
    parts.append(cur)
    return [p + (" \\" if i < len(parts) - 1 else "") for i, p in enumerate(parts)]


def colour_for(line):
    s = line.strip()
    if s.startswith("ML model") or "NOT A LEAD" in s:
        return ORANGE
    if s.startswith(("Could not", "usage:", "cli.py: error", "Refused")) or "problem(s)" in s or "duplicate id" in s:
        return RED
    if s.startswith(("Warning", "rejected", "Decision")):
        return YELLOW
    if s.startswith(("Next step", "->", "(")):
        return DIM
    return OUT


def session(records, cols=None):
    """records: [{'cmd': ..., 'output': ...}] -> coloured terminal lines [(prompt, text, colour)]."""
    cols = cols or COLS
    lines = []
    for rec in records:
        for i, c in enumerate(wrap_cmd(rec["cmd"], cols)):
            lines.append((PS1 if i == 0 else "    ", c, CMD))
        for o in rec["output"].splitlines():
            for piece in (textwrap.wrap(o, cols, subsequent_indent="    ", drop_whitespace=False) or [""]):
                lines.append(("", piece, colour_for(o)))
        lines.append(("", "", OUT))
    lines.append((PS1, "", CMD))
    return lines


def render(lines, size=17, cols=None, title="Terminal — ~/lead-scorer", min_rows=0, cursor=False):
    cols = cols or COLS
    f, fb = ImageFont.truetype(MONO, size), ImageFont.truetype(MONO_B, size)
    cw = f.getlength("M")
    lh = int(size * 1.45)
    pad, bar = 22, 38
    w = int(cw * (cols + 2) + 2 * pad)
    h = bar + pad * 2 + lh * max(len(lines), min_rows)
    im = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 10, outline=(60, 64, 76), width=1)
    d.rectangle([1, 1, w - 2, bar], fill=BAR)
    for i, c in enumerate([(237, 106, 94), (245, 191, 79), (98, 197, 84)]):
        d.ellipse([16 + i * 22, bar / 2 - 6, 28 + i * 22, bar / 2 + 6], fill=c)
    d.text((w / 2, bar / 2), title, fill=DIM, font=ImageFont.truetype(MONO, 14), anchor="mm")
    y = bar + pad
    for prompt, text, col in lines:
        x = pad
        if prompt.strip():
            d.text((x, y), prompt, fill=PROMPT, font=fb)
        x += cw * len(prompt)
        d.text((x, y), text, fill=col, font=f, features=NO_LIGATURES)
        y += lh
    if cursor and lines:
        p, t, _ = lines[-1]
        cx = pad + cw * (len(p) + len(t))
        d.rectangle([cx, y - lh + 3, cx + cw - 2, y - 3], fill=CMD)
    return im

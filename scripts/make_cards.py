#!/usr/bin/env python3
"""Draws the header and project cards in assets/. Run by hand after editing the text below."""
import html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANS = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
BG, LINE, TEXT, MUTED, ACCENT = "#0d1117", "#262c36", "#e6edf3", "#8b949e", "#ffb454"
W = 880


def t(x, y, s, size, color=TEXT, weight=400, font=SANS, anchor="start", spacing=0):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
            f'style="font:{weight} {size}px {font};letter-spacing:{spacing}px">{html.escape(s)}</text>')


def frame(h, body):
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">',
                      f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="10" fill="{BG}" stroke="{LINE}"/>',
                      *body, "</svg>"]) + "\n"


def dots(x0, y0, cols, rows, gap):
    out = []
    for r in range(rows):
        for c in range(cols):
            op = 0.10 + 0.5 * (c / cols) * (1 - r / rows)
            out.append(f'<circle cx="{x0 + c*gap}" cy="{y0 + r*gap}" r="1.6" fill="{ACCENT}" opacity="{op:.2f}"/>')
    return out


def header():
    h = 290
    b = dots(640, 40, 12, 6, 16)
    b += [t(36, 48, "TORONTO, CANADA", 12, MUTED, 500, MONO, spacing=1.5),
          t(36, 112, "ates tural", 58, TEXT, 800),
          t(36, 148, "swe student at ontario tech. interned at idrak on the python, fastapi and", 16, MUTED),
          t(36, 172, "postgresql backend of a shopify fulfillment platform.", 16, MUTED),
          f'<line x1="36" y1="200" x2="{W-36}" y2="200" stroke="{LINE}"/>']
    stats = [("apr-jul '26", "swe intern @ idrak"), ("$1,000+", "from my side project"),
             ("1,000+", "swimmers taught"), ("bronze", "toronto science fair")]
    col = (W - 72) / 4
    for i, (big, small) in enumerate(stats):
        x = 36 + i * col
        b += [t(x, 240, big, 24, ACCENT, 700), t(x, 264, small, 12, MUTED, 500, MONO)]
    return frame(h, b)


PROJECTS = [
    ("cs trade up maximizer", "finds counter-strike trade ups worth more than they cost", "python · fastapi · postgresql", "$1,000+", "profit so far"),
    ("posture correction device", "a wearable that catches you slouching. built with a partner", "arduino · c++", "bronze", "toronto science fair"),
    ("pomodoro phone lockbox", "locks your phone away until your study cycles are done", "arduino · c++ · 3d printed", "100%", "stem showcase"),
    ("extra-credit", "marketplace for ontario tech students. i built almost all of it", "python · flask · mysql · docker", "97%", "final grade"),
]


def projects():
    row, top = 92, 64
    h = top + row * len(PROJECTS) + 16
    b = [t(36, 42, "PROJECTS", 12, MUTED, 500, MONO, spacing=1.5)]
    for i, (name, line, tags, big, small) in enumerate(PROJECTS):
        y = top + i * row
        b.append(f'<line x1="36" y1="{y}" x2="{W-36}" y2="{y}" stroke="{LINE}"/>')
        b += [t(36, y + 36, f"0{i+1}", 13, ACCENT, 600, MONO),
              t(80, y + 36, name, 19, TEXT, 700),
              t(80, y + 60, line, 14, MUTED),
              t(80, y + 80, tags, 11, MUTED, 500, MONO),
              t(W - 36, y + 42, big, 26, ACCENT, 700, anchor="end"),
              t(W - 36, y + 64, small, 11, MUTED, 500, MONO, anchor="end")]
    return frame(h, b)


if __name__ == "__main__":
    for name, svg in [("header", header()), ("projects", projects())]:
        with open(os.path.join(ROOT, "assets", f"{name}.svg"), "w") as f:
            f.write(svg)

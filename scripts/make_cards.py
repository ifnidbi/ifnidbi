#!/usr/bin/env python3
"""Draws the section titles, stats strip, project grid and link buttons in assets/.
Run by hand after editing the text below."""
import html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANS = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
BG, TILE, LINE, TEXT, MUTED = "#0d1117", "#161b22", "#2a313c", "#e6edf3", "#8b949e"
GREEN, DEEP, MID = "#34d399", "#064e3b", "#0f3d2e"
W = 880
CHAR_W = 6.4  # rough average glyph width of 14px semibold sans, used to size the buttons


def t(x, y, s, size, color=TEXT, weight=400, font=SANS, anchor="start", spacing=0):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
            f'style="font:{weight} {size}px {font};letter-spacing:{spacing}px">{html.escape(s)}</text>')


def svg(w, h, body, defs=""):
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
                      defs, *body, "</svg>"]) + "\n"


def section(num, title, note):
    h = 48
    b = [f'<rect x="0" y="8" width="44" height="26" rx="13" fill="{DEEP}"/>',
         t(22, 26, num, 12, GREEN, 700, MONO, "middle"),
         t(58, 28, title, 20, TEXT, 800),
         f'<line x1="{58 + len(title) * 11.5 + 16}" y1="21" x2="{W}" y2="21" stroke="{LINE}"/>',
         t(W, 44, note, 11, MUTED, 500, MONO, "end")]
    return svg(W, h, b)


def stats():
    h = 116
    items = [("Apr-Jul '26", "swe intern @ idrak"), ("$1,000+", "from my side project"),
             ("1,000+", "swimmers taught"), ("Bronze", "toronto science fair")]
    defs = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{DEEP}"/><stop offset="1" stop-color="#0b2a22"/></linearGradient></defs>')
    b = [f'<rect width="{W}" height="{h}" rx="14" fill="url(#g)"/>']
    col = W / 4
    for i, (big, small) in enumerate(items):
        cx = col * i + col / 2
        if i:
            b.append(f'<line x1="{col*i}" y1="30" x2="{col*i}" y2="86" stroke="#ffffff" stroke-opacity="0.12"/>')
        b += [t(cx, 64, big, 30, "#ffffff", 800, anchor="middle"),
              t(cx, 88, small, 12, GREEN, 600, MONO, "middle")]
    return svg(W, h, b, defs)


PROJECTS = [
    ("CS Trade Up Maximizer", "Finds Counter-Strike trade ups", "worth more than they cost", "python · fastapi · postgresql", "$1,000+", "profit so far"),
    ("Posture Correction Device", "A wearable that catches you", "slouching. Built with a partner", "arduino · c++", "Bronze", "toronto science fair"),
    ("Pomodoro Phone Lockbox", "Locks your phone away until", "your study cycles are done", "arduino · c++ · 3d printed", "100%", "stem showcase"),
    ("Extra-Credit", "Marketplace for Ontario Tech", "students. I built almost all of it", "python · flask · mysql · docker", "97%", "final grade"),
]


def projects():
    gap, th, band = 18, 190, 64
    tw = (W - gap) / 2
    h = th * 2 + gap
    b = []
    for i, (name, l1, l2, tags, big, small) in enumerate(PROJECTS):
        x, y = (i % 2) * (tw + gap), (i // 2) * (th + gap)
        b += [f'<clipPath id="c{i}"><rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="14"/></clipPath>',
              f'<g clip-path="url(#c{i})">',
              f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="{TILE}"/>',
              f'<rect x="{x}" y="{y}" width="{tw}" height="{band}" fill="{MID}"/>',
              "</g>",
              f'<rect x="{x+0.5}" y="{y+0.5}" width="{tw-1}" height="{th-1}" rx="14" fill="none" stroke="{LINE}"/>',
              t(x + 22, y + 42, big, 26, "#ffffff", 800),
              t(x + tw - 22, y + 39, small, 11, GREEN, 600, MONO, "end"),
              t(x + 22, y + band + 34, name, 18, TEXT, 700),
              t(x + 22, y + band + 58, l1, 14, MUTED),
              t(x + 22, y + band + 77, l2, 14, MUTED),
              t(x + 22, y + th - 16, tags, 11, GREEN, 500, MONO)]
    return svg(W, h, b)


ICONS = {
    "linkedin": '<rect x="16" y="10" width="18" height="18" rx="4" fill="{a}"/><text x="25" y="24" text-anchor="middle" fill="#0d1117" style="font:800 11px {f}">in</text>',
    "email": '<rect x="15" y="12" width="20" height="14" rx="2.5" fill="none" stroke="{a}" stroke-width="2"/><path d="M16 13.5 L25 20 L34 13.5" fill="none" stroke="{a}" stroke-width="2"/>',
    "location": '<path d="M25 9 C20 9 17 12.5 17 16.5 C17 22 25 29 25 29 C25 29 33 22 33 16.5 C33 12.5 30 9 25 9 Z" fill="{a}"/><circle cx="25" cy="16.5" r="3" fill="#0d1117"/>',
}


def button(icon, label):
    w = round(44 + len(label) * CHAR_W + 20)
    b = [f'<rect x="0.5" y="0.5" width="{w-1}" height="37" rx="19" fill="{TILE}" stroke="{LINE}"/>',
         ICONS[icon].format(a=GREEN, f=SANS),
         t(44, 24, label, 14, TEXT, 600)]
    return svg(w, 38, b)


if __name__ == "__main__":
    out = {"stats": stats(), "projects": projects(),
           "sec-projects": section("01", "projects", "hardware, school and side projects"),
           "sec-oss": section("02", "open source", "updates on its own every 3 hours"),
           "btn-linkedin": button("linkedin", "LinkedIn"),
           "btn-email": button("email", "Email me"),
           "btn-location": button("location", "Toronto, open to all of Canada")}
    for name, s in out.items():
        with open(os.path.join(ROOT, "assets", f"{name}.svg"), "w") as f:
            f.write(s)

#!/usr/bin/env python3
"""Draws the stats strip, project grid and link buttons in assets/. Run by hand after editing the text below."""
import html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANS = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
BG, TILE, LINE, TEXT, MUTED, ACCENT = "#0d1117", "#161b22", "#2a313c", "#e6edf3", "#8b949e", "#ffb454"
W = 880


def t(x, y, s, size, color=TEXT, weight=400, font=SANS, anchor="start", spacing=0):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
            f'style="font:{weight} {size}px {font};letter-spacing:{spacing}px">{html.escape(s)}</text>')


def svg(w, h, body):
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
                      *body, "</svg>"]) + "\n"


def stats():
    h = 112
    items = [("Apr-Jul '26", "swe intern @ idrak"), ("$1,000+", "from my side project"),
             ("1,000+", "swimmers taught"), ("Bronze", "toronto science fair")]
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="12" fill="{BG}" stroke="{LINE}"/>',
         f'<rect x="0" y="0" width="{W}" height="4" rx="2" fill="{ACCENT}"/>']
    col = W / 4
    for i, (big, small) in enumerate(items):
        cx = col * i + col / 2
        if i:
            b.append(f'<line x1="{col*i}" y1="30" x2="{col*i}" y2="86" stroke="{LINE}"/>')
        b += [t(cx, 62, big, 28, ACCENT, 800, anchor="middle"), t(cx, 86, small, 12, MUTED, 500, MONO, "middle")]
    return svg(W, h, b)


PROJECTS = [
    ("CS Trade Up Maximizer", "Finds Counter-Strike trade ups", "worth more than they cost", "python · fastapi · postgresql", "$1,000+", "profit so far"),
    ("Posture Correction Device", "A wearable that catches you", "slouching. Built with a partner", "arduino · c++", "Bronze", "toronto science fair"),
    ("Pomodoro Phone Lockbox", "Locks your phone away until", "your study cycles are done", "arduino · c++ · 3d printed", "100%", "stem showcase"),
    ("Extra-Credit", "Marketplace for Ontario Tech", "students. I built almost all of it", "python · flask · mysql · docker", "97%", "final grade"),
]


def projects():
    gap, th = 16, 176
    tw = (W - gap) / 2
    h = th * 2 + gap
    b = []
    for i, (name, l1, l2, tags, big, small) in enumerate(PROJECTS):
        x, y = (i % 2) * (tw + gap), (i // 2) * (th + gap)
        b += [f'<rect x="{x+0.5}" y="{y+0.5}" width="{tw-1}" height="{th-1}" rx="12" fill="{TILE}" stroke="{LINE}"/>',
              t(x + 24, y + 36, f"0{i+1}", 12, ACCENT, 600, MONO, spacing=1),
              t(x + tw - 24, y + 40, big, 26, ACCENT, 800, anchor="end"),
              t(x + tw - 24, y + 58, small, 11, MUTED, 500, MONO, "end"),
              t(x + 24, y + 86, name, 19, TEXT, 700),
              t(x + 24, y + 110, l1, 14, MUTED),
              t(x + 24, y + 129, l2, 14, MUTED),
              f'<line x1="{x+24}" y1="{y+146}" x2="{x+tw-24}" y2="{y+146}" stroke="{LINE}"/>',
              t(x + 24, y + 164, tags, 11, MUTED, 500, MONO)]
    return svg(W, h, b)


ICONS = {
    "linkedin": '<rect x="16" y="10" width="18" height="18" rx="4" fill="{a}"/><text x="25" y="24" text-anchor="middle" fill="#0d1117" style="font:800 11px {f}">in</text>',
    "email": '<rect x="15" y="12" width="20" height="14" rx="2.5" fill="none" stroke="{a}" stroke-width="2"/><path d="M16 13.5 L25 20 L34 13.5" fill="none" stroke="{a}" stroke-width="2"/>',
    "location": '<path d="M25 9 C20 9 17 12.5 17 16.5 C17 22 25 29 25 29 C25 29 33 22 33 16.5 C33 12.5 30 9 25 9 Z" fill="{a}"/><circle cx="25" cy="16.5" r="3" fill="#0d1117"/>',
}


def button(icon, label):
    w = 48 + len(label) * 8.4 + 18
    b = [f'<rect x="0.5" y="0.5" width="{w-1}" height="37" rx="19" fill="{TILE}" stroke="{LINE}"/>',
         ICONS[icon].format(a=ACCENT, f=SANS),
         t(44, 24, label, 14, TEXT, 600)]
    return svg(int(w), 38, b)


if __name__ == "__main__":
    out = {"stats": stats(), "projects": projects(),
           "btn-linkedin": button("linkedin", "LinkedIn"),
           "btn-email": button("email", "Email me"),
           "btn-location": button("location", "Toronto, open to all of Canada")}
    for name, s in out.items():
        with open(os.path.join(ROOT, "assets", f"{name}.svg"), "w") as f:
            f.write(s)

#!/usr/bin/env python3
"""Count my pull requests to other people's open source projects.

Writes OSS.md and the one-line summary between the OSS markers in README.md.
Runs daily from .github/workflows/oss-stats.yml. Needs GITHUB_TOKEN.
"""
import html
import json
import os
import re
import urllib.request

USER = "ifnidbi"
SKIP_OWNERS = {USER.lower(), "idrak-entreprises"}
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def get(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "oss-stats",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch():
    prs, page = [], 1
    while True:
        data = get(f"https://api.github.com/search/issues?q=author:{USER}+type:pr+is:public&per_page=100&page={page}")
        prs += data["items"]
        if len(data["items"]) < 100:
            break
        page += 1
    out, stars = [], {}
    for p in prs:
        repo = p["repository_url"].split("/repos/")[1]
        if repo.split("/")[0].lower() in SKIP_OWNERS:
            continue
        merged = bool((p.get("pull_request") or {}).get("merged_at"))
        state = "merged" if merged else ("open" if p["state"] == "open" else "closed")
        if repo not in stars:
            stars[repo] = get(f"https://api.github.com/repos/{repo}")["stargazers_count"]
        out.append(dict(repo=repo, title=p["title"], url=p["html_url"], state=state, stars=stars[repo],
                        date=(p["pull_request"].get("merged_at") or p["created_at"])[:10]))
    return out


def fmt_stars(n):
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def card(prs):
    merged = [p for p in prs if p["state"] == "merged"]
    review = [p for p in prs if p["state"] == "open"]
    projects = {p["repo"] for p in merged + review}
    nums = [(len(merged), "merged"), (len(review), "in review"), (len(projects), "projects")]
    w, h = 840, 120
    f = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f2027"/>'
         '<stop offset="0.5" stop-color="#203a43"/><stop offset="1" stop-color="#2c5364"/></linearGradient></defs>',
         f'<rect width="{w}" height="{h}" rx="14" fill="url(#g)"/>']
    for i, (n, label) in enumerate(nums):
        cx = w / 6 * (2 * i + 1)
        if i:
            s.append(f'<rect x="{w / 3 * i - 0.5}" y="28" width="1" height="64" fill="#ffffff" opacity="0.12"/>')
        s.append(f'<text x="{cx}" y="64" text-anchor="middle" style="font:800 36px {f}" fill="#58a6ff">{n}</text>')
        s.append(f'<text x="{cx}" y="90" text-anchor="middle" style="font:500 13px {f}" fill="#9fb3bf">{label}</text>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


def summary(prs):
    merged = sorted((p for p in prs if p["state"] == "merged"), key=lambda p: -p["stars"])
    rows = "\n".join(f'<tr><td><a href="{p["url"]}"><b>{p["repo"]}</b></a></td><td>{html.escape(p["title"])}</td><td align="right">⭐&nbsp;{fmt_stars(p["stars"])}</td></tr>' for p in merged)
    return "\n".join([
        '<div align="center">',
        '<img src="oss-card.svg" width="100%" alt="open source pull requests"/>',
        "",
        f"<table>\n<tr><th>merged into</th><th>fix</th><th>stars</th></tr>\n{rows}\n</table>",
        "",
        '<sub><a href="OSS.md">see what\'s in review</a> · updates every few hours</sub>',
        "</div>",
    ])


def full_list(prs):
    merged = sorted((p for p in prs if p["state"] == "merged"), key=lambda p: -p["stars"])
    review = sorted((p for p in prs if p["state"] == "open"), key=lambda p: -p["stars"])
    lines = ["# Open source pull requests", ""]
    if merged:
        lines += ["## Merged", ""] + [f"- [{p['repo']}]({p['url']}) ({fmt_stars(p['stars'])} stars): {p['title']}" for p in merged] + [""]
    if review:
        lines += ["## In review", ""] + [f"- [{p['repo']}]({p['url']}) ({fmt_stars(p['stars'])} stars): {p['title']}" for p in review] + [""]
    lines.append("_Updated daily by a GitHub Action in this repo._")
    return "\n".join(lines) + "\n"


def main():
    prs = fetch()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "oss-card.svg"), "w") as f:
        f.write(card(prs))
    with open(os.path.join(root, "OSS.md"), "w") as f:
        f.write(full_list(prs))
    path = os.path.join(root, "README.md")
    text = open(path).read()
    new = re.sub(r"(<!-- OSS:START -->).*?(<!-- OSS:END -->)", lambda m: m.group(1) + "\n" + summary(prs) + "\n" + m.group(2), text, flags=re.S)
    open(path, "w").write(new)
    print(sum(p["state"] == "merged" for p in prs), "merged,", sum(p["state"] == "open" for p in prs), "open")


if __name__ == "__main__":
    main()

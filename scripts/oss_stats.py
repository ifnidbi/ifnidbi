#!/usr/bin/env python3
"""Count my pull requests to other people's open source projects.

Writes OSS.md and the one-line summary between the OSS markers in README.md.
Runs daily from .github/workflows/oss-stats.yml. Needs GITHUB_TOKEN.
"""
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
    w, h = 420, 96
    f = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
         f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="#0d1117" stroke="#30363d"/>']
    for i, (n, label) in enumerate(nums):
        x = 28 + i * 135
        color = "#a371f7" if i == 0 else "#e6edf3"
        s.append(f'<text x="{x}" y="52" style="font:700 32px {f}" fill="{color}">{n}</text>')
        s.append(f'<text x="{x}" y="76" style="font:13px {f}" fill="#8b949e">{label}</text>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


def summary(prs):
    merged = sorted((p for p in prs if p["state"] == "merged"), key=lambda p: -p["stars"])
    lines = ['<img src="oss-card.svg" width="420" alt="open source pull requests"/>', "", "Merged fixes in:", ""]
    lines += [f"- [{p['repo']}]({p['url']}): {p['title']}" for p in merged]
    lines += ["", "<sub>[see everything in review](OSS.md) · updated daily by a GitHub Action</sub>"]
    return "\n".join(lines)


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

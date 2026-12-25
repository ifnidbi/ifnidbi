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


def summary(prs):
    merged = sum(p["state"] == "merged" for p in prs)
    review = sum(p["state"] == "open" for p in prs)
    return f"<p align=\"center\"><sub>also fixing bugs in open source on the side: {merged} merged, {review} in review · <a href=\"OSS.md\">list</a></sub></p>"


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
    with open(os.path.join(root, "OSS.md"), "w") as f:
        f.write(full_list(prs))
    path = os.path.join(root, "README.md")
    text = open(path).read()
    new = re.sub(r"(<!-- OSS:START -->).*?(<!-- OSS:END -->)", lambda m: m.group(1) + "\n" + summary(prs) + "\n" + m.group(2), text, flags=re.S)
    open(path, "w").write(new)
    print(sum(p["state"] == "merged" for p in prs), "merged,", sum(p["state"] == "open" for p in prs), "open")


if __name__ == "__main__":
    main()

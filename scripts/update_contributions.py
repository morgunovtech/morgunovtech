#!/usr/bin/env python3
"""Rebuild CONTRIBUTIONS.md: a log of work done for other people's projects.

Every row is checked against a page anyone can open, and against its author:
a pull request, issue or comment must be by `user`, a forum topic by the
account in `forum_users`, a RIPE Atlas probe must be public. Pull requests
and issues by `user` in other people's public repositories are found through
GitHub search; contributions.json adds what search cannot see and sets kinds.

A security report is shown only once it is fixed: either its advisory is
published (the page is fetched without a token, and a 404 fails the run), or
the advisory is still private but the fix is public — then the item links the
fix (a release note, a commit) and carries its own date, project and line,
written without the details of the attack.
Any other dead link or wrong author fails the run too, so the log never holds
a row nobody can check.

Token: GITHUB_TOKEN (or PROFILE_TOKEN) from the environment.
"""

import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "CONTRIBUTIONS.md"
NBH = "\u2011"  # non-breaking hyphen: a date stays on one line

SECTIONS = [
    ("code", "Code and data", "Changes to other projects' code and device or holiday databases."),
    ("docs", "Documentation", "Corrections and new pages in official documentation."),
    ("bug", "Bug reports and analysis", "Reports with steps to reproduce, and root causes added to existing reports."),
    ("security", "Security disclosures", "Vulnerabilities reported privately; listed once fixed — the published advisory, or the public fix while the advisory stays private."),
    ("guide", "Guides", "Step-by-step guides in community forums for problems that had no written answer."),
    ("infra", "Public infrastructure", "Machines that do work for an open dataset."),
]

GH_PR = re.compile(r"^https://github\.com/([^/]+)/([^/]+)/pull/(\d+)$")
GH_ISSUE = re.compile(r"^https://github\.com/([^/]+)/([^/]+)/issues/(\d+)$")
GH_COMMENT = re.compile(r"^https://github\.com/([^/]+)/([^/]+)/(?:issues|pull)/(\d+)#issuecomment-(\d+)$")
GH_GHSA = re.compile(r"^https://github\.com/([^/]+)/([^/]+)/security/advisories/(GHSA-[\w-]+)$")
DISCOURSE = re.compile(r"^https://([^/]+)/t/(?:[^/]+/)?(\d+)/?$")
RIPE = re.compile(r"^https://atlas\.ripe\.net/probes/(\d+)/?$")


PAUSE = 5  # seconds before the second try; twice that before the third


class Dead(Exception):
    """A link that does not prove what its row says."""


class Incomplete(Exception):
    """GitHub search answered with part of the list; a log built from it would lose rows."""


def get(url: str, token: str | None = None, raw: bool = False):
    headers = {"User-Agent": "profile-contributions", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as resp:
                return resp.status if raw else json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code in (404, 410, 451) or (raw and e.code < 500):
                if raw:
                    return e.code
                raise Dead(f"{url}: HTTP {e.code}") from e
            if attempt == 2:
                raise
        except (OSError, http.client.HTTPException, json.JSONDecodeError):
            # URLError, a timeout, and what urllib does not wrap: a connection the
            # server dropped (http.client.RemoteDisconnected) or half a body.
            if attempt == 2:
                raise
        time.sleep(PAUSE * (attempt + 1))


def gh(path: str, token: str):
    return get(f"https://api.github.com/{path}", token)


def day(iso: str) -> str:
    return iso[:10]


def nb(date: str) -> str:
    return date.replace("-", NBH)


def esc(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def stars(n: int) -> str:
    if n >= 1000:
        return f"{n / 1000:.1f}k".replace(".0k", "k")
    return str(n // 10 * 10) if n >= 100 else str(n)


class Log:
    def __init__(self, cfg: dict, token: str):
        self.cfg = cfg
        self.user = cfg["user"]
        self.token = token
        self.repos: dict[str, dict] = {}

    def repo(self, owner: str, name: str) -> str:
        key = f"{owner}/{name}"
        if key not in self.repos:
            self.repos[key] = gh(f"repos/{key}", self.token)
        r = self.repos[key]
        if r["private"]:
            # A local run's token can read private repos; their names never reach the log.
            raise Dead(f"{key}: private repository")
        return f"[{r['full_name']}]({r['html_url']}) ★{stars(r['stargazers_count'])}"

    def mine(self, login: str, url: str):
        if login.lower() != self.user.lower():
            raise Dead(f"{url}: author is {login}, not {self.user}")

    # One method per kind of link; each returns the row or raises Dead.

    def pull(self, owner, name, num, url):
        p = gh(f"repos/{owner}/{name}/pulls/{num}", self.token)
        self.mine(p["user"]["login"], url)
        proof = f"[PR #{num}]({url})"
        if p.get("merged_at"):
            by = p["merged_by"]["login"]
            status = f"Merged by [{by}](https://github.com/{by}), {nb(day(p['merged_at']))}"
            sha = p["merge_commit_sha"]
            proof += f" · [commit {sha[:7]}](https://github.com/{owner}/{name}/commit/{sha})"
            accepted = True
        elif p["state"] == "closed":
            status, accepted = "Closed without merge", False
        else:
            # Each reviewer's latest decision counts: an approval later withdrawn is not one.
            latest: dict[str, str] = {}
            page = 1
            while True:
                reviews = gh(f"repos/{owner}/{name}/pulls/{num}/reviews?per_page=100&page={page}", self.token)
                for r in reviews:
                    if r["user"] and r["state"] in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
                        latest[r["user"]["login"]] = r["state"]
                if len(reviews) < 100:
                    break
                page += 1
            ok = sorted(u for u, st in latest.items() if st == "APPROVED")
            status = "Approved by " + ", ".join(f"[{u}](https://github.com/{u})" for u in ok) + ", awaiting merge" if ok else "Open, in review"
            accepted = False
        return dict(date=day(p["created_at"]), project=self.repo(owner, name), what=p["title"],
                    status=status, proof=proof, accepted=accepted)

    def issue(self, owner, name, num, url):
        i = gh(f"repos/{owner}/{name}/issues/{num}", self.token)
        self.mine(i["user"]["login"], url)
        return dict(date=day(i["created_at"]), project=self.repo(owner, name), what=i["title"],
                    status=self.issue_state(i), proof=f"[#{num}]({url})", accepted=False)

    @staticmethod
    def issue_state(i: dict) -> str:
        if i["state"] == "open":
            return "Open"
        reason = {"completed": "completed", "not_planned": "not planned"}.get(i.get("state_reason") or "", "")
        closed = nb(day(i["closed_at"]))
        return f"Closed{' as ' + reason if reason else ''}, {closed}"

    def comment(self, owner, name, num, cid, url):
        c = gh(f"repos/{owner}/{name}/issues/comments/{cid}", self.token)
        self.mine(c["user"]["login"], url)
        parent = gh(f"repos/{owner}/{name}/issues/{num}", self.token)
        # Both URLs come back canonical from the API, so a renamed repo still matches.
        if c["issue_url"].lower() != parent["url"].lower():
            raise Dead(f"{url}: the comment belongs to {c['issue_url']}, not #{num}")
        where = "PR" if parent.get("pull_request") else "Issue"
        return dict(date=day(c["created_at"]), project=self.repo(owner, name),
                    what=f"On «{parent['title']}»", status=f"{where}: {self.issue_state(parent).lower()}",
                    proof=f"[comment]({url}) on #{num}", accepted=False)

    def advisory(self, owner, name, ghsa, url):
        # Without a token on purpose: only what the public can see counts.
        code = get(url, raw=True)
        if code != 200:
            raise Dead(f"{url}: HTTP {code} without a token — not public yet, remove it until the vendor publishes")
        a = gh(f"repos/{owner}/{name}/security-advisories/{ghsa}", self.token)
        credited = any((c.get("user") or {}).get("login", "").lower() == self.user.lower() for c in a.get("credits_detailed") or [])
        status = f"Published {nb(day(a['published_at']))}" + (f" · {a['cve_id']}" if a.get("cve_id") else "")
        status += f" · {a['severity']}" if a.get("severity") else ""
        status += " · credited" if credited else ""
        return dict(date=day(a.get("created_at") or a["published_at"]),
                    project=self.repo(owner, name), what=a["summary"], status=status,
                    proof=f"[{ghsa}]({url})", accepted=True)

    def forum(self, host, tid, url):
        t = get(f"https://{host}/t/{tid}.json")
        who = t["details"]["created_by"]["username"]
        want = self.cfg.get("forum_users", {}).get(host)
        if not want or who.lower() != want.lower():
            raise Dead(f"{url}: started by {who}, expected {want}")
        replies = t["posts_count"] - 1
        return dict(date=day(t["created_at"]), project=f"[{host}](https://{host}/)", what=t["title"],
                    status=f"Published · {replies} {'reply' if replies == 1 else 'replies'}",
                    proof=f"[topic {tid}](https://{host}/t/{t['slug']}/{tid})", accepted=False)

    def probe(self, pid, url):
        p = get(f"https://atlas.ripe.net/api/v2/probes/{pid}/")
        if not p.get("is_public"):
            raise Dead(f"{url}: probe is not public")
        since = datetime.fromtimestamp(p["first_connected"], timezone.utc).strftime("%Y-%m-%d")
        return dict(date=since, project="[RIPE Atlas](https://atlas.ripe.net/)", what=p.get("description") or "",
                    status=f"{p['status']['name']}", proof=f"[probe {pid}](https://atlas.ripe.net/probes/{pid}/)",
                    accepted=False)

    def page(self, it: dict) -> dict:
        """An item GitHub cannot describe: its fields are written by hand, its link must open for anyone."""
        url = it["url"]
        code = get(url, raw=True)
        if code != 200:
            raise Dead(f"{url}: HTTP {code} without a token")
        missing = [k for k in ("date", "project", "what") if not it.get(k)]
        if missing:
            raise Dead(f"{url}: a hand-written item needs {', '.join(missing)}")
        return dict(date=it["date"], project=it["project"], what=it["what"], status=it.get("status", ""),
                    proof=f"[{it.get('proof', 'source')}]({url})", accepted=bool(it.get("accepted")))

    def row(self, url: str) -> dict:
        for rx, fn in ((GH_COMMENT, self.comment), (GH_PR, self.pull), (GH_ISSUE, self.issue),
                       (GH_GHSA, self.advisory), (RIPE, self.probe), (DISCOURSE, self.forum)):
            m = rx.match(url)
            if m:
                return fn(*m.groups(), url)
        raise Dead(f"{url}: no rule knows how to check this link")

    def found(self) -> dict[str, str]:
        """PRs and issues by the user in other people's public repositories, with default kinds."""
        out: dict[str, str] = {}
        for kind, q in (("code", "is:pr"), ("bug", "is:issue")):
            page = 1
            while True:
                query = urllib.parse.quote(f"{q} author:{self.user} -user:{self.user} is:public")
                for attempt in range(3):
                    res = gh(f"search/issues?q={query}&per_page=100&page={page}", self.token)
                    # Search may time out inside GitHub and say so in the body, with 200.
                    if not res.get("incomplete_results"):
                        break
                    if attempt == 2:
                        raise Incomplete(f"search «{q}», page {page}: incomplete_results after three tries")
                    time.sleep(PAUSE * (attempt + 1))
                for it in res["items"]:
                    out[it["html_url"]] = kind
                if len(res["items"]) < 100:
                    break
                page += 1
        return out


def render(sections: dict[str, list[dict]], total: int, projects: int, merged: int, since: str) -> str:
    lines = [
        "# Contributions",
        "",
        "A log of work done for other people's open projects: code and data sent upstream, documentation,"
        " bug reports, guides and public infrastructure. It is a record, not a portfolio: a row is here because"
        " a link in it lets anyone check it, and its status says how the project took it.",
        "",
        f"**{total}** contributions to **{projects}** projects since {nb(since)} · **{merged}** accepted upstream"
        " (merged, or a published advisory).",
        "",
        "How this list is kept:",
        "",
        "- Pull requests and issues by [morgunovtech](https://github.com/morgunovtech) in other people's public"
        " repositories appear by themselves; [contributions.json](contributions.json) adds what GitHub search"
        " cannot see — comments, forum topics, a RIPE Atlas probe.",
        "- [scripts/update_contributions.py](scripts/update_contributions.py) rebuilds this file every day. It checks"
        " each link and its author; a dead link or a wrong author stops the run instead of staying in the list.",
        "- Statuses come from the projects themselves: who merged a pull request, and the commit it became.",
        "- Security reports appear only once fixed: with the published advisory, or with the public fix while"
        " the vendor keeps the advisory private.",
        "- The [history of this file](https://github.com/morgunovtech/morgunovtech/commits/main/CONTRIBUTIONS.md)"
        " shows when each row appeared.",
        "",
        "Stars (★) are the project's own count on GitHub, to show how many people use it.",
    ]
    for kind, title, blurb in SECTIONS:
        rows = sections.get(kind)
        if not rows:
            continue
        lines += ["", f"## {title}", "", blurb, "", "| Date | Project | What | Status | Proof |", "|---|---|---|---|---|"]
        for r in sorted(rows, key=lambda r: (r["date"], r["proof"]), reverse=True):
            lines.append(f"| {nb(r['date'])} | {r['project']} | {esc(r['what'])} | {r['status']} | {r['proof']} |")
    lines += ["", "<sub>Rebuilt daily; a run that changes nothing writes nothing.</sub>", ""]
    return "\n".join(lines)


def main() -> int:
    token = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        print("set GITHUB_TOKEN (or PROFILE_TOKEN)", file=sys.stderr)
        return 1
    cfg = json.loads((ROOT / "contributions.json").read_text())
    log = Log(cfg, token)

    try:
        kinds = log.found()
    except Incomplete as e:
        print(f"Not written — {e}", file=sys.stderr)
        return 1
    whats: dict[str, str] = {}
    pages: dict[str, dict] = {}
    for it in cfg["items"]:
        kinds[it["url"]] = it["kind"]
        if it.get("what"):
            whats[it["url"]] = it["what"]
        if it.get("date"):
            pages[it["url"]] = it
    for url in cfg.get("skip", []):
        kinds.pop(url, None)

    sections: dict[str, list[dict]] = {}
    errors = []
    for url, kind in kinds.items():
        if kind not in {k for k, *_ in SECTIONS}:
            errors.append(f"{url}: unknown kind {kind!r}")
            continue
        try:
            r = log.page(pages[url]) if url in pages else log.row(url)
        except Dead as e:
            errors.append(str(e))
            continue
        if url in whats:
            r["what"] = whats[url]
        sections.setdefault(kind, []).append(r)
    if errors:
        print("Not written — fix these rows in contributions.json (or add the URL to skip):", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        return 1

    rows = [r for rs in sections.values() for r in rs]
    projects = len({r["project"].split("]")[0] for r in rows})
    merged = sum(r["accepted"] for r in rows)
    new = render(sections, len(rows), projects, merged, min(r["date"] for r in rows))
    old = OUT.read_text() if OUT.exists() else ""
    if new != old:
        OUT.write_text(new)
        print(f"CONTRIBUTIONS.md updated: {len(rows)} rows")
    else:
        print("CONTRIBUTIONS.md unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())

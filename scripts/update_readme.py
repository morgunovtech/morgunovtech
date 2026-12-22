#!/usr/bin/env python3
"""Rebuild the projects table in README.md from projects.json and the GitHub API.

projects.json holds what a person writes: name, link, `short` — the one phrase the
table shows, `what` — the project's README lead word for word (not shown here;
claude-kit's docs-sync compares the two), `for` — who it is for. GitHub supplies what
changes: whether the source is open, a licence other than MIT and the date of the last commit on the default
branch. The table sits between <!-- projects:start --> and <!-- projects:end -->.

Token: GITHUB_TOKEN (or PROFILE_TOKEN) from the environment. A token that cannot
see a private repo leaves that row's last date as it was, so a scheduled run
with the default Actions token does not erase what a local run filled in.

An answer that is not an answer — a rate limit, an outage, a body without
`data` — stops the run and leaves README.md as it was: otherwise every row
would turn into «closed source» and be committed.
"""

import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWNER = os.environ.get("PROFILE_OWNER", "morgunovtech")
START, END = "<!-- projects:start -->", "<!-- projects:end -->"


class NoAnswer(Exception):
    """GitHub did not say what the repositories are; the table must not be rebuilt."""


def graphql(query: str, token: str, pause: float = 5) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme"},
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            # A wrong token or query will not get better; a 429 or a 5xx may.
            if (e.code < 500 and e.code != 429) or attempt == 2:
                raise NoAnswer(f"GitHub GraphQL: HTTP {e.code}") from e
        except (OSError, http.client.HTTPException, json.JSONDecodeError) as e:
            # A dropped connection (RemoteDisconnected), a timeout, half a body.
            if attempt == 2:
                raise NoAnswer(f"GitHub GraphQL: {type(e).__name__}: {e}") from e
        time.sleep(pause * (attempt + 1))
    raise NoAnswer("GitHub GraphQL: no answer")  # unreachable; keeps the return type honest


def fetch(repos: list[str], token: str) -> dict[str, dict | None]:
    parts = [
        f'r{i}: repository(owner: "{OWNER}", name: "{name}") '
        "{ isPrivate pushedAt licenseInfo { spdxId } "
        "defaultBranchRef { target { ... on Commit { committedDate } } } }"
        for i, name in enumerate(repos)
    ]
    answer = graphql("query { " + " ".join(parts) + " }", token)
    data = answer.get("data") if isinstance(answer, dict) else None
    # A repository the token cannot see comes back as null with an error of its own
    # (NOT_FOUND, or FORBIDDEN for a fine-grained token) whose path names the row:
    # that row is closed source. Any other error (RATE_LIMITED, a timeout answered
    # with 200) or a body without `data` says nothing about any row.
    def of_a_row(e: dict) -> bool:
        return e.get("type") in ("NOT_FOUND", "FORBIDDEN") and len(e.get("path") or []) == 1

    other = [e for e in (answer.get("errors") or []) if not of_a_row(e)] if isinstance(answer, dict) else []
    if not isinstance(data, dict) or other:
        why = "; ".join(str(e.get("message") or e.get("type")) for e in other) or "no data in the answer"
        raise NoAnswer(f"GitHub GraphQL: {why}")
    return {name: data.get(f"r{i}") for i, name in enumerate(repos)}


def last_change(repo: dict) -> str:
    """The day of the last commit on the default branch.

    `pushedAt` moves with a push to any branch — a Dependabot branch, a draft — so
    a project looked updated on a day nothing in it changed. It stays the fallback
    for a repository without a default branch.
    """
    target = ((repo.get("defaultBranchRef") or {}).get("target") or {})
    return (target.get("committedDate") or repo["pushedAt"])[:10]


def previous_dates(readme: str) -> dict[str, str]:
    """Last dates already in the table, keyed by project name."""
    dates = {}
    for line in readme.splitlines():
        m = re.match(r"\| \*\*\[?([^\]|*]+)\]?.*\| (\d{4}[-‑]\d{2}[-‑]\d{2}|—) \|$", line)
        if m:
            dates[m.group(1).strip()] = m.group(2)
    return dates


def render(projects: list[dict], info: dict, old: dict[str, str]) -> str:
    rows = [
        "| Project | What it does | For whom | Updated |",
        "|---|---|---|---|",
    ]
    for p in projects:
        repo = info.get(p["repo"])
        name = f"**[{p['name']}]({p['url']})**" if p["url"] else f"**{p['name']}**"
        source = f"https://github.com/{OWNER}/{p['repo']}"
        if not repo or repo["isPrivate"]:
            name += " · closed source"
        else:
            if p["url"] != source:
                name += f" · [code]({source})"
            # The README says «MIT unless a row says otherwise»: this is the row saying so.
            licence = (repo.get("licenseInfo") or {}).get("spdxId") or "no licence"
            if licence != "MIT":
                name += f" · {licence}"
        # Non-breaking hyphens keep the date on one line in a narrow column.
        updated = last_change(repo).replace("-", "\u2011") if repo else old.get(p["name"], "—")
        rows.append(f"| {name} | {p['short']} | {p['for']} | {updated} |")
    return "\n".join(rows)


def main() -> int:
    token = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        print("set GITHUB_TOKEN (or PROFILE_TOKEN)", file=sys.stderr)
        return 1
    projects = json.loads((ROOT / "projects.json").read_text())
    readme_path = ROOT / "README.md"
    readme = readme_path.read_text()
    if START not in readme or END not in readme:
        print(f"README.md has no {START} … {END} block", file=sys.stderr)
        return 1
    try:
        info = fetch([p["repo"] for p in projects], token)
    except NoAnswer as e:
        print(f"README.md left as it was — {e}", file=sys.stderr)
        return 1
    table = render(projects, info, previous_dates(readme))
    head, rest = readme.split(START, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{START}\n{table}\n{END}{tail}"
    if new != readme:
        readme_path.write_text(new)
        print("README.md updated")
    else:
        print("README.md unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())

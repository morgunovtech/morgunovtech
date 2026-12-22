"""The two scripts against a GitHub that misbehaves — no network, no token.

Run: python -m unittest discover -s tests -v
"""

import http.client
import io
import json
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import update_contributions as contributions  # noqa: E402
import update_readme as readme  # noqa: E402


class Answer(io.BytesIO):
    """What urlopen returns: a body to read, a status, a context manager."""

    def __init__(self, body, status: int = 200):
        super().__init__(json.dumps(body).encode())
        self.status = status


def urlopen(*replies):
    """A urlopen that gives the replies in turn; an exception is raised, not returned."""
    queue = list(replies)

    def fake(req, timeout=None):
        fake.calls.append(req.full_url)
        reply = queue.pop(0)
        if isinstance(reply, BaseException):
            raise reply
        return reply

    fake.calls = []
    return fake


REPO = {"isPrivate": False, "pushedAt": "2026-12-19T08:00:00Z", "licenseInfo": {"spdxId": "MIT"},
        "defaultBranchRef": {"target": {"committedDate": "2026-12-17T21:30:00Z"}}}
PROJECTS = [
    {"name": "Open", "repo": "open", "url": "https://example.org/", "short": "s", "what": "w", "for": "f"},
    {"name": "Closed", "repo": "closed", "url": "", "short": "s", "what": "w", "for": "f"},
]


class ProjectsTable(unittest.TestCase):
    def fetch(self, *replies):
        fake = urlopen(*replies)
        with mock.patch.object(readme.urllib.request, "urlopen", fake), mock.patch.object(readme.time, "sleep"):
            return readme.fetch(["open", "closed"], "token"), fake

    def test_a_repository_the_token_cannot_see_is_a_closed_row(self):
        info, _ = self.fetch(Answer({"data": {"r0": REPO, "r1": None},
                                     "errors": [{"type": "NOT_FOUND", "path": ["r1"], "message": "Could not resolve"}]}))
        self.assertEqual(info, {"open": REPO, "closed": None})
        table = readme.render(PROJECTS, info, {"Closed": "2026\u201112\u201107"})
        self.assertIn("| **[Open](https://example.org/)** · [code](https://github.com/morgunovtech/open) | s | f | 2026\u201112\u201117 |", table)
        self.assertIn("| **Closed** · closed source | s | f | 2026\u201112\u201107 |", table)

    def test_a_row_that_links_to_its_repository_has_no_second_link(self):
        row = dict(PROJECTS[0], url="https://github.com/morgunovtech/open")
        self.assertIn("| **[Open](https://github.com/morgunovtech/open)** | s | f | 2026\u201112\u201117 |",
                      readme.render([row], {"open": REPO}, {}))

    def test_a_licence_other_than_mit_is_named_in_the_row(self):
        for info, said in (({"spdxId": "GPL-3.0"}, " · GPL-3.0 | s |"), (None, " · no licence | s |")):
            with self.subTest(licence=info):
                self.assertIn(said, readme.render(PROJECTS[:1], {"open": dict(REPO, licenseInfo=info)}, {}))

    def test_an_answer_without_data_rebuilds_nothing(self):
        for body in ({"message": "API rate limit exceeded"}, {"data": None, "errors": [{"type": "RATE_LIMITED", "message": "slow down"}]},
                     {"data": {"r0": REPO, "r1": None}, "errors": [{"message": "Something went wrong while executing your query"}]}, []):
            with self.subTest(body=body), self.assertRaises(readme.NoAnswer):
                self.fetch(Answer(body))

    def test_main_leaves_the_readme_alone_when_github_says_nothing(self):
        fake = urlopen(Answer({"data": None, "errors": [{"type": "RATE_LIMITED", "message": "slow down"}]}))
        before = (ROOT / "README.md").read_text()
        with mock.patch.object(readme.urllib.request, "urlopen", fake), mock.patch.dict(readme.os.environ, {"GITHUB_TOKEN": "t"}), \
                mock.patch.object(readme.Path, "write_text") as write, mock.patch("sys.stderr", io.StringIO()) as err:
            self.assertEqual(readme.main(), 1)
        write.assert_not_called()
        self.assertIn("left as it was", err.getvalue())
        self.assertEqual((ROOT / "README.md").read_text(), before)

    def test_a_dropped_connection_is_tried_again_and_a_wrong_token_is_not(self):
        good = {"data": {"r0": REPO, "r1": None}}
        info, fake = self.fetch(http.client.RemoteDisconnected("Remote end closed connection without response"),
                                urllib.error.HTTPError("u", 502, "Bad Gateway", {}, None), Answer(good))
        self.assertEqual(info["open"], REPO)
        self.assertEqual(len(fake.calls), 3)
        with self.assertRaises(readme.NoAnswer):
            _, fake = self.fetch(urllib.error.HTTPError("u", 401, "Unauthorized", {}, None), Answer(good))
        with self.assertRaises(readme.NoAnswer):
            self.fetch(TimeoutError("timed out"), TimeoutError("timed out"), TimeoutError("timed out"))

    def test_the_date_is_the_default_branch_not_the_last_push(self):
        self.assertEqual(readme.last_change(REPO), "2026-12-17")
        self.assertEqual(readme.last_change({"pushedAt": "2026-12-19T08:00:00Z", "defaultBranchRef": None}), "2026-12-19")

    def test_previous_dates_reads_the_table_it_wrote(self):
        info = {"open": REPO, "closed": None}
        table = readme.render(PROJECTS, info, {"Closed": "2026\u201112\u201107"})
        self.assertEqual(readme.previous_dates(table), {"Open": "2026\u201112\u201117", "Closed": "2026\u201112\u201107"})

    def test_projects_json_has_what_the_table_needs(self):
        projects = json.loads((ROOT / "projects.json").read_text())
        self.assertTrue(projects)
        for p in projects:
            self.assertEqual(sorted(p), ["for", "name", "repo", "short", "url", "what"], p.get("name"))
            self.assertTrue(all(isinstance(v, str) for v in p.values()), p["name"])
            self.assertTrue(p["name"] and p["repo"] and p["short"] and p["what"] and p["for"], p["name"])
            self.assertNotIn("|", p["short"] + p["for"] + p["name"], p["name"])


class Contributions(unittest.TestCase):
    def get(self, *replies, **kw):
        fake = urlopen(*replies)
        with mock.patch.object(contributions.urllib.request, "urlopen", fake), mock.patch.object(contributions.time, "sleep"):
            return contributions.get("https://api.github.com/x", **kw), fake

    def test_a_dropped_connection_is_tried_again(self):
        # http.client.RemoteDisconnected is not a URLError: urllib raises it as it is.
        got, fake = self.get(http.client.RemoteDisconnected("Remote end closed connection without response"),
                             http.client.IncompleteRead(b"{"), Answer({"ok": True}))
        self.assertEqual(got, {"ok": True})
        self.assertEqual(len(fake.calls), 3)

    def test_three_failures_fail_the_run_and_a_404_is_a_dead_link(self):
        with self.assertRaises(http.client.RemoteDisconnected):
            self.get(*[http.client.RemoteDisconnected("x")] * 3)
        with self.assertRaises(contributions.Dead):
            self.get(urllib.error.HTTPError("u", 404, "Not Found", {}, None))
        code, _ = self.get(urllib.error.HTTPError("u", 404, "Not Found", {}, None), raw=True)
        self.assertEqual(code, 404)

    def found(self, *replies):
        fake = urlopen(*replies)
        log = contributions.Log({"user": "someone"}, "token")
        with mock.patch.object(contributions.urllib.request, "urlopen", fake), mock.patch.object(contributions.time, "sleep"):
            return log.found(), fake

    def test_an_incomplete_search_is_asked_again_and_never_written(self):
        item = {"html_url": "https://github.com/a/b/pull/1"}
        part = Answer({"incomplete_results": True, "items": []})
        full = Answer({"incomplete_results": False, "items": [item]})
        none = Answer({"incomplete_results": False, "items": []})
        out, fake = self.found(part, full, none)
        self.assertEqual(out, {"https://github.com/a/b/pull/1": "code"})
        self.assertEqual(len(fake.calls), 3)
        with self.assertRaises(contributions.Incomplete):
            self.found(*[Answer({"incomplete_results": True, "items": [item]}) for _ in range(3)])

    def test_main_writes_nothing_after_an_incomplete_search(self):
        fake = urlopen(*[Answer({"incomplete_results": True, "items": []}) for _ in range(3)])
        with mock.patch.object(contributions.urllib.request, "urlopen", fake), mock.patch.object(contributions.time, "sleep"), \
                mock.patch.dict(contributions.os.environ, {"GITHUB_TOKEN": "t"}), \
                mock.patch.object(contributions.Path, "write_text") as write, mock.patch("sys.stderr", io.StringIO()) as err:
            self.assertEqual(contributions.main(), 1)
        write.assert_not_called()
        self.assertIn("Not written", err.getvalue())

    def test_contributions_json_has_the_kinds_the_log_knows(self):
        cfg = json.loads((ROOT / "contributions.json").read_text())
        kinds = {k for k, *_ in contributions.SECTIONS}
        self.assertTrue(cfg["user"])
        for it in cfg["items"]:
            self.assertIn(it["kind"], kinds, it["url"])
            self.assertTrue(it["url"].startswith("https://"), it["url"])


if __name__ == "__main__":
    unittest.main()

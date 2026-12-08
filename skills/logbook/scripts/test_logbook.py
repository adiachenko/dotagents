#!/usr/bin/env python3
from __future__ import annotations

import contextlib
import io
import json
import sqlite3
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import NamedTuple

import logbook


class CLIResult(NamedTuple):
    returncode: int
    stdout: str
    stderr: str


class LogbookTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.log_dir = root / "Logbook"
        self.cache_path = root / "cache" / "index.db"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_cli(
        self,
        args: list[str],
        stdin: str | None = None,
        cache_path: Path | None = None,
        check: bool = True,
    ) -> CLIResult:
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        old_stdin = sys.stdin
        returncode = 0
        try:
            sys.stdin = io.StringIO(stdin or "")
            with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
                try:
                    logbook.main(args, log_dir=self.log_dir, cache_path=cache_path or self.cache_path)
                except SystemExit as exc:
                    if exc.code is None or exc.code == 0:
                        returncode = 0
                    elif isinstance(exc.code, int):
                        returncode = exc.code
                    else:
                        stderr_buf.write(f"{exc.code}\n")
                        returncode = 1
        finally:
            sys.stdin = old_stdin

        result = CLIResult(returncode, stdout_buf.getvalue(), stderr_buf.getvalue())
        if check and result.returncode != 0:
            raise AssertionError(f"CLI exited with {result.returncode}: {result.stderr}")
        return result

    def test_add_writes_tags_only_frontmatter_and_avoids_collisions(self) -> None:
        first = json.loads(
            self.run_cli(
                [
                    "add",
                    "--title",
                    "Storage Format Choice",
                    "--tags",
                    "Core Design, sqlite, sqlite",
                    "--json",
                ],
                stdin="Store concise rationale in Markdown.\n\n- Works with read-only tools.\n",
            ).stdout
        )
        second = json.loads(
            self.run_cli(
                [
                    "add",
                    "--title",
                    "Storage Format Choice",
                    "--tags",
                    "sqlite",
                    "--json",
                ],
                stdin="Second entry in same minute.\n",
            ).stdout
        )

        first_text = (self.log_dir / first["filename"]).read_text(encoding="utf-8")
        self.assertTrue(first["filename"].endswith("-storage-format-choice.md"))
        self.assertRegex(first["date"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z$")
        self.assertEqual(first["tags"], ["core-design", "sqlite"])
        self.assertTrue(first_text.startswith("---\ntags: [core-design, sqlite]\n---\n\n# Storage Format Choice\n"))
        self.assertTrue(second["filename"].endswith("-storage-format-choice-2.md"))
        self.assertTrue((self.log_dir / second["filename"]).is_file())

    def test_add_rejects_invalid_title_empty_body_and_frontmatter_or_h1_on_stdin(self) -> None:
        empty_title = self.run_cli(
            ["add", "--title", "   "],
            stdin="Body.\n",
            check=False,
        )
        multiline_title = self.run_cli(
            ["add", "--title", "Line one\nLine two"],
            stdin="Body.\n",
            check=False,
        )
        empty_body = self.run_cli(
            ["add", "--title", "Empty"],
            stdin="   \n",
            check=False,
        )
        frontmatter = self.run_cli(
            ["add", "--title", "Dup Frontmatter"],
            stdin="---\r\ntags: [sqlite]\r\n---\r\nBody.\r\n",
            check=False,
        )
        h1_heading = self.run_cli(
            ["add", "--title", "Dup Heading"],
            stdin="# Dup Heading\n\nBody.\n",
            check=False,
        )

        self.assertNotEqual(empty_title.returncode, 0)
        self.assertNotEqual(multiline_title.returncode, 0)
        self.assertNotEqual(empty_body.returncode, 0)
        self.assertNotEqual(frontmatter.returncode, 0)
        self.assertNotEqual(h1_heading.returncode, 0)
        self.assertFalse(self.log_dir.exists())

    def test_update_preserves_date_and_supports_body_or_metadata_only_updates(self) -> None:
        created = json.loads(
            self.run_cli(
                ["add", "--title", "Initial Title", "--tags", "sqlite", "--json"],
                stdin="Original rationale.\n",
            ).stdout
        )

        body_updated = json.loads(
            self.run_cli(
                ["update", created["filename"], "--tags", "sqlite,backend", "--json"],
                stdin="Replaced rationale for queue workers.\n",
            ).stdout
        )
        meta_updated = json.loads(
            self.run_cli(
                ["update", created["filename"], "--title", "Queue Worker Timeouts", "--json"],
                stdin="",
            ).stdout
        )
        shown = json.loads(self.run_cli(["show", created["filename"], "--json"]).stdout)
        shown_text = self.run_cli(["show", created["filename"]]).stdout

        self.assertEqual(body_updated["date"], created["date"])
        self.assertEqual(meta_updated["date"], created["date"])
        self.assertEqual(shown["title"], "Queue Worker Timeouts")
        self.assertEqual(shown["tags"], ["sqlite", "backend"])
        self.assertEqual(shown["body"], "Replaced rationale for queue workers.")
        self.assertTrue(shown_text.startswith(f"{created['date']}  {created['filename']}\n\n---\ntags: [sqlite, backend]\n---\n"))

    def test_search_handles_hyphenated_tokens_stemming_and_filters(self) -> None:
        entry = json.loads(
            self.run_cli(
                [
                    "add",
                    "--title",
                    "Queue Worker Timeouts",
                    "--tags",
                    "Backend, sqlite",
                    "--json",
                ],
                stdin="Queue workers stalled under rate-limiter and retry-policy.\n",
            ).stdout
        )

        hyphen_hits = json.loads(self.run_cli(["search", "rate-limiter retry-policy", "--json"]).stdout)
        stem_hits = json.loads(
            self.run_cli(
                ["search", "Queue worker", "--tag", "Backend", "--json"]
            ).stdout
        )
        text_output = self.run_cli(["search", "rate-limiter"]).stdout
        empty_query = self.run_cli(["search", "   "], check=False)

        self.assertEqual([h["filename"] for h in hyphen_hits], [entry["filename"]])
        self.assertEqual(hyphen_hits[0]["date"], entry["date"])
        self.assertEqual([h["filename"] for h in stem_hits], [entry["filename"]])
        self.assertIn(entry["date"], text_output)
        self.assertIn(entry["filename"], text_output)
        self.assertNotEqual(empty_query.returncode, 0)

    def test_filename_date_drives_since_filter_and_ignores_nonconforming_files(self) -> None:
        self.log_dir.mkdir(parents=True, exist_ok=True)
        (self.log_dir / "20250101-0815-older-decision.md").write_text(
            "---\r\ntags: [backend]\r\n---\r\n\r\n# Older Decision\r\n\r\nOlder rationale.\r\n",
            encoding="utf-8",
        )
        (self.log_dir / "20250615-1430-newer-decision.md").write_text(
            "---\ntags: [backend]\n---\n\n# Newer Decision\n\nNewer rationale.\n",
            encoding="utf-8",
        )
        (self.log_dir / "2025-06-15-wrong-format.md").write_text(
            "---\ntags: [backend]\n---\n\n# Wrong Format\n\nShould not be indexed.\n",
            encoding="utf-8",
        )
        (self.log_dir / "README.md").write_text("# Notes\n\nNot an entry.\n", encoding="utf-8")

        all_entries = json.loads(self.run_cli(["list", "--json"]).stdout)
        recent_entries = json.loads(self.run_cli(["list", "--since", "2025-06-15", "--json"]).stdout)
        older = json.loads(self.run_cli(["show", "20250101-0815-older-decision.md", "--json"]).stdout)

        self.assertEqual(
            [(e["filename"], e["date"]) for e in all_entries],
            [
                ("20250615-1430-newer-decision.md", "2025-06-15T14:30Z"),
                ("20250101-0815-older-decision.md", "2025-01-01T08:15Z"),
            ],
        )
        self.assertEqual([e["filename"] for e in recent_entries], ["20250615-1430-newer-decision.md"])
        self.assertEqual(older["tags"], ["backend"])
        self.assertEqual(older["title"], "Older Decision")
        self.assertEqual(older["body"], "Older rationale.")

    def test_sync_picks_up_cross_machine_adds_updates_and_deletes(self) -> None:
        remote_cache = Path(self._tmp.name) / "remote" / "index.db"
        remote_entry = json.loads(
            self.run_cli(
                ["add", "--title", "Remote Entry", "--tags", "sync", "--json"],
                stdin="Written from another host.\n",
                cache_path=remote_cache,
            ).stdout
        )

        initial_hits = json.loads(self.run_cli(["search", "another host", "--json"]).stdout)
        self.assertEqual([h["filename"] for h in initial_hits], [remote_entry["filename"]])

        time.sleep(0.02)
        self.run_cli(
            ["update", remote_entry["filename"], "--json"],
            stdin="Updated with unique-token-xyz.\n",
            cache_path=remote_cache,
        )
        updated_hits = json.loads(self.run_cli(["search", "unique-token-xyz", "--json"]).stdout)
        self.assertEqual([h["filename"] for h in updated_hits], [remote_entry["filename"]])

        (self.log_dir / remote_entry["filename"]).unlink()
        after_delete = json.loads(self.run_cli(["search", "unique-token-xyz", "--json"]).stdout)
        self.assertEqual(after_delete, [])

    def test_tags_and_show_resolve_full_path_and_frequency_order(self) -> None:
        first = json.loads(
            self.run_cli(
                ["add", "--title", "Alpha Choice", "--tags", "sqlite,design", "--json"],
                stdin="Alpha rationale.\n",
            ).stdout
        )
        self.run_cli(
            ["add", "--title", "Beta Choice", "--tags", "sqlite", "--json"],
            stdin="Beta rationale.\n",
        )

        tags = json.loads(self.run_cli(["tags", "--json"]).stdout)
        shown = json.loads(self.run_cli(["show", str(self.log_dir / first["filename"]), "--json"]).stdout)

        self.assertEqual(tags, [{"tag": "sqlite", "count": 2}, {"tag": "design", "count": 1}])
        self.assertEqual(shown["title"], "Alpha Choice")

    def test_cache_self_heals_on_corrupt_db_or_schema_mismatch_and_reindex(self) -> None:
        created = json.loads(
            self.run_cli(
                ["add", "--title", "Durable Entry", "--json"],
                stdin="Survives cache loss.\n",
            ).stdout
        )

        self.cache_path.write_bytes(b"corrupt")
        after_corrupt = json.loads(self.run_cli(["list", "--json"]).stdout)
        self.assertEqual([item["filename"] for item in after_corrupt], [created["filename"]])

        conn = sqlite3.connect(str(self.cache_path))
        conn.execute("PRAGMA user_version = 99")
        conn.commit()
        conn.close()
        after_version = json.loads(self.run_cli(["list", "--json"]).stdout)
        self.assertEqual([item["filename"] for item in after_version], [created["filename"]])

        reindexed = json.loads(self.run_cli(["reindex", "--json"]).stdout)
        self.assertEqual(reindexed["indexed"], 1)

    def test_help_exposes_delegated_cli_contracts(self) -> None:
        root_help = self.run_cli(["--help"]).stdout
        add_help = self.run_cli(["add", "--help"]).stdout
        update_help = self.run_cli(["update", "--help"]).stdout
        search_help = self.run_cli(["search", "--help"]).stdout

        self.assertIn("add", root_help)
        self.assertIn("update", root_help)
        self.assertIn("syncs automatically", root_help)
        self.assertIn("body only on stdin", add_help)
        self.assertIn("replaces the full body", update_help)
        self.assertIn("ANDed", search_help)


if __name__ == "__main__":
    unittest.main()

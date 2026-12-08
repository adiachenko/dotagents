#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import time
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any, NamedTuple

LOGBOOK_DIR = Path("~/Drive/Ongoing/Logbook")
LOGBOOK_CACHE = Path("~/.cache/logbook/index.db")

SCHEMA_VERSION = 3

FILENAME_DATE_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})-.+\.md$")

SCHEMA_SQL = """
CREATE TABLE entries (
    filename TEXT PRIMARY KEY,
    date TEXT NOT NULL,
    tags_json TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    mtime_ns INTEGER NOT NULL,
    size INTEGER NOT NULL
);
CREATE TABLE entry_tags (
    filename TEXT NOT NULL REFERENCES entries(filename) ON DELETE CASCADE,
    tag TEXT NOT NULL,
    PRIMARY KEY (filename, tag)
);
CREATE INDEX idx_entries_date ON entries(date DESC);
CREATE INDEX idx_entry_tags_tag ON entry_tags(tag);
CREATE VIRTUAL TABLE entries_fts USING fts5(
    filename UNINDEXED,
    title,
    tags,
    body,
    tokenize = 'porter unicode61'
);
"""


class Entry(NamedTuple):
    filename: str
    date: str
    tags: tuple[str, ...]
    title: str
    body: str


def normalize_tags(raw: str | None) -> tuple[str, ...]:
    if not raw:
        return ()
    seen: dict[str, None] = {}
    for part in raw.split(","):
        tag = re.sub(r"[^a-z0-9-]+", "-", part.strip().lower()).strip("-")
        if tag:
            seen[tag] = None
    return tuple(seen)


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:60].rstrip("-") or "entry"


def parse_filename_date(filename: str) -> str | None:
    match = FILENAME_DATE_RE.match(filename)
    if not match:
        return None
    year, month, day, hour, minute = match.groups()
    return f"{year}-{month}-{day}T{hour}:{minute}Z"


def render_entry(tags: Iterable[str], title: str, body: str) -> str:
    return f"---\ntags: [{', '.join(tags)}]\n---\n\n# {title.strip()}\n\n{body.strip()}\n"


def parse_entry(filename: str, text: str) -> Entry:
    date = parse_filename_date(filename)
    if date is None:
        raise ValueError(f"Filename does not match YYYYMMDD-HHMM-<slug>.md: {filename}")

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    meta: dict[str, str] = {}
    rest = text
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            for line in text[4:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            rest = text[end + 5 :]

    lines = rest.lstrip("\n").splitlines()
    title = Path(filename).stem
    body = rest.strip()
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip() or title
        body = "\n".join(lines[1:]).strip()

    tags_raw = meta.get("tags", "").strip("[]")
    return Entry(
        filename=filename,
        date=date,
        tags=normalize_tags(tags_raw),
        title=title,
        body=body,
    )


def remove_db_files(cache_path: Path) -> None:
    for suffix in ("", "-wal", "-shm"):
        target = Path(f"{cache_path}{suffix}")
        if target.exists():
            target.unlink()


def connect_db(cache_path: Path) -> sqlite3.Connection:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(cache_path), timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(cache_path: Path) -> sqlite3.Connection:
    remove_db_files(cache_path)
    conn = connect_db(cache_path)
    conn.executescript(SCHEMA_SQL)
    conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
    conn.commit()
    return conn


def open_db(cache_path: Path) -> sqlite3.Connection:
    if not cache_path.exists():
        return init_db(cache_path)
    try:
        conn = connect_db(cache_path)
        if conn.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
            conn.close()
            return init_db(cache_path)
        return conn
    except sqlite3.DatabaseError:
        return init_db(cache_path)


def scan_files(log_dir: Path) -> dict[str, tuple[Path, int, int]]:
    if not log_dir.exists():
        return {}
    found: dict[str, tuple[Path, int, int]] = {}
    with os.scandir(log_dir) as it:
        for item in it:
            if item.name.startswith(".") or not item.is_file() or parse_filename_date(item.name) is None:
                continue
            st = item.stat()
            found[item.name] = (Path(item.path), st.st_mtime_ns, st.st_size)
    return found


def upsert_entry(conn: sqlite3.Connection, entry: Entry, mtime_ns: int, size: int) -> None:
    conn.execute(
        """
        INSERT INTO entries (filename, date, tags_json, title, body, mtime_ns, size)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(filename) DO UPDATE SET
            date=excluded.date, tags_json=excluded.tags_json,
            title=excluded.title, body=excluded.body, mtime_ns=excluded.mtime_ns, size=excluded.size
        """,
        (entry.filename, entry.date, json.dumps(list(entry.tags)), entry.title, entry.body, mtime_ns, size),
    )
    conn.execute("DELETE FROM entry_tags WHERE filename = ?", (entry.filename,))
    conn.executemany(
        "INSERT INTO entry_tags (filename, tag) VALUES (?, ?)",
        [(entry.filename, tag) for tag in entry.tags],
    )
    conn.execute("DELETE FROM entries_fts WHERE filename = ?", (entry.filename,))
    conn.execute(
        "INSERT INTO entries_fts (filename, title, tags, body) VALUES (?, ?, ?, ?)",
        (entry.filename, entry.title, " ".join(entry.tags), entry.body),
    )


def sync_index(conn: sqlite3.Connection, log_dir: Path) -> int:
    disk = scan_files(log_dir)
    cached = {
        r["filename"]: (r["mtime_ns"], r["size"])
        for r in conn.execute("SELECT filename, mtime_ns, size FROM entries")
    }
    to_delete = [name for name in cached if name not in disk]
    to_upsert = [(name, info) for name, info in disk.items() if cached.get(name) != (info[1], info[2])]
    if not to_delete and not to_upsert:
        return len(disk)

    with conn:
        for name in to_delete:
            conn.execute("DELETE FROM entries_fts WHERE filename = ?", (name,))
            conn.execute("DELETE FROM entries WHERE filename = ?", (name,))
        for name, (path, mtime_ns, size) in to_upsert:
            upsert_entry(conn, parse_entry(name, path.read_text(encoding="utf-8")), mtime_ns, size)
    return len(disk)


def safe_fts_query(raw: str) -> str:
    return " ".join(f'"{tok.replace(chr(34), chr(34) * 2)}"' for tok in raw.split())


def build_fts_query(raw: str) -> str:
    if any(op in raw for op in ('"', " OR ", " AND ", " NOT ", "*")):
        return raw.strip()
    return safe_fts_query(raw)


def build_filters(args: argparse.Namespace) -> tuple[str, list[str], list[Any]]:
    clauses: list[str] = []
    params: list[Any] = []
    join_tags = ""
    if args.tag:
        normalized = normalize_tags(args.tag)
        if not normalized:
            sys.exit(f"Invalid tag: {args.tag}")
        join_tags = "JOIN entry_tags et ON et.filename = e.filename"
        clauses.append("et.tag = ?")
        params.append(normalized[0])
    if args.since:
        clauses.append("e.date >= ?")
        params.append(args.since)
    return join_tags, clauses, params


def resolve_filename(conn: sqlite3.Connection, target: str) -> str:
    name = Path(target).name
    with_ext = name if name.endswith(".md") else f"{name}.md"
    row = conn.execute("SELECT filename FROM entries WHERE filename = ?", (with_ext,)).fetchone()
    if row:
        return row["filename"]
    matches = [
        r["filename"]
        for r in conn.execute(
            "SELECT filename FROM entries WHERE filename LIKE ? ORDER BY date DESC",
            (f"%{name}%",),
        )
    ]
    if len(matches) == 1:
        return matches[0]
    if not matches:
        sys.exit(f"Entry not found: {target}")
    sys.exit("Ambiguous entry. Matches:\n" + "\n".join(f"  {m}" for m in matches[:10]))


def read_stdin() -> str:
    return "" if sys.stdin.isatty() else sys.stdin.read().replace("\r\n", "\n").replace("\r", "\n").strip()


def validate_title(raw: str) -> str:
    if "\n" in raw or "\r" in raw:
        sys.exit("Title must be a single line.")
    title = raw.strip()
    if not title:
        sys.exit("Title cannot be empty.")
    return title


def validate_body(body: str) -> None:
    if body.startswith(("---\n", "# ")):
        sys.exit("Pass only the entry body on stdin (frontmatter and # title are generated automatically).")


def row_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "filename": row["filename"],
        "date": row["date"],
        "tags": json.loads(row["tags_json"]),
        "title": row["title"],
    }


def format_row(item: dict[str, Any]) -> str:
    tag_part = f" [{', '.join(item['tags'])}]" if item["tags"] else ""
    line = f"{item['date']}  {item['filename']}  {item['title']}{tag_part}"
    if item.get("snippet"):
        snippet = re.sub(r"\s+", " ", str(item["snippet"])).strip()
        line += f"\n    {snippet}"
    return line


def write_and_index(conn: sqlite3.Connection, log_dir: Path, entry: Entry) -> Path:
    log_dir.mkdir(parents=True, exist_ok=True)
    path = log_dir / entry.filename
    path.write_text(render_entry(entry.tags, entry.title, entry.body), encoding="utf-8")
    st = path.stat()
    with conn:
        upsert_entry(conn, entry, st.st_mtime_ns, st.st_size)
    return path


def cmd_add(args: argparse.Namespace, log_dir: Path, cache_path: Path) -> None:
    title = validate_title(args.title)
    body = read_stdin()
    if not body:
        sys.exit("Body is required on stdin.")
    validate_body(body)
    now = time.gmtime()
    date_str = time.strftime("%Y-%m-%dT%H:%MZ", now)
    base = f"{time.strftime('%Y%m%d-%H%M', now)}-{slugify(title)}"
    filename = f"{base}.md"
    counter = 2
    while (log_dir / filename).exists():
        filename = f"{base}-{counter}.md"
        counter += 1

    entry = Entry(filename, date_str, normalize_tags(args.tags), title, body)
    conn = open_db(cache_path)
    try:
        path = write_and_index(conn, log_dir, entry)
    finally:
        conn.close()

    if args.json:
        print(json.dumps({"filename": filename, "path": str(path), "date": date_str, "tags": list(entry.tags), "title": entry.title}, indent=2))
    else:
        print(filename)


def cmd_update(args: argparse.Namespace, log_dir: Path, cache_path: Path) -> None:
    new_title = validate_title(args.title) if args.title is not None else None
    new_body = read_stdin()
    if new_body:
        validate_body(new_body)
    conn = open_db(cache_path)
    try:
        sync_index(conn, log_dir)
        filename = resolve_filename(conn, args.target)
        existing = parse_entry(filename, (log_dir / filename).read_text(encoding="utf-8"))
        updated = Entry(
            filename=filename,
            date=existing.date,
            tags=normalize_tags(args.tags) if args.tags is not None else existing.tags,
            title=new_title if new_title is not None else existing.title,
            body=new_body or existing.body,
        )
        path = write_and_index(conn, log_dir, updated)
    finally:
        conn.close()

    if args.json:
        print(json.dumps({"filename": filename, "path": str(path), "date": updated.date, "tags": list(updated.tags), "title": updated.title}, indent=2))
    else:
        print(filename)


def cmd_search(args: argparse.Namespace, log_dir: Path, cache_path: Path) -> None:
    if not args.query.strip():
        sys.exit("Search query cannot be empty.")
    conn = open_db(cache_path)
    try:
        sync_index(conn, log_dir)
        join_tags, clauses, params = build_filters(args)
        clauses.insert(0, "entries_fts MATCH ?")
        params.insert(0, build_fts_query(args.query))
        sql = f"""
            SELECT e.filename, e.date, e.tags_json, e.title,
                   snippet(entries_fts, 3, '[', ']', '...', 24) AS snippet
            FROM entries_fts
            JOIN entries e ON e.filename = entries_fts.filename
            {join_tags}
            WHERE {' AND '.join(clauses)}
            ORDER BY bm25(entries_fts, 0.0, 5.0, 2.0, 1.0), e.date DESC, e.filename DESC
            LIMIT ?
        """
        try:
            rows = conn.execute(sql, [*params, args.limit]).fetchall()
        except sqlite3.OperationalError:
            params[0] = safe_fts_query(args.query)
            rows = conn.execute(sql, [*params, args.limit]).fetchall()
    finally:
        conn.close()

    items = [{**row_dict(r), "snippet": r["snippet"]} for r in rows]
    print(json.dumps(items, indent=2) if args.json else "\n".join(format_row(i) for i in items))


def cmd_list(args: argparse.Namespace, log_dir: Path, cache_path: Path) -> None:
    conn = open_db(cache_path)
    try:
        sync_index(conn, log_dir)
        join_tags, clauses, params = build_filters(args)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT e.filename, e.date, e.tags_json, e.title
            FROM entries e
            {join_tags}
            {where}
            ORDER BY e.date DESC, e.filename DESC
            LIMIT ?
        """
        rows = conn.execute(sql, [*params, args.limit]).fetchall()
    finally:
        conn.close()

    items = [row_dict(r) for r in rows]
    print(json.dumps(items, indent=2) if args.json else "\n".join(format_row(i) for i in items))


def cmd_show(args: argparse.Namespace, log_dir: Path, cache_path: Path) -> None:
    conn = open_db(cache_path)
    try:
        sync_index(conn, log_dir)
        filename = resolve_filename(conn, args.target)
        row = conn.execute(
            "SELECT filename, date, tags_json, title, body FROM entries WHERE filename = ?",
            (filename,),
        ).fetchone()
    finally:
        conn.close()

    if args.json:
        print(json.dumps({**row_dict(row), "body": row["body"]}, indent=2))
    else:
        print(f"{row['date']}  {filename}\n\n{(log_dir / filename).read_text(encoding='utf-8')}", end="")


def cmd_tags(args: argparse.Namespace, log_dir: Path, cache_path: Path) -> None:
    conn = open_db(cache_path)
    try:
        sync_index(conn, log_dir)
        rows = conn.execute(
            "SELECT tag, COUNT(*) AS count FROM entry_tags GROUP BY tag ORDER BY count DESC, tag ASC"
        ).fetchall()
    finally:
        conn.close()

    items = [{"tag": r["tag"], "count": r["count"]} for r in rows]
    print(json.dumps(items, indent=2) if args.json else "\n".join(f"{i['count']:>4}  {i['tag']}" for i in items))


def cmd_reindex(args: argparse.Namespace, log_dir: Path, cache_path: Path) -> None:
    conn = init_db(cache_path)
    try:
        count = sync_index(conn, log_dir)
    finally:
        conn.close()
    if args.json:
        print(json.dumps({"indexed": count, "cache": str(cache_path)}, indent=2))
    else:
        print(f"Indexed {count} entries into {cache_path}")


def add_filter_args(parser: argparse.ArgumentParser, default_limit: int) -> None:
    parser.add_argument("--tag", default=None, help="Filter by exact tag.")
    parser.add_argument("--since", default=None, help="Filter entries with date >= prefix (YYYY-MM-DD).")
    parser.add_argument("--limit", type=int, default=default_limit, help=f"Max results (default {default_limit}).")


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="Output JSON.")

    parser = argparse.ArgumentParser(prog="logbook", description="Minimal Markdown + SQLite FTS5 AI logbook.")
    sub = parser.add_subparsers(dest="command", required=True)

    add_help = "Write a new entry (pipe body only on stdin, frontmatter and # title are generated)."
    p_add = sub.add_parser("add", parents=[common], help=add_help, description=add_help)
    p_add.add_argument("--title", required=True, help="Short descriptive title.")
    p_add.add_argument("--tags", default="", help="Comma-separated lowercase tags.")

    upd_help = "Update an existing entry (piped stdin replaces the full body, empty stdin keeps it)."
    p_upd = sub.add_parser("update", parents=[common], help=upd_help, description=upd_help)
    p_upd.add_argument("target", help="Filename or unique substring of an existing entry.")
    p_upd.add_argument("--title", default=None, help="Updated title.")
    p_upd.add_argument("--tags", default=None, help="Replacement comma-separated tags.")

    search_help = "Full-text search (space-separated words are ANDed, supports FTS5 OR, *, and quotes)."
    p_search = sub.add_parser("search", parents=[common], help=search_help, description=search_help)
    p_search.add_argument("query", help="Search query.")
    add_filter_args(p_search, default_limit=10)

    p_list = sub.add_parser("list", parents=[common], help="List recent log entries.")
    add_filter_args(p_list, default_limit=20)

    p_show = sub.add_parser("show", parents=[common], help="Display a single log entry.")
    p_show.add_argument("target", help="Filename or unique substring.")

    sub.add_parser("tags", parents=[common], help="List existing tags sorted by frequency.")
    sub.add_parser("reindex", parents=[common], help="Rebuild the local SQLite FTS5 cache for recovery (the index syncs automatically).")

    return parser


def main(
    argv: Sequence[str] | None = None,
    log_dir: Path = LOGBOOK_DIR,
    cache_path: Path = LOGBOOK_CACHE,
) -> None:
    args = build_parser().parse_args(argv)
    handlers = {
        "add": cmd_add,
        "update": cmd_update,
        "search": cmd_search,
        "list": cmd_list,
        "show": cmd_show,
        "tags": cmd_tags,
        "reindex": cmd_reindex,
    }
    handlers[args.command](args, log_dir.expanduser(), cache_path.expanduser())


if __name__ == "__main__":
    main()

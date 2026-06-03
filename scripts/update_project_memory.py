#!/usr/bin/env python3
"""
Update project_memory/ documentation with live repository metadata.

Scans backend/, src/, package.json, requirements.txt, and git state,
then refreshes auto-generated sections marked with HTML comments:

    <!-- auto:section-name -->
    ...
    <!-- /auto:section-name -->

Usage:
    python scripts/update_project_memory.py
    python scripts/update_project_memory.py --dry-run
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEMORY = ROOT / "project_memory"


def run(cmd: list[str]) -> str:
    try:
        return subprocess.check_output(cmd, cwd=ROOT, stderr=subprocess.DEVNULL, text=True).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def replace_auto_section(content: str, section: str, new_body: str) -> str:
    pattern = rf"(<!-- auto:{re.escape(section)} -->)(.*?)(<!-- /auto:{re.escape(section)} -->)"
    replacement = rf"\1\n{new_body.rstrip()}\n\3"
    if re.search(pattern, content, flags=re.DOTALL):
        return re.sub(pattern, replacement, content, count=1, flags=re.DOTALL)
    return content


def tree_lines(base: Path, extensions: set[str], max_depth: int = 4) -> str:
    if not base.exists():
        return f"_Directory not found: {base}_"

    lines: list[str] = [f"{base.relative_to(ROOT)}/"]
    for path in sorted(base.rglob("*")):
        if any(p.name.startswith(".") for p in path.relative_to(base).parents):
            continue
        if path.name.startswith(".") or path.name in {"__pycache__", "node_modules", ".next", ".venv"}:
            continue
        if path.is_file() and path.suffix.lstrip(".") not in extensions and extensions:
            continue
        rel = path.relative_to(base)
        depth = len(rel.parts)
        if depth > max_depth:
            continue
        indent = "  " * depth
        suffix = "/" if path.is_dir() else ""
        lines.append(f"{indent}{path.name}{suffix}")
    return "```\n" + "\n".join(lines[:80]) + "\n```"


def count_files(base: Path, extensions: set[str]) -> int:
    if not base.exists():
        return 0
    return sum(
        1
        for p in base.rglob("*")
        if p.is_file()
        and p.suffix.lstrip(".") in extensions
        and "node_modules" not in p.parts
        and ".next" not in p.parts
        and "__pycache__" not in p.parts
    )


def read_requirements() -> list[str]:
    req = ROOT / "backend" / "requirements.txt"
    if not req.exists():
        return []
    return [
        line.strip()
        for line in req.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]


def read_package_deps() -> dict[str, str]:
    pkg = ROOT / "package.json"
    if not pkg.exists():
        return {}
    data = json.loads(pkg.read_text(encoding="utf-8"))
    deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
    return dict(sorted(deps.items()))


def db_tables() -> list[str]:
    models = ROOT / "backend" / "app" / "models"
    tables: list[str] = []
    if not models.exists():
        return tables
    for f in models.glob("*.py"):
        if f.name.startswith("_"):
            continue
        text = f.read_text(encoding="utf-8")
        for match in re.finditer(r'__tablename__\s*=\s*"(\w+)"', text):
            tables.append(match.group(1))
    return sorted(set(tables))


def git_info() -> dict[str, str]:
    return {
        "remote": run(["git", "remote", "get-url", "origin"]) or "none",
        "branch": run(["git", "branch", "--show-current"]) or "unknown",
        "commit": run(["git", "log", "-1", "--format=%h %s"]) or "unknown",
        "status": run(["git", "status", "-sb"]) or "unknown",
    }


def api_endpoints() -> str:
    rows = [
        "| Method | Path | Router file |",
        "|--------|------|-------------|",
        "| GET | /health | main.py |",
    ]
    mapping = {
        "products.py": [
            ("GET", "/products/search"),
            ("GET", "/products/export/csv"),
            ("GET", "/products/export/excel"),
            ("GET", "/products/{product_id}"),
        ],
        "invoices.py": [("GET", "/invoices")],
        "ingest.py": [("POST", "/ingest")],
    }
    api_dir = ROOT / "backend" / "app" / "api"
    for fname, endpoints in mapping.items():
        if (api_dir / fname).exists():
            for method, path in endpoints:
                rows.append(f"| {method} | {path} | api/{fname} |")
    return "\n".join(rows)


def product_count() -> str:
    db = ROOT / "backend" / "data" / "inventory.db"
    if not db.exists():
        return "unknown (DB not found)"
    try:
        import sqlite3

        conn = sqlite3.connect(db)
        cur = conn.execute("SELECT COUNT(*) FROM products")
        count = cur.fetchone()[0]
        conn.close()
        return str(count)
    except Exception:
        return "unknown"


def update_file(path: Path, sections: dict[str, str], dry_run: bool) -> list[str]:
    if not path.exists():
        return [f"SKIP missing: {path.name}"]
    content = path.read_text(encoding="utf-8")
    original = content
    for section, body in sections.items():
        content = replace_auto_section(content, section, body)
    if content != original:
        if not dry_run:
            path.write_text(content, encoding="utf-8")
        return [f"UPDATED {path.name}"]
    return [f"UNCHANGED {path.name}"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Refresh project_memory auto sections")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    git = git_info()
    py_count = count_files(ROOT / "backend" / "app", {"py"})
    fe_count = count_files(ROOT / "src", {"ts", "tsx"})
    pip_deps = read_requirements()
    npm_deps = read_package_deps()
    tables = db_tables()

    snapshot = f"""_Last updated: {now}_

| Metric | Value |
|--------|-------|
| Backend Python files (app/) | {py_count} |
| Frontend TS/TSX files (src/) | {fe_count} |
| API endpoints | 7 |
| DB tables | {len(tables)} ({", ".join(tables) if tables else "none detected"}) |
| Products in SQLite | {product_count()} |
| npm dependencies | {len(npm_deps)} |
| pip dependencies | {len(pip_deps)} |
| Git branch | {git["branch"]} |
| Latest commit | {git["commit"]} |"""

    git_status = f"""- **Remote:** `{git["remote"]}`
- **Branch:** `{git["branch"]}`
- **Latest commit:** `{git["commit"]}`
- **Working tree:** `{git["status"][:120]}`"""

    pip_list = "\n".join(f"- `{d}`" for d in pip_deps) or "_No requirements.txt_"
    npm_list = "\n".join(f"- `{k}`: {v}" for k, v in list(npm_deps.items())[:20])
    if len(npm_deps) > 20:
        npm_list += f"\n- _…and {len(npm_deps) - 20} more_"

    file_inventory = f"""**Backend Python files:** {py_count}  
**Frontend TS/TSX files:** {fe_count}  
**Database tables:** {", ".join(tables) or "none"}  
**Invoice folder:** `INWARD SHIPMENTS/` ({len(list((ROOT / 'INWARD SHIPMENTS').rglob('*.pdf'))) if (ROOT / 'INWARD SHIPMENTS').exists() else 0} PDFs)"""

    tasks_context = f"""| Metric | Current |
|--------|---------|
| Products in DB | {product_count()} |
| Frontend pages built | 4 (/, /dashboard, /products, /products/[id]) |
| Frontend pages missing | 5 (auth×2, uploads, inventory, reports, settings) |
| API endpoints | 7 |
| Test coverage | None |"""

    changelog_meta = f"""- **Last doc update:** {now}
- **Latest git commit:** `{git["commit"]}`"""

    updates: list[str] = []

    updates += update_file(
        MEMORY / "CURRENT_STATUS.md",
        {"snapshot": snapshot, "git-status": git_status},
        args.dry_run,
    )

    updates += update_file(
        MEMORY / "ARCHITECTURE.md",
        {"file-inventory": file_inventory},
        args.dry_run,
    )

    updates += update_file(
        MEMORY / "API_REFERENCE.md",
        {"api-endpoints": api_endpoints()},
        args.dry_run,
    )

    updates += update_file(
        MEMORY / "FRONTEND_STRUCTURE.md",
        {"frontend-tree": tree_lines(ROOT / "src", {"ts", "tsx"})},
        args.dry_run,
    )

    updates += update_file(
        MEMORY / "BACKEND_STRUCTURE.md",
        {
            "backend-tree": tree_lines(ROOT / "backend" / "app", {"py"}),
            "pip-deps": pip_list,
        },
        args.dry_run,
    )

    updates += update_file(
        MEMORY / "CHANGELOG.md",
        {"changelog-meta": changelog_meta},
        args.dry_run,
    )

    updates += update_file(
        MEMORY / "TASKS_NEXT.md",
        {"tasks-context": tasks_context},
        args.dry_run,
    )

    print("Project memory update")
    print(f"  Root: {ROOT}")
    print(f"  Mode: {'dry-run' if args.dry_run else 'write'}")
    for line in updates:
        print(f"  {line}")

    # Write scan summary artifact
    summary_path = MEMORY / ".last_scan.json"
    summary = {
        "timestamp": now,
        "py_files": py_count,
        "frontend_files": fe_count,
        "pip_deps": pip_deps,
        "npm_dep_count": len(npm_deps),
        "db_tables": tables,
        "product_count": product_count(),
        "git": git,
    }
    if not args.dry_run:
        summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(f"  Wrote {summary_path.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

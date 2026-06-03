# Project Memory

**Persistent documentation for the Inventory ERP System.**

When Cursor context is lost or a new chat starts, read these files to understand the entire project without exploring the codebase.

## Start here

1. **[PROJECT_OVERVIEW.md](./PROJECT_OVERVIEW.md)** — What this system is and why it exists
2. **[CURRENT_STATUS.md](./CURRENT_STATUS.md)** — What's done, partial, and missing *right now*
3. **[ARCHITECTURE.md](./ARCHITECTURE.md)** — System design and data flow diagrams

## Reference

| Document | Contents |
|----------|----------|
| [DATABASE_SCHEMA.md](./DATABASE_SCHEMA.md) | Tables, fields, relationships, dedup strategy |
| [API_REFERENCE.md](./API_REFERENCE.md) | Every endpoint with examples |
| [OCR_PIPELINE.md](./OCR_PIPELINE.md) | Text vs OCR extraction flow |
| [FRONTEND_STRUCTURE.md](./FRONTEND_STRUCTURE.md) | Next.js pages, components, state |
| [BACKEND_STRUCTURE.md](./BACKEND_STRUCTURE.md) | FastAPI services, parsers, models |
| [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) | Local setup and production plan |
| [KNOWN_ISSUES.md](./KNOWN_ISSUES.md) | Current bugs and limitations |
| [CHANGELOG.md](./CHANGELOG.md) | Milestone history |
| [TASKS_NEXT.md](./TASKS_NEXT.md) | Prioritized roadmap |

## Keep docs fresh

Auto-generated sections are marked with HTML comments and refreshed by:

```bash
python scripts/update_project_memory.py
```

Run after:
- Adding new API endpoints or database tables
- Creating new frontend pages
- Changing architecture or dependencies
- Completing roadmap tasks

Use `--dry-run` to preview changes without writing files.

## For AI assistants

Recommended reading order for a new session:

```
PROJECT_OVERVIEW → CURRENT_STATUS → ARCHITECTURE → DATABASE_SCHEMA → API_REFERENCE
```

Then read domain-specific docs as needed (OCR, frontend, backend).

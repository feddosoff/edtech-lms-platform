# EdTech LMS Platform — Architecture & Core-Module Showcase

[![CI](https://github.com/feddosoff/edtech-lms-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/feddosoff/edtech-lms-platform/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](requirements.txt)

A **curated public showcase** of core engineering modules and all **57 sequential SQL migrations** from a **20.7k-LOC production self-hosted LMS** (Flask 3.1 + gunicorn + SQLite WAL + S3 Object Storage + Web Push VAPID + Caddy + systemd) built to replace third-party SaaS platforms (Skillspace + CloudText).

> **Note on scope:** Student records, proprietary course content, billing/CRM templates, legal documents, and deployment secrets are intentionally omitted. All domains, bucket names, and server IPs are replaced with safe placeholders. The full private production codebase comprises **83 Python modules (20,684 LOC), 160 HTML templates, 57 SQL migrations, and 107 test files** across 174 commits.

---

## Architecture

```mermaid
flowchart LR
    U["Browser / PWA\n(student · curator · owner)"] --> C["Caddy Reverse Proxy\n(TLS · headers)"]
    C --> G["gunicorn + Flask 3.1\n(passwordless auth · CSRF · RBAC)"]
    G --> DB["SQLite (WAL mode)\n57 SQL migrations · events audit log"]
    G --> S3["S3 Object Storage\n(local fallback · access-checked downloads)"]
    G --> VP["Web Push (VAPID)\npywebpush · Service Worker"]
    T["systemd timer\n(nightly)"] --> B["backup.py\nonline SQLite snapshot -> tar.gz -> S3 (30d)"]
    B --> DB
    B --> S3
```

## What Is Included in This Showcase

| File / Directory | Purpose |
|---|---|
| [`app/auth.py`](app/auth.py) | Passwordless personal-link token auth (`/k/<token>` — only token hash stored in DB, 1-year HttpOnly/Secure/SameSite sessions, instant revocation), RBAC (`student`/`curator`/`owner`), CSRF protection, phone normalization |
| [`app/db.py`](app/db.py) | SQLite connection helper (WAL, `foreign_keys=ON`), sequential SQL migration runner, structured audit `events` logger |
| [`app/backup.py`](app/backup.py) | Consistent online SQLite backup snapshots + `.env` archival to S3-compatible Object Storage with **30-day retention** |
| [`app/config.py`](app/config.py) | Environment-driven configuration with safe defaults (zero hardcoded secrets) |
| [`app/course/autocheck.py`](app/course/autocheck.py) | Tolerance-aware per-item numeric/scientific-notation/unit autochecker for physics & math homework |
| [`app/course/storage.py`](app/course/storage.py) | Dual backend file storage abstraction (S3 Object Storage or local `DATA_DIR/uploads`) enforcing access checks before download |
| [`app/plan/planlib.py`](app/plan/planlib.py) | Pure-Python study-plan DSL parser, timezone-aware deadline scheduler, duplicate-day handling, and deterministic check-state hashing |
| [`app/notify/__init__.py`](app/notify/__init__.py) | Web Push (VAPID) subscription management and background delivery hooks for Android/iOS PWA |
| [`app/migrations/`](app/migrations/) | All **57 production SQL schema migrations** (`001_init.sql` → `057_crm.sql`) |
| [`deploy/`](deploy/) | Sanitized `Caddyfile.example`, `platform-backup.service`, and `platform-backup.timer` |
| [`tests/test_showcase.py`](tests/test_showcase.py) | Standalone verification suite checking clean application of all 57 migrations, FK integrity, auth hashing, and core module sanity |

## Key Production Capabilities (Full Platform)

- **Self-hosted LMS replacing SaaS:** courses, modules, video progress tracking (90%+ completion), structured homework queues, manual grading rubrics, trainer bank, mock exams, weekly/monthly/annual student plans, parent view, CRM & leads.
- **Automated Ingestion:** `.docx` lesson/script import and `pdfplumber` homework extraction with image cropping and automatic answer-key parsing.
- **Security Hygiene:** hashed-only bearer links in DB, CSRF on every state-changing form, `HttpOnly`/`Secure`/`SameSite` cookies, access-checked file downloads, audit `events` log, no secret values in git.
- **Operations:** Caddy TLS reverse proxy, systemd services, automated nightly S3 backups with 30-day retention.

## Quick Verification

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install flask pytest boto3 cryptography pywebpush
pytest -v
```

---

## Кратко (RU)

Публичная витрина ключевых модулей и **57 SQL-миграций** продакшн-LMS на Python 3.12 + Flask 3.1 + SQLite WAL + S3 Object Storage + Web Push (VAPID) + Caddy/systemd. В приватном боевом репозитории: 20 684 строки Python, 160 шаблонов, 107 файлов тестов и 174 коммита. Персональные данные, коммерческий контент, договоры и секреты полностью исключены.

## License

[MIT](LICENSE)

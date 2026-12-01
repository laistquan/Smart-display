# Documentation

This directory contains the operator manuals, technical guides, delivery records and the source used to generate the printed manuals. The product is **Smart Screen 1.9.0**; future work is kept in the undated backlog.

## Start here

| Document | Audience | Notes |
| --- | --- | --- |
| [README (English)](../README.md) | Everyone | Product overview, quick start and configuration |
| [README (中文)](../README.zh.md) | 中文读者 | 产品概览、快速启动与配置 |
| [README (Français)](../README.fr.md) | Lecteurs francophones | Présentation, démarrage et configuration |
| [Operator manual, Chinese](智慧企业信息展示系统_操作手册_V2.0.docx) / [PDF](智慧企业信息展示系统_操作手册_V2.0.pdf) | Editors, workplace managers, IT | 25 pages, V2.0 |
| [Operator manual, English](Smart-Screen_Operator-Manual_V2.0_en.docx) / [PDF](Smart-Screen_Operator-Manual_V2.0_en.pdf) | Editors, workplace managers, IT | 23 pages, V2.0 |

## Technical guides

| Document | Contents |
| --- | --- |
| [Data APIs](data-apis.md) | Weather, metro, PRIM setup, response shapes, quotas and fallback behaviour |
| [Deployment](deployment.md) | Per-client Nginx, systemd, SQLite, kiosk and upgrade notes |
| [Backlog](BACKLOG.md) | Future work, intentionally without dates or milestones |

## Delivery records

These records describe what was verified at each delivery point. They are historical, not a roadmap.

| Record | Scope |
| --- | --- |
| [M0 acceptance](M0-验收报告.md) | Upload hardening, polling, migrations, deployment baseline |
| [M1 acceptance](M1-验收报告.md) | Layouts, zones, playlists and dynamic player |
| [M2 acceptance](M2-验收报告.md) | Custom layout editor and zone validation |
| [P0 acceptance](P0-验收报告.md) | Per-device services, metro line picker, offline cache, localisation |
| [Delivery plan](开发计划_V1.4-V1.5.md) | Original milestone plan and execution notes |

The announcement ticker, bright UI and documentation refresh are recorded in the git history rather than in a separate report.

## Manual sources

```text
docs/
├── assets/                  # diagrams and UI screenshots used in the manuals
├── build/                   # generated raw and clean DOCX files (ignored)
├── src/
│   ├── docx_helpers.py      # DOCX styling, tables, notes, headers and footers
│   ├── build_operator_manual.py
│   ├── finalize_manuals.ps1 # Word COM: update TOC/page fields, export DOCX + PDF
│   └── ...                  # legacy V1 manual sources, kept for reference
├── 智慧企业信息展示系统_操作手册_V2.0.docx / .pdf
└── Smart-Screen_Operator-Manual_V2.0_en.docx / .pdf
```

## Regenerating the manuals

Requirements: Python 3.12 with `python-docx`, Microsoft Word on Windows, and the screenshots in `docs/assets/screen-*.png`.

```powershell
# 1. Build both raw DOCX files
& 'C:\Users\laist\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' docs\src\build_operator_manual.py

# 2. Normalise the DOCX XML (resaving avoids a Word open issue with the first build)
& 'C:\Users\laist\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' -c "import docx; [docx.Document(p).save(p.replace('-raw.docx','-clean.docx')) for p in [r'docs/build/manual-zh-raw.docx', r'docs/build/manual-en-raw.docx']]"

# 3. Update the TOC and page fields, then export DOCX + PDF
powershell -NoProfile -ExecutionPolicy Bypass -File docs\src\finalize_manuals.ps1
```

The final files are written into `docs/`; the intermediate files stay in the ignored `docs/build/` directory.

## Conventions

- English is the default language for code, API names, logs and the English manual.
- Chinese is used for the Chinese README and manual; French for the French README.
- User-facing product strings live in `frontend/src/i18n.js` and the admin UI.
- Do not add dates or delivery promises to the backlog.
- Keep screenshots current when the UI changes; use `docs/assets/screen-*.png`.

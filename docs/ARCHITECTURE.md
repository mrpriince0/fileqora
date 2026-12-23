# FILEQORA architecture

```
Browser ──> Next.js (pages, SEO, UI)
   │
   └─ REST ──> FastAPI ── rate limit, size limit, content validation
                  │
                  └─ JobManager (in-memory queue, N slots)
                        └─ one child process per job (killed on timeout)
                              pypdf / pikepdf / PDFium / Pillow / pdf2docx
                              LibreOffice headless / Tesseract
                  temp folder per job: <storage>/<random id>/{in,out}
```

## API
| Method | Path | Purpose |
|---|---|---|
| GET | /api/v1/health | health check |
| GET | /api/v1/tools | enabled tools and limits |
| POST | /api/v1/tools/{slug} | multipart `files` + `options` (JSON) → `job_id`, `token` |
| GET | /api/v1/jobs/{id}?token= | status |
| GET | /api/v1/jobs/{id}/download?token= | result |
| DELETE | /api/v1/jobs/{id}?token= | delete now |

Interactive docs: http://localhost:8000/docs

## Folder structure
```
fileqora/
├── backend/
│   ├── app/
│   │   ├── main.py            app factory, CORS, cleanup loop
│   │   ├── api/routes.py      endpoints
│   │   ├── core/              config, validation, jobs, middleware, errors
│   │   └── tools/             registry, pdf, image, office, ocr, common
│   ├── tests/                 end-to-end API tests
│   ├── requirements*.txt, Dockerfile, .env.example
├── frontend/
│   ├── src/app/               routes: home, all-tools, [slug], legal, sitemap, robots
│   ├── src/components/        Navbar, Dropzone, ToolRunner, ...
│   ├── src/lib/               tools, api, handoff
│   ├── src/data/tools.json    tool catalogue
│   └── package.json, Dockerfile, .env.example
├── docs/                      architecture, checklist, deployment, licences
└── docker-compose.yml
```

## Adding a tool
1. Write `def my_tool(inputs, out_dir, options) -> Result` in `app/tools/`.
2. Register it in `app/tools/registry.py`.
3. Add an entry with `"live": true` to `tools.json`. The page, search and sitemap follow.
4. Add a test. `test_catalogue_matches_handlers` fails if 2 and 3 disagree.

## Decisions
- **No database, no Redis yet.** One server and short-lived jobs do not need them. To run several
  workers, replace `JobManager` with Redis + RQ and use shared storage.
- **PDFium for rendering** (permissive licence) instead of PyMuPDF.
- **tools.json is the single catalogue** so SEO pages can be built statically.
- Framer Motion is not included; CSS transitions cover current needs.

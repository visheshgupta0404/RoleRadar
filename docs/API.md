# RoleRadar HTTP API

Local base URL: `http://127.0.0.1:8765`. Public reports enforce India scope on the server. Responses are JSON; static product assets are served from a fixed allowlist. No CORS access is enabled. All responses disable caching. WSGI responses include `X-Request-ID` for correlation with structured timing/status logs; logs do not contain descriptions, skills entered by the user, or annotation contents.

## Read endpoints

| Endpoint | Purpose | Important behavior |
|---|---|---|
| `GET /api/live` | Process liveness and software version | Independent of the database; useful for diagnosis, not data readiness |
| `GET /api/health` | Database readiness, observation age, unexpired/unknown-expiry count and fetch status | 503 for missing/unreadable or empty usable data; freshness remains a separate flag |
| `GET /api/quality` | India source coverage, expiry completeness, country evidence, employer concentration and warnings | Does not claim statistical representativeness or ML accuracy |
| `GET /api/report` | Role-filtered evidence, frequencies, co-occurrence, taxonomy and provenance | Known expired ads excluded; unknown expiry remains explicitly unknown |

Report parameters: `role=all|data|ml|analyst|scientist|analytics|backend|frontend|fullstack|software|devops|qa|mobile|security`, `level=all|entry|senior|unspecified`, `language=all|en-likely|other-or-unknown`, `requirement=all|required|preferred|mentioned|unclear|negated`, `extractor=baseline|rules`, `deduplicate=true|false`, and exact `source` / `location` labels returned in the filter metadata. Unknown parameters or duplicate values are rejected with 400. There is no country override. Empty valid cohorts return 200 with zero counts, not invented recommendations. `HEAD` is supported by the WSGI service.

Additional report parameters: `work_mode=all|remote|hybrid|onsite|unknown` and `view=full|product`. Work mode and source are applied before grouping/counting; unknown means not established by the source, never assumed remote. The default full view retains technical mention contexts and provenance. The product view omits the duplicate `mentions` array and redundant mention `context`; it preserves canonical text, visible mention offsets/evidence, versions, counts and attribution. The web app uses the product view; Advanced JSON requests the full view explicitly. The private collection checkpoint/cursor is never part of either report.

Example: `/api/report?role=data&source=joa&work_mode=hybrid&extractor=rules&view=product`.

Each posting carries source identity/link, observation date, source publication/expiry dates when known, cleaning/content versions, country/work-mode metadata, grouping members and exact skill spans in cleaned Unicode code points. JavaScript consumers must account for code points rather than UTF-16 indices. Source expiry is evidence about the source date, not independent proof that the employer is hiring.

## Local research endpoints

These endpoints exist only when the server is explicitly configured with an annotation file. The CLI refuses non-loopback binding with annotations enabled.

`GET /api/annotations` returns `{dataset, revision, csrf_token, taxonomy, review_summary}`. The same fields are returned after a successful save. `review_summary` contains declared human/synthetic/draft counts, first-five development progress, recorded median minutes (or null), known validation/leakage issues and a next step. It never scores accuracy or activates a model. To save one record, `POST /api/annotations` with `Content-Type: application/json` and `X-RoleRadar-Token` from that response. Browser Origin must match the host. Body limit: 100,000 bytes at both Waitress and application layers.

Payload: `{revision, record_id, changes}`. Changes may include reviewer, split, cluster ID, notes, duration, reviewed flag and labels; source text cannot be edited. `reviewed=false` preserves unreviewed provenance. Marking a real review requires an identified human and valid spans. A process-owned file lock serializes writers across application instances; stale revisions or busy saves return 409. Previous revisions are retained before atomic file replacement.

Errors: 400 invalid request, 403 host/origin/token rejected, 404 unknown route, 405 unsupported method, 409 revision/write conflict, 413 oversized HTTP body, 503 unavailable data. Unexpected WSGI failures return 500 without exposing document contents. Never expose this research endpoint publicly without a separate access design.

## Role catalog and lightweight setup

`GET /api/catalog` returns India-scoped unexpired/unknown-expiry source-ad counts for each role, the public role catalog and candidate skill taxonomy. It returns no descriptions or mention evidence and performs no extraction. Missing/unreadable data returns 503. Counts precede exact-text grouping and cohorts overlap; do not sum them as unique jobs. The profile page uses this endpoint instead of downloading all descriptions.

`GET /roles.js` supplies public role IDs/labels/groups/foundation heuristics without database access. `/role-tools.js` shares labels and validation across the frontend. Report responses also include `role_catalog_version`, `role_catalog`, and `role_profile`. Unknown report role IDs return 400. Existing data/ml links remain valid. Candidate taxonomy is rules-0.5; foundations are explicit heuristics rather than learned prerequisites.

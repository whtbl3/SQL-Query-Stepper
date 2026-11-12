# File manifest và kết quả xác minh v1

File mới:

- `backend/sqlstepper/content_contract.py`: Pydantic typed validators, schema version 1.
- `backend/sqlstepper/content_system.py`: discovery, YAML/JSON/frontmatter/Markdown AST,
  validation, index, stable ID/slug resolver, publication filter, schema CLI.
- `backend/tests/test_content_system.py`: schema, reference, ordering, parsing, publication,
  authoring-without-React và private leakage tests.
- `frontend/scripts/content-plugin.mjs`, `content-plugin.d.mts`: build/dev integration và
  private import/artifact guards. MJS để dùng Node build tools mà không thêm frontend deps.
- `frontend/scripts/check-content-artifacts.mjs`: audit build artifacts độc lập.
- `frontend/src/content/contract.ts`, `virtual.d.ts`, `index.ts`, `datasets.ts`: public types,
  virtual index, resolver/getters, public dataset schema.
- `frontend/src/content/adapters.ts`: SQL/grading interfaces và mock rõ ràng.
- `frontend/src/content/LessonRenderer.tsx`: LessonRenderer, MarkdownRenderer, SQLCodeBlock,
  ExerciseRenderer, QuizRenderer, SchemaViewer, LessonNavigation.
- `frontend/src/content/content.test.tsx`, `private-guard.test.ts`: renderer/adapter/catalog
  integration và build guard tests.
- `frontend/e2e/content-system.spec.ts`: pilot interaction, progress, private HTTP/artifact
  checks, existing Learning/Practice/Sandbox routes.
- `content/sql/curriculum.yaml`, `content/sql/basic/02-select-where/chapter.yaml`.
- `content/sql/basic/02-select-where/{01-select,02-where}/{lesson.md,exercises.json,quizzes.json}`.
- `content/sql/{intermediate,advanced}/.gitkeep`: placeholder folders, không thêm khóa học.
- `content/datasets.json`, `content/schemas/*.schema.json`: public schema registry và năm
  machine-readable JSON Schemas cho YAML/JSON/frontmatter.
- `content/README.md`, `content/IMPLEMENTATION.md`: audit kiến trúc, contract và authoring.
- `private/README.md`, `private/grading/sql/pilot.json`: server-only sample grading data.

File chỉnh sửa cho Content System:

- `backend/pyproject.toml`, `backend/uv.lock`: Mistune parser; khai báo trực tiếp Pydantic
  và PyYAML vốn đã có trong backend environment. Không thêm frontend runtime dependency.
- `frontend/vite.config.ts`: content plugin và dev filesystem deny private.
- `frontend/src/learn/curriculum.ts`: nối ordered file-based chapters vào level hiện có.
- `frontend/src/learn/lesson.ts`: hasContent nhận biết lesson mới.
- `frontend/src/learn/UnitPage.tsx`: render lesson mới trong layout cũ, minutes và reading
  completion dùng progress hiện có.
- `frontend/src/learn/curriculum.test.ts`, `frontend/e2e/learn.spec.ts`: giữ regression của
  legacy và cập nhật tổng Basic từ 50 thành 52 khi có pilot.
- `Makefile`, `README.md`: commands và liên kết tài liệu.

Không chỉnh CSS, homepage, branding, Shell/navigation hoặc Practice cho Content System.
Workspace đã có nhiều thay đổi trước tác vụ này; manifest trên chỉ mô tả phần v1.

Kết quả thực thi:

- Content validation: 1 chapter / 2 published lessons hợp lệ.
- Backend Content System: 50 tests passed.
- Frontend suite: 232 tests passed trong 36 test files, gồm 8 tests Content System.
- Biome source/scripts/e2e: 304 files checked; TypeScript strict check qua.
- Production build và e2e build thành công; Vite vẫn cảnh báo chunk lớn của bundle hiện có.
- Audit 102 production artifact files: không private grading fields/canary.
- `make check` đã chạy: backend Ruff qua, frontend quality gate dừng vì 59 lỗi Biome
  ở assets có sẵn `frontend/public/datacravio/`; không sửa các asset Hybrid V8 đó.
- Playwright đã thử: server Uvicorn khởi động nhưng sandbox chặn readiness HTTP bằng
  `connect EPERM 127.0.0.1:8765`. Không có assertion browser nào được xác nhận đã qua.
- Full backend suite đã thử; dừng chờ ở test API đầu tiên dùng TestClient. Content System
  tests chạy độc lập và qua. Không tuyên bố toàn bộ backend regression suite đã qua.

Chạy trên môi trường có localhost/browser:

```bash
make content-validate content-test
(cd frontend && npm run build && node scripts/check-content-artifacts.mjs)
(cd frontend && npm run build -- --mode e2e && npx playwright test content-system.spec.ts learn.spec.ts practice.spec.ts workspace.spec.ts)
```

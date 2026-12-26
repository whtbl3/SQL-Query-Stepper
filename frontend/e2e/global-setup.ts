import { execFileSync } from "node:child_process";
import { writeFileSync } from "node:fs";
import { request } from "@playwright/test";

/** Mints a test session directly in the E2E SQLite accounts database (no password route on
 *  the production HTTP API) so browser tests start signed in while keeping Google-only auth. */
export default async function globalSetup() {
  const raw = execFileSync(
    "uv",
    [
      "run",
      "python",
      "-c",
      "import json; from sqlstepper import auth; print(json.dumps({'name': auth.COOKIE, 'value': auth.open_session('admin')}))",
    ],
    {
      cwd: "../backend",
      env: { ...process.env, CHALKLINE_ACCOUNTS_DB: "/tmp/chalkline-e2e-accounts.sqlite3" },
      encoding: "utf-8",
    },
  ).trim();
  const cookie = JSON.parse(raw) as { name: string; value: string };

  const context = await request.newContext({
    baseURL: "http://127.0.0.1:8765",
    extraHTTPHeaders: { Cookie: `${cookie.name}=${cookie.value}` },
  });
  const check = await context.get("/api/session");
  if (!check.ok()) throw new Error(`E2E session verification failed: ${check.status()}`);
  await context.dispose();

  const state = {
    cookies: [
      {
        name: cookie.name,
        value: cookie.value,
        domain: "127.0.0.1",
        path: "/",
        expires: -1,
        httpOnly: true,
        secure: false,
        sameSite: "Lax" as const,
      },
    ],
    origins: [
      {
        origin: "http://127.0.0.1:8765",
        localStorage: [{ name: "chalkline.content-lang", value: "vi" }],
      },
    ],
  };
  writeFileSync("e2e/.auth.json", JSON.stringify(state));
}

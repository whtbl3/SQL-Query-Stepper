import { request } from "@playwright/test";

/** Signs in once as the default account (spec 043) and keeps the browser state, so every
 *  browser test starts signed in; the sign-in tests start from an empty state instead. */
export default async function globalSetup() {
  const context = await request.newContext({ baseURL: "http://127.0.0.1:8765" });
  const response = await context.post("/api/session", {
    data: { name: "admin", password: "admin" },
  });
  if (!response.ok()) throw new Error(`sign-in for the browser tests failed: ${response.status()}`);
  await context.storageState({ path: "e2e/.auth.json" });
  await context.dispose();
}

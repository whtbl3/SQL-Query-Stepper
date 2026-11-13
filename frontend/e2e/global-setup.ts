import { writeFileSync } from "node:fs";
import { request } from "@playwright/test";

/** Signs in once as the default account (spec 043) and keeps the browser state, so every
 *  browser test starts signed in; the sign-in tests start from an empty state instead. */
export default async function globalSetup() {
  const context = await request.newContext({ baseURL: "http://127.0.0.1:8765" });
  const response = await context.post("/api/session", {
    data: { name: "admin", password: "admin" },
  });
  if (!response.ok()) throw new Error(`sign-in for the browser tests failed: ${response.status()}`);
  const state = await context.storageState();
  // The tests read the lessons as written, in Vietnamese; English is the default for a new
  // visitor (lesson-language.spec.ts checks that on an empty state).
  state.origins = [
    {
      origin: "http://127.0.0.1:8765",
      localStorage: [{ name: "chalkline.content-lang", value: "vi" }],
    },
  ];
  writeFileSync("e2e/.auth.json", JSON.stringify(state));
  await context.dispose();
}

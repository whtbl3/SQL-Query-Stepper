import { useCallback, useEffect, useState } from "react";
import { SIGNED_OUT, currentSession, signIn, signOut } from "../api";
import { setKeepsProgress, startSync, stopSync } from "./cloud";

/** Who is signed in (spec 043): checking while the server is asked, then out or in. */
export type Session =
  | { state: "checking" }
  | { state: "out" }
  | { state: "in"; name: string; personal?: boolean; author?: boolean };

function hintedName(): string | null {
  const found = document.cookie.split("; ").find((c) => c.startsWith("stepwise_user="));
  if (!found) return null;
  try {
    // The server quotes the name (a Google name may hold spaces or accents).
    return decodeURIComponent(found.slice("stepwise_user=".length).replace(/^"|"$/g, "")) || null;
  } catch {
    return null;
  }
}

export function useSession() {
  // The server's readable hint opens the page at once; the server is still asked, and a
  // missing session signs the page out.
  const [session, setSession] = useState<Session>(() => {
    const name = hintedName();
    return name ? { state: "in", name } : { state: "checking" };
  });

  // Progress is kept only while someone is signed in (cloud.ts asks).
  setKeepsProgress(session.state === "in");

  useEffect(() => {
    let live = true;
    currentSession()
      .then((info) => {
        if (!live) return;
        setSession(info ? { state: "in", ...info } : { state: "out" });
        // A learner's own account keeps their progress (spec 059).
        if (info?.personal) void startSync().catch(() => undefined);
      })
      .catch(() => {
        if (live) setSession({ state: "out" });
      });
    // Any API call that finds the session gone signs the page out.
    const out = () => {
      void stopSync();
      setSession({ state: "out" });
    };
    window.addEventListener(SIGNED_OUT, out);
    return () => {
      live = false;
      window.removeEventListener(SIGNED_OUT, out);
    };
  }, []);

  const enter = useCallback(async (name: string, password: string) => {
    const signed = await signIn(name, password);
    setSession({ state: "in", ...signed });
  }, []);

  const leave = useCallback(async () => {
    try {
      await stopSync();
      await signOut();
    } finally {
      setSession({ state: "out" });
    }
  }, []);

  return { session, enter, leave };
}

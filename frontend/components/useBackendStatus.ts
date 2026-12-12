"use client";

import { useEffect, useState } from "react";

export type BackendStatus =
  | { state: "loading" }
  | { state: "online"; tickets: number; llm: string }
  | { state: "offline" };

/** Interroge /api/health toutes les 30 s. */
export function useBackendStatus(): BackendStatus {
  const [status, setStatus] = useState<BackendStatus>({ state: "loading" });

  useEffect(() => {
    let alive = true;
    const check = async () => {
      try {
        const data = await (await fetch("/api/health", { cache: "no-store" })).json();
        if (!alive) return;
        setStatus(
          data.online ? { state: "online", tickets: data.tickets, llm: data.llm } : { state: "offline" },
        );
      } catch {
        if (alive) setStatus({ state: "offline" });
      }
    };
    check();
    const id = setInterval(check, 30_000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  return status;
}

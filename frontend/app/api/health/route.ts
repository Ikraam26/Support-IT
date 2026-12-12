// Relaie l'état du backend (évite les appels cross-origin depuis le navigateur).
export async function GET() {
  const base = process.env.AGENT_URL ?? "http://localhost:8000/";
  try {
    const res = await fetch(new URL("health", base), { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = (await res.json()) as { tickets: number; llm: string };
    return Response.json({ online: true, tickets: data.tickets, llm: data.llm });
  } catch {
    return Response.json({ online: false });
  }
}

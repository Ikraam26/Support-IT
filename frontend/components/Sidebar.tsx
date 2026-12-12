"use client";

import { TOPICS } from "../lib/topics";
import { IconDatabase, TOPIC_ICONS } from "./Icons";
import type { BackendStatus } from "./useBackendStatus";
import { useSupportActions } from "./useSupportActions";

export function Sidebar({ status }: { status: BackendStatus }) {
  const { ask, isRunning } = useSupportActions();

  return (
    <aside className="sidebar">
      <nav aria-label="Catégories">
        <div className="section-title">Catégories</div>
        {TOPICS.map((t) => {
          const Icon = TOPIC_ICONS[t.id];
          return (
            <button
              key={t.id}
              type="button"
              className="nav-item"
              disabled={isRunning || status.state !== "online"}
              onClick={() => ask(t.message)}
            >
              <span className="nav-icon">
                <Icon size={16} />
              </span>
              <span>{t.label}</span>
            </button>
          );
        })}
      </nav>

      {status.state === "online" && (
        <div className="kb-card">
          <div className="kb-icon">
            <IconDatabase size={18} />
          </div>
          <div className="kb-value">{status.tickets.toLocaleString("fr-FR")}</div>
          <div className="kb-label">incidents résolus dans la base de connaissances</div>
        </div>
      )}
    </aside>
  );
}

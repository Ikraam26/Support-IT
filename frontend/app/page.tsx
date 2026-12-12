"use client";

import { Sidebar } from "../components/Sidebar";
import { SupportChat } from "../components/SupportChat";
import { IconPlus } from "../components/Icons";
import { useBackendStatus } from "../components/useBackendStatus";
import { useSupportActions } from "../components/useSupportActions";

export default function Page() {
  const status = useBackendStatus();
  const { newConversation } = useSupportActions();

  return (
    <div className="app">
      <header className="topbar">
        <div className="topbar-brand">
          <div className="logo">IT</div>
          <span className="product">Service Desk</span>
          <span className="divider" />
          <span className="product-sub">Support informatique</span>
        </div>

        <div className="topbar-actions">
          <span className="service-status">
            <span className={`dot dot-${status.state}`} />
            {status.state === "online" && "Service opérationnel"}
            {status.state === "offline" && "Service indisponible"}
            {status.state === "loading" && "Vérification…"}
          </span>
          <button type="button" className="btn-primary" onClick={newConversation}>
            <IconPlus size={16} />
            Nouvelle demande
          </button>
        </div>
      </header>

      <div className="body">
        <Sidebar status={status} />
        <main className="workspace">
          <SupportChat />
        </main>
      </div>
    </div>
  );
}

"use client";

import { useCallback } from "react";
import { useAgent, useCopilotKit } from "@copilotkit/react-core/v2";

export const AGENT_ID = "it_support_agent";

/** Actions partagées par la barre latérale et l'en-tête. */
export function useSupportActions() {
  const { agent } = useAgent({ agentId: AGENT_ID });
  const { copilotkit } = useCopilotKit();

  const newConversation = useCallback(() => {
    agent.abortRun();
    agent.setMessages([]);
    agent.threadId = crypto.randomUUID();
  }, [agent]);

  const ask = useCallback(
    async (message: string) => {
      if (agent.isRunning) return;
      agent.addMessage({ id: crypto.randomUUID(), role: "user", content: message });
      await copilotkit.runAgent({ agent });
    },
    [agent, copilotkit],
  );

  return { newConversation, ask, isRunning: agent.isRunning };
}

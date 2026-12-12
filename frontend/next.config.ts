import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Masque le badge "N" de développement (les erreurs de compilation restent affichées)
  devIndicators: false,
};

export default nextConfig;

import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // The root CLAUDE.md is the only agent file: stop `next dev` from
  // recreating web/AGENTS.md.
  agentRules: false,
  experimental: {
    agentUpgrade: false,
  },
  cacheComponents: true,
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;

import type { NextConfig } from "next";

// Static export: `npm run build` writes plain files to out/, which website/Dockerfile serves with nginx
// (pushes to main deploy it, see .github/workflows/website.yml). Cache Components and Partial Prefetching are not
// supported with `output: "export"`, and the default image loader needs a Next server,
// so images ship as the pre-sized JPEGs in src/assets.
const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true, // /world/ -> world/index.html, which nginx serves with no extra config
  images: { unoptimized: true },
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

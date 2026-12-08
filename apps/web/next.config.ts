import path from "node:path";
import type { NextConfig } from "next";

// Next.js forwards /api/* to FastAPI (D19: UI only, no business logic). The origin is fixed at build time.
const apiOrigin = process.env.EEIP_API_ORIGIN ?? "http://api:8000";

const nextConfig: NextConfig = {
  output: "standalone",
  outputFileTracingRoot: path.resolve(process.cwd(), "../.."),
  poweredByHeader: false,
  reactStrictMode: true,
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${apiOrigin}/api/:path*` }];
  },
};

export default nextConfig;

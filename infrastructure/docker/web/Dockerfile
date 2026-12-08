# Next.js UI (D19). Build context: repository root (pnpm workspace). Image by tag and digest (§1.3).
FROM node:26.13.1-slim@sha256:abe7e5a82b61a8ef67b315b85497c9e65173387ccf2f4a029248184b8e020be5 AS base
ENV NEXT_TELEMETRY_DISABLED=1
# Corepack is not bundled with Node >= 25: install the pinned pnpm with npm (§1.3).
RUN npm install -g --no-fund --no-audit pnpm@12.23.0

FROM base AS deps
WORKDIR /repo
COPY package.json pnpm-workspace.yaml pnpm-lock.yaml ./
COPY apps/web/package.json apps/web/
COPY packages/api-client/package.json packages/api-client/
# Frozen lockfile; dependency build scripts stay denied (§1.5).
RUN pnpm install --frozen-lockfile

FROM deps AS build
COPY apps/web apps/web
COPY packages/api-client packages/api-client
ARG EEIP_API_ORIGIN=http://api:8000
ENV EEIP_API_ORIGIN=${EEIP_API_ORIGIN}
RUN pnpm --filter @eeip/web build

FROM node:26.13.1-slim@sha256:abe7e5a82b61a8ef67b315b85497c9e65173387ccf2f4a029248184b8e020be5 AS runtime
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    PORT=3000 \
    HOSTNAME=0.0.0.0
WORKDIR /app
COPY --from=build --chown=node:node /repo/apps/web/.next/standalone ./
COPY --from=build --chown=node:node /repo/apps/web/.next/static ./apps/web/.next/static
USER node
EXPOSE 3000
CMD ["node", "apps/web/server.js"]

# Build from the repository root: docker build -f infra/deploy/web.Dockerfile .
FROM node:22-alpine AS build
WORKDIR /web
COPY apps/web/package.json apps/web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY apps/web/ ./
RUN npm run build

FROM caddy:2.10-alpine
COPY infra/deploy/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /web/dist /srv/web

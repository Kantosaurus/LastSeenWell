# syntax=docker/dockerfile:1
# The site is a static export (next.config.ts), served by nginx on port 80. Built and pushed to
# ghcr.io/kantosaurus/lsw by .github/workflows/website.yml; the web server pulls it within 5 minutes.
FROM node:24-alpine AS build
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/out /usr/share/nginx/html

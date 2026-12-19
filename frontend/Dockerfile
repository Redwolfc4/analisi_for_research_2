FROM oven/bun:1 AS build
WORKDIR /app
COPY frontend/package.json frontend/bun.lock ./
RUN bun install --frozen-lockfile
COPY frontend/ ./
RUN bun run build
FROM oven/bun:1-slim AS runtime
ENV NODE_ENV=production PORT=3002
WORKDIR /app
RUN addgroup --system --gid 10001 app && adduser --system --uid 10001 app
COPY --from=build --chown=app:app /app/public ./public
COPY --from=build --chown=app:app /app/.next/standalone ./
COPY --from=build --chown=app:app /app/.next/static ./.next/static
USER app
EXPOSE 3002
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 CMD bun -e "fetch('http://127.0.0.1:3002').then(r=>{if(!r.ok)process.exit(1)})"
CMD ["bun", "server.js"]

FROM oven/bun:1 AS build
WORKDIR /app
COPY frontend/package.json frontend/bun.lock ./
RUN bun install --frozen-lockfile
COPY frontend/ ./
RUN bun run build
FROM oven/bun:1-slim AS runtime
ENV NODE_ENV=production PORT=3002
WORKDIR /app
RUN mkdir -p /home/app && chown -R 10001:10001 /app /home/app
COPY --from=build --chown=10001:10001 /app/public ./public
COPY --from=build --chown=10001:10001 /app/.next/standalone ./
COPY --from=build --chown=10001:10001 /app/.next/static ./.next/static
USER 10001
EXPOSE 3002
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 CMD bun -e "fetch('http://127.0.0.1:3002').then(r=>{if(!r.ok)process.exit(1)})"
CMD ["bun", "server.js"]

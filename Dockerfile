# One portable image for the API and the web app (D-15, D-108): runs on Railway now and on AWS later
# (ECS or App Runner) without changes. All settings come from environment variables; nothing is
# Railway-specific. The same image runs the migration job with a different command.
#
#   docker build -t almiras-erp .
#   web:      node app/api/dist/src/server.js        (default)
#   migrate:  node app/api/dist/src/cli/migrate.js   (owner credentials only; see docs/plan-phase1.html)

FROM node:22.23.5-bookworm-slim AS build
WORKDIR /src
RUN corepack enable
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml tsconfig.base.json ./
COPY app/api/package.json app/api/
COPY app/web/package.json app/web/
COPY app/contracts/package.json app/contracts/
RUN pnpm install --frozen-lockfile
COPY app ./app
RUN pnpm --filter @almiras/web build && pnpm --filter @almiras/api build
# Keep only production dependencies for the runtime image.
RUN rm -rf node_modules app/*/node_modules && pnpm install --frozen-lockfile --prod

FROM node:22.23.5-bookworm-slim
ENV NODE_ENV=production \
    WEB_DIST_DIR=/app/app/web/dist \
    PORT=3000
WORKDIR /app
COPY --from=build /src/package.json /src/pnpm-workspace.yaml ./
COPY --from=build /src/node_modules ./node_modules
COPY --from=build /src/app/contracts/package.json app/contracts/package.json
COPY --from=build /src/app/contracts/src app/contracts/src
COPY --from=build /src/app/contracts/node_modules app/contracts/node_modules
COPY --from=build /src/app/api/package.json app/api/package.json
COPY --from=build /src/app/api/node_modules app/api/node_modules
COPY --from=build /src/app/api/dist app/api/dist
COPY --from=build /src/app/api/migrations app/api/migrations
COPY --from=build /src/app/web/dist app/web/dist
USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=5s CMD node -e "fetch('http://127.0.0.1:'+(process.env.PORT||3000)+'/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "app/api/dist/src/server.js"]

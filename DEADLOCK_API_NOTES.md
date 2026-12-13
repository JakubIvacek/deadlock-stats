# Deadlock API — field notes

Notes for a future Deadlock stats app (planned v1 has two thin parts: a
**player lookup** and a **meta/analytics** page, built on the same stack as
`../Dota_app`: Vue 3, Vite, TS, Chart.js, vue-i18n, Vercel).
Checked against the live API and its OpenAPI spec on 2026-12-12.

## Where Deadlock data comes from

Valve has **no official Steam Web API for Deadlock** (Dota has
`IDOTA2Match_570`; Deadlock has nothing like it). Every stats site gets its
data the same way:

1. **Game Coordinator (GC) bots.** Steam accounts log into Deadlock's GC and
   send the same protobuf requests the game client sends
   (`CMsgClientToGcGetMatchHistory` and others; definitions are in
   [SteamDatabase/Protobufs](https://github.com/SteamDatabase/Protobufs)).
2. **Match salts.** These are keys that unlock match metadata and replay
   downloads from Valve's CDN. They come from the GC and from crowdsourced
   ingest clients (deadlock-api's ingest tool, Deadlock Plus, DeadChaps).
3. **Demo (replay) parsing.** This gives item timings, builds used,
   damage, etc. It's the same idea as OpenDota's parser.
4. **Game-file extraction.** This gives static data (heroes, items, abilities,
   images) after each patch.

We don't do any of that ourselves. We use **deadlock-api.com**, which is
effectively "OpenDota for Deadlock" (community-run, open source, free).

## deadlock-api.com basics

- Base URL: `https://api.deadlock-api.com`
- Docs: <https://api.deadlock-api.com/docs>. Spec: `/openapi.json`.
- Generated TS clients: <https://github.com/deadlock-api/openapi-clients>.
  We could also just use typed `fetch`, as `Dota_app/src/api/opendota.ts` does.
- Source: <https://github.com/deadlock-api/deadlock-api>
- **No API key needed.** The browser can call it directly, as in Dota_app.
- Responses are edge-cached: `cache-control: public, max-age=3599`.
  Analytics results are cached for 1h per unique set of query params.
- Not endorsed by Valve, so show a disclaimer in the app footer.

### Rate limits (important)

- Most data routes (analytics, player hero/mate/enemy stats, match history,
  bulk metadata) share a **ClickHouse budget measured in MB read, not
  request count**. Per IP: 26 000 MB/min and 65 000 MB/h. With a key: 104 000
  MB/min and 520 000 MB/h. The `X-CH-Read-Compressed-Bytes` response header
  shows the cost. Cached responses cost almost nothing.
  (`ratelimit-limit: 26000` / `ratelimit-period: 60` in headers = this.)
- At most 16 concurrent requests per client per server; more → `429` with
  `Retry-After: 1`.
- When the DB is busy, uncached queries get `503` + `Retry-After`. Queries that
  time out get `504`, and the same query is blocked for a few minutes, so
  **narrow the filters instead of retrying**.
- Simple routes (`/v1/builds`, `/v1/players/steam-search`): 100 req/s per IP.
- **Live Steam refresh of match history** is limited to 10 req/h per IP
  (1 req/h with `force_refetch=true`).

→ App implications: send default time filters (current patch or season),
avoid firing many uncached queries in parallel, and respect `Retry-After`.

## Coverage caveat (player data)

Not every player's matches are tracked.
`/v1/players/{id}/match-history` returns:

- **Steam + stored history** (full and up to date) if the account is
  **friends with one of their bots**;
- otherwise **only what's already stored** (matches someone else's salts
  unlocked), which can have gaps.

`/v1/players/{id}/ingest-status` reports whether the player's tracker is
"open". It is open when an ingest client uploaded salts for the account (or
for a Steam friend's account) within the last 14 days, or when a patron
prioritized the account. This is the Deadlock equivalent of what
`DotaGameChecker` does for OpenDota parse requests. The UI needs an
empty/partial-history state that explains this.

## Endpoints for the planned app

### Player lookup

| Need | Endpoint | Notes |
|---|---|---|
| Search player | `GET /v1/players/steam-search?search_query=` | by personaname or account_id |
| Profiles (batch) | `GET /v1/players/steam?account_ids=` | avatar and name |
| Match history | `GET /v1/players/{account_id}/match-history` | verified ✅ |
| Per-hero stats | `GET /v1/players/hero-stats?account_ids=` | filters: `hero_ids`, time, badge, etc. |
| Rank | `GET /v1/players/{account_id}/rank` | rank after latest ranked match |
| Teammates / opponents | `GET /v1/players/{account_id}/mate-stats`, `/enemy-stats` | `same_party` filter |
| Match detail | `GET /v1/matches/{match_id}/metadata` | costs 2.7× budget; adds `hero_build_ids` per player from demo analysis |
| Tracking status | `GET /v1/players/{account_id}/ingest-status` | see coverage caveat |

`account_id` is the **32-bit Steam3 ID** (same as OpenDota). Convert
SteamID64 by subtracting `76561197960265728`.

Match-history row (trimmed, real response):

```json
{ "account_id": 4028775, "match_id": 108439746, "hero_id": 27,
  "hero_level": 32, "start_time": 1790665102, "game_mode": 1, "match_mode": 4,
  "player_team": 1, "player_kills": 8, "player_deaths": 6, "player_assists": 17,
  "denies": 0, "net_worth": 38679, "last_hits": 147, "match_duration_s": 2000,
  "match_result": 1, "player_match_outcome": 1, "ranked_display_badge": 105 }
```

### Meta / analytics

| Need | Endpoint | Notes |
|---|---|---|
| Hero win/pick rates | `GET /v1/analytics/hero-stats` | verified ✅; returns totals (`wins`, `losses`, `matches`, kills, damage, net worth, etc.), so compute the rates client-side. Filters: `min_average_badge`/`max_average_badge` (rank bracket), time range, `bucket` |
| Item stats | `GET /v1/analytics/item-stats` | per item; filters `hero_id(s)`, `enemy_hero_ids`, `min/max_bought_at_s`, badge, time |
| Item impact | `GET /v1/analytics/item-wpa-stats` | win-probability-added per item |
| Counters / synergies | `GET /v1/analytics/hero-counter-stats`, `hero-synergy-stats` | hero vs hero / hero with hero |
| Build performance | `GET /v1/analytics/hero-build-stats?hero_ids=` | the `/{hero_id}` variant is **deprecated** |
| Ability order | `GET /v1/analytics/ability-order-stats` | skill-order win rates |
| Community builds | `GET /v1/builds?hero_id=&sort_by=favorites&limit=` | verified ✅; the in-game build browser (name, description, author, items) |
| Leaderboards | `GET /v1/leaderboard/{region}[/{hero_id}]` | verified ✅; entries carry `possible_account_ids` (**not one definite ID**) |
| Patch notes | `GET /v1/patches` | |
| Ad-hoc | `GET /v1/sql`, `/v1/sql/tables` | read-only ClickHouse SQL, for experiments |

### Static assets

- `GET /v1/assets/heroes` returns 65 entries (includes non-playable and
  disabled heroes, so filter them). Each has `id`, `name`, `class_name`, and
  `images.*` (`icon_hero_card`, `icon_image_small`, `minimap_image`, plus
  `_webp` variants).
- `GET /v1/assets/items`, `/items/by-hero-id/{id}`, `/v1/assets/ranks`
  (badge images), `/v1/assets/ranked-seasons`, `/v1/assets/map`.
- `ranked_display_badge` (e.g. `105`) = tier × 10 + subrank. Map it through
  `/v1/assets/ranks` for the name and image.
- These assets change only on patches, so cache them for a long time (as
  Dota_app does with OpenDota constants).

## Planned architecture

Based on a HAR capture of deadlocklabs.gg/heroes/mo-and-krill (2026-12-12):
that site is Next.js and **renders on the server**. The browser never calls
`api.deadlock-api.com`. Their server fetches the analytics routes, merges
asset data (names, images) and computes `win_rate`/`pick_rate`, then embeds
it all in the HTML. They say the data refreshes every 5–15 min, and they
mirror images on their own CDN.

Our plan:

- **Meta pages** (home/tier list, hero, hero items/builds): a small
  server layer calls deadlock-api, merges in the assets, and caches results
  for ~15 min on a CDN, so visitors cost almost no API budget.
  Hosting is undecided. Candidates: Vercel functions (same as Dota_app;
  Hobby plan is non-commercial), Cloudflare Workers, or a GitHub Actions cron
  that writes static JSON.
- **Player pages**: the browser calls deadlock-api directly, as Dota_app does
  with OpenDota. Each lookup is a small, unique query.
- **Screens for v1**: home (tier list, patch, leaderboard teaser), hero page,
  hero items/builds, player profile.
- **Design**: three Design canvases are being mocked: two "Occult art-deco"
  variants and one "Data terminal" using a real-data snapshot in
  `design/digest.json`.

## Open questions before building

- Which filter should hero win rates use by default: current patch
  (`/v1/patches` timestamp → `min_unix_timestamp`) or a rank bracket?
- Should the app link to deadlock-api.com's ingest tool so players can make
  their own history complete?
- Do we want match-detail pages in v1? They're expensive (2.7× budget) and
  need demo data for builds.

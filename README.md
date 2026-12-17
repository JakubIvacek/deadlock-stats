<p align="center">
  <img src="public/favicon.svg" alt="Deadlock Stats logo" width="96">
</p>

<h1 align="center">Deadlock Stats</h1>

<p align="center">
  An unofficial Deadlock stats site: hero tier list, per-hero items, ability routes, matchups, community builds, regional leaderboards and player profiles, straight from the free deadlock-api.com API.
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-0.3.0-2b2e33?style=flat-square">
  <img alt="Vue 3" src="https://img.shields.io/badge/Vue-3-42b883?style=flat-square&logo=vuedotjs&logoColor=white">
  <img alt="Vite" src="https://img.shields.io/badge/Vite-8-646cff?style=flat-square&logo=vite&logoColor=white">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-3178c6?style=flat-square&logo=typescript&logoColor=white">
  <a href="./LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-brightgreen?style=flat-square"></a>
</p>

<p align="center"><a href="https://deadlock-stats-bykeno.vercel.app"><img src="./public/og.png" alt="Deadlock Stats: hero tier list, item builds and player profiles" width="840"></a></p>

<p align="center"><a href="https://deadlock-stats-bykeno.vercel.app"><strong>Live: deadlock-stats-bykeno.vercel.app</strong></a></p>

---

## What is this

A clear look at
which heroes are winning this patch, what to build on them, and how a given
player has been doing. The visual style is "Terminal Deco": ink background,
brass accents, mono numbers.

It is **frontend-only**. There is no backend of my own, and none of the data is
mine: it is Valve's game data, collected and served by the community project
[deadlock-api.com](https://deadlock-api.com). Valve has no official Steam Web
API for Deadlock. Field notes on that API are in
[DEADLOCK_API_NOTES.md](./DEADLOCK_API_NOTES.md).

## Screenshots

Taken in fixture mode (`npm run dev:fixtures`), so the player page shows an
anonymized sample account.

<p align="center">
  <img src="docs/screenshots/home.png" alt="Home: patch summary, win and pick leaders, tier list" width="100%">
  <br><em>Home: current patch, win and pick leaders, tier list, leaderboard teaser</em>
</p>

<p align="center">
  <img src="docs/screenshots/hero.png" alt="Hero page" width="100%">
  <br><em>Hero page: ability routes, matchups, synergies, community builds</em>
</p>

<table>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/items.png" alt="Hero items page"><br>
      <em>Items: pick rate and win rate per item, core vs situational</em>
    </td>
    <td width="50%">
      <img src="docs/screenshots/leaderboard.png" alt="Regional leaderboard"><br>
      <em>Leaderboard: top 100 per region with top heroes</em>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/player.png" alt="Player profile (anonymized fixture)"><br>
      <em>Player: recent matches, hero stats, teammates</em>
    </td>
    <td width="50%">
      <img src="docs/screenshots/phone-home.png" alt="Home on a 390px phone" width="260"><br>
      <em>Phone layout: tables turn into two-line cards</em>
    </td>
  </tr>
</table>

## Features

- **Home**: latest update and the stats window, win and pick leaders,
  a "worth a look" sleeper and long-odds hero, a sortable tier list of every
  hero with enough matches, a leaderboard teaser and recent patches.
- **Hero page** (`/heroes/:slug`): rank and tier, ability upgrade routes
  compared against a baseline, worst and best matchups, best teammates, and
  top community builds.
- **Hero items** (`/heroes/:slug/items`): items split into core and
  situational by pick rate, with win rate and average buy time; rarely bought
  items are listed by name only. Community builds come as "Recently updated"
  and "All time" lists; open a build to see its sections, items, description
  and in-game build ID.
- **Match page** (`/matches/:matchId`, opened from a player's match list):
  both team scoreboards with final items, a souls lead chart over time and an
  objective timeline; the player you came from is highlighted.
- **In-game style tooltips**: hover, focus or tap any item or ability for its
  card: cost or cooldown, description with highlighted terms, stats, item
  upgrades, ability upgrade tiers (1, 2 and 5 points) and, in the item tables,
  how often this hero buys it.
- **Leaderboard** (`/leaderboard`): top 100 for Europe, North America, South
  America, Asia and Oceania, with each player's top heroes. Names are the public
  display names the API returns, shown as given.
- **Player profile** (`/players/:accountId`): rank, form over the last 20,
  the full match history in pages of 20 (`?page=N`), per-hero stats, frequent teammates and whether the account is tracked.
  Search by name, account ID, SteamID64 or profile URL.
- **Players** (`/players`): search, favorites (star a profile) and the last 8
  profiles you viewed, kept in this browser only. Pick two and open
  `/compare?a=<id>&b=<id>` for a side-by-side of rank, win rate, KDA and the
  heroes both have played.
- **Honest about data**: every threshold is shown where it applies, and parts
  that fail to load say so instead of showing up as empty.
- **Fixture mode**: runs fully offline on a bundled data snapshot.

## Getting started

```bash
npm install
npm run dev            # live data from deadlock-api.com
npm run dev:fixtures   # offline, from the bundled fixtures
npm run build          # typecheck (vue-tsc -b) + Vite build
npm run preview        # local preview of the build
npm run fixtures:refresh  # download a fresh snapshot and rebuild the fixtures
```

In dev and preview, Vite proxies `/api/dl/*` to deadlock-api.com, so the app
behaves like the deployed version without the CDN cache.

## Deploying

The app deploys to Vercel as is: no API key and no environment variables.

1. Import the GitHub repo at [vercel.com/new](https://vercel.com/new), or run
   `npx vercel --prod` in the project folder. Vercel picks up `vercel.json`.
2. Check the proxy: `curl -I https://<your-app>/api/dl/v1/patches` should
   return 200, and repeating it should show `x-vercel-cache: HIT`.

Optional: set `VITE_META_BASE=https://api.deadlock-api.com` to skip the proxy
and call the API straight from the browser (for static hosts without functions).

## Tech stack

- **Frontend:** Vue 3 + Vite + TypeScript, vue-router, vue-i18n (English)
- **Data:** [deadlock-api.com](https://api.deadlock-api.com/docs), no API key
- **Persistence:** in-memory cache, plus localStorage for static assets
  (heroes, items, ranks)
- **Hosting:** Vercel: static build with an SPA rewrite, plus one function
  (`api/dl.ts`) that caches stats requests on the CDN

## Data source and how stats are computed

All requests go through `src/api/`. Stats requests (patches, analytics, builds,
leaderboards, assets) go through the cached proxy `api/dl.ts`: the CDN keeps
each response 15 minutes (assets 24 hours) and serves the old copy while it
refreshes, so many visitors cost one upstream call. The proxy only forwards
those routes and known query parameters. Player requests go straight from the
browser to deadlock-api.com. Data is therefore at most about 15 minutes old,
with no rebuild needed.

On top of that, the UI only sees the domain types in
`src/types/deadlock.ts`. The thresholds below live in
[`src/config.ts`](./src/config.ts), the single source of truth.

- **Patches** come from `/v2/patches` (forum changelog plus Steam news). The
  date is parsed from the title when it has one (never the forum post date,
  which was wrong for reposts), else the Steam post date. Steam posts that are
  not updates are dropped.
- **Stats window:** stats cover the latest gameplay patch ("Minor Update"
  hotfixes don't count) when it is less than 30 days old. Otherwise they cover
  the API's default last 30 days, and the query leaves `min_unix_timestamp`
  out on purpose: deadlock-api precomputes the default window, while long
  custom windows time out upstream. The home page says which window is shown.
- **Rates** are computed in the app from the API's totals (wins, losses,
  matches).
- **Tier list:** heroes need `MIN_HERO_MATCHES` (100,000) matches in the window.
  Tiers by win rate: S at 54% or more, A 52%, B 50%, C 48%, otherwise D
  (`TIER_CUTS`).
- **Matchups, synergies and ability routes** need `MIN_PAIR_MATCHES` (10,000)
  matches. Rows below it are dropped, and the page names the heroes that were
  hidden.
- **Items:** under `MIN_ITEM_PICK` (5%) an item is listed by name only; at
  `CORE_ITEM_PICK` (20%) or above it is "core", in between "situational".
- **Ability routes** are compared at full length (the first 16 upgrade points).
  Their win rates are shown relative to a baseline: the pooled win rate of all
  routes of that length, with how much of the hero's matches it covers.
- **Teammates** need `MIN_TEAMMATE_MATCHES` (10) shared matches.
- **Community builds** come in two lists per hero (latest version of each build):
  "Recently updated" and "All time" (10 most favorited). The API returns no
  favorite counts for recently updated builds, so the recent list takes the 50
  builds updated since the stats window began, keeps those with a description of
  60+ characters, 3+ sections and 12+ items, and ranks them by version (most
  kept up to date first). It is the default unless fewer than 5 qualify.

## Project structure

- `src/views/`: pages (Home, Hero, HeroItems, Leaderboard, Player, Search,
  NotFound)
- `src/components/`: shared components, plus `home/`, `hero/`, `player/` and
  `leaderboard/` groups
- `src/composables/`: `useAsync`, `useHeroPage`, `useHomeData`, `useSort`
- `src/api/`: the only data module the UI imports (`index.ts`), HTTP client
  with cache and retry (`client.ts`, `cache.ts`), mapping from raw responses to
  domain types (`mappers.ts`), offline `fixtures/`
- `src/types/`: domain contract (`deadlock.ts`) and raw API types (`raw.ts`)
- `src/i18n/`: translations (`locales/en.json`)
- `src/styles/tokens.css`: design tokens
- `api/dl.ts`: Vercel function, cached proxy for stats requests
- `scripts/`: snapshot download (`fetch-snapshot.mjs`) and fixture build
  (`make-fixtures.mjs`); the fixture heroes are listed in `fixture-heroes.mjs`
- `design/data/`: raw API snapshot the fixtures are built from (git-ignored:
  it contains real player names)

### Fixtures

Fixtures are trimmed raw API responses, so the real mappers run on them.
Refresh them from the live API with:

```bash
npm run fixtures:refresh
```

That downloads a snapshot of the current stats window into `design/data/` and rebuilds
`src/api/fixtures/`. The sample player is kept from the previous snapshot; to
replace it, run the steps by hand:

```bash
node scripts/fetch-snapshot.mjs design/data --player <account id>
node scripts/make-fixtures.mjs design/data src/api/fixtures
```

Item, route and build data is bundled for Mo & Krill, Haze, Drifter, Graves,
Bebop, Venator and Violet; other heroes have no item, route or build data in fixture mode.
Player names are never written: the sample player is `[PLAYER NAME]`,
teammates have no profile, leaderboard names are `Player N`, and account IDs
are fake. Needs Node 22.18 or newer.

## Known limits

- **Coverage:** not every player's matches are tracked. Unless the account is
  friends with one of the API's bots, only matches already stored (unlocked by
  someone else's data) are available, so histories can have gaps. The player
  page shows the tracking status.
- **Player pages are not cached server-side:** each lookup goes from the
  browser to deadlock-api.com.
- **Rate limits:** most analytics routes share a per-IP data budget (measured
  in MB read, not requests) and return 429/503/504 when busy. The app caches
  responses for 5 minutes, limits concurrent requests, retries once on a short
  `Retry-After`, and shows the wait time otherwise.
- **Leaderboards** give display names and possible account IDs, not one
  definite ID, so names are not linked to profiles.

## Disclaimer

Not affiliated with Valve. Data: [deadlock-api.com](https://deadlock-api.com).
Deadlock is a trademark of Valve Corporation.

## License

[MIT](./LICENSE)

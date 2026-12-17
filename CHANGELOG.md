# Changelog

## 0.3.0

- Player profile: the full match history in numbered pages of 20 (was capped at the latest 50). The page is kept in the URL (`?page=N`), so going back from a match returns to the same page.
- Match detail page (`/matches/:matchId`): scoreboard, final items, souls lead chart and objectives. A whole match row on the profile opens it.
- Players page (`/players`) with search, favorites and recently viewed profiles; player compare (`/compare`); "Find your profile" on home.
- Changing only the URL query (leaderboard region, compare picks, match pages) keeps the scroll position.

## 0.2.0

- In-game style tooltips for items and abilities on the hero pages: hover, keyboard focus or tap shows the item's cost, description, stats and upgrades, or the ability's cooldown, stats and upgrade tiers. Item tables add how often the hero buys the item.
- Social preview image (`public/og.png`) with Open Graph and Twitter meta tags for link previews.
- Header: the search box is vertically centered.

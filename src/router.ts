import { createRouter, createWebHistory } from 'vue-router'

/** Route map (owned by the UI coder; paths are part of the contract). */
export const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: (to, from, saved) => {
    if (saved) return saved
    // Query-only changes (e.g. ?page=N) keep the scroll position; the view handles it.
    if (to.path === from.path && to.hash === from.hash) return false
    if (to.hash) return { el: to.hash, top: 12 }
    return { top: 0 }
  },
  routes: [
    { path: '/', name: 'home', component: () => import('./views/HomeView.vue') },
    { path: '/heroes/:slug', name: 'hero', component: () => import('./views/HeroView.vue') },
    { path: '/heroes/:slug/items', name: 'hero-items', component: () => import('./views/HeroItemsView.vue') },
    { path: '/leaderboard', name: 'leaderboard', component: () => import('./views/LeaderboardView.vue') },
    { path: '/players', name: 'players', component: () => import('./views/PlayersView.vue') },
    { path: '/compare', name: 'compare', component: () => import('./views/CompareView.vue') },
    { path: '/players/:accountId', name: 'player', component: () => import('./views/PlayerView.vue') },
    { path: '/matches/:matchId', name: 'match', component: () => import('./views/MatchView.vue') },
    { path: '/search', name: 'search', component: () => import('./views/SearchView.vue') },
    { path: '/terms', name: 'terms', component: () => import('./views/TermsView.vue') },
    { path: '/privacy', name: 'privacy', component: () => import('./views/PrivacyView.vue') },
    { path: '/:pathMatch(.*)*', name: 'not-found', component: () => import('./views/NotFoundView.vue') },
  ],
})

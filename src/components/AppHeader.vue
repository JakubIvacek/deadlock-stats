<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { getCurrentPatch } from '../api'
import { loadSuccessTick } from '../composables/useAsync'
import { isoDate } from '../utils/format'
import SearchBox from './SearchBox.vue'

const { t } = useI18n()
const route = useRoute()
const patchDate = ref<string | null>(null)
const failed = ref(false)
const playersActive = computed(() => ['players', 'player', 'compare'].includes(String(route.name)))
let loading = false

/** Loads the current patch (patch list only, cached by the data layer); retried on navigation or after any page load succeeds while in error. */
async function load() {
  if (patchDate.value || loading) return
  loading = true
  try {
    patchDate.value = isoDate((await getCurrentPatch()).date)
    failed.value = false
  } catch {
    failed.value = true
  } finally {
    loading = false
  }
}

onMounted(load)
watch(
  [() => route.fullPath, loadSuccessTick],
  () => {
    if (failed.value) load()
  },
)
</script>

<template>
  <header class="hd">
    <div class="in">
      <RouterLink to="/" class="d brand">
        <svg class="mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
          <g fill="none" stroke="currentColor" stroke-width="3">
            <path d="M32 5 L59 32 L32 59 L5 32 Z" />
            <path d="M32 15 L49 32 L32 49 L15 32 Z" stroke-width="2" />
            <path d="M32 5 V12 M32 52 V59 M5 32 H12 M52 32 H59" />
          </g>
          <path d="M32 24 L40 32 L32 40 L24 32 Z" fill="currentColor" />
        </svg>
        {{ t('app.name') }}
      </RouterLink>
      <nav :aria-label="t('nav.primary')" class="nav">
        <RouterLink class="nl" :to="{ name: 'home' }" :aria-current="route.name === 'home' && !route.hash ? 'page' : undefined">{{ t('nav.home') }}</RouterLink>
        <RouterLink class="nl" :to="{ name: 'home', hash: '#tier-list' }" :aria-current="route.name === 'home' && route.hash === '#tier-list' ? 'page' : undefined">{{ t('nav.tierList') }}</RouterLink>
        <RouterLink class="nl" :to="{ name: 'leaderboard' }" :aria-current="route.name === 'leaderboard' ? 'page' : undefined">{{ t('nav.leaderboard') }}</RouterLink>
        <RouterLink class="nl" :to="{ name: 'players' }" :aria-current="playersActive ? 'page' : undefined">{{ t('nav.players') }}</RouterLink>
        <RouterLink class="nl" :to="{ name: 'home', hash: '#patches' }" :aria-current="route.name === 'home' && route.hash === '#patches' ? 'page' : undefined">{{ t('nav.patches') }}</RouterLink>
      </nav>
      <SearchBox />
      <span class="patch note">
        {{ t('nav.patch') }}
        <span v-if="patchDate" class="m val">{{ patchDate }}</span>
        <span v-else-if="failed" class="m val" :title="t('nav.patchUnavailable')">-</span>
        <span v-else class="skel ph-dot" aria-hidden="true" />
      </span>
    </div>
  </header>
</template>

<style scoped>
.hd {
  border-bottom: 1px solid var(--rule);
  background: var(--panel);
}
.in {
  max-width: var(--page-max);
  margin: 0 auto;
  padding: 0 var(--page-pad);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px 20px;
  /* same space above and below so the search box sits vertically centered */
  padding-top: 6px;
  padding-bottom: 6px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 56px;
  font-size: 24px;
  color: var(--brass);
  text-decoration: none;
}
.mark {
  width: 28px;
  height: 28px;
  flex: none;
}
.nav {
  display: flex;
  flex-wrap: wrap;
}
@media (max-width: 480px) {
  .in {
    gap: 4px 12px;
  }
  .nav {
    flex-wrap: nowrap;
    margin: 0 -6px;
  }
  .nav .nl {
    padding: 0 6px;
    font-size: 13px;
    white-space: nowrap;
  }
}
.patch {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.val {
  color: var(--text);
}
.ph-dot {
  display: inline-block;
  width: 84px;
  height: 14px;
}
</style>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import type { PlayerMatch } from '../../types/deadlock'
import { duration, kda, num, unixDateTime } from '../../utils/format'
import BarValue from '../BarValue.vue'
import EmptyState from '../EmptyState.vue'
import HeroName from '../HeroName.vue'
import Panel from '../Panel.vue'
import PickBar from '../PickBar.vue'
import RankBadge from '../RankBadge.vue'
import WinLossMark from '../WinLossMark.vue'

const props = defineProps<{ matches: PlayerMatch[]; accountId: number }>()
const { t } = useI18n()
const router = useRouter()

const matchLink = (id: number) => ({ name: 'match', params: { matchId: id }, query: { p: String(props.accountId) } })

/** Whole row opens the match; links inside it (date, hero) keep their own target. Keyboard users use the date link. */
function openRow(e: MouseEvent, id: number) {
  if ((e.target as HTMLElement).closest('a, button')) return
  if (window.getSelection()?.toString()) return
  const to = router.resolve(matchLink(id))
  if (e.ctrlKey || e.metaKey || e.button === 1) window.open(to.href, '_blank', 'noopener')
  else router.push(to)
}
const maxNw = computed(() => Math.max(0, ...props.matches.map((m) => m.netWorth)) || 1)
const form = computed(() => [...props.matches].reverse())
</script>

<template>
  <Panel :title="t('player.lastN', { n: matches.length })" :sub="t('player.newestFirst')">
    <EmptyState v-if="!matches.length" :title="t('player.noMatches')" :body="t('player.noMatchesBody')" />
    <template v-else>
      <div class="form">
        <span class="note">{{ t('player.form') }}</span>
        <ol :aria-label="t('player.formLabel')">
          <li v-for="m in form" :key="m.matchId"><WinLossMark :won="m.won" /></li>
        </ol>
      </div>
      <div class="wide">
        <table class="t rt" style="min-width: 800px">
          <caption class="sr">{{ t('player.lastN', { n: matches.length }) }}</caption>
          <thead>
            <tr>
              <th scope="col" style="width: 15%">{{ t('player.cols.date') }}</th>
              <th scope="col" style="width: 6%">{{ t('player.cols.result') }}</th>
              <th scope="col" style="width: 18%">{{ t('player.cols.hero') }}</th>
              <th scope="col" class="n" style="width: 12%">{{ t('player.cols.kdaTriple') }}</th>
              <th scope="col" class="n" style="width: 8%">{{ t('player.cols.kda') }}</th>
              <th scope="col" class="n" style="width: 13%">{{ t('player.cols.souls') }}</th>
              <th scope="col" class="n" style="width: 6%">{{ t('player.cols.lh') }}</th>
              <th scope="col" class="n" style="width: 5%">{{ t('player.cols.lvl') }}</th>
              <th scope="col" class="n" style="width: 8%">{{ t('player.cols.duration') }}</th>
              <th scope="col" style="width: 13%">{{ t('player.cols.rank') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="m in matches" :key="m.matchId" class="go" @click="openRow($event, m.matchId)" @auxclick="openRow($event, m.matchId)">
              <td class="x m muted" data-l=""><RouterLink class="when" :to="matchLink(m.matchId)" :aria-label="t('match.openAt', { when: unixDateTime(m.startTime) })">{{ unixDateTime(m.startTime) }}</RouterLink></td>
              <td><WinLossMark :won="m.won" /></td>
              <th scope="row" class="rh"><HeroName :hero="m.hero" /></th>
              <td class="n">{{ m.kills }} / {{ m.deaths }} / {{ m.assists }}</td>
              <td class="n x" :data-l="t('player.cols.kda')">{{ kda(m.kills, m.deaths, m.assists).toFixed(2) }}</td>
              <td class="n x" :data-l="t('player.cols.souls')"><BarValue>{{ num(m.netWorth) }}<PickBar :frac="m.netWorth / maxNw" :width="44" /></BarValue></td>
              <td class="n x hm">{{ m.lastHits }}</td>
              <td class="n x hm">{{ m.heroLevel }}</td>
              <td class="n x" :data-l="t('player.cols.duration')">{{ duration(m.durationS) }}</td>
              <td class="x hm"><RankBadge :rank="m.rank" /></td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </Panel>
</template>

<style scoped>
.go {
  cursor: pointer;
}
.go:hover > * {
  background: color-mix(in srgb, var(--brass) 7%, transparent);
}
.when {
  color: var(--brass);
  text-decoration: none;
}
.when:hover {
  color: var(--brass-hi);
  text-decoration: underline;
}
.form {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  padding: 8px 12px;
  border-bottom: 1px solid var(--line);
}
ol {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 2px;
}
</style>

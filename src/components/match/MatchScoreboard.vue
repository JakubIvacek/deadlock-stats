<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { MatchTeam } from '../../types/deadlock'
import { duration, num } from '../../utils/format'
import AvatarMark from '../AvatarMark.vue'
import BarValue from '../BarValue.vue'
import HeroName from '../HeroName.vue'
import Panel from '../Panel.vue'
import PickBar from '../PickBar.vue'
import ItemStrip from './ItemStrip.vue'
import TeamMark from './TeamMark.vue'

const props = defineProps<{ team: MatchTeam; viewerId: number | null; maxNetWorth: number }>()
const { t } = useI18n()
const headingId = computed(() => `sb-${props.team.team}`)
</script>

<template>
  <Panel>
    <div class="ph">
      <h3 :id="headingId"><TeamMark :team="team.team" /></h3>
      <span>
        <span class="tag" :class="{ win: team.won }">{{ team.won ? t('match.winnerTag') : t('match.loserTag') }}</span>
        {{ t('match.teamSub', { kills: team.kills, souls: num(team.netWorth) }) }}
      </span>
    </div>
    <div class="wide">
      <table class="t rt" style="min-width: 1180px; table-layout: fixed">
        <caption class="sr">{{ t('match.team', { letter: team.team === 0 ? 'A' : 'B' }) }}</caption>
        <thead>
          <tr>
            <th scope="col" style="width: 15%">{{ t('match.cols.player') }}</th>
            <th scope="col" style="width: 12%">{{ t('match.cols.hero') }}</th>
            <th scope="col" class="n" style="width: 8%">{{ t('match.cols.kda') }}</th>
            <th scope="col" class="n" style="width: 9%">{{ t('match.cols.souls') }}</th>
            <th scope="col" class="n" style="width: 6%">{{ t('match.cols.damage') }}</th>
            <th scope="col" class="n" style="width: 6%">{{ t('match.cols.healing') }}</th>
            <th scope="col" class="n" style="width: 4%">{{ t('match.cols.lh') }}</th>
            <th scope="col" class="n" style="width: 4%">{{ t('match.cols.denies') }}</th>
            <th scope="col" class="n" style="width: 4%">{{ t('match.cols.lvl') }}</th>
            <th scope="col">{{ t('match.cols.items') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in team.players" :key="p.slot" :class="{ me: viewerId !== null && p.accountId === viewerId }">
            <th scope="row" class="rh">
              <span class="pl">
                <AvatarMark :url="p.avatarUrl" :name="p.name || t('match.anonymous')" :size="24" />
                <RouterLink v-if="p.accountId > 0" :to="{ name: 'player', params: { accountId: p.accountId } }" :title="p.name">{{ p.name }}</RouterLink>
                <span v-else class="muted">{{ t('match.anonymous') }}</span>
                <span v-if="viewerId !== null && p.accountId === viewerId" class="sr">{{ t('match.viewed') }}</span>
              </span>
              <span v-if="p.abandonedS !== null" class="left">{{ t('match.left', { time: duration(p.abandonedS) }) }}</span>
            </th>
            <td class="hc">
              <HeroName v-if="p.hero" :hero="p.hero" />
              <span v-else class="muted">{{ t('match.unknownHero', { id: p.heroId }) }}</span>
            </td>
            <td class="n">{{ p.kills }} / {{ p.deaths }} / {{ p.assists }}</td>
            <td class="n x" :data-l="t('match.cols.souls')"><BarValue>{{ num(p.netWorth) }}<PickBar :frac="p.netWorth / maxNetWorth" :width="44" /></BarValue></td>
            <td class="n x" :data-l="t('match.cols.damage')">{{ p.damage === null ? '-' : num(p.damage) }}</td>
            <td class="n x" :data-l="t('match.cols.healing')">{{ p.healing === null ? '-' : num(p.healing) }}</td>
            <td class="n x" :data-l="t('match.cols.lh')">{{ p.lastHits }}</td>
            <td class="n x" :data-l="t('match.cols.denies')">{{ p.denies }}</td>
            <td class="n x" :data-l="t('match.cols.lvl')">{{ p.level }}</td>
            <td class="x fullrow ic"><ItemStrip :items="p.items" /></td>
          </tr>
        </tbody>
      </table>
    </div>
  </Panel>
</template>

<style scoped>
.tag {
  display: inline-block;
  padding: 1px 6px;
  margin-right: 6px;
  border: 1px solid var(--line);
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
.tag.win {
  border-color: var(--brass);
  color: var(--brass);
}
.pl {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.pl a {
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 180px;
}
tr.me > * {
  background: var(--panel2);
}
tr.me > :first-child {
  box-shadow: inset 3px 0 0 var(--brass);
}
.ic {
  white-space: normal;
}
.left {
  display: block;
  margin: 2px 0 0 32px;
  font-size: 12px;
  color: var(--muted);
}
@container pg (max-width: 639px) {
  .pl a {
    max-width: 130px;
  }
  tr.me {
    background: var(--panel2);
    box-shadow: inset 3px 0 0 var(--brass);
  }
  tr.me > :first-child {
    box-shadow: none;
  }
  .ic::before {
    content: none !important;
  }
}
</style>

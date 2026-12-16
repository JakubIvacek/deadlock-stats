<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { MatchEvent } from '../../types/deadlock'
import { duration } from '../../utils/format'
import EmptyState from '../EmptyState.vue'
import Panel from '../Panel.vue'
import TeamMark from './TeamMark.vue'

defineProps<{ events: MatchEvent[] }>()
const { t } = useI18n()

/** Kinds come from the protobuf ECitadelTeamObjective; an id outside it stays generic. */
const label = (e: MatchEvent) => (e.kind === 'objective' ? t('match.events.objective', { id: e.objectiveId }) : t(`match.events.${e.kind}`))
</script>

<template>
  <Panel :title="t('match.events.title')" :sub="t('match.events.note')">
    <EmptyState v-if="!events.length" :title="t('match.events.none')" />
    <table v-else class="t">
      <caption class="sr">{{ t('match.events.caption') }}</caption>
      <thead>
        <tr>
          <th scope="col" class="n" style="width: 18%">{{ t('match.events.time') }}</th>
          <th scope="col" style="width: 30%">{{ t('match.events.team') }}</th>
          <th scope="col">{{ t('match.events.event') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(e, i) in events" :key="i">
          <th scope="row" class="rh n m">{{ duration(e.timeS) }}</th>
          <td><TeamMark :team="e.team" /></td>
          <td class="wrap">{{ label(e) }}</td>
        </tr>
      </tbody>
    </table>
  </Panel>
</template>

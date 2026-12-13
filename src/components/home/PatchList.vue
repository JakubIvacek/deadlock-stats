<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { Patch } from '../../types/deadlock'
import { isoDate } from '../../utils/format'
import Panel from '../Panel.vue'

defineProps<{ patches: Patch[] }>()
const { t } = useI18n()
</script>

<template>
  <Panel>
    <table class="t">
      <caption class="sr">{{ t('home.patchesCaption') }}</caption>
      <thead>
        <tr>
          <th scope="col" style="width: 60%">{{ t('home.update') }}</th>
          <th scope="col" class="n" style="width: 40%">{{ t('home.date') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="p in patches" :key="p.url">
          <th scope="row" class="rh wrap"><a :href="p.url" rel="noopener">{{ p.title }}</a></th>
          <td class="n">{{ isoDate(p.date) }}</td>
        </tr>
      </tbody>
    </table>
  </Panel>
</template>

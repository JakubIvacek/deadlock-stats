import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { getHeroPage } from '../api'
import { useAsync } from './useAsync'

/** Loads the hero page payload for the current :slug route param (null data + no error = unknown hero). */
export function useHeroPage() {
  const route = useRoute()
  const slug = computed(() => String(route.params.slug ?? ''))
  const state = useAsync(() => getHeroPage(slug.value))
  const missing = computed(() => !state.loading.value && !state.error.value && state.data.value === null)
  return { ...state, slug, missing }
}

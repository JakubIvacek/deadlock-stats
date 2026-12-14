import { ref } from 'vue'

/** Id of the one open tooltip, shared by every TooltipShell instance (only one is open at a time). */
export const openTooltipId = ref<symbol | null>(null)

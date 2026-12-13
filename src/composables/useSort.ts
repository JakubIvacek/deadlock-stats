import { computed, ref, type Ref } from 'vue'

export type SortDir = 'asc' | 'desc'

export interface SortColumn<T> {
  key: string
  /** Value to compare. Strings compare alphabetically, numbers numerically. */
  value: (row: T) => number | string
  /** Direction used the first time the column is chosen. */
  firstDir?: SortDir
}

/** Client-side sorting with a stable result and ARIA state for headers. */
export function useSort<T>(rows: Ref<readonly T[]>, columns: SortColumn<T>[], initialKey: string, initialDir: SortDir = 'desc') {
  const key = ref(initialKey)
  const dir = ref<SortDir>(initialDir)

  const sorted = computed(() => {
    const col = columns.find((c) => c.key === key.value)
    if (!col) return [...rows.value]
    const sign = dir.value === 'asc' ? 1 : -1
    return rows.value
      .map((row, i) => ({ row, i }))
      .sort((a, b) => {
        const va = col.value(a.row)
        const vb = col.value(b.row)
        const cmp = typeof va === 'string' && typeof vb === 'string' ? va.localeCompare(vb) : Number(va) - Number(vb)
        return cmp * sign || a.i - b.i
      })
      .map((x) => x.row)
  })

  function setSort(next: string) {
    if (key.value === next) {
      dir.value = dir.value === 'asc' ? 'desc' : 'asc'
      return
    }
    key.value = next
    dir.value = columns.find((c) => c.key === next)?.firstDir ?? 'desc'
  }

  function toggleDir() {
    dir.value = dir.value === 'asc' ? 'desc' : 'asc'
  }

  function ariaSort(k: string): 'ascending' | 'descending' | undefined {
    if (key.value !== k) return undefined
    return dir.value === 'asc' ? 'ascending' : 'descending'
  }

  return { key, dir, sorted, setSort, toggleDir, ariaSort }
}

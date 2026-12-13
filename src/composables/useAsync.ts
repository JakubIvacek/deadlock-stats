import { ref, watchEffect, type Ref } from 'vue'
import { ApiError } from '../types/deadlock'

export interface AsyncError {
  message: string
  status: number | null
  retryAfterS: number | null
}

/** Bumped whenever any useAsync load succeeds: lets shell parts (the header) retry after the API recovers. */
export const loadSuccessTick = ref(0)

/**
 * Runs an async loader and exposes data/loading/error. The loader runs inside
 * watchEffect, so reactive inputs (route params) re-trigger it. A slow older
 * run never overwrites a newer one. `reload()` re-runs the same loader.
 */
export function useAsync<T>(loader: () => Promise<T>) {
  const data = ref<T | null>(null) as Ref<T | null>
  const loading = ref(true)
  const error = ref<AsyncError | null>(null)
  const nonce = ref(0)
  let seq = 0

  watchEffect(async () => {
    void nonce.value
    const run = ++seq
    loading.value = true
    error.value = null
    data.value = null
    try {
      const result = await loader()
      if (run === seq) data.value = result
      loadSuccessTick.value++
    } catch (e) {
      if (run !== seq) return
      error.value =
        e instanceof ApiError
          ? { message: e.message, status: e.status, retryAfterS: e.retryAfterS }
          : { message: e instanceof Error ? e.message : String(e), status: null, retryAfterS: null }
    } finally {
      if (run === seq) loading.value = false
    }
  })

  function reload() {
    nonce.value++
  }

  return { data, loading, error, reload }
}

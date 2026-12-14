import { ref } from 'vue'
import { useRouter } from 'vue-router'

const MAX_ACCOUNT_ID = 0xffffffff

/** 32-bit account ids only; larger numbers are SteamID64 and go through search. */
export function isAccountId(q: string): boolean {
  if (!/^\d{1,10}$/.test(q)) return false
  const n = Number(q)
  return n > 0 && n <= MAX_ACCOUNT_ID
}

/** Shared submit logic of the header box and the home / players search fields. */
export function usePlayerSearch() {
  const router = useRouter()
  const query = ref('')

  function submit() {
    const q = query.value.trim()
    if (!q) return
    if (isAccountId(q)) router.push({ name: 'player', params: { accountId: q } })
    else router.push({ name: 'search', query: { q } })
  }

  return { query, submit }
}

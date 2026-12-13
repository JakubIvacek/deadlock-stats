<script setup lang="ts">
import { useI18n } from 'vue-i18n'

defineProps<{ title?: string; body?: string }>()
const { t } = useI18n()
</script>

<template>
  <section class="nf p" aria-labelledby="nf-h">
    <p class="code m" aria-hidden="true">404</p>
    <h1 id="nf-h" class="d">{{ title ?? t('notFound.title') }}</h1>
    <p>{{ body ?? t('notFound.body') }}</p>
    <RouterLink class="btn" to="/">{{ t('notFound.home') }}</RouterLink>
  </section>
</template>

<style scoped>
.nf {
  align-items: flex-start;
  gap: 10px;
  padding: 36px 28px;
}
.code {
  font-size: 14px;
  letter-spacing: 0.2em;
  color: var(--muted);
}
h1 {
  font-size: 40px;
  line-height: 1.1;
  color: var(--brass);
}
.btn {
  margin-top: 8px;
}
</style>

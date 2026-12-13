<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import AppHeader from './components/AppHeader.vue'
import AppFooter from './components/AppFooter.vue'

const { t } = useI18n()
</script>

<template>
  <div class="app">
    <a href="#main" class="skip">{{ t('nav.skip') }}</a>
    <AppHeader />
    <main id="main" class="page">
      <RouterView />
    </main>
    <AppFooter />
  </div>
</template>

<style>
.app {
  container: pg / inline-size;
  min-height: 100dvh;
  display: flex;
  flex-direction: column;
}
.page {
  flex: 1;
  width: 100%;
  max-width: var(--page-max);
  margin: 0 auto;
  padding: 20px var(--page-pad) 0;
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.skip {
  position: absolute;
  left: -9999px;
  top: 8px;
  z-index: 10;
  padding: 10px 14px;
  background: var(--brass);
  color: var(--pg);
}
.skip:focus {
  left: 8px;
}
@media (max-width: 639px) {
  :root {
    --page-pad: 14px;
  }
}
</style>

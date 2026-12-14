<script setup lang="ts">
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
const year = new Date().getFullYear()
</script>

<template>
  <footer class="ft">
    <div class="in">
      <i18n-t keypath="footer.disclaimer" tag="p" class="note disc">
        <template #link>
          <a href="https://deadlock-api.com" target="_blank" rel="noopener">deadlock-api.com</a>
        </template>
      </i18n-t>
      <nav class="links" :aria-label="t('footer.navLabel')">
        <RouterLink to="/terms">{{ t('footer.terms') }}</RouterLink>
        <RouterLink to="/privacy">{{ t('footer.privacy') }}</RouterLink>
        <a href="https://github.com/JakubIvacek/deadlock-stats" target="_blank" rel="noopener">{{ t('footer.github') }}</a>
      </nav>
      <span class="note m copy">© {{ year }} byKeno</span>
    </div>
  </footer>
</template>

<style scoped>
.ft {
  border-top: 1px solid var(--rule);
  margin-top: 24px;
}
.in {
  max-width: var(--page-max);
  margin: 0 auto;
  padding: 10px var(--page-pad) 14px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 2px 24px;
}
.disc {
  flex: 1 1 280px;
  line-height: 1.5;
}
.links {
  display: flex;
  flex-wrap: wrap;
  gap: 0 20px;
}
.links a,
.disc a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  font-size: 13px;
}
.disc a {
  min-height: 24px;
  font-size: inherit;
}
.copy {
  white-space: nowrap;
}
</style>

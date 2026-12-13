<script setup lang="ts">
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
</script>

<template>
  <footer class="ft">
    <div class="in note">
      <p>{{ t('footer.disclaimer') }} <a href="https://deadlock-api.com" rel="noopener">deadlock-api.com</a></p>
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
  padding: 14px var(--page-pad) 20px;
}
a {
  display: inline-flex;
  align-items: center;
  min-height: 24px;
}
</style>

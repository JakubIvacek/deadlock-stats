<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import LegalTabs from '../components/LegalTabs.vue'
import Panel from '../components/Panel.vue'

const { t } = useI18n()
</script>

<template>
  <div class="legal stack">
    <LegalTabs />
    <header class="hd">
      <h1 class="d">{{ t('terms.title') }}</h1>
      <p class="note m">{{ t('legal.effective', { date: t('legal.date') }) }}</p>
    </header>

    <Panel>
      <div class="body">
        <section>
          <h2>{{ t('terms.whatTitle') }}</h2>
          <p>{{ t('terms.whatBody') }}</p>
        </section>
        <section>
          <h2>{{ t('terms.dataTitle') }}</h2>
          <i18n-t keypath="terms.dataBody" tag="p">
            <template #api>
              <a href="https://deadlock-api.com" target="_blank" rel="noopener">deadlock-api.com</a>
            </template>
          </i18n-t>
        </section>
        <section>
          <h2>{{ t('terms.warrantyTitle') }}</h2>
          <p>{{ t('terms.warrantyBody') }}</p>
        </section>
        <section>
          <h2>{{ t('terms.contactTitle') }}</h2>
          <i18n-t keypath="terms.contactBody" tag="p">
            <template #github>
              <a href="https://github.com/JakubIvacek/deadlock-stats" target="_blank" rel="noopener">GitHub</a>
            </template>
          </i18n-t>
        </section>
      </div>
    </Panel>
  </div>
</template>

<style scoped>
.legal {
  max-width: 760px;
  width: 100%;
  margin: 0 auto;
}
.hd {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
h1 {
  font-size: 32px;
  line-height: 1.15;
  color: var(--brass);
}
.body {
  padding: 8px 20px 20px;
}
section {
  margin-top: 16px;
}
h2 {
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  margin-bottom: 6px;
}
p,
li {
  color: var(--muted);
  line-height: 1.65;
}
p + p {
  margin-top: 8px;
}
ul {
  margin: 6px 0;
  padding-left: 20px;
}
code {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--text);
}
a {
  text-decoration: underline;
  text-underline-offset: 2px;
}
@media (max-width: 639px) {
  h1 {
    font-size: 26px;
  }
  .body {
    padding: 4px 14px 16px;
  }
}
</style>

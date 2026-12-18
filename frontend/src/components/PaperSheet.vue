<script setup>
defineProps({
  code: { type: String, default: 'PDF' },
  title: { type: String, required: true },
  stamp: { type: String, default: 'DONE' },
  tab: { type: String, default: 'SHEET' },
  footer: { type: String, default: '01 / 29' },
  lines: { type: Array, default: () => ['72%', '58%', '80%', '46%'] },
  duration: { type: String, default: '7s' },
  delay: { type: String, default: '0s' },
})
</script>

<template>
  <div class="paper-sheet" data-kinetic aria-hidden="true">
    <div class="sheet-float" :style="{ '--float-duration': duration, '--float-delay': delay }">
      <span v-if="tab" class="sheet-tab">{{ tab }}</span>
      <div class="sheet-head">
        <span class="sheet-mark">{{ code }}</span>
        <span class="sheet-title">{{ title }}</span>
      </div>
      <div class="sheet-lines">
        <span
          v-for="(width, index) in lines"
          :key="index"
          :class="{ 'accent-line': index === 0 }"
          :style="{ '--w': width }"
        />
      </div>
      <div class="sheet-stamp">{{ stamp }}</div>
      <div class="sheet-footer"><span>{{ footer }}</span><i /></div>
    </div>
  </div>
</template>

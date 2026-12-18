<script setup>
import { RouterLink } from 'vue-router'
import { ArrowRight } from 'lucide-vue-next'

defineProps({
  tool: { type: Object, required: true },
  index: { type: Number, default: 0 },
})
</script>

<template>
  <RouterLink
    :to="`/tool/${tool.slug}`"
    class="tool-row group flex items-center gap-3 py-3.5"
    :style="{ '--reveal-delay': `${Math.min(index, 7) * 45}ms` }"
  >
    <span class="tool-icon grid h-8 w-8 shrink-0 place-items-center rounded-md border border-border bg-surface text-muted">
      <component :is="tool.icon" :size="15" :stroke-width="1.8" />
    </span>
    <span class="tool-copy min-w-0 flex-1">
      <span class="block text-[13px] font-medium text-content transition-colors group-hover:text-accent">{{ tool.name }}</span>
      <span class="mt-0.5 block truncate text-[11px] text-muted">{{ tool.desc }}</span>
    </span>
    <ArrowRight :size="14" class="tool-arrow shrink-0 text-muted" />
  </RouterLink>
</template>

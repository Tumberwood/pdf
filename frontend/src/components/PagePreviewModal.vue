<script setup>
import { computed, ref } from 'vue'
import { X, Check, CheckCheck, RotateCcw, LoaderCircle } from 'lucide-vue-next'

const props = defineProps({
  file: { type: Object, required: true },
  preview: { type: Object, default: null },
  pageUrl: { type: Function, required: true },
  selected: { type: Array, default: () => [] },
  selectable: { type: Boolean, default: true },
  loading: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'apply'])

const activePage = ref(1)
const draft = ref([...props.selected])
const pages = computed(() => Array.from({ length: props.preview?.page_count || 0 }, (_, i) => i + 1))

function toggle(page) {
  if (!props.selectable) return
  const index = draft.value.indexOf(page)
  if (index >= 0) draft.value = draft.value.filter((item) => item !== page)
  else draft.value = [...draft.value, page].sort((a, b) => a - b)
}

function selectAll() {
  draft.value = [...pages.value]
}
</script>

<template>
  <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-3 sm:p-6" @click.self="emit('close')">
    <div class="flex h-[min(90vh,820px)] w-full max-w-5xl flex-col overflow-hidden rounded-lg border border-border bg-surface shadow-pop">
      <div class="flex items-center justify-between gap-3 border-b border-border px-4 py-3">
        <div class="min-w-0">
          <h2 class="truncate text-[13px] font-semibold">{{ file.name }}</h2>
          <p class="text-[11px] text-muted">{{ preview?.page_count || 0 }} halaman · Klik halaman untuk {{ selectable ? 'memilih' : 'melihat' }}</p>
        </div>
        <button type="button" class="icon-btn" aria-label="Tutup pratinjau" @click="emit('close')"><X :size="17" /></button>
      </div>

      <div v-if="loading || !preview" class="grid flex-1 place-items-center">
        <div class="flex items-center gap-2 text-[13px] text-muted"><LoaderCircle :size="16" class="animate-spin" /> Menyiapkan pratinjau...</div>
      </div>

      <div v-else class="flex min-h-0 flex-1 flex-col md:flex-row">
        <div class="flex min-h-0 flex-1 items-center justify-center overflow-auto bg-surface-2 p-4">
          <img
            :src="pageUrl(preview.id, activePage, false)"
            :alt="`Halaman ${activePage}`"
            class="max-h-full rounded-sm bg-white shadow-pop"
          />
        </div>
        <div class="flex max-h-48 w-full flex-col border-t border-border md:max-h-none md:w-52 md:border-l md:border-t-0">
          <div class="grid flex-1 grid-cols-4 gap-2 overflow-auto p-3 md:grid-cols-2 md:content-start">
            <button
              v-for="page in pages"
              :key="page"
              type="button"
              class="group relative overflow-hidden rounded-sm border-2 text-left transition-colors"
              :class="[
                page === activePage ? 'border-accent' : 'border-transparent hover:border-border-strong',
                selectable && !draft.includes(page) ? 'opacity-45' : '',
              ]"
              @click="activePage = page; toggle(page)"
            >
              <img :src="pageUrl(preview.id, page, true)" :alt="`Halaman ${page}`" loading="lazy" class="w-full bg-white" />
              <span class="absolute bottom-1 left-1 rounded-sm bg-black/70 px-1.5 text-[10px] font-semibold text-white">{{ page }}</span>
              <span v-if="selectable && draft.includes(page)" class="absolute right-1 top-1 grid h-4 w-4 place-items-center rounded-full bg-accent text-on-accent"><Check :size="10" :stroke-width="3" /></span>
            </button>
          </div>
          <div v-if="selectable" class="flex gap-1 border-t border-border p-2">
            <button type="button" class="btn-ghost flex-1 !px-1 !text-[11px]" @click="selectAll"><CheckCheck :size="12" /> Semua</button>
            <button type="button" class="btn-ghost flex-1 !px-1 !text-[11px]" @click="draft = []"><RotateCcw :size="12" /> Kosongkan</button>
          </div>
        </div>
      </div>

      <div class="flex items-center justify-between gap-3 border-t border-border px-4 py-3">
        <p v-if="selectable" class="text-[11px] text-muted">{{ draft.length }} dari {{ preview?.page_count || 0 }} halaman dipilih</p>
        <p v-else class="text-[11px] text-muted">Mode pratinjau</p>
        <div class="flex gap-2">
          <button type="button" class="btn-secondary !px-3 !py-2" @click="emit('close')">Tutup</button>
          <button v-if="selectable" type="button" class="btn-primary !px-3 !py-2" @click="emit('apply', [...draft])">Gunakan pilihan</button>
        </div>
      </div>
    </div>
  </div>
</template>

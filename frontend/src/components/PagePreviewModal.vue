<script setup>
import { computed, ref, watch } from 'vue'
import { X, Check, CheckCheck, RotateCcw, LoaderCircle, GripVertical, ArrowLeft, ArrowRight } from 'lucide-vue-next'

const props = defineProps({
  file: { type: Object, required: true },
  preview: { type: Object, default: null },
  pageUrl: { type: Function, required: true },
  selected: { type: Array, default: () => [] },
  selectable: { type: Boolean, default: true },
  loading: { type: Boolean, default: false },
  reorderable: { type: Boolean, default: false },
  order: { type: String, default: '' },
  selectionLabel: { type: String, default: 'dipilih' },
  selectionHint: { type: String, default: '' },
})
const emit = defineEmits(['close', 'apply', 'apply-order'])

const activePage = ref(1)
const draft = ref([...props.selected])
const draftOrder = ref([])
const dragging = ref(null)
const pages = computed(() => Array.from({ length: props.preview?.page_count || 0 }, (_, i) => i + 1))

function parseOrder(raw) {
  const total = pages.value.length
  const parsed = String(raw || '')
    .replace(/;/g, ',')
    .split(',')
    .map((value) => Number.parseInt(value.trim(), 10))
  const valid = parsed.length === total
    && parsed.every((page) => Number.isInteger(page) && page >= 1 && page <= total)
    && new Set(parsed).size === total
  return valid ? parsed : [...pages.value]
}

function initDraft() {
  draft.value = [...props.selected]
  draftOrder.value = parseOrder(props.order)
  activePage.value = draftOrder.value[0] || 1
}

watch([() => props.preview, () => props.order], initDraft, { immediate: true })

function toggle(page) {
  if (!props.selectable) return
  const index = draft.value.indexOf(page)
  if (index >= 0) draft.value = draft.value.filter((item) => item !== page)
  else draft.value = [...draft.value, page].sort((a, b) => a - b)
}

function selectAll() {
  draft.value = [...pages.value]
}

function selectPage(page) {
  activePage.value = page
  if (!props.reorderable) toggle(page)
}

function resetOrder() {
  draftOrder.value = [...pages.value]
  activePage.value = draftOrder.value[0] || 1
}

function moveActive(offset) {
  const from = draftOrder.value.indexOf(activePage.value)
  const to = from + offset
  if (from < 0 || to < 0 || to >= draftOrder.value.length) return
  movePage(from, to)
}

function movePage(from, to) {
  if (from === to || from < 0 || to < 0) return
  const next = [...draftOrder.value]
  const [moved] = next.splice(from, 1)
  next.splice(to, 0, moved)
  draftOrder.value = next
  activePage.value = moved
}

function onDragStart(event, index) {
  dragging.value = index
  event.dataTransfer.effectAllowed = 'move'
  event.dataTransfer.setData('text/plain', String(index))
}

function onDragOver(event) {
  if (dragging.value === null) return
  event.preventDefault()
  event.dataTransfer.dropEffect = 'move'
}

function onDrop(event, index) {
  event.preventDefault()
  if (dragging.value !== null) movePage(dragging.value, index)
  dragging.value = null
}
</script>

<template>
  <div class="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-3 sm:p-6" @click.self="emit('close')">
    <div class="flex h-[min(90vh,820px)] w-full max-w-5xl flex-col overflow-hidden rounded-lg border border-border bg-surface shadow-pop">
      <div class="flex items-center justify-between gap-3 border-b border-border px-4 py-3">
        <div class="min-w-0">
          <h2 class="truncate text-[13px] font-semibold">{{ file.name }}</h2>
          <p class="text-[11px] text-muted">
            {{ preview?.page_count || 0 }} halaman · {{ reorderable ? 'Tarik kartu untuk mengubah urutan' : `Klik halaman untuk ${selectable ? 'memilih' : 'melihat'}` }}
          </p>
          <p v-if="selectionHint && selectable" class="mt-1 text-[10px] text-accent">{{ selectionHint }}</p>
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
          <div class="grid flex-1 grid-cols-4 gap-2 overflow-auto p-3 md:grid-cols-2 md:content-start" :class="reorderable ? 'select-none' : ''">
            <button
              v-for="(item, index) in reorderable ? draftOrder : pages"
              :key="item"
              type="button"
              :draggable="reorderable"
              class="group relative overflow-hidden rounded-sm border-2 text-left transition-colors"
              :class="[
                item === activePage ? 'border-accent' : 'border-transparent hover:border-border-strong',
                selectable && !draft.includes(item) ? 'opacity-45' : '',
                dragging === index ? 'opacity-30' : '',
                reorderable ? 'cursor-grab active:cursor-grabbing' : '',
              ]"
              @click="selectPage(item)"
              @dragstart="onDragStart($event, index)"
              @dragover="onDragOver($event)"
              @drop="onDrop($event, index)"
              @dragend="dragging = null"
            >
              <img :src="pageUrl(preview.id, item, true)" :alt="`Halaman ${item}`" loading="lazy" class="pointer-events-none w-full bg-white" />
              <span v-if="reorderable" class="absolute left-1 top-1 grid h-5 min-w-5 place-items-center rounded-sm bg-accent px-1 text-[10px] font-semibold text-on-accent">{{ index + 1 }}</span>
              <span class="absolute bottom-1 left-1 rounded-sm bg-black/70 px-1.5 text-[10px] font-semibold text-white">{{ reorderable ? `Hal ${item}` : item }}</span>
              <GripVertical v-if="reorderable" :size="12" class="absolute right-1 top-1 text-white drop-shadow" />
              <span v-if="!reorderable && selectable && draft.includes(item)" class="absolute right-1 top-1 grid h-4 w-4 place-items-center rounded-full bg-accent text-on-accent"><Check :size="10" :stroke-width="3" /></span>
            </button>
          </div>
          <div v-if="reorderable" class="flex items-center gap-1 border-t border-border p-2">
            <button type="button" class="btn-ghost flex-1 !px-1 !text-[11px]" @click="resetOrder"><RotateCcw :size="12" /> Urutan awal</button>
            <button type="button" class="btn-ghost !px-2 !py-1.5" title="Geser halaman aktif ke kiri" @click="moveActive(-1)"><ArrowLeft :size="13" /></button>
            <button type="button" class="btn-ghost !px-2 !py-1.5" title="Geser halaman aktif ke kanan" @click="moveActive(1)"><ArrowRight :size="13" /></button>
          </div>
          <div v-else-if="selectable" class="flex gap-1 border-t border-border p-2">
            <button type="button" class="btn-ghost flex-1 !px-1 !text-[11px]" @click="selectAll"><CheckCheck :size="12" /> Semua</button>
            <button type="button" class="btn-ghost flex-1 !px-1 !text-[11px]" @click="draft = []"><RotateCcw :size="12" /> Kosongkan</button>
          </div>
        </div>
      </div>

      <div class="flex items-center justify-between gap-3 border-t border-border px-4 py-3">
        <p v-if="reorderable" class="min-w-0 truncate text-[11px] text-muted">
          Urutan: <span class="font-mono text-content">{{ draftOrder.join(', ') || '-' }}</span>
        </p>
        <p v-else-if="selectable" class="text-[11px] text-muted">{{ draft.length }} dari {{ preview?.page_count || 0 }} halaman {{ selectionLabel }}</p>
        <p v-else class="text-[11px] text-muted">Mode pratinjau</p>
        <div class="flex shrink-0 gap-2">
          <button type="button" class="btn-secondary !px-3 !py-2" @click="emit('close')">Tutup</button>
          <button v-if="reorderable" type="button" class="btn-primary !px-3 !py-2" @click="emit('apply-order', draftOrder.join(','))"><Check :size="14" /> Gunakan urutan</button>
          <button v-else-if="selectable" type="button" class="btn-primary !px-3 !py-2" @click="emit('apply', [...draft])">Gunakan pilihan</button>
        </div>
      </div>
    </div>
  </div>
</template>

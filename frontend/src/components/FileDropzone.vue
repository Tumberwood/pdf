<script setup>
import { ref } from 'vue'
import { UploadCloud, X, FileText, FileImage, FileSpreadsheet, Presentation, FileType2, Eye } from 'lucide-vue-next'
import { formatBytes } from '../composables/useApi'

const props = defineProps({
  files: { type: Array, required: true },
  accept: { type: String, default: '.pdf' },
  multiple: { type: Boolean, default: true },
  maxFiles: { type: Number, default: 20 },
  compact: { type: Boolean, default: false },
})
const emit = defineEmits(['update:files', 'preview'])

const dragging = ref(false)
const input = ref(null)

function iconFor(name) {
  const ext = name.split('.').pop()?.toLowerCase()
  if (['jpg', 'jpeg', 'png', 'webp', 'bmp', 'tif', 'tiff'].includes(ext)) return FileImage
  if (['xls', 'xlsx'].includes(ext)) return FileSpreadsheet
  if (['ppt', 'pptx'].includes(ext)) return Presentation
  if (['doc', 'docx', 'html', 'htm', 'txt'].includes(ext)) return FileType2
  return FileText
}

function addFiles(list) {
  const incoming = Array.from(list || [])
  const accepted = props.accept.split(',').map((item) => item.trim().toLowerCase())
  const valid = incoming.filter((file) => {
    const ext = `.${file.name.split('.').pop()?.toLowerCase()}`
    return accepted.includes(ext) || 
      accepted.includes(ext.replace('.jpg', '.jpeg'))
  })
  let next = [...props.files, ...valid]
  if (!props.multiple) next = next.slice(-1)
  else next = next.slice(0, props.maxFiles)
  emit('update:files', next)
}

function onDrop(event) {
  dragging.value = false
  addFiles(event.dataTransfer.files)
}

function onSelect(event) {
  addFiles(event.target.files)
  event.target.value = ''
}

function remove(index) {
  emit('update:files', props.files.filter((_, i) => i !== index))
}
</script>

<template>
  <div>
    <div
      class="group flex cursor-pointer flex-col items-center justify-center rounded-lg border border-dashed text-center transition-colors"
      :class="[
        dragging ? 'border-accent bg-accent/[0.04]' : 'border-border-strong bg-surface-2/40 hover:border-accent/60',
        compact ? 'px-4 py-6' : 'px-4 py-9',
      ]"
      role="button"
      tabindex="0"
      @click="input?.click()"
      @keydown.enter.prevent="input?.click()"
      @dragover.prevent="dragging = true"
      @dragleave.prevent="dragging = false"
      @drop.prevent="onDrop"
    >
      <input ref="input" type="file" class="hidden" :accept="accept" :multiple="multiple" @change="onSelect" />
      <span class="grid h-9 w-9 place-items-center rounded-md border border-border bg-surface text-muted transition-colors group-hover:text-accent">
        <UploadCloud :size="17" :stroke-width="1.8" />
      </span>
      <p class="mt-3 text-[13px] font-medium">Tarik file ke sini atau <span class="text-accent">pilih file</span></p>
      <p class="mt-1 text-[11px] text-muted">{{ accept.replaceAll('.', '').toUpperCase() }} · Maksimal {{ maxFiles }} file · 60 MB per file</p>
      <p v-if="!multiple" class="mt-0.5 text-[11px] text-muted">Satu file per proses</p>
    </div>

    <TransitionGroup v-if="files.length" name="fade" tag="div" class="mt-3 divide-y divide-border rounded-lg border border-border">
      <div
        v-for="(file, index) in files"
        :key="`${file.name}-${index}-${file.size}`"
        class="flex items-center gap-3 px-3 py-2.5"
      >
        <span class="grid h-7 w-7 shrink-0 place-items-center rounded-md border border-border bg-surface-2 text-muted">
          <component :is="iconFor(file.name)" :size="14" />
        </span>
        <div class="min-w-0 flex-1">
          <p class="truncate text-[12px] font-medium">{{ file.name }}</p>
          <p class="text-[10px] text-muted">{{ formatBytes(file.size) }}</p>
        </div>
        <button
          v-if="file.name.toLowerCase().endsWith('.pdf')"
          type="button"
          class="icon-btn !h-7 !w-7"
          title="Pratinjau"
          @click="emit('preview', file, index)"
        >
          <Eye :size="14" />
        </button>
        <button type="button" class="icon-btn !h-7 !w-7" title="Hapus file" @click="remove(index)">
          <X :size="14" />
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

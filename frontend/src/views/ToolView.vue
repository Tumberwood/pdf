<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import {
  Check, CircleAlert, Download, Eye, LoaderCircle,
  RotateCcw, ShieldCheck, UploadCloud,
} from 'lucide-vue-next'
import { findTool } from '../data/tools'
import FileDropzone from '../components/FileDropzone.vue'
import PagePreviewModal from '../components/PagePreviewModal.vue'
import { formatBytes, useJobApi } from '../composables/useApi'

const route = useRoute()
const tool = computed(() => findTool(route.params.slug))
const { loading, error, createJob, createPreview, pageUrl } = useJobApi()

const files = ref([])
const options = reactive({})
const selectedPages = ref([])
const perFilePages = reactive({})
const previewState = reactive({ open: false, loading: false, data: null, file: null, index: -1 })
const result = ref(null)
const progress = ref(0)
const progressMessage = ref('')
const processError = ref('')

const needsSelection = computed(() => Boolean(tool.value?.needsPages || tool.value?.perFilePages))
const isOrganize = computed(() => tool.value?.slug === 'organize')
const isCompress = computed(() => tool.value?.slug === 'compress')
const isRemove = computed(() => tool.value?.slug === 'remove')
const isUnlock = computed(() => tool.value?.slug === 'unlock')
const isSign = computed(() => tool.value?.slug === 'sign')
const sourceFile = computed(() => files.value[0] || null)
const sourceKb = computed(() => (sourceFile.value?.size || 0) / 1024)
const resultKb = computed(() => (result.value?.output?.size || 0) / 1024)
const resultUrl = ref('')
const resultPreviewError = ref('')

const signPreview = ref(null)
const signPage = ref(1)
const signStage = ref(null)
const signPlacement = ref({ x: 0.62, y: 0.82, w: 0.28, h: 0.1 })
const signDrag = ref(null)
const signImageNatural = ref({ w: 1, h: 1 })

const signPad = ref(null)
const signPadDrawing = ref(false)
const signPadHasInk = ref(false)
const signPadDirty = ref(false)
const signSource = ref('draw') // 'draw' | 'upload'
const signColors = ['#1e3a8a', '#111827', '#0f766e', '#b91c1c', '#7c3aed']

const signBoxStyle = computed(() => ({
  left: `${signPlacement.value.x * 100}%`,
  top: `${signPlacement.value.y * 100}%`,
  width: `${signPlacement.value.w * 100}%`,
  height: `${signPlacement.value.h * 100}%`,
}))
const hasSignatureContent = computed(() => Boolean((options.text || '').trim() || options.imageData))

function syncSignPlacement() {
  if (!isSign.value) return
  options.placement = JSON.stringify({ page: signPage.value, ...signPlacement.value })
}

async function ensureSignPreview() {
  if (!isSign.value || !files.value[0]) return
  if (signPreview.value) return
  try {
    signPreview.value = await createPreview(files.value[0])
    signPage.value = 1
    syncSignPlacement()
  } catch (err) {
    processError.value = err.message
  }
}

function signPoint(event) {
  const rect = signStage.value?.getBoundingClientRect()
  if (!rect) return null
  return { x: (event.clientX - rect.left) / rect.width, y: (event.clientY - rect.top) / rect.height }
}

function startSignDrag(event, mode = 'move') {
  if (!signStage.value) return
  event.preventDefault()
  const p = signPoint(event)
  if (!p) return
  signDrag.value = { mode, startX: p.x, startY: p.y, orig: { ...signPlacement.value } }
  event.currentTarget.setPointerCapture?.(event.pointerId)
}

function onSignMove(event) {
  if (!signDrag.value) return
  const p = signPoint(event)
  if (!p) return
  const dx = p.x - signDrag.value.startX
  const dy = p.y - signDrag.value.startY
  const o = signDrag.value.orig
  if (signDrag.value.mode === 'resize') {
    const w = Math.max(0.06, Math.min(1 - o.x, o.w + dx))
    const h = Math.max(0.04, Math.min(1 - o.y, o.h + dy))
    signPlacement.value = { ...o, w, h }
  } else {
    const x = Math.max(0, Math.min(1 - o.w, o.x + dx))
    const y = Math.max(0, Math.min(1 - o.h, o.y + dy))
    signPlacement.value = { ...o, x, y }
  }
  syncSignPlacement()
}

function endSignDrag() {
  signDrag.value = null
}

function resetSignPlacement() {
  signPlacement.value = { x: 0.62, y: 0.82, w: 0.28, h: 0.1 }
  syncSignPlacement()
}

function setupSignPad(clear = false) {
  const canvas = signPad.value
  if (!canvas) return
  const ratio = window.devicePixelRatio || 1
  const rect = canvas.getBoundingClientRect()
  const width = Math.max(280, Math.floor(rect.width || 520))
  const height = 180
  const nextW = Math.floor(width * ratio)
  const nextH = Math.floor(height * ratio)
  if (canvas.width !== nextW || canvas.height !== nextH) {
    canvas.width = nextW
    canvas.height = nextH
  }
  canvas.style.height = `${height}px`
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0)
  ctx.lineCap = 'round'
  ctx.lineJoin = 'round'
  ctx.lineWidth = 2.4
  ctx.strokeStyle = options.color || '#1e3a8a'
  if (clear) {
    ctx.clearRect(0, 0, width, height)
    signPadHasInk.value = false
    signPadDirty.value = false
  }
}

function signPadPos(event) {
  const canvas = signPad.value
  if (!canvas) return null
  const rect = canvas.getBoundingClientRect()
  return {
    x: event.clientX - rect.left,
    y: event.clientY - rect.top,
  }
}

function startSignDraw(event) {
  if (!isSign.value) return
  const canvas = signPad.value
  const ctx = canvas?.getContext('2d')
  const p = signPadPos(event)
  if (!canvas || !ctx || !p) return
  event.preventDefault()
  setupSignPad(false)
  ctx.strokeStyle = options.color || '#1e3a8a'
  signPadDrawing.value = true
  signPadDirty.value = true
  ctx.beginPath()
  ctx.moveTo(p.x, p.y)
  canvas.setPointerCapture?.(event.pointerId)
}

function drawSign(event) {
  if (!signPadDrawing.value) return
  const canvas = signPad.value
  const ctx = canvas?.getContext('2d')
  const p = signPadPos(event)
  if (!canvas || !ctx || !p) return
  ctx.lineTo(p.x, p.y)
  ctx.stroke()
  signPadHasInk.value = true
}

function endSignDraw(event) {
  if (!signPadDrawing.value) return
  signPadDrawing.value = false
  const canvas = signPad.value
  if (canvas && event?.pointerId != null) {
    try { canvas.releasePointerCapture(event.pointerId) } catch {}
  }
  if (signPadHasInk.value) {
    applyDrawnSignature()
  }
}

function clearSignPad() {
  setupSignPad(true)
  signPadHasInk.value = false
  signPadDirty.value = false
  if (signSource.value === 'draw' || !options.imageData) {
    options.imageData = ''
  }
  // if an uploaded image is active, keep it; user can re-draw to replace
}

function setSignColor(color) {
  options.color = color
  // update canvas stroke for next strokes; existing drawing keeps its color
  nextTick(() => setupSignPad(false))
}

function applyDrawnSignature() {
  const canvas = signPad.value
  if (!canvas || !signPadHasInk.value) return
  // export trimmed-ish by using the canvas as-is (transparent PNG)
  options.imageData = canvas.toDataURL('image/png')
  signSource.value = 'draw'
}

function useDrawnSignature() {
  signSource.value = 'draw'
  if (signPadHasInk.value) applyDrawnSignature()
  nextTick(() => setupSignPad(false))
}

function useUploadedSignature() {
  signSource.value = 'upload'
}

watch(files, async (list) => {
  if (isSign.value && list[0]) {
    signPreview.value = null
    signPage.value = 1
    signPlacement.value = { x: 0.62, y: 0.82, w: 0.28, h: 0.1 }
    await ensureSignPreview()
  } else if (!list.length) {
    signPreview.value = null
  }
})

watch(signPage, () => { if (isSign.value) syncSignPlacement() })

function formatKb(kb) {
  return new Intl.NumberFormat('id-ID', { maximumFractionDigits: 1 }).format(kb)
}

function estimateKb(percent) {
  return sourceKb.value * (Number(percent) / 100)
}
const canProcess = computed(() => {
  if (!tool.value || loading.value || result.value) return false
  if (files.value.length < (tool.value.minFiles || 1)) return false
  if (needsSelection.value) {
    if (tool.value.perFilePages) return files.value.every((_, i) => (perFilePages[i] || []).length > 0)
    return selectedPages.value.length > 0
  }
  return true
})

function initOptions() {
  Object.keys(options).forEach((key) => delete options[key])
  tool.value?.fields.forEach((field) => {
    options[field.key] = field.default ?? ''
  })
  if (isSign.value) {
    options.placement = JSON.stringify({ page: signPage.value, ...signPlacement.value })
    nextTick(() => setupSignPad(true))
  }
}

function visibleFields() {
  return (tool.value?.fields || []).filter((field) => {
    if (!field.showIf) return true
    return String(options[field.showIf.key]) === String(field.showIf.value)
  })
}

function clearResultPreview() {
  if (resultUrl.value && resultUrl.value.startsWith('blob:')) URL.revokeObjectURL(resultUrl.value)
  resultUrl.value = ''
  resultPreviewError.value = ''
}

function resetAll() {
  files.value = []
  selectedPages.value = []
  Object.keys(perFilePages).forEach((key) => delete perFilePages[key])
  result.value = null
  processError.value = ''
  progress.value = 0
  clearResultPreview()
  signPreview.value = null
  signPage.value = 1
  signPlacement.value = { x: 0.62, y: 0.82, w: 0.28, h: 0.1 }
  signPadHasInk.value = false
  signPadDirty.value = false
  signSource.value = 'draw'
  initOptions()
}

function stepState(index) {
  if (index === 0) return files.value.length ? 'done' : 'active'
  if (index === 1) return result.value ? 'done' : (files.value.length ? 'active' : 'todo')
  return result.value ? 'done' : 'todo'
}

async function openPreview(file, index) {
  previewState.open = true
  previewState.loading = true
  previewState.data = null
  previewState.file = file
  previewState.index = index
  try {
    previewState.data = await createPreview(file)
    if (tool.value?.needsPages && selectedPages.value.length === 0) {
      selectedPages.value = Array.from({ length: previewState.data.page_count }, (_, i) => i + 1)
    }
    if (tool.value?.perFilePages && !perFilePages[index]) {
      perFilePages[index] = Array.from({ length: previewState.data.page_count }, (_, i) => i + 1)
    }
  } catch (err) {
    previewState.open = false
    processError.value = err.message
  } finally {
    previewState.loading = false
  }
}

function readFileOption(field, event) {
  const file = event.target.files?.[0]
  if (!file) return
  if (file.size > 2 * 1024 * 1024) {
    processError.value = 'Gambar tanda tangan maksimal 2 MB.'
    event.target.value = ''
    return
  }
  const reader = new FileReader()
  reader.onload = () => { options[field.key] = String(reader.result) }
  reader.readAsDataURL(file)
}

function applySelection(pages) {
  const index = previewState.index
  if (tool.value?.needsPages) selectedPages.value = pages
  if (tool.value?.perFilePages && index >= 0) perFilePages[index] = pages
  previewState.open = false
}

function applyOrder(order) {
  options.order = order
  previewState.open = false
}

async function loadResultPreview(response) {
  clearResultPreview()
  if (!response?.output?.filename?.toLowerCase().endsWith('.pdf')) return
  try {
    // Gunakan endpoint download yang sudah terbukti berfungsi, lalu tampilkan sebagai blob URL.
    // Ini menghindari ketergantungan pada endpoint inline baru dan masalah SPA fallback/server lama.
    const res = await fetch(`/api/jobs/${response.jobId}/download`)
    if (!res.ok) throw new Error(`Preview gagal dimuat (${res.status})`)
    const blob = await res.blob()
    const pdfBlob = blob.type === 'application/pdf' ? blob : new Blob([blob], { type: 'application/pdf' })
    resultUrl.value = URL.createObjectURL(pdfBlob)
  } catch (err) {
    resultPreviewError.value = err.message || 'Pratinjau gagal dimuat.'
  }
}

async function process() {
  processError.value = ''
  clearResultPreview()
  if (needsSelection.value) {
    if (isRemove.value && selectedPages.value.length === 0) {
      processError.value = 'Pilih minimal satu halaman untuk dipertahankan.'
      return
    }
    if (tool.value?.perFilePages && !files.value.every((_, i) => (perFilePages[i] || []).length > 0)) {
      processError.value = 'Pilih minimal satu halaman untuk diproses.'
      return
    }
  }
  progress.value = 4
  progressMessage.value = 'Mengunggah berkas'
  const payload = { ...options }
  if (tool.value?.needsPages && selectedPages.value.length) {
    payload.pages = selectedPages.value.join(',')
  }
  if (tool.value?.perFilePages) {
    payload.selection = JSON.stringify(
      Object.fromEntries(files.value.map((file, index) => [file.name, (perFilePages[index] || []).map((page) => page - 1)])),
    )
  }
  try {
    const response = await createJob(tool.value.slug, files.value, payload, (state) => {
      progress.value = state.progress || 0
      progressMessage.value = state.message || 'Memproses'
    })
    result.value = response
    progress.value = 100
    await loadResultPreview(response)
  } catch (err) {
    processError.value = err.message || 'Pemrosesan gagal.'
    progress.value = 0
  }
}

watch(() => route.params.slug, resetAll, { immediate: true })
onMounted(initOptions)
onBeforeUnmount(clearResultPreview)
</script>

<template>
  <main v-if="tool" class="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8 lg:py-10">
    <nav class="flex items-center gap-2 text-[11px] text-muted" aria-label="Breadcrumb">
      <RouterLink to="/" class="hover:text-content">Beranda</RouterLink>
      <span class="text-border-strong">/</span>
      <RouterLink to="/tools" class="hover:text-content">Tools</RouterLink>
      <span class="text-border-strong">/</span>
      <span class="truncate text-content">{{ tool.name }}</span>
    </nav>

    <header v-reveal class="mt-6 flex flex-col gap-5 border-b border-border pb-6 sm:flex-row sm:items-end sm:justify-between">
      <div class="flex items-start gap-3.5">
        <span class="grid h-10 w-10 shrink-0 place-items-center rounded-md border border-border bg-surface text-muted">
          <component :is="tool.icon" :size="18" :stroke-width="1.8" />
        </span>
        <div>
          <p class="eyebrow">{{ tool.categoryName }}</p>
          <h1 class="mt-1.5 text-[26px] font-semibold tracking-tight sm:text-[30px]">{{ tool.name }}</h1>
          <p class="mt-2 max-w-xl text-[13px] leading-relaxed text-muted">{{ tool.desc }}</p>
        </div>
      </div>
      <p class="inline-flex shrink-0 items-center gap-1.5 text-[11px] text-muted">
        <ShieldCheck :size="14" class="text-success" /> Diproses sementara · tanpa watermark
      </p>
    </header>

    <div v-reveal="{ delay: 80 }" class="mt-5 flex flex-wrap items-center gap-x-3 gap-y-2 text-[11px]">
      <template v-for="(step, index) in ['Unggah berkas', 'Atur & proses', 'Unduh hasil']" :key="step">
        <span
          class="inline-flex items-center gap-1.5"
          :class="[
            stepState(index) === 'done' ? 'text-success' :
            stepState(index) === 'active' ? 'font-medium text-content' : 'text-muted'
          ]"
        >
          <Check v-if="stepState(index) === 'done'" :size="12" :stroke-width="3" />
          <span v-else class="font-mono text-[10px]">0{{ index + 1 }}</span>
          {{ step }}
        </span>
        <span v-if="index < 2" class="text-border-strong">/</span>
      </template>
    </div>

    <div class="mt-6 grid gap-5 lg:grid-cols-[minmax(0,1.5fr)_minmax(280px,1fr)]">
      <section v-reveal="{ delay: 120 }" class="panel min-w-0 rounded-lg">
        <div class="flex items-center justify-between border-b border-border px-5 py-3">
          <h2 class="text-[13px] font-semibold">Berkas</h2>
          <span class="font-mono text-[10px] text-muted">{{ files.length }} / {{ tool.maxFiles || 20 }} file</span>
        </div>
        <div class="p-5">
          <div v-if="!result">
            <FileDropzone
              :files="files"
              :accept="tool.accept"
              :multiple="tool.multiple"
              :max-files="tool.maxFiles || 20"
              @update:files="files = $event; processError = ''"
              @preview="openPreview"
            />

            <div v-if="files.length && tool.accept.includes('.pdf')" class="mt-4 flex flex-wrap items-center gap-3">
              <button type="button" class="btn-secondary !py-2 !text-[12px]" @click="openPreview(files[0], 0)">
                <Eye :size="14" /> {{ isOrganize ? 'Pratinjau & geser halaman' : 'Pratinjau & pilih halaman' }}
              </button>
              <span v-if="isRemove" class="text-[11px] text-muted">Centang halaman yang ingin dipertahankan. Halaman yang tidak dicentang akan dihapus.</span>
              <span v-else-if="needsSelection" class="text-[11px] text-muted">Pilih halaman yang ingin diproses.</span>
              <span v-else-if="isOrganize" class="text-[11px] text-muted">Geser halaman di pratinjau atau isi "Urutan baru".</span>
            </div>
          </div>

          <div v-else class="py-4">
            <div class="flex flex-wrap items-start justify-between gap-3">
              <div class="flex items-start gap-3">
                <span class="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-success/10 text-success">
                  <Check :size="19" :stroke-width="2.5" />
                </span>
                <div>
                  <h2 class="text-[16px] font-semibold">{{ isRemove ? 'PDF berhasil diproses.' : 'Berkas siap' }}</h2>
                  <p class="mt-1 text-[12px] text-muted">{{ result.output.filename }} · {{ formatBytes(result.output.size) }}</p>
                  <p v-if="isCompress && sourceKb" class="mt-1 text-[11px] text-muted">
                    {{ formatKb(sourceKb) }} KB → {{ formatKb(resultKb) }} KB
                    <span class="font-mono text-success">({{ Math.round((resultKb / sourceKb) * 100) }}% dari ukuran awal)</span>
                  </p>
                  <p v-if="isRemove" class="mt-1 text-[11px] text-muted">Pratinjau di bawah ini adalah hasil akhir.</p>
                </div>
              </div>
              <div class="flex flex-wrap gap-2">
                <a class="btn-primary !px-3 !py-2" :href="`/api/jobs/${result.jobId}/download`" download><Download :size="14" /> Unduh hasil</a>
                <button type="button" class="btn-secondary !px-3 !py-2" @click="resetAll"><RotateCcw :size="14" /> Proses file lain</button>
              </div>
            </div>

            <div class="mt-5 overflow-hidden rounded-lg border border-border bg-surface-2">
              <div class="flex items-center justify-between gap-2 border-b border-border px-3.5 py-2.5">
                <span class="text-[11px] font-medium text-muted">Pratinjau hasil</span>
                <span class="text-[10px] text-muted">Scroll untuk melihat semua halaman</span>
              </div>
              <iframe
                v-if="resultUrl"
                :src="resultUrl"
                class="h-[70vh] min-h-[420px] w-full bg-white"
                title="Pratinjau hasil PDF"
              />
              <div v-else-if="resultPreviewError" class="px-4 py-10 text-center text-[12px] text-muted">
                {{ resultPreviewError }} Gunakan tombol "Unduh hasil".
              </div>
              <div v-else class="px-4 py-10 text-center text-[12px] text-muted">
                Pratinjau tidak tersedia untuk format ini. Silakan unduh hasilnya.
              </div>
            </div>
            <p class="mt-3 text-[11px] text-muted">Tautan unduh otomatis nonaktif setelah 30 menit.</p>
          </div>

          <div v-if="loading" class="mt-5">
            <div class="flex items-center justify-between text-[11px]">
              <span class="inline-flex items-center gap-2 text-content">
                <LoaderCircle :size="13" class="animate-spin text-accent" /> {{ progressMessage || 'Memproses' }}
              </span>
              <span class="font-mono text-muted">{{ progress }}%</span>
            </div>
            <div class="mt-2 h-1 overflow-hidden rounded-full bg-surface-3">
              <div class="h-full rounded-full bg-accent transition-all duration-300" :style="{ width: `${progress}%` }" />
            </div>
          </div>

          <div v-if="processError" class="mt-5 flex gap-2.5 rounded-md border border-danger/25 bg-danger/5 px-3.5 py-3 text-[12px] text-danger">
            <CircleAlert :size="15" class="mt-0.5 shrink-0" />
            <div>
              <p class="font-semibold">Pemrosesan gagal</p>
              <p class="mt-1 text-muted">{{ processError }}</p>
            </div>
          </div>
        </div>
      </section>

      <aside class="min-w-0 space-y-4">
        <section v-reveal="{ delay: 180 }" class="panel rounded-lg">
          <div class="border-b border-border px-5 py-3">
            <h2 class="text-[13px] font-semibold">Pengaturan</h2>
          </div>
          <div class="p-5">
            <p v-if="!visibleFields().length && !needsSelection" class="rounded-md bg-surface-2 px-3.5 py-3 text-[12px] leading-relaxed text-muted">
              Tidak ada pengaturan tambahan. Unggah berkas lalu langsung jalankan proses.
            </p>

            <div v-for="field in visibleFields()" :key="field.key" class="mt-5 first:mt-0">
              <label class="label">{{ field.label }}</label>

              <select v-if="field.type === 'select'" v-model="options[field.key]" class="field">
                <option v-for="item in field.options" :key="item.value" :value="item.value">{{ item.label }}</option>
              </select>

              <input
                v-else-if="field.type === 'text' || field.type === 'password'"
                v-model="options[field.key]"
                :type="field.type === 'password' ? 'password' : 'text'"
                class="field"
                :placeholder="field.placeholder"
              />

              <input
                v-else-if="field.type === 'number'"
                v-model.number="options[field.key]"
                type="number"
                class="field"
                :min="field.min"
                :max="field.max"
              />

              <div v-else-if="field.type === 'color'" class="flex items-center gap-3">
                <input
                  v-model="options[field.key]"
                  type="color"
                  class="h-9 w-14 cursor-pointer rounded-md border border-border bg-surface p-1"
                />
                <span class="font-mono text-[11px] text-muted">{{ options[field.key] || field.default }}</span>
              </div>

              <div v-else-if="field.type === 'file'" class="rounded-md border border-dashed border-border bg-surface-2/50 px-3.5 py-3">
                <input
                  type="file"
                  class="w-full text-[11px] text-muted file:mr-3 file:rounded-md file:border file:border-border file:bg-surface file:px-2.5 file:py-1.5 file:text-[11px] file:font-medium file:text-content hover:file:border-border-strong"
                  :accept="field.accept"
                  @change="readFileOption(field, $event); if (isSign && field.key === 'imageData') { signSource = 'upload'; ensureSignPreview(); }"
                />
                <p v-if="options[field.key] && signSource === 'upload'" class="mt-2 text-[11px] text-success">Gambar upload siap digunakan.</p>
                <p v-else-if="options[field.key] && signSource === 'draw'" class="mt-2 text-[11px] text-success">Tanda tangan dari kanvas siap digunakan.</p>
              </div>

              <div v-else-if="field.type === 'radio'">
                <p v-if="field.estimate && sourceFile" class="mb-2 text-[11px] text-muted">
                  Ukuran awal: <span class="font-mono text-content">{{ formatKb(sourceKb) }} KB</span>
                </p>
                <div class="grid gap-2">
                  <label
                    v-for="item in field.options"
                    :key="item.value"
                    class="flex cursor-pointer items-start gap-2.5 rounded-md border px-3 py-2.5 text-[12px] transition-colors"
                    :class="options[field.key] === item.value ? 'border-accent bg-accent/[0.04]' : 'border-border hover:border-border-strong'"
                  >
                    <input v-model="options[field.key]" type="radio" :value="item.value" class="mt-0.5 accent-accent" />
                    <span class="min-w-0">
                      <span class="block font-medium">{{ item.label }}</span>
                      <span class="mt-0.5 block text-[11px] text-muted">{{ item.hint }}</span>
                      <span v-if="field.estimate && sourceFile" class="mt-0.5 block font-mono text-[10px] text-accent">± {{ formatKb(estimateKb(item.value)) }} KB</span>
                    </span>
                  </label>
                </div>
                <p v-if="field.estimate && sourceFile" class="mt-1.5 text-[10px] leading-relaxed text-muted">
                  Perkiraan ukuran akhir dari ukuran awal; hasil bisa berbeda tergantung isi PDF.
                </p>
              </div>

              <p v-if="field.hint" class="mt-1.5 text-[11px] text-muted">{{ field.hint }}</p>
            </div>

            <div v-if="isSign" class="mt-5 border-t border-border pt-5">
              <div class="flex items-center justify-between gap-2">
                <label class="label !mb-0">Gambar tanda tangan</label>
                <div class="flex items-center gap-2">
                  <button type="button" class="btn-ghost !px-2 !py-1 !text-[11px]" @click="clearSignPad">Hapus</button>
                </div>
              </div>
              <p class="mt-1 text-[11px] text-muted">Gambar tanda tangan Anda langsung di kanvas ini. Hasilnya otomatis dipakai sebagai tanda tangan (bisa dipakai tanpa upload foto).</p>

              <div class="mt-3 flex flex-wrap items-center gap-2">
                <span class="text-[11px] text-muted">Warna cepat:</span>
                <button
                  v-for="c in signColors"
                  :key="c"
                  type="button"
                  class="h-6 w-6 rounded-full border-2 transition-transform hover:scale-105"
                  :class="options.color === c ? 'border-accent ring-2 ring-accent/20' : 'border-white shadow-sm'"
                  :style="{ backgroundColor: c }"
                  :aria-label="`Pilih warna ${c}`"
                  @click="setSignColor(c)"
                ></button>
              </div>

              <div class="mt-3 rounded-lg border border-border bg-white p-2">
                <canvas
                  ref="signPad"
                  class="block w-full rounded-md border border-dashed border-border bg-white"
                  style="touch-action: none; cursor: crosshair; height: 180px;"
                  @pointerdown="startSignDraw"
                  @pointermove="drawSign"
                  @pointerup="endSignDraw"
                  @pointerleave="endSignDraw"
                ></canvas>
                <div class="mt-2 flex items-center justify-between gap-2">
                  <p class="text-[10px] text-muted">
                    <span v-if="signPadHasInk" class="text-success">Tanda tangan kanvas siap dipakai.</span>
                    <span v-else>Gunakan mouse atau sentuhan untuk menggambar.</span>
                  </p>
                  <button v-if="signPadHasInk" type="button" class="btn-ghost !px-2 !py-1 !text-[11px]" @click="useDrawnSignature">Pakai tanda tangan ini</button>
                </div>
              </div>

              <div class="mt-5 border-t border-border pt-5">
                <div class="flex items-center justify-between gap-2">
                  <label class="label !mb-0">Tempatkan tanda tangan</label>
                  <button type="button" class="btn-ghost !px-2 !py-1 !text-[11px]" @click="resetSignPlacement">Reset posisi</button>
                </div>
                <p class="mt-1 text-[11px] text-muted">Geser (drag) kotak tanda tangan ke posisi mana pun pada halaman. Tarik sudut kanan bawah untuk mengubah ukuran.</p>

              <div v-if="!files.length" class="mt-3 rounded-md bg-surface-2 px-3.5 py-3 text-[12px] text-muted">
                Unggah PDF dulu untuk menampilkan halaman.
              </div>
              <div v-else class="mt-3">
                <div class="mb-2 flex items-center gap-2">
                  <label class="text-[11px] text-muted">Halaman</label>
                  <select v-model.number="signPage" class="field !w-auto !py-1.5 !text-[12px]">
                    <option v-for="n in (signPreview?.page_count || 1)" :key="n" :value="n">{{ n }}</option>
                  </select>
                  <span v-if="signPreview" class="text-[10px] text-muted">dari {{ signPreview.page_count }}</span>
                </div>

                <div class="rounded-lg border border-border bg-surface-2 p-2">
                  <div
                    v-if="signPreview"
                    ref="signStage"
                    class="relative mx-auto w-full max-w-[420px] select-none overflow-hidden rounded-sm bg-white shadow-pop"
                    @pointermove="onSignMove"
                    @pointerup="endSignDrag"
                    @pointerleave="endSignDrag"
                  >
                    <img :src="pageUrl(signPreview.id, signPage, false)" :alt="`Halaman ${signPage}`" class="block h-auto w-full" draggable="false" />
                    <div
                      class="absolute border-2 border-accent bg-accent/10"
                      :style="signBoxStyle"
                      style="touch-action:none; cursor:move;"
                      @pointerdown="startSignDrag($event, 'move')"
                    >
                      <div class="pointer-events-none absolute inset-0 flex items-center justify-center overflow-hidden p-1">
                        <img v-if="options.imageData" :src="options.imageData" alt="Tanda tangan" class="max-h-full max-w-full object-contain" />
                        <span v-else class="truncate px-1 text-[12px] font-semibold" :style="{ fontSize: 'min(2.2vw, 18px)', color: options.color || '#1e3a8a' }">
                          {{ options.text || 'Tanda tangan' }}
                        </span>
                      </div>
                      <div
                        class="absolute -bottom-1.5 -right-1.5 h-3.5 w-3.5 rounded-sm border border-white bg-accent"
                        style="cursor:nwse-resize; touch-action:none;"
                        @pointerdown.stop="startSignDrag($event, 'resize')"
                      ></div>
                    </div>
                  </div>
                  <div v-else class="px-3 py-8 text-center text-[12px] text-muted">
                    <button type="button" class="btn-secondary !py-2 !text-[12px]" @click="ensureSignPreview">Muat pratinjau halaman</button>
                  </div>
                </div>
                <p class="mt-2 text-[10px] text-muted">Posisi disimpan dalam koordinat PDF (relatif halaman), jadi tetap akurat saat diproses.</p>
              </div>
              </div>
            </div>

            <div v-if="needsSelection" class="mt-5 border-t border-border pt-5">
              <label class="label">{{ isRemove ? 'Halaman yang dipertahankan' : 'Halaman dipilih' }}</label>
              <div class="rounded-md bg-surface-2 px-3.5 py-3 text-[12px] text-muted">
                <p v-if="tool.perFilePages">
                  <template v-for="(file, index) in files" :key="index">
                    <span class="block truncate">{{ file.name }}: {{ (perFilePages[index] || []).length }} halaman</span>
                  </template>
                </p>
                <p v-else-if="isRemove">
                  {{ selectedPages.length ? `${selectedPages.length} halaman dipertahankan` : 'Belum ada halaman dipilih' }}
                  <span class="mt-1 block text-[11px]">Halaman yang tidak dicentang akan dihapus.</span>
                </p>
                <p v-else>{{ selectedPages.length ? `${selectedPages.length} halaman dipilih` : 'Belum ada halaman dipilih' }}</p>
              </div>
            </div>

            <button type="button" class="btn-primary mt-6 w-full" :disabled="!canProcess" @click="process">
              <LoaderCircle v-if="loading" :size="14" class="animate-spin" />
              <UploadCloud v-else :size="14" />
              {{ loading ? 'Memproses...' : result ? 'Selesai' : 'Mulai proses' }}
            </button>
            <p class="mt-2.5 text-center text-[10px] text-muted">Gratis · Tanpa pendaftaran · Hasil tanpa watermark</p>
          </div>
        </section>

        <section v-reveal="{ delay: 240 }" class="rounded-lg border border-border bg-surface-2/50 px-5 py-4 text-[11px] leading-relaxed text-muted">
          <h3 class="mb-1 text-[12px] font-semibold text-content">Catatan privasi</h3>
          Berkas Anda diberi nama acak, diproses dalam lingkungan terisolasi, dan dihapus otomatis setelah selesai atau setelah 30 menit. Tidak ada berkas yang disimpan permanen.
        </section>
      </aside>
    </div>

    <Transition name="modal">
      <PagePreviewModal
        v-if="previewState.open"
        :file="previewState.file"
        :preview="previewState.data"
        :page-url="pageUrl"
        :selected="tool.perFilePages ? (perFilePages[previewState.index] || []) : selectedPages"
        :selectable="needsSelection"
        :loading="previewState.loading"
        :reorderable="isOrganize"
        :order="options.order || ''"
        :selection-label="isRemove ? 'dipertahankan' : 'dipilih'"
        :selection-hint="isRemove ? 'Centang halaman yang ingin dipertahankan. Halaman yang tidak dicentang akan dihapus.' : ''"
        @close="previewState.open = false"
        @apply="applySelection"
        @apply-order="applyOrder"
      />
    </Transition>
  </main>

  <main v-else class="mx-auto grid max-w-xl place-items-center px-4 py-24 text-center">
    <div>
      <p class="eyebrow">Tool tidak tersedia</p>
      <h1 class="mt-3 text-[22px] font-semibold tracking-tight">Halaman yang Anda cari tidak tersedia</h1>
      <p class="mt-2 text-[13px] text-muted">Tool yang diminta belum tersedia atau sudah dipindahkan.</p>
      <RouterLink to="/tools" class="btn-primary mt-6">Lihat semua tools</RouterLink>
    </div>
  </main>
</template>

<script setup>
import { computed, ref } from 'vue'
import { ArrowRight, Check, Search } from 'lucide-vue-next'
import { categories, enabledTools, findTool } from '../data/tools'
import ToolCard from '../components/ToolCard.vue'
import PaperSheet from '../components/PaperSheet.vue'
import { useKineticMotion } from '../composables/useKineticMotion'
import { searchTerm } from '../stores/search'

const heroRef = ref(null)
useKineticMotion(heroRef)

const results = computed(() => {
  const query = searchTerm.value.trim().toLowerCase()
  if (!query) return []
  return enabledTools.filter((tool) =>
    `${tool.name} ${tool.desc} ${tool.keywords} ${tool.categoryName}`.toLowerCase().includes(query),
  )
})

const quickTools = ['merge', 'compress', 'pdf-to-word', 'split', 'protect']
  .map((slug) => findTool(slug))
  .filter((tool) => tool?.enabled)

const tapeItems = ['Gabungkan', 'Pisahkan', 'Kompres', 'PDF ke Word', 'Putar', 'Hapus halaman', 'Nomor halaman', 'Lindungi']

function enabledIn(category) {
  return category.tools.filter((tool) => tool.enabled)
}

function enabledCount(category) {
  return enabledIn(category).length
}

const steps = [
  { title: 'Unggah berkas', desc: 'Tarik file ke halaman tool. Tidak perlu daftar atau login.' },
  { title: 'Atur & proses', desc: 'Pilih halaman dan pengaturan, lalu jalankan prosesnya.' },
  { title: 'Unduh hasil', desc: 'Hasil bersih tanpa watermark, langsung tersedia untuk diunduh.' },
]
</script>

<template>
  <main>
    <section ref="heroRef" class="kinetic-hero relative overflow-hidden border-b border-border bg-page">
      <div aria-hidden="true" class="pointer-events-none absolute inset-0 z-0">
        <div
          data-kinetic
          data-depth="0.32"
          data-shift="6"
          data-rot="0"
          data-fade="0.9"
          data-opacity="0.75"
          class="hero-rules absolute -left-[10%] -right-[10%] -top-16 bottom-[-18%]"
        />
        <div
          data-kinetic
          data-depth="0.7"
          data-shift="-8"
          data-rot="-8"
          data-turn="7"
          data-fade="1"
          data-opacity="0.55"
          class="absolute -left-20 -top-20 h-56 w-56 border border-border-strong/70"
        />
        <div
          data-kinetic
          data-depth="0.18"
          data-shift="4"
          data-fade="0.8"
          data-opacity="0.7"
          class="absolute right-[7%] top-[-110px] h-[420px] w-px bg-border-strong/70"
        />
      </div>

      <div class="relative z-10 mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
        <div class="grid gap-10 py-14 lg:grid-cols-[minmax(0,1.05fr)_minmax(0,0.95fr)] lg:gap-8 lg:py-20">
          <div class="relative min-w-0">
            <span class="hero-rail hidden sm:block" aria-hidden="true"><span class="hero-rail-dot" /></span>

            <p class="eyebrow hero-in" style="--hero-delay: 60ms">PDF Studio / Kinetic paperwork</p>
            <h1 class="hero-title mt-5 font-display text-[clamp(2.1rem,5.2vw,3.5rem)] font-semibold leading-[1.06] tracking-[-0.035em]">
              <span class="hero-line"><span style="--hero-delay: 130ms">Kerja PDF yang rapi,</span></span>
              <span class="hero-line"><span style="--hero-delay: 240ms">tanpa langkah berlebih.</span></span>
            </h1>
            <p class="hero-in mt-5 max-w-lg text-[14px] leading-relaxed text-muted" style="--hero-delay: 360ms">
              Gabungkan, pisahkan, kompres, konversi, dan edit dokumen langsung dari satu tempat. Tanpa akun, tanpa watermark.
            </p>

            <div class="hero-in mt-7 max-w-lg" style="--hero-delay: 440ms">
              <label for="home-search" class="sr-only">Cari tool PDF</label>
              <div class="relative">
                <Search :size="17" class="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-muted" />
                <input
                  id="home-search"
                  v-model="searchTerm"
                  type="search"
                  placeholder="Cari tool, misalnya gabungkan atau kompres..."
                  class="field !bg-surface !py-3 !pl-10 !text-[14px]"
                />
              </div>
            </div>

            <div class="hero-in mt-5 flex flex-wrap items-center gap-x-5 gap-y-2 text-[12px] text-muted" style="--hero-delay: 520ms">
              <span class="inline-flex items-center gap-1.5"><Check :size="13" class="text-success" /> Tanpa login</span>
              <span class="inline-flex items-center gap-1.5"><Check :size="13" class="text-success" /> Tanpa watermark</span>
              <span class="inline-flex items-center gap-1.5"><Check :size="13" class="text-success" /> Berkas dihapus otomatis</span>
            </div>
          </div>

          <div class="relative min-w-0 lg:pl-6">
            <div class="paper-viewport mx-auto w-full max-w-[520px]">
              <div data-stage class="paper-stage">
                <PaperSheet
                  class="sheet-back"
                  data-depth="0.45"
                  data-shift="-10"
                  data-rot="-13"
                  data-turn="6"
                  data-fade="0.85"
                  data-opacity="0.72"
                  code="PDF"
                  title="Dokumen kerja"
                  stamp="ARSIP"
                  tab="SOURCE"
                  footer="01 / 03"
                  :lines="['72%', '58%', '80%', '46%', '66%']"
                  duration="8.4s"
                  delay="-1.2s"
                />
                <PaperSheet
                  class="sheet-mid"
                  data-depth="0.9"
                  data-shift="-4"
                  data-rot="7"
                  data-turn="-5"
                  data-fade="1"
                  data-opacity="0.94"
                  code="DOC"
                  title="Hasil proses"
                  stamp="BERSIH"
                  tab="OUTPUT"
                  footer="02 / 03"
                  :lines="['64%', '84%', '52%', '74%']"
                  duration="7.1s"
                  delay="-3.4s"
                />
                <PaperSheet
                  class="sheet-front"
                  data-depth="1.35"
                  data-shift="6"
                  data-rot="-2"
                  data-turn="3"
                  data-fade="0.7"
                  data-opacity="1"
                  code="PDF"
                  title="Siap dikirim"
                  stamp="SELESAI"
                  tab="FINAL"
                  footer="03 / 03"
                  :lines="['80%', '68%', '76%', '54%', '70%']"
                  duration="6.5s"
                  delay="-0.6s"
                />
              </div>
            </div>
            <div
              class="hero-in mt-1 flex items-center justify-between font-mono text-[10px] uppercase tracking-[0.14em] text-muted"
              style="--hero-delay: 620ms"
            >
              <span>01 / {{ enabledTools.length }} tools</span>
              <span>Tarik · pilih · unduh</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section aria-hidden="true" class="overflow-hidden border-b border-border bg-surface-2">
      <div v-reveal="'line'" class="h-px w-full bg-accent/60" />
      <div class="flex h-11 items-center">
        <div class="tape-track">
          <div v-for="copy in 2" :key="copy" class="flex shrink-0 items-center">
            <span
              v-for="item in tapeItems"
              :key="`${copy}-${item}`"
              class="inline-flex shrink-0 items-center gap-3 px-5 font-mono text-[10px] uppercase tracking-[0.18em] text-muted"
            >
              <i class="h-1 w-1 rotate-45 bg-accent" />{{ item }}
            </span>
          </div>
        </div>
      </div>
    </section>

    <section class="mx-auto max-w-6xl px-4 pt-10 sm:px-6 lg:px-8">
      <div v-reveal="{ delay: 80 }" class="flex flex-col gap-4 border-b border-border pb-6 sm:flex-row sm:items-center sm:justify-between">
        <p class="eyebrow shrink-0">Akses cepat</p>
        <div class="flex flex-wrap gap-2">
          <RouterLink
            v-for="tool in quickTools"
            :key="tool.slug"
            :to="`/tool/${tool.slug}`"
            class="inline-flex items-center gap-2 rounded-md border border-border bg-surface px-3 py-2 text-[12px] font-medium transition-all duration-300 hover:-translate-y-0.5 hover:border-accent/50 hover:text-accent"
          >
            <component :is="tool.icon" :size="14" :stroke-width="1.8" />
            {{ tool.name }}
          </RouterLink>
        </div>
      </div>
    </section>

    <section id="tools" class="mx-auto max-w-6xl scroll-mt-20 px-4 py-12 sm:px-6 lg:px-8">
      <div class="flex flex-col gap-8 lg:flex-row lg:gap-12">
        <aside v-if="!searchTerm.trim()" class="hidden w-44 shrink-0 lg:block">
          <div class="sticky top-24">
            <p class="eyebrow">Kategori</p>
            <nav class="mt-4 flex flex-col gap-0.5" aria-label="Kategori tool">
              <a
                v-for="category in categories"
                :key="category.id"
                :href="`#cat-${category.id}`"
                class="flex items-center justify-between rounded-md px-2.5 py-2 text-[13px] text-muted transition-colors hover:bg-surface-2 hover:text-content"
              >
                <span>{{ category.name }}</span>
                <span class="font-mono text-[10px] text-muted/70">{{ enabledCount(category) }}</span>
              </a>
            </nav>
            <p class="mt-5 border-t border-border pt-5 text-[11px] leading-relaxed text-muted">
              Pilih tool, unggah berkas, lalu unduh hasilnya. Tidak ada langkah tambahan.
            </p>
          </div>
        </aside>

        <div class="min-w-0 flex-1">
          <div v-if="searchTerm.trim()" class="mb-8">
            <div v-reveal class="flex flex-wrap items-end justify-between gap-3 border-b border-border pb-4">
              <div>
                <p class="eyebrow">Pencarian</p>
                <h2 class="mt-2 font-display text-[24px] font-semibold tracking-tight">Hasil untuk “{{ searchTerm }}”</h2>
              </div>
              <button type="button" class="btn-ghost !text-[12px]" @click="searchTerm = ''">Hapus pencarian</button>
            </div>
            <p class="mt-3 font-mono text-[10px] uppercase tracking-wider text-muted">{{ results.length }} tool ditemukan</p>
            <div v-if="results.length" class="mt-1 divide-y divide-border border-b border-border">
              <ToolCard
                v-for="(tool, index) in results"
                :key="tool.slug"
                :tool="tool"
                :index="index"
                v-reveal="{ delay: Math.min(index, 7) * 45 }"
              />
            </div>
            <div v-else v-reveal class="mt-4 flex items-center gap-3 border border-border bg-surface px-4 py-6 text-[13px] text-muted">
              <Search :size="17" class="shrink-0" />
              <span>Tidak ada tool yang cocok. Coba kata kunci lain seperti “gabung”, “kompres”, atau “putar”.</span>
            </div>
          </div>

          <template v-else>
            <div v-reveal class="mb-9">
              <p class="eyebrow">Toolbox / {{ enabledTools.length }} tools</p>
              <h2 class="mt-2 font-display text-[28px] font-semibold tracking-tight">Pilih tool, lalu selesai.</h2>
            </div>

            <section
              v-for="category in categories"
              :id="`cat-${category.id}`"
              :key="category.id"
              class="mb-11 scroll-mt-24"
            >
              <div v-reveal="{ type: 'fold' }" class="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 border-b border-border pb-3">
                <div class="flex flex-wrap items-baseline gap-x-3 gap-y-1">
                  <h3 class="text-[14px] font-semibold">{{ category.name }}</h3>
                  <p class="text-[12px] text-muted">{{ category.description }}</p>
                </div>
                <span class="font-mono text-[10px] uppercase tracking-wider text-muted">{{ enabledCount(category) }} tools</span>
              </div>
              <div class="divide-y divide-border">
                <ToolCard
                  v-for="(tool, index) in enabledIn(category)"
                  :key="tool.slug"
                  :tool="tool"
                  :index="index"
                  v-reveal="{ delay: Math.min(index, 7) * 45 }"
                />
              </div>
            </section>
          </template>
        </div>
      </div>
    </section>

    <section id="cara-kerja" class="scroll-mt-20 border-y border-border bg-surface-2/50">
      <div class="mx-auto max-w-6xl px-4 py-11 sm:px-6 lg:px-8">
        <div v-reveal class="flex flex-wrap items-baseline justify-between gap-2">
          <p class="eyebrow">Alur kerja</p>
          <p class="text-[13px] text-muted">Tiga langkah, tanpa kejutan.</p>
        </div>
        <div class="mt-7 grid gap-7 md:grid-cols-3 md:gap-10">
          <div
            v-for="(step, index) in steps"
            :key="step.title"
            v-reveal="{ delay: index * 100 }"
            class="work-step border-t border-border pt-4"
          >
            <div class="flex items-center gap-2.5">
              <span class="step-num font-mono text-[10px] text-accent">0{{ index + 1 }}</span>
              <h3 class="text-[13px] font-semibold">{{ step.title }}</h3>
            </div>
            <p class="mt-2 text-[12px] leading-relaxed text-muted">{{ step.desc }}</p>
          </div>
        </div>
      </div>
    </section>

    <section class="mx-auto max-w-6xl px-4 py-11 sm:px-6 lg:px-8">
      <div v-reveal="{ type: 'fold' }" class="flex flex-col gap-5 border border-border bg-surface px-6 py-6 sm:flex-row sm:items-center sm:justify-between">
        <div class="max-w-xl">
          <h2 class="font-display text-[19px] font-semibold tracking-tight">Dokumen Anda tidak disimpan permanen.</h2>
          <p class="mt-1.5 text-[13px] leading-relaxed text-muted">
            Berkas diberi nama acak, dihapus setelah pemrosesan selesai atau setelah 30 menit. Tidak ada akun dan tidak ada pelacakan dokumen.
          </p>
        </div>
        <a href="#tools" class="btn-secondary shrink-0">Mulai sekarang <ArrowRight :size="14" /></a>
      </div>
    </section>
  </main>
</template>

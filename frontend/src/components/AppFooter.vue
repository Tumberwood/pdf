<script setup>
import { RouterLink } from 'vue-router'
import { Combine } from 'lucide-vue-next'
</script>

<template>
  <footer class="mt-16 border-t border-border bg-surface">
    <div class="mx-auto max-w-6xl px-4 py-9 sm:px-6 lg:px-8">
      <div class="flex flex-col gap-8 sm:flex-row sm:justify-between">
        <div v-reveal class="max-w-sm">
          <div class="flex items-center gap-2">
            <span class="grid h-7 w-7 place-items-center rounded-md bg-accent text-on-accent">
              <Combine :size="15" :stroke-width="2.2" />
            </span>
            <span class="text-[14px] font-semibold tracking-tight">PDF <span class="font-normal text-muted">Studio</span></span>
          </div>
          <p class="mt-3 text-[12px] leading-relaxed text-muted">
            Ruang kerja PDF yang sederhana, cepat, dan privat. Berkas diproses sementara lalu dihapus otomatis setelah selesai.
          </p>
        </div>

        <div v-reveal="{ delay: 90 }" class="grid grid-cols-2 gap-8 sm:gap-14">
          <div>
            <h3 class="eyebrow">Tools populer</h3>
            <div class="mt-3 grid gap-2 text-[12px]">
              <RouterLink to="/tool/merge" class="text-muted hover:text-content">Gabungkan PDF</RouterLink>
              <RouterLink to="/tool/compress" class="text-muted hover:text-content">Kompres PDF</RouterLink>
              <RouterLink to="/tool/split" class="text-muted hover:text-content">Pisahkan PDF</RouterLink>
              <RouterLink to="/tool/rotate" class="text-muted hover:text-content">Putar PDF</RouterLink>
            </div>
          </div>
          <div>
            <h3 class="eyebrow">Tentang</h3>
            <div class="mt-3 grid gap-2 text-[12px]">
              <RouterLink to="/#cara-kerja" class="text-muted hover:text-content">Cara kerja</RouterLink>
              <RouterLink to="/#tools" class="text-muted hover:text-content">Semua tools</RouterLink>
            </div>
          </div>
        </div>
      </div>

      <div class="mt-8 flex flex-col gap-1 border-t border-border pt-5 text-[11px] text-muted sm:flex-row sm:items-center sm:justify-between">
        <span>© {{ new Date().getFullYear() }} PDF Studio. Dibuat untuk produktivitas.</span>
        <span>Berkas dihapus otomatis setelah 30 menit.</span>
      </div>
    </div>
  </footer>
</template>

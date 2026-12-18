<script setup>
import { RouterLink } from 'vue-router'
</script>

<template>
  <main class="mx-auto grid max-w-xl place-items-center px-4 py-24 text-center">
    <div>
      <p class="eyebrow">404 / Halaman tidak ditemukan</p>
      <h1 class="mt-3 text-[24px] font-semibold tracking-tight">Alamat ini tidak tersedia</h1>
      <p class="mt-2 text-[13px] text-muted">Halaman yang Anda buka tidak tersedia di PDF Studio.</p>
      <RouterLink to="/" class="btn-primary mt-6">Kembali ke beranda</RouterLink>
    </div>
  </main>
</template>

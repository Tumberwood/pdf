<script setup>
import { computed, ref } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { Menu, Moon, Sun, Search, Combine, X, ArrowRight } from 'lucide-vue-next'
import { theme, toggleTheme } from '../stores/theme'
import { searchTerm } from '../stores/search'
import { enabledTools } from '../data/tools'

const route = useRoute()
const mobileOpen = ref(false)
const searchOpen = ref(false)
const results = computed(() => {
  const query = searchTerm.value.trim().toLowerCase()
  if (!query) return []
  return enabledTools.filter((tool) =>
    `${tool.name} ${tool.desc} ${tool.keywords}`.toLowerCase().includes(query),
  ).slice(0, 6)
})

function goToTool() {
  searchOpen.value = false
  mobileOpen.value = false
}

function closeSearch() {
  setTimeout(() => (searchOpen.value = false), 160)
}
</script>

<template>
  <header class="sticky top-0 z-40 border-b border-border bg-page">
    <div class="mx-auto flex h-14 max-w-6xl items-center gap-3 px-4 sm:px-6 lg:px-8">
      <RouterLink to="/" class="flex shrink-0 items-center gap-2" @click="mobileOpen = false">
        <span class="grid h-7 w-7 place-items-center rounded-md bg-accent text-on-accent">
          <Combine :size="15" :stroke-width="2.2" />
        </span>
        <span class="text-[15px] font-semibold tracking-tight">PDF <span class="font-normal text-muted">Studio</span></span>
      </RouterLink>

      <nav class="ml-5 hidden items-center gap-0.5 md:flex" aria-label="Navigasi utama">
        <RouterLink to="/" class="nav-link" :class="{ '!text-content': route.name === 'home' }">Beranda</RouterLink>
        <RouterLink to="/tools" class="nav-link">Semua tools</RouterLink>
        <RouterLink to="/#cara-kerja" class="nav-link">Cara kerja</RouterLink>
      </nav>

      <div class="relative ml-auto hidden w-52 md:block">
        <Search :size="14" class="pointer-events-none absolute left-2.5 top-1/2 -translate-y-1/2 text-muted" />
        <input
          v-model="searchTerm"
          type="search"
          placeholder="Cari tool..."
          class="field !py-1.5 !pl-8 !text-[12px]"
          @focus="searchOpen = true"
          @blur="closeSearch"
        />
        <div v-if="searchOpen && results.length" class="absolute left-0 right-0 top-10 z-50 overflow-hidden rounded-lg border border-border bg-surface p-1 shadow-pop">
          <RouterLink
            v-for="item in results"
            :key="item.slug"
            :to="`/tool/${item.slug}`"
            class="flex items-center gap-2 rounded-md px-2 py-1.5 text-[12px] hover:bg-surface-2"
            @click="goToTool"
          >
            <component :is="item.icon" :size="13" class="shrink-0 text-muted" />
            <span class="truncate">{{ item.name }}</span>
            <ArrowRight :size="11" class="ml-auto shrink-0 text-muted" />
          </RouterLink>
        </div>
        <div v-else-if="searchOpen && searchTerm" class="absolute left-0 right-0 top-10 z-50 rounded-lg border border-border bg-surface p-3 text-[11px] text-muted shadow-pop">
          Tidak ada tool yang cocok.
        </div>
      </div>

      <button class="icon-btn theme-toggle" type="button" :aria-label="theme === 'dark' ? 'Aktifkan mode terang' : 'Aktifkan mode gelap'" @click="toggleTheme">
        <span class="theme-icon" :class="theme === 'dark' ? 'is-dark' : 'is-light'" aria-hidden="true">
          <Sun class="theme-sun" :size="17" />
          <Moon class="theme-moon" :size="17" />
        </span>
      </button>

      <button class="icon-btn md:hidden" type="button" aria-label="Buka menu" @click="mobileOpen = !mobileOpen">
        <X v-if="mobileOpen" :size="18" />
        <Menu v-else :size="18" />
      </button>
    </div>

    <div v-if="mobileOpen" class="border-t border-border px-4 py-3 md:hidden">
      <div class="relative mb-2">
        <Search :size="15" class="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted" />
        <input v-model="searchTerm" type="search" placeholder="Cari tool..." class="field !py-2 !pl-9" />
      </div>
      <nav class="grid gap-0.5" aria-label="Navigasi seluler">
        <RouterLink to="/" class="btn-ghost justify-start" @click="mobileOpen = false">Beranda</RouterLink>
        <RouterLink to="/tools" class="btn-ghost justify-start" @click="mobileOpen = false">Semua tools</RouterLink>
        <RouterLink to="/#cara-kerja" class="btn-ghost justify-start" @click="mobileOpen = false">Cara kerja</RouterLink>
      </nav>
    </div>
  </header>
</template>

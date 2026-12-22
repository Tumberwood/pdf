import { ref } from 'vue'

const STORAGE_KEY = 'pdfstudio.theme'

function initialTheme() {
  const saved = localStorage.getItem(STORAGE_KEY)
  if (saved === 'light' || saved === 'dark') return saved
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

export const theme = ref(initialTheme())

function applyTheme(value) {
  document.documentElement.classList.toggle('dark', value === 'dark')
  localStorage.setItem(STORAGE_KEY, value)
}

// apply initial theme
applyTheme(theme.value)

export function toggleTheme(event) {
  const next = theme.value === 'dark' ? 'light' : 'dark'
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const x = event?.clientX ?? window.innerWidth / 2
  const y = event?.clientY ?? 0

  const commit = () => {
    theme.value = next
    applyTheme(next)
  }

  if (reduce) {
    commit()
    return
  }

  const endRadius = Math.hypot(
    Math.max(x, window.innerWidth - x),
    Math.max(y, window.innerHeight - y),
  )
  const root = document.documentElement
  root.style.setProperty('--theme-x', `${x}px`)
  root.style.setProperty('--theme-y', `${y}px`)
  root.style.setProperty('--theme-r', `${endRadius}px`)

  // View Transitions API (circular reveal)
  if (typeof document.startViewTransition === 'function') {
    const transition = document.startViewTransition(() => {
      commit()
    })
    transition.finished.finally(() => {
      root.style.removeProperty('--theme-x')
      root.style.removeProperty('--theme-y')
      root.style.removeProperty('--theme-r')
    })
    return
  }

  // Fallback: expanding circle overlay in target theme color
  const overlay = document.createElement('div')
  overlay.className = 'theme-reveal-overlay'
  overlay.style.setProperty('--theme-x', `${x}px`)
  overlay.style.setProperty('--theme-y', `${y}px`)
  overlay.style.setProperty('--theme-r', `${endRadius}px`)
  overlay.style.background = next === 'dark' ? 'rgb(14 14 13)' : 'rgb(244 241 234)'
  document.body.appendChild(overlay)

  // expand
  requestAnimationFrame(() => {
    overlay.classList.add('is-expanding')
  })

  const finish = () => {
    if (overlay.dataset.done) return
    overlay.dataset.done = '1'
    root.classList.add('theme-color-sync')
    commit()
    // fade overlay out after theme is applied (colors now match)
    requestAnimationFrame(() => {
      overlay.classList.add('is-fading')
      overlay.addEventListener('transitionend', () => {
        overlay.remove()
        root.classList.remove('theme-color-sync')
      }, { once: true })
      setTimeout(() => {
        overlay.remove()
        root.classList.remove('theme-color-sync')
      }, 500)
    })
  }

  overlay.addEventListener('transitionend', (e) => {
    if (e.propertyName === 'clip-path') finish()
  }, { once: true })
  setTimeout(finish, 850) // safety
}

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

function rand(min, max) {
  return Math.random() * (max - min) + min
}

function buildLiquidPolygons() {
  // Pseudo-random direction and organic wave shape per toggle.
  const directions = ['left', 'right', 'top', 'bottom']
  const dir = directions[Math.floor(Math.random() * directions.length)]
  const steps = 9
  const amp = rand(7, 16) // wave amplitude (%)
  const amp2 = rand(3, 9)
  const freq = rand(0.7, 1.6)
  const phase = rand(0, Math.PI * 2)
  const phase2 = rand(0, Math.PI * 2)

  const wave = (i) => {
    const t = i / steps
    return Math.sin(t * Math.PI * 2 * freq + phase) * amp + Math.sin(t * Math.PI * 4 * freq + phase2) * amp2
  }

  const make = (base) => {
    // base is the leading-edge position in % (0 = start edge, 100 = end edge)
    const pts = []
    if (dir === 'left' || dir === 'right') {
      const sign = dir === 'left' ? 1 : -1
      const edgeX = (p) => (dir === 'left' ? base + p : 100 - base - p)
      // anchor corner behind the wave
      pts.push([dir === 'left' ? -40 : 140, -10])
      for (let i = 0; i <= steps; i++) {
        const y = (i / steps) * 100
        const x = edgeX(wave(i) * sign * 0.6)
        pts.push([x, y])
      }
      pts.push([dir === 'left' ? -40 : 140, 110])
    } else {
      const sign = dir === 'top' ? 1 : -1
      const edgeY = (p) => (dir === 'top' ? base + p : 100 - base - p)
      pts.push([-10, dir === 'top' ? -40 : 140])
      for (let i = 0; i <= steps; i++) {
        const x = (i / steps) * 100
        const y = edgeY(wave(i) * sign * 0.6)
        pts.push([x, y])
      }
      pts.push([110, dir === 'top' ? -40 : 140])
    }
    return `polygon(${pts.map(([x, y]) => `${x.toFixed(2)}% ${y.toFixed(2)}%`).join(', ')})`
  }

  // start: wave fully offscreen; end: wave fully past viewport
  return { start: make(-35), end: make(145) }
}

export function toggleTheme(_event) {
  const next = theme.value === 'dark' ? 'light' : 'dark'
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches

  const commit = () => {
    theme.value = next
    applyTheme(next)
  }

  if (reduce) {
    commit()
    return
  }

  const { start, end } = buildLiquidPolygons()
  const root = document.documentElement
  root.style.setProperty('--theme-clip-start', start)
  root.style.setProperty('--theme-clip-end', end)

  // View Transitions API (organic liquid morph + blur dissolve)
  if (typeof document.startViewTransition === 'function') {
    const transition = document.startViewTransition(() => {
      commit()
    })
    transition.finished.finally(() => {
      root.style.removeProperty('--theme-clip-start')
      root.style.removeProperty('--theme-clip-end')
    })
    return
  }

  // Fallback: organic liquid overlay in target theme color
  const overlay = document.createElement('div')
  overlay.className = 'theme-reveal-overlay'
  overlay.style.setProperty('--theme-clip-start', start)
  overlay.style.setProperty('--theme-clip-end', end)
  overlay.style.background = next === 'dark' ? 'rgb(14 14 13)' : 'rgb(244 241 234)'
  document.body.appendChild(overlay)

  // start expansion
  requestAnimationFrame(() => {
    overlay.classList.add('is-expanding')
  })

  const finish = () => {
    if (overlay.dataset.done) return
    overlay.dataset.done = '1'
    // Commit while overlay fully covers the page (same color as target) to avoid any flash.
    commit()
    requestAnimationFrame(() => {
      overlay.classList.add('is-fading')
      overlay.addEventListener('transitionend', () => {
        overlay.remove()
      }, { once: true })
      setTimeout(() => {
        overlay.remove()
      }, 400)
    })
  }

  overlay.addEventListener('transitionend', (e) => {
    if (e.propertyName === 'clip-path') finish()
  }, { once: true })
  setTimeout(finish, 1050) // safety
}

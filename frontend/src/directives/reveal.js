const pending = new Set()
const config = new WeakMap()
let observer = null

const motionQuery = typeof window !== 'undefined' && window.matchMedia
  ? window.matchMedia('(prefers-reduced-motion: reduce)')
  : null

function show(element) {
  element.classList.add('is-visible')
  pending.delete(element)
  observer?.unobserve(element)
}

function ensureObserver() {
  if (observer || typeof IntersectionObserver === 'undefined') return
  observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting) show(entry.target)
    }
  }, { rootMargin: '0px 0px -6% 0px', threshold: 0.08 })
}

function onMotionChange(event) {
  if (!event.matches) return
  for (const element of [...pending]) show(element)
}

if (motionQuery) {
  if (motionQuery.addEventListener) motionQuery.addEventListener('change', onMotionChange)
  else motionQuery.addListener(onMotionChange)
}

export default {
  created(element, binding) {
    const options = typeof binding.value === 'object' && binding.value !== null ? binding.value : {}
    const type = typeof binding.value === 'string' ? binding.value : (options.type || 'rise')
    config.set(element, { type, delay: options.delay })
    element.style.opacity = '0'
  },
  mounted(element) {
    const { type, delay } = config.get(element) || {}
    element.classList.add('reveal')
    if (type && type !== 'rise') element.classList.add(`reveal-${type}`)
    if (delay !== undefined) element.style.setProperty('--reveal-delay', `${delay}ms`)
    element.style.removeProperty('opacity')

    if (motionQuery?.matches || typeof IntersectionObserver === 'undefined') {
      show(element)
      return
    }
    ensureObserver()
    pending.add(element)
    observer.observe(element)
    config.delete(element)
  },
  unmounted(element) {
    observer?.unobserve(element)
    pending.delete(element)
    config.delete(element)
  },
}

import { onBeforeUnmount, onMounted } from 'vue'

/**
 * KINETIC PAPER motion engine.
 *
 * Native, rAF-driven scroll progress + pointer tilt for decorative paper layers.
 * Mark elements inside the container:
 *   data-kinetic            element is animated
 *   data-depth="0..1"       scroll travel factor (up to 160px)
 *   data-shift="px"         pointer travel
 *   data-rot="deg"          resting rotation
 *   data-turn="deg"         extra rotation across scroll progress
 *   data-fade="0..1"        opacity lost across scroll progress
 *   data-opacity="0..1"     resting opacity
 *   data-stage              container that receives the 3D pointer tilt
 */
export function useKineticMotion(containerRef) {
  let layers = []
  let stage = null
  let frame = 0
  let targetX = 0
  let targetY = 0
  let currentX = 0
  let currentY = 0
  let progress = 0
  let targetProgress = 0
  let reduced = false
  let finePointer = false
  let motionQuery = null
  let pointerQuery = null

  function read() {
    const root = containerRef.value
    if (!root) return
    layers = Array.from(root.querySelectorAll('[data-kinetic]')).map((el) => ({
      el,
      depth: Number(el.dataset.depth || 0),
      shift: Number(el.dataset.shift || 0),
      rot: Number(el.dataset.rot || 0),
      turn: Number(el.dataset.turn || 0),
      fade: Number(el.dataset.fade || 0),
      opacity: el.dataset.opacity === undefined ? 1 : Number(el.dataset.opacity),
    }))
    stage = root.querySelector('[data-stage]')
  }

  function readScroll() {
    const root = containerRef.value
    if (!root) return
    const rect = root.getBoundingClientRect()
    const height = rect.height || 1
    targetProgress = Math.min(Math.max(0, -rect.top / height), 1)
  }

  function tick() {
    frame = 0
    if (reduced) return

    currentX += (targetX - currentX) * 0.12
    currentY += (targetY - currentY) * 0.12
    progress += (targetProgress - progress) * 0.14

    containerRef.value?.style.setProperty('--scroll-progress', progress.toFixed(3))

    for (const layer of layers) {
      const x = currentX * layer.shift
      const y = currentY * layer.shift - progress * layer.depth * 160
      const rotation = layer.rot + progress * layer.turn
      layer.el.style.transform = `translate3d(${x.toFixed(2)}px, ${y.toFixed(2)}px, 0) rotateZ(${rotation.toFixed(2)}deg)`
      layer.el.style.opacity = (layer.opacity * (1 - progress * layer.fade)).toFixed(3)
    }

    if (stage) {
      stage.style.transform = `rotateX(${(-currentY * 5).toFixed(2)}deg) rotateY(${(currentX * 7).toFixed(2)}deg)`
    }

    const settled = Math.abs(targetX - currentX) < 0.002
      && Math.abs(targetY - currentY) < 0.002
      && Math.abs(targetProgress - progress) < 0.002
    if (!settled) schedule()
  }

  function schedule() {
    if (!frame && !reduced) frame = window.requestAnimationFrame(tick)
  }

  function onScroll() {
    readScroll()
    schedule()
  }

  function onPointerMove(event) {
    if (!finePointer) return
    targetX = (event.clientX / window.innerWidth - 0.5) * 2
    targetY = (event.clientY / window.innerHeight - 0.5) * 2
    schedule()
  }

  function clear() {
    if (frame) window.cancelAnimationFrame(frame)
    frame = 0
    for (const layer of layers) {
      layer.el.style.transform = ''
      layer.el.style.opacity = ''
      layer.el.style.willChange = ''
    }
    if (stage) {
      stage.style.transform = ''
      stage.style.willChange = ''
    }
    containerRef.value?.style.removeProperty('--scroll-progress')
  }

  function detach() {
    window.removeEventListener('scroll', onScroll)
    window.removeEventListener('resize', onScroll)
    window.removeEventListener('pointermove', onPointerMove)
    if (frame) window.cancelAnimationFrame(frame)
    frame = 0
  }

  function attach() {
    if (reduced) {
      targetX = 0
      targetY = 0
      currentX = 0
      currentY = 0
      progress = 0
      targetProgress = 0
      clear()
      return
    }
    for (const layer of layers) layer.el.style.willChange = 'transform, opacity'
    if (stage) stage.style.willChange = 'transform'
    window.addEventListener('scroll', onScroll, { passive: true })
    window.addEventListener('resize', onScroll, { passive: true })
    if (finePointer) window.addEventListener('pointermove', onPointerMove, { passive: true })
    onScroll()
  }

  function onMotionChange() {
    reduced = motionQuery.matches
    detach()
    attach()
  }

  function onPointerChange() {
    finePointer = pointerQuery.matches
    if (!finePointer) {
      targetX = 0
      targetY = 0
    }
    detach()
    attach()
  }

  function onMediaChange(query, handler) {
    if (query.addEventListener) query.addEventListener('change', handler)
    else query.addListener(handler)
  }

  function offMediaChange(query, handler) {
    if (query.removeEventListener) query.removeEventListener('change', handler)
    else query.removeListener(handler)
  }

  onMounted(() => {
    if (typeof window === 'undefined' || !window.matchMedia) return
    read()
    motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
    pointerQuery = window.matchMedia('(pointer: fine)')
    reduced = motionQuery.matches
    finePointer = pointerQuery.matches
    onMediaChange(motionQuery, onMotionChange)
    onMediaChange(pointerQuery, onPointerChange)
    attach()
  })

  onBeforeUnmount(() => {
    if (!motionQuery) return
    detach()
    clear()
    offMediaChange(motionQuery, onMotionChange)
    offMediaChange(pointerQuery, onPointerChange)
  })
}

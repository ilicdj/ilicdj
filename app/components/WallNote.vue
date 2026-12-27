<!--
  A longer text that has no place on the wall itself: a patch of fresh plaster laid over it, in the light of the hour.
  One of these serves all lines. What it says comes from `more` in app/content/inscriptions.ts.
-->
<script setup lang="ts">
import type { WallEngine } from '~/wall/engine'

export interface Note { title: string, lead?: string, text: string }

const props = defineProps<{ engine: WallEngine | undefined }>()

const { $lenis } = useNuxtApp()
const dialog = useTemplateRef<HTMLDialogElement>('dialog')
const id = useId()
const note = shallowRef<Note>()
const light = shallowRef<Record<string, string | number>>()
/** An empty line begins a new paragraph. Single line breaks and indentation are only there for the person who writes. */
const paragraphs = computed(() => note.value?.text.trim().split(/\n\s*\n/).map(p => p.replace(/\s+/g, ' ')) ?? [])

async function open(next: Note) {
  note.value = next
  const day = props.engine?.daylight
  light.value = day && { '--slab': slabColour(day.bare, document.documentElement.hasAttribute('data-night')), '--side': day.fromLeft ? 1 : -1 }
  if (day) document.documentElement.style.setProperty('--wall-now', wallColour(day.bare))
  await nextTick()
  if (!dialog.value || dialog.value.open) return
  $lenis.stop()
  dialog.value.showModal()
  dialog.value.querySelector('.note__scroll')!.scrollTop = 0
}

const release = () => $lenis.start()
onBeforeUnmount(() => { if (dialog.value?.open) release() })

// Pressed and released outside. Marking text that ends out there must not close anything.
let pressedOutside = false
const outside = (e: MouseEvent) => e.target === dialog.value
function onPress(e: MouseEvent) {
  pressedOutside = outside(e)
}
function onClick(e: MouseEvent) {
  if (pressedOutside && outside(e)) dialog.value!.close()
}

defineExpose({ open })
</script>

<template>
  <dialog ref="dialog" class="note" :style="light" :aria-labelledby="`${id}-title`" data-lenis-prevent
    @close="release" @pointerdown="onPress" @click="onClick">
    <!-- Bends the straight edge of the patch the way a trowel leaves it. -->
    <svg class="note__tools" aria-hidden="true">
      <filter :id="`${id}-edge`" x="-5%" y="-5%" width="110%" height="110%">
        <feTurbulence type="fractalNoise" baseFrequency="0.007 0.009" numOctaves="2" seed="7" />
        <feDisplacementMap in="SourceGraphic" scale="15" xChannelSelector="R" yChannelSelector="G" />
      </filter>
    </svg>
    <div v-if="note" class="note__patch">
      <div class="note__plaster" aria-hidden="true"><div :style="{ filter: `url(#${id}-edge)` }" /></div>
      <div class="note__scroll" tabindex="-1" autofocus>
        <h2 :id="`${id}-title`" class="note__title">{{ note.title }}</h2>
        <p v-if="note.lead" class="note__lead">{{ note.lead }}</p>
        <p v-for="(p, i) in paragraphs" :key="i" class="note__text">{{ p }}</p>
      </div>
      <button type="button" class="note__close" aria-label="Close" @click="dialog!.close()"><InkSign close /></button>
    </div>
  </dialog>
</template>

<style scoped>
.note {
  --slab: var(--plaster);
  --side: 1;
  --calm: cubic-bezier(0.3, 0.1, 0.2, 1);
  width: min(39rem, 100vw - 2 * var(--page-margin));
  max-width: none;
  max-height: none;
  margin: auto;
  padding: 0;
  border: 0;
  overflow: visible;
  background: none;
  color: var(--ink);
  opacity: 0;
  transform: translateY(14px);
  transition: opacity 0.4s ease, transform 0.4s ease, overlay 0.4s allow-discrete, display 0.4s allow-discrete;
}

.note[open] {
  opacity: 1;
  transform: none;
  transition-duration: 0.75s;
  transition-timing-function: var(--calm);
}

/* The wall stays in sight and goes on living, it only steps back. */
.note::backdrop {
  background: radial-gradient(farthest-side at 50% 50%, rgb(38 31 24 / 0.56), rgb(38 31 24 / 0.36));
  opacity: 0;
  transition: opacity 0.4s ease, overlay 0.4s allow-discrete, display 0.4s allow-discrete;
}

.note[open]::backdrop {
  opacity: 1;
  transition-duration: 0.75s;
}

@starting-style {
  .note[open] {
    opacity: 0;
    transform: translateY(14px);
  }

  .note[open]::backdrop {
    opacity: 0;
  }
}

.note__tools {
  position: absolute;
  width: 0;
  height: 0;
}

.note__patch {
  position: relative;
}

/* Lit from the left in the morning and from the right in the evening, like everything else: --side turns the picture over. */
.note__plaster {
  position: absolute;
  inset: 0;
  transform: scaleX(var(--side));
  filter:
    drop-shadow(-1px -1px 0 rgb(255 250 240 / 0.38))
    drop-shadow(1px 1.5px 0.5px rgb(40 30 20 / 0.42))
    drop-shadow(9px 13px 15px rgb(28 21 14 / 0.42));
}

.note__plaster div {
  height: 100%;
  border-radius: 14px;
  background: var(--slab) url('/wall/slab.webp') center / cover;
  background-blend-mode: hard-light;
}

.note__scroll {
  position: relative;
  box-sizing: border-box;
  max-height: calc(100dvh - 2 * var(--page-margin));
  padding: clamp(2.25rem, 7vw, 3.5rem) clamp(1.6rem, 7vw, 3.75rem);
  overflow-y: auto;
  overscroll-behavior: contain;
  outline: none;
  scrollbar-width: thin;
  scrollbar-color: color-mix(in srgb, var(--ink) 35%, transparent) transparent;
  /* Text leaves softly at both ends instead of being cut off by the edge, and makes room for the sign that closes. */
  mask-image:
    linear-gradient(transparent 14px, #000 44px, #000 calc(100% - 44px), transparent calc(100% - 14px)),
    radial-gradient(circle at calc(100% - 2.475rem) 2.475rem, transparent 1.2rem, #000 2.1rem);
  mask-composite: intersect;
}

.note__title,
.note__lead {
  margin: 0;
  font-weight: 400;
  font-synthesis: none;
  text-wrap: balance;
}

.note__title {
  padding-right: 2.5rem;
  font-family: var(--incisa);
  font-size: clamp(1.875rem, 1.4rem + 2vw, 2.625rem);
  line-height: 1.15;
}

.note__lead {
  margin-top: 0.55em;
  font-family: var(--mano);
  font-size: clamp(1.375rem, 1.2rem + 0.8vw, 1.625rem);
  line-height: 1.3;
  color: var(--pigment);
}

.note__text {
  margin: 1.1em 0 0;
  font-size: 1.0625rem;
  line-height: 1.65;
  text-wrap: pretty;
  overflow-wrap: break-word;
}

.note__lead + .note__text,
.note__title + .note__text {
  margin-top: 1.7em;
}

.note__close {
  position: absolute;
  top: 1.1rem;
  right: 1.1rem;
  width: 2.75rem;
  height: 2.75rem;
  padding: 0.5rem;
  border: 0;
  background: none;
  color: var(--pigment);
  cursor: pointer;
}

.note__close:focus-visible {
  outline: 1.5px solid currentcolor;
  border-radius: 50%;
}

@media (prefers-reduced-motion: reduce) {
  .note {
    transform: none !important;
  }
}

@media (forced-colors: active) {
  .note {
    border: 1px solid CanvasText;
    background: Canvas;
  }

  .note__plaster {
    display: none;
  }
}
</style>

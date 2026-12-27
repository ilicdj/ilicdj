<script setup lang="ts">
import type { Inscription, InscriptionLine, Place } from '~/content/inscriptions';
import { inscriptions, proofInscriptions } from '~/content/inscriptions';
import type { WallEngine } from '~/wall/engine';
import type { WallLayout } from '~/wall/wall.types';

const props = defineProps<{
  engine: WallEngine | undefined
  layout: WallLayout | undefined
}>()

const route = useRoute()
const blocks = import.meta.dev && route.query.proof === 'letters' ? proofInscriptions : inscriptions

const layer = useTemplateRef<HTMLElement>('layer')
useCarvedLetters(layer, () => props.engine, () => props.layout)

const note = useTemplateRef('note')
/** What the button behind a line opens: under the heading of its block, with the line itself as the first words. */
function noteOf(block: Inscription, line: InscriptionLine) {
  const { title, text } = typeof line.more === 'string' ? { title: undefined, text: line.more } : line.more!
  const heading = title ?? block.lines.find(l => l.as !== 'p')?.text ?? line.text
  return { title: heading, lead: heading === line.text ? undefined : line.text, text }
}
/** Fetched when somebody is about to press, so that the plaster is there when the note opens. */
const prepare = () => { new Image().src = '/wall/slab.webp' }

/** Places are plain numbers in wall units. The style sheet turns them into pixels, before any script has run. */
const place = (wide: Place, tall: Place) => ({
  '--x': wide.x, '--y': wide.y, '--w': wide.width,
  '--tall-x': tall.x, '--tall-y': tall.y, '--tall-w': tall.width,
})
const type = ({ size: [min, wall, max], tracking }: InscriptionLine) => ({ '--min': `${min / 16}rem`, '--size': wall, '--max': `${max / 16}rem`, 'letterSpacing': tracking ? `${tracking}em` : undefined })
</script>

<template>
  <div ref="layer" class="inscriptions" :style="layout ? { '--unit': `${layout.unit}px` } : undefined">
    <div v-for="block in blocks" :key="block.id" class="inscription" :class="{ 'inscription--night': block.night }"
      :style="place(block.wide, block.tall)">
      <component :is="line.as" v-for="(line, i) in block.lines" :key="i" class="inscription__line"
        :class="[`inscription__line--${line.face}`, { 'inscription__line--wide-only': line.wideOnly, 'inscription__line--more': line.more }]"
        :style="type(line)" :data-face="line.face" :data-tracking="line.tracking">{{ line.text }}<template
          v-if="line.more"><!--
        The text has to stay the first node: useCarvedLetters reads it there. The space ties the button to the last word.
        --><span aria-hidden="true">&nbsp;</span><button type="button" class="inscription__more" aria-haspopup="dialog"
            :aria-label="`Read more: ${noteOf(block, line).title}`" @pointerenter="prepare" @focus="prepare"
            @click="note!.open(noteOf(block, line))">
            <InkSign />
          </button></template></component>
    </div>
  </div>
  <WallNote ref="note" :engine="engine" />
</template>

<style scoped>
/*
 * This layer is the wall, laid over its picture: one wall unit is --unit. It moves with the page like the wall does, and like
 * the wall it stops at its foot while night falls. That is all `sticky` does here; no script moves the text.
 */
.inscriptions {
  /* The view is 28.6 wall units wide, on upright screens 28. The exact value comes with the renderer, as an inline style. */
  --unit: calc(100vw / 28.6);
  position: sticky;
  z-index: 1;
  /* `foot` in wall.config.ts. STARRY NIGHT, off for now: 133.8 */
  top: calc(100lvh - 126.2 * var(--unit));
  height: calc(126.2 * var(--unit));
  /* Whatever is written here later, it cannot make the page scroll sideways. */
  overflow-x: clip;
  pointer-events: none;
}

.inscription {
  position: absolute;
  top: calc(var(--y) * var(--unit));
  left: calc(50% + var(--x) * var(--unit));
  width: calc(var(--w) * var(--unit));
}

.inscription__line {
  margin: 0;
  width: fit-content;
  max-width: 100%;
  font-size: clamp(var(--min), var(--size) * var(--unit), var(--max));
  font-style: normal;
  font-weight: 400;
  font-synthesis: none;
  font-kerning: normal;
  /* The atlas has no ligatures. Both versions of a line have to have the same letters. */
  font-variant-ligatures: none;
  line-height: 1.3;
  text-wrap: balance;
  overflow-wrap: break-word;
  color: var(--ink);
  pointer-events: auto;
  /* cursor: text; */
  transition: opacity 0.25s ease;
}

/* On its way out of the view a line passes the navigation. Words over words cannot be read, so it leaves a little earlier. */
.inscription__line[data-leaving]:not([data-carved]) {
  opacity: 0;
}

.inscription__line--incisa {
  font-family: var(--incisa);
}

/* The endings of Mano reach beyond their own width on both sides. */
.inscription__line--mano {
  box-sizing: border-box;
  padding-inline: 0.12em;
  margin-left: -0.12em;
  font-family: var(--mano);
  color: var(--pigment);
}

.inscription__line+.inscription__line {
  margin-top: 0.3em;
}

/* The same words are cut into the wall behind this text. The text itself stays: it can be read out, searched, selected. */
.inscription__line[data-carved] {
  -webkit-text-fill-color: transparent;
}

/* As tall as the letters, so that the line keeps its height. Fingers get more room than one can see. */
.inscription__more {
  position: relative;
  display: inline-block;
  width: 0.86em;
  height: 0.86em;
  margin: 0;
  padding: 0;
  border: 0;
  vertical-align: -0.12em;
  font: inherit;
  font-size: clamp(var(--min), var(--size) * var(--unit), var(--max));
  background: none;
  color: var(--pigment);
  cursor: pointer;
  transition: opacity 0.25s ease, color 0.9s ease;
}

.inscription__more::after {
  content: '';
  position: absolute;
  inset: -0.7rem;
}

.inscription__more:focus-visible {
  outline: 1.5px solid currentcolor;
  outline-offset: 0.25em;
  border-radius: 50%;
}

/* The carved words fade before they reach the navigation, and their button with them. */
.inscription__line[data-leaving] .inscription__more {
  opacity: 0;
  pointer-events: none;
}

.inscription__line::selection {
  background: rgb(150 104 52 / 0.34);
}

@media (max-width: 760px) and (orientation: portrait) {
  .inscriptions {
    --unit: calc(100vw / 28);
  }

  .inscription {
    top: calc(var(--tall-y) * var(--unit));
    left: calc(50% + var(--tall-x) * var(--unit));
    width: calc(var(--tall-w) * var(--unit));
  }

  .inscription__line--wide-only:not(.inscription__line--more) {
    display: none;
  }

  /* No room for the words, but for their button. It has a size of its own. */
  .inscription__line--wide-only.inscription__line--more {
    font-size: 0;
  }

  /* It stands behind the heading. Below it there may already be a branch. */
  .inscription:has(.inscription__line--wide-only.inscription__line--more) {
    display: flex;
    align-items: center;
    gap: 0.7rem;
  }

  .inscription:has(.inscription__line--wide-only.inscription__line--more) .inscription__line {
    flex: none;
    margin-top: 0;
  }
}

@media (forced-colors: active) {
  .inscription__line {
    -webkit-text-fill-color: CanvasText;
    color: CanvasText;
    background: Canvas;
  }
}
</style>

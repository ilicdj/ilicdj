<!--
  Makes a small bird sit on one of the links of a list. When `at` changes it flies there, also if it has to turn round in
  mid-air, and reaching for the link it sits on makes it flutter up and come back down. Whoever does that too often hears
  about it: the bird goes after the cursor for a while before it returns to its link. In the section it loves it stays with
  the cursor out of affection, until the visitor goes somewhere else.
  The bird itself goes into the slot, see BirdSwallow.vue: a drawing that stands on the upper left corner of its parent and
  moves its parts with the custom properties set here. LinkBird needs a positioned parent that it shares with the list.
-->
<script setup lang="ts">
import { addTick } from '~/utils/ticker'

const { list, at, loves = '', flaps = 8.5, glides } = defineProps<{
  list: HTMLElement | null
  /** Which link it belongs to, counted from 0. */
  at: number
  /** The section it loves: the # part of the address of its link. */
  loves?: string
  /** Wingbeats per second. Large birds are slower. */
  flaps?: number
  /** Takes its time and holds its wings still halfway. */
  glides?: boolean
}>()

interface Point { x: number, y: number }
interface Flight {
  /** The curve through the air: start, two handles, end. */
  curve: [Point, Point, Point, Point]
  /** All times in milliseconds. */
  age: number
  crouch: number
  duration: number
  /** It was already in the air and only changes its mind. */
  airborne: boolean
  /** Flies somewhere, instead of fluttering on the spot. */
  travels: boolean
  /** Comes from somewhere on the page, not just from another link. */
  far: boolean
  turnFrom: number
}

const SETTLE = 420

/** The hover that is one too many, and how long the bird remembers the one before, in milliseconds. */
const PATIENCE = 5
const MEMORY = 8000
/** First it only stares, then it goes after the cursor. */
const STARE = 900
/** How long it gives away hearts after a click on the link it loves. */
const HEARTS = 10000
/** How it circles round the cursor: for how long, how wide, in radians per second, and at most in pixels per millisecond. */
const MOODS = {
  angry: { time: 7000, width: 50, height: 30, pace: 2.7, speed: 0.85, response: 190, haste: 1.5 },
  fond: { time: Infinity, width: 42, height: 22, pace: 1.7, speed: 0.6, response: 240, haste: 1.1 },
}

const bird = useTemplateRef<HTMLElement>('bird')
const shout = useTemplateRef<HTMLElement>('shout')
const placed = ref(false)
const shouting = ref(false)

interface Heart extends Point { id: number, size: number, drift: number, tilt: number }
/** They stay where they have left the bird, rise and fade. */
const hearts = ref<Heart[]>([])

// Changes every frame while it flies, so none of this is reactive.
let links: HTMLAnchorElement[] = []
let position: Point = { x: 0, y: 0 }
let velocity: Point = { x: 0, y: 0 }
/** 1 looks to the right, -1 to the left. It turns from `turn` to `side`. */
let side = 1
let turn = 1
let flight: Flight | undefined
/** Milliseconds since it has lost its patience, or its heart. */
let hunt: number | undefined
let mood: keyof typeof MOODS = 'angry'
/** Milliseconds for which it goes on giving away hearts, and until the next one. */
let inLove = 0
let nextHeart = 0
let inTheAir = false
/** Phase of the wingbeat, and how far it points down along its way, in degrees. */
let beat = 0
let dive = 0
/** How far the wings are open. */
let open = 0
let hovers = 0
let hoveredAt = 0
let fedUp = false
/** In the window, or undefined once it has left. Fingers do not have one. */
let cursor: Point | undefined
let stopTick: (() => void) | undefined
let pen: CanvasRenderingContext2D | null = null

const smooth = (from: number, to: number, value: number) => {
  const t = Math.min(Math.max((value - from) / (to - from), 0), 1)
  return t * t * (3 - 2 * t)
}

/** The top of the first letter of a link, measured from the parent of the bird. */
function perch(index: number): Point {
  const link = links[index]!
  const box = link.getBoundingClientRect()
  const origin = bird.value!.parentElement!.getBoundingClientRect()
  pen ??= document.createElement('canvas').getContext('2d')!
  pen.font = getComputedStyle(link).font
  const letter = pen.measureText(link.textContent!.trim().charAt(0))
  return {
    x: box.left - origin.left + letter.width / 2,
    // The box of an inline link begins at the ascender of its font, the letter a little below.
    y: box.top - origin.top + letter.fontBoundingBoxAscent - letter.actualBoundingBoxAscent,
  }
}

/** What a bird can move, as custom properties: angles in degrees, everything else as a share. The drawing decides what they do. */
function draw({ squash = 0, pitch = 0, wag = 0, tuck = 0, open = 0, near = 0, far = 0 } = {}) {
  const { style } = bird.value!
  const place = `translate(${position.x.toFixed(2)}px, ${position.y.toFixed(2)}px)`
  // `dive` turns it round its middle, which is a little above its feet.
  style.transform = `${place} scale(${(turn * (1 + squash / 2)).toFixed(3)}, ${(1 - squash).toFixed(3)}) translateY(-10px) rotate(${dive.toFixed(1)}deg) translateY(10px)`
  for (const [name, value] of Object.entries({ pitch, wag, tuck, open, near, far })) style.setProperty(`--${name}`, value.toFixed(3))
}

/** Above its head, or beside it where the window ends too soon. */
function drawShout() {
  const room = bird.value!.parentElement!.getBoundingClientRect().top + position.y - 16
  const up = Math.min(Math.max(room, 8), 20)
  shout.value!.style.transform = `translate(${(position.x + 14 - up / 2).toFixed(2)}px, ${(position.y - up).toFixed(2)}px)`
}

const ease = (delta: number, time: number) => 1 - Math.exp(-delta / time)
/** The way it is flying, in degrees below the horizon. */
const heading = () => Math.min(Math.max(Math.atan2(velocity.y, Math.abs(velocity.x)) * 180 / Math.PI, -50), 50)
  * smooth(0.03, 0.15, Math.hypot(velocity.x, velocity.y))
function lookAhead(delta: number) {
  if (Math.abs(velocity.x) > 0.04) side = Math.sign(velocity.x)
  turn += (side - turn) * ease(delta, 60)
}

function sit() {
  stopTick?.()
  stopTick = flight = hunt = undefined
  calmDown()
  inTheAir = false
  dive = open = 0
  velocity = { x: 0, y: 0 }
  side = turn = 1
  position = perch(at)
  draw()
}

/** To its link, or up and back down again if it is already there. */
function fly(travels: boolean) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return sit()

  const airborne = inTheAir
  const start = { ...position }
  const end = perch(at)
  const dx = end.x - start.x
  const distance = Math.hypot(dx, end.y - start.y)
  const duration = (travels ? 540 + Math.min(distance, 170) * 2.4 + Math.max(distance - 170, 0) * 0.7 : 640) * (glides ? 1.35 : 1)
  // Not higher than there is room above the bar.
  const room = bird.value!.parentElement!.getBoundingClientRect().top + end.y - bird.value!.firstElementChild!.clientHeight
  const lift = Math.min(Math.max(room, 4), travels ? 15 : 11) * 4 / 3

  const away = airborne
    // Goes on in the direction it already has. The factor is the slope at which the easing below begins.
    ? { x: start.x + velocity.x * duration / 3 / (Math.PI / 2), y: start.y + velocity.y * duration / 3 / (Math.PI / 2) }
    : { x: start.x + (travels ? dx * 0.1 : side * -9), y: start.y - lift }
  const back = { x: end.x + (travels ? Math.max(Math.min(dx * -0.18, 90), -90) : side * 11), y: end.y - lift }

  flight = { curve: [start, away, back, end], age: 0, crouch: airborne ? 0 : 90, duration, airborne, travels, far: distance > 200, turnFrom: turn }
  // It may have turned back right after leaving. Then there is no way to look along.
  if (Math.abs(dx) > 4) side = Math.sign(dx)
  if (!airborne) beat = 0
  begin()
}

function begin() {
  stopTick ??= addTick((_, delta) => {
    if (delta <= 0) return
    if (hunt === undefined) step(delta * 1000)
    else chase(delta * 1000)
    if (inLove > 0) giveHearts(delta * 1000)
  })
}

function step(delta: number) {
  if (!flight) return
  flight.age += delta
  const { curve: [a, b, c, d], age, crouch, duration, airborne, travels, far, turnFrom } = flight
  const landed = age - crouch - duration
  inTheAir = age > crouch && landed < 0
  if (fedUp && landed > 140) return loseTemper()
  if (landed >= SETTLE) return sit()

  const share = Math.min(Math.max((age - crouch) / duration, 0), 1)
  const t = airborne ? Math.sin(share * Math.PI / 2) : (1 - Math.cos(share * Math.PI)) / 2
  const along = (k: 'x' | 'y') => (1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * b[k] + 3 * (1 - t) * t ** 2 * c[k] + t ** 3 * d[k]
  const next = { x: along('x'), y: along('y') }
  velocity = { x: (next.x - position.x) / delta, y: (next.y - position.y) / delta }
  position = next

  open = (airborne ? 1 : smooth(0, 0.1, share)) * (1 - smooth(0.92, 1, share))
  if (age > crouch) beat += delta / 1000 * flaps * 2 * Math.PI
  const still = glides && travels ? smooth(0.32, 0.45, share) * (1 - smooth(0.64, 0.76, share)) : 0
  /** From -1, all the way down, to 1. Gliding wings are held a little above the back. */
  const stroke = (reach: number, lead: number) => open * (0.18 + 0.25 * still + reach * Math.sin(beat + lead) * (1 - still))
  const settling = Math.max(landed, 0)
  if (far && landed < 0) lookAhead(delta)
  else turn = far ? side : turnFrom + (side - turnFrom) * smooth(0, 0.18, share)
  dive += ((far ? heading() * (1 - smooth(0.7, 0.92, share)) : 0) - dive) * ease(delta, 70)
  if (landed > 0 && side < 0) {
    // It has come from the right. A small hop turns it round, or its tail would lie across the word.
    const hop = smooth(SETTLE * 0.4, SETTLE, landed)
    turn = side + (1 - side) * hop
    position.y -= 2.5 * Math.sin(hop * Math.PI)
  }
  draw({
    squash: landed > 0
      ? 0.24 * Math.exp(-settling / 110) * Math.sin(settling / 45)
      : airborne ? 0 : 0.2 * Math.sin(Math.min(age / (crouch * 1.7), 1) * Math.PI),
    // Upright when it starts and brakes, stretched out in between. On the spot it stays upright.
    pitch: open * (travels ? -18 + 36 * (airborne ? 1 : smooth(0, 0.3, share)) - 38 * smooth(0.6, 0.92, share) : -14),
    wag: landed > 0 ? 20 * Math.exp(-settling / 130) * Math.sin(settling / 40) : open * Math.sin(beat) * 4,
    tuck: open * (1 - smooth(0.68, 0.9, share)),
    open,
    near: stroke(0.95, 0.6),
    far: stroke(0.9, 0.2),
  })
}

/** Somebody reaches for its link. Every time counts, also while it is still fluttering from the last one. */
function hover(e: PointerEvent) {
  // A finger does not hover, it is already clicking.
  if (e.pointerType === 'touch' || hunt !== undefined || flight?.travels || !links[at]!.contains(e.target as Node)) return
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return
  hovers = e.timeStamp - hoveredAt < MEMORY ? hovers + 1 : 1
  hoveredAt = e.timeStamp
  if (hovers >= PATIENCE) fedUp = true
  if (!flight) fly(false)
}

const isLoved = (link?: HTMLAnchorElement) => loves !== '' && link?.hash === loves

/** Lets it stay with the cursor. False if there is none, or if the visitor does not want things to move. */
function accompany() {
  if (hunt !== undefined && mood === 'fond') return true
  if (!cursor || matchMedia('(prefers-reduced-motion: reduce)').matches) return false
  shouting.value = fedUp = false
  hovers = 0
  flight = undefined
  mood = 'fond'
  hunt = STARE
  begin()
  return true
}

/** Somebody has clicked a link. Going there is up to `at`, this is only about feelings. */
function click(e: MouseEvent) {
  const link = links.find(a => a.contains(e.target as Node))
  // The router has taken care of a real visit. Everything else opens somewhere else.
  if (!isLoved(link) || !e.defaultPrevented || matchMedia('(prefers-reduced-motion: reduce)').matches) return
  nextHeart = 0
  if (accompany()) inLove = HEARTS
  else {
    // Without a cursor the hearts are for the link.
    inLove = 2600
    if (link === links[at] && !flight) fly(false)
  }
}

let heartsGiven = 0
function giveHearts(delta: number) {
  inLove -= delta
  nextHeart -= delta
  if (nextHeart > 0) return
  // Many at first, then fewer and fewer.
  nextHeart = 330 + heartsGiven % 3 * 60 + Math.max(HEARTS - inLove, 0) * (hunt === undefined ? 0 : 0.07)
  const n = heartsGiven++
  hearts.value = [...hearts.value.slice(-11), {
    id: n,
    x: position.x + turn * 5 + [0, 6, -5, 3][n % 4]!,
    y: position.y - 17,
    size: [0.7, 0.5, 0.6][n % 3]!,
    drift: [-7, 8, 3, -4, 10][n % 5]!,
    tilt: [-14, 10, -5, 16][n % 4]!,
  }]
}
const fade = (id: number) => { hearts.value = hearts.value.filter(h => h.id !== id) }

function track(e: PointerEvent) {
  if (e.pointerType === 'touch') return
  cursor = { x: e.clientX, y: e.clientY }
  // Also when the page was opened here, or when the cursor comes back into the window.
  if (placed.value && isLoved(links[at])) accompany()
}

function calmDown() {
  shouting.value = fedUp = false
  inLove = 0
}

function comeHome() {
  hunt = undefined
  calmDown()
  fly(true)
}

function loseTemper() {
  flight = undefined
  mood = 'angry'
  hunt = hovers = 0
  velocity = { x: 0, y: 0 }
  position = perch(at)
  drawShout()
  shouting.value = true
}

/** Swallows do this with cats: they circle round the intruder until he has understood. In love it looks much the same. */
function chase(delta: number) {
  hunt! += delta
  const flown = hunt! - STARE
  if (flown < 0) {
    // Stretches up with a start, then stands and stares.
    const start = smooth(0, 80, hunt!) * (1 - smooth(80, 280, hunt!))
    position.y = perch(at).y - 5 * start
    drawShout()
    return draw({ squash: -0.22 * start })
  }
  const { time, width, height, pace, speed: fastest, response, haste } = MOODS[mood]
  if (!cursor || flown > time) return comeHome()

  if (!inTheAir) beat = 0
  inTheAir = true
  const origin = bird.value!.parentElement!.getBoundingClientRect()
  const angle = flown / 1000 * pace
  // The whole circle has to fit into the window, and above it there has to be room for a word or a heart.
  const goal = {
    x: Math.min(Math.max(cursor.x, width + 24), innerWidth - width - 24) + width * Math.cos(angle) - origin.left,
    y: Math.min(Math.max(cursor.y + 10, height + 42), innerHeight - height - 16) + height * Math.sin(angle) - origin.top,
  }
  // It wants to be there soon, but it is not faster than a bird, and it needs a moment to change its direction.
  const away = { x: goal.x - position.x, y: goal.y - position.y }
  const speed = Math.min(Math.hypot(away.x, away.y) * 0.0034, fastest * smooth(-100, 500, flown))
  const reach = Math.hypot(away.x, away.y) || 1
  velocity.x += (away.x / reach * speed - velocity.x) * ease(delta, response)
  velocity.y += (away.y / reach * speed - velocity.y) * ease(delta, response)
  position = { x: position.x + velocity.x * delta, y: position.y + velocity.y * delta }

  lookAhead(delta)
  dive += (heading() - dive) * ease(delta, 90)
  open += (1 - open) * ease(delta, 50)
  beat += delta / 1000 * flaps * haste * 2 * Math.PI
  // Downwards it lets itself fall with still wings.
  const still = glides ? smooth(0.12, 0.4, velocity.y) : 0
  const stroke = (reach: number, lead: number) => open * (0.18 + 0.25 * still + reach * Math.sin(beat + lead) * (1 - still))
  draw({ pitch: 18 * open, wag: open * Math.sin(beat) * 4, tuck: open, open, near: stroke(0.95, 0.6), far: stroke(0.9, 0.2) })
  drawShout()
  if (flown > 700) shouting.value = false
}

watch(() => list, (list, _, onCleanup) => {
  if (!list) return
  links = [...list.querySelectorAll('a')]
  if (!links.length) return
  const abort = new AbortController()
  const options = { passive: true, signal: abort.signal }
  list.addEventListener('pointerover', hover, options)
  list.addEventListener('click', click, options)
  addEventListener('pointermove', track, options)
  document.documentElement.addEventListener('pointerleave', () => { cursor = undefined }, options)

  // Also runs once at the beginning, and when the font of the page has arrived.
  const observer = new ResizeObserver(() => {
    // Away from the links it does not matter where they are.
    if (hunt !== undefined && inTheAir) return
    sit()
    placed.value = true
  })
  observer.observe(list)
  onCleanup(() => {
    abort.abort()
    observer.disconnect()
    calmDown()
    stopTick?.()
    stopTick = flight = hunt = undefined
  })
}, { immediate: true, flush: 'post' })

// Before it has been placed for the first time there is nothing to fly from.
watch(() => at, () => {
  if (!placed.value || (isLoved(links[at]) && accompany())) return
  if (hunt === undefined) fly(true)
  // An angry bird has no time for links, and finds the right one when it comes back. Affection ends where the visitor leaves.
  else if (mood === 'fond') comeHome()
})
</script>

<template>
  <span ref="bird" class="bird" :class="{ 'bird--placed': placed }" aria-hidden="true"><slot /></span>
  <span ref="shout" class="shout" :class="{ 'shout--out': shouting }" aria-hidden="true"><InkShout /></span>
  <span
    v-for="{ id, x, y, size, drift, tilt } in hearts" :key="id" class="heart" aria-hidden="true"
    :style="{ 'left': `${x}px`, 'top': `${y}px`, 'width': `${size}rem`, '--drift': `${drift}px`, '--tilt': `${tilt}deg` }"
    @animationend="fade(id)"><InkHeart /></span>
</template>

<style scoped>
/* A point without size: where its feet are. */
.bird {
  --pitch: 0;
  --wag: 0;
  --tuck: 0;
  --open: 0;
  --near: 0;
  --far: 0;

  position: absolute;
  top: 0;
  left: 0;
  width: 0;
  height: 0;
  transform-origin: 0 0;
  pointer-events: none;
  opacity: 0;
  transition: opacity 0.6s ease;
}

.bird--placed {
  opacity: 1;
}

/* Its lower left corner follows the bird. */
.shout {
  position: absolute;
  top: 0;
  left: 0;
  width: 0;
  height: 0;
  color: var(--pigment);
  pointer-events: none;
}

.shout > * {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 0.975rem;
  height: 0.9rem;
  transform-origin: 20% 100%;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.shout--out > * {
  opacity: 1;
  transition-duration: 0.05s;
  animation: shout 0.42s cubic-bezier(0.3, 0.6, 0.3, 1);
}

/* The red of the wall's handwriting, but warmer. */
.heart {
  position: absolute;
  color: #b23a2b;
  pointer-events: none;
  opacity: 0;
  animation: heart 1.5s ease-out;
}

:root[data-night] .heart {
  color: #f2957f;
}

@keyframes heart {
  0% { opacity: 0; transform: translate(-50%, -50%) scale(0.2) rotate(0deg); }
  18% { opacity: 1; transform: translate(-50%, calc(-50% - 5px)) scale(1.15) rotate(calc(var(--tilt) * 0.4)); }
  30% { transform: translate(calc(-50% + var(--drift) * 0.2), calc(-50% - 9px)) scale(1) rotate(calc(var(--tilt) * 0.6)); }
  60% { opacity: 0.95; }
  100% { opacity: 0; transform: translate(calc(-50% + var(--drift)), calc(-50% - 27px)) scale(0.85) rotate(var(--tilt)); }
}

@keyframes shout {
  0% { transform: scale(0.2) rotate(-24deg); }
  45% { transform: scale(1.3) rotate(9deg); }
  70% { transform: scale(0.94) rotate(-4deg); }
  100% { transform: none; }
}
</style>

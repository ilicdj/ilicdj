<!-- The first bird: a slender black one with a long tail. Only the drawing, LinkBird.vue makes it move. -->
<template>
  <svg class="crow" viewBox="0 0 100 80">
    <g class="crow__body">
      <path class="crow__wing crow__wing--far" d="M70 35C68 14 56-10 30-26c-1 10 1 17 5 24-1 5 2 11 6 15 0 6 3 14 8 22z" />
      <path class="crow__legs" d="M54 57l1.5 16.5M50 74h10M62 57l2.5 16.5M59 74h10" />
      <path class="crow__tail" d="M36 38C26 45 14 51 2 56l1 3 4 .5.5 3C18 61 30 58 40 54z" />
      <path d="M66 11C57 21 42 25 32 38c-4 6-3 12 3 16 11 8 29 9 39-1 8-8 11-17 12-29z" />
      <path class="crow__head" fill-rule="evenodd" d="M62 20C62 10 69 4 77 4c6 0 10 3 12 8l9.500 5.500-10 3C87 28 82 33 75 33c-8 0-13-5-13-13zm17.500-6.500a2.600 2.600 0 1 0 5.200 0 2.600 2.600 0 1 0-5.200 0z" />
      <path class="crow__wing" d="M70 35C68 14 56-10 30-26c-1 10 1 17 5 24-1 5 2 11 6 15 0 6 3 14 8 22z" />
    </g>
  </svg>
</template>

<style scoped>
.crow {
  --size: 1.625rem;

  position: absolute;
  /* It stands on the point 60, 74.5 of the picture. */
  top: calc(-0.745 * var(--size));
  left: calc(-0.6 * var(--size));
  width: var(--size);
  height: calc(0.8 * var(--size));
  overflow: visible;
  fill: currentcolor;
}

.crow__body {
  transform: rotate(calc(var(--pitch) * 1deg));
  transform-origin: 56px 44px;
}

.crow__tail {
  transform: rotate(calc(var(--wag) * 1deg));
  transform-origin: 32px 47px;
}

.crow__legs {
  fill: none;
  stroke: currentcolor;
  stroke-width: 3;
  stroke-linecap: round;
  stroke-linejoin: round;
  transform: rotate(calc(var(--tuck) * 50deg)) scaleY(calc(1 - var(--tuck) * 0.6));
  transform-origin: 56px 58px;
}

/* Seen from the side a beating wing only gets taller and flatter, and folded it disappears in front of the body. */
.crow__wing {
  transform: scale(calc(0.4 + var(--open) * 0.6), var(--near));
  transform-origin: 58px 34px;
}

.crow__wing--far {
  transform: translateX(8px) scale(calc(0.4 + var(--open) * 0.6), var(--far));
}

/* Birds do not turn their head, it is suddenly somewhere else. */
.crow__head {
  transform-origin: 72px 26px;
  animation: glance 9s infinite;
}

@keyframes glance {
  0%, 38%, 47%, 71%, 80%, 100% { transform: none; }
  39%, 46% { transform: rotate(-13deg); }
  72%, 75% { transform: rotate(16deg); }
  76%, 79% { transform: rotate(5deg); }
}

@media (prefers-reduced-motion: reduce) {
  .crow__head {
    animation: none;
  }
}
</style>

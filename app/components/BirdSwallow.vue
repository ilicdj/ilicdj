<!-- A swallow like the ones on the wall: one line from the beak to the forked tail, no eye. Only the drawing, LinkBird.vue makes it move. -->
<template>
  <svg class="swallow" viewBox="0 0 120 80">
    <g class="swallow__body">
      <path class="swallow__wing swallow__wing--far" d="M87 25C70 20 46 38 24 66 42 55 60 54 72 48 83 42.500 90 34 87 25z" />
      <path class="swallow__legs" d="M74 54l1.300 11.500M79.500 52l1.300 13.500" />
      <path d="M105.500 20.300L100 17.300C98 12.800 94.200 10.800 89.800 11.500 82.500 12.700 80 19.500 73 26 63 35 52 42 42 50 30 59.500 16 67.500 0 72.500 14 71.500 26 68.500 36.500 63 29.500 69.500 21 75 11 79.500 30 76 46.500 67.500 58 57 71.500 56 85 51 92.500 41.500 97.500 35 98.300 28 100.800 23.600z" />
      <path class="swallow__wing" d="M87 25C70 20 46 38 24 66 42 55 60 54 72 48 83 42.500 90 34 87 25z" />
    </g>
  </svg>
</template>

<style scoped>
.swallow {
  --size: 2rem;

  position: absolute;
  /* It stands on the point 78, 66 of the picture. */
  top: calc(var(--size) * -66 / 120);
  left: calc(var(--size) * -78 / 120);
  width: var(--size);
  height: calc(var(--size) * 80 / 120);
  overflow: visible;
  fill: currentcolor;
}

.swallow__body {
  /* It sits upright already, so it lowers its head more than it raises it. */
  transform: rotate(calc((max(var(--pitch) * 1.15, var(--pitch) * 0.45) + var(--wag) * 0.25) * 1deg));
  transform-origin: 78px 40px;
}

.swallow__legs {
  fill: none;
  stroke: currentcolor;
  stroke-width: 2.2;
  stroke-linecap: round;
  opacity: calc(1 - var(--tuck));
}

/* Folded, a wing lies along the back and cannot be seen. In the air it swings round the shoulder and grows into a long blade,
   higher above the body than below it. */
.swallow__wing {
  transform:
    rotate(calc((max(var(--near) * 54, var(--near) * 34) + var(--open) * 20 - 8) * 1deg))
    scale(calc(0.86 + var(--open) * 0.54), calc(0.6 + var(--open) * 0.6));
  transform-origin: 82px 31px;
}

.swallow__wing--far {
  transform:
    translateX(calc(var(--open) * 5px))
    rotate(calc((max(var(--far) * 54, var(--far) * 34) + var(--open) * 20 - 8) * 1deg))
    scale(calc(0.86 + var(--open) * 0.48), calc(0.6 + var(--open) * 0.52));
}
</style>

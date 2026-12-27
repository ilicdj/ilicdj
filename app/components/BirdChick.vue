<!-- A round little bird, drawn with one line from head to tail. Only the drawing, LinkBird.vue makes it move. -->
<template>
  <svg class="chick" viewBox="0 0 100 100">
    <g class="chick__body">
      <path class="chick__wing chick__wing--far" d="M62 56C60 36 46 16 27 10c-6-2-10 2-9 8 2 18 10 32 25 42z" />
      <path class="chick__legs" d="M46 80v15M59 80v15" />
      <path class="chick__beak" d="M85 39l8 4.500-7.500 4.500z" />
      <path fill-rule="evenodd" d="M59 15C77 15 87 28 87 44c0 27-14 43-37 43C28 87 14 76 8 60c-2-4 2-7 6-5C25 59 33 51 37 38 41 24 48 15 59 15zM65.500 39a5.300 5.300 0 1 0 10.600 0 5.300 5.300 0 1 0-10.600 0z" />
      <path class="chick__wing" d="M62 56C60 36 46 16 27 10c-6-2-10 2-9 8 2 18 10 32 25 42z" />
    </g>
  </svg>
</template>

<style scoped>
.chick {
  --size: 1.25rem;

  position: absolute;
  /* It stands on the point 52.5, 97 of the picture. */
  top: calc(-0.97 * var(--size));
  left: calc(-0.525 * var(--size));
  width: var(--size);
  height: var(--size);
  overflow: visible;
  fill: currentcolor;
  stroke-linecap: round;
  stroke-linejoin: round;
}

/* The tail is part of the body, so all of it bobs. */
.chick__body {
  transform: rotate(calc((var(--pitch) * 0.8 + var(--wag) * 0.5) * 1deg));
  transform-origin: 50px 66px;
}

.chick__beak {
  stroke: currentcolor;
  stroke-width: 3;
}

.chick__legs {
  fill: none;
  stroke: currentcolor;
  stroke-width: 4.5;
  transform: rotate(calc(var(--tuck) * 35deg)) scaleY(calc(1 - var(--tuck) * 0.45));
  transform-origin: 52px 80px;
}

/* Seen from the side a beating wing only gets taller and flatter, and folded it disappears in front of the body.
   Both stay behind the eye, which is a hole. */
.chick__wing {
  transform: translateX(-7px) scale(calc(0.4 + var(--open) * 0.6), var(--near));
  transform-origin: 52px 57px;
}

.chick__wing--far {
  transform: translateX(1px) scale(calc(0.4 + var(--open) * 0.6), var(--far));
}
</style>

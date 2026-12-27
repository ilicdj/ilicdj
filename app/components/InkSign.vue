<!-- A small ring and a plus, drawn with the pen of Fresco Mano. Turned by an eighth it closes what it has opened. -->
<script setup lang="ts">
defineProps<{ close?: boolean }>()
</script>

<template>
  <svg class="sign" :class="{ 'sign--close': close }" viewBox="0 0 40 40" fill="none" aria-hidden="true">
    <circle class="sign__wash" cx="20" cy="20" r="16" />
    <path d="M21.6 3.5C11.2 2.7 3.4 10 3.3 20.3c-.1 9.8 7.3 16.5 16.8 16.4 9.7-.1 16.8-7.2 16.6-16.9C36.5 11.3 30.6 4.8 23.6 3.3" />
    <path class="sign__cross" d="M20.1 12.4c.3 5 .1 10-.2 15.1M12.4 20.3c5.1-.5 10.1-.6 15.2-.2" />
  </svg>
</template>

<style scoped>
.sign {
  display: block;
  width: 100%;
  height: 100%;
  overflow: visible;
  stroke: currentcolor;
  stroke-width: 1.9;
  stroke-linecap: round;
}

.sign__wash {
  fill: currentcolor;
  stroke: none;
  opacity: 0;
  transition: opacity 0.45s ease;
}

.sign__cross {
  stroke-width: 2.3;
  transform-origin: 20px 20px;
}

.sign--close .sign__cross {
  transform: rotate(45deg);
}

:is(button:hover, button:focus-visible) .sign__wash {
  opacity: 0.17;
}
</style>

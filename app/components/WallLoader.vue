<script setup lang="ts">
/** How much of the wall has been downloaded, 0…1. */
defineProps<{ share: number }>()
</script>

<!-- A groove in the bare plaster that fills with pigment while the wall is on its way. -->
<template>
  <div class="loader" :class="{ 'loader--here': share >= 1 }" :style="{ '--share': share }" role="progressbar" aria-label="Loading the wall" :aria-valuenow="Math.round(share * 100)">
    <div class="loader__groove"><div class="loader__pigment" /></div>
  </div>
</template>

<style scoped>
/* No `display` here: without JavaScript CreativeWall.vue hides this element. */
.loader {
  position: fixed;
  top: 50%;
  left: 50%;
  width: clamp(8.5rem, 14vw, 13rem);
  translate: -50% -50%;
  pointer-events: none;
}

/* Who has the wall in the cache should not see a loader flash by. This runs before any script does. */
.loader__groove {
  height: 3px;
  overflow: hidden;
  border-radius: 2px;
  background: rgb(27 26 24 / 0.13);
  /* Light from above, as on the wall: the upper edge throws a shadow, the lower one catches the sun. */
  box-shadow: inset 0 1px 1px rgb(27 26 24 / 0.22), 0 1px 0 rgb(255 255 255 / 0.4);
  animation: loader-appear 0.7s 0.35s ease both;
}

@keyframes loader-appear {
  from { opacity: 0; }
}

/*
 * The download is four fifths of the way. Unpacking and compiling come after it and cannot be measured, and they block the
 * page for a second or two of the three or four they take. So the rest is one slow transition: the browser moves it on its own, without the page.
 * The colour is --pigment by day. The variable already turns light here when the visitor arrives at night.
 */
.loader__pigment {
  height: 100%;
  border-radius: inherit;
  background: #5a2016;
  transform: scaleX(calc(var(--share) * 0.8));
  transform-origin: left;
  transition: transform 0.4s ease-out;
}

.loader--here .loader__pigment {
  transform: scaleX(0.985);
  transition: transform 4.5s cubic-bezier(0.25, 0.45, 0.55, 1);
}

/* The wall is there: the groove is filled to its end and closes while the wall fades in. */
.loader-leave-active {
  transition: opacity 0.6s 0.2s ease;
}

.loader-leave-active .loader__pigment {
  transform: none;
  transition: transform 0.3s ease-out;
}

.loader-leave-to {
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .loader .loader__pigment {
    transition: none;
  }
}

@media (forced-colors: active) {
  .loader__groove {
    outline: 1px solid CanvasText;
  }

  .loader__pigment {
    background: CanvasText;
  }
}
</style>

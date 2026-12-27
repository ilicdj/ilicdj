const clamp = (v: number) => Math.max(0, Math.min(1, v))
const toScreen = (v: number) => Math.round(255 * (v <= 0.0031308 ? 12.92 * v : 1.055 * v ** (1 / 2.4) - 0.055))

/** The colour of the lit wall itself. `bare`: linear. */
export const wallColour = (bare: number[]) => `rgb(${bare.map(v => toScreen(clamp(v))).join(' ')})`

/**
 * Colour of a patch of plaster in the light of the hour. `bare`: the lit wall, linear.
 * Around sunset the wall is a middle grey on which no small text can be read. The patch keeps the hue of the hour, but by
 * day it is never that dark, and by night, when the text is pale, never that bright.
 */
export function slabColour(bare: [number, number, number], night: boolean) {
  const brightness = 0.2126 * bare[0] + 0.7152 * bare[1] + 0.0722 * bare[2]
  const wanted = night ? Math.min(0.05, Math.max(0.018, brightness)) : Math.min(0.68, Math.max(0.46, brightness))
  return wallColour(bare.map(v => v * wanted / Math.max(brightness, 1e-4)))
}

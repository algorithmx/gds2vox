import type { MaterialState } from "./types";

// Bright, light colors for all materials except substrate
const BRIGHT_COLORS: [number, number, number][] = [
  [0.40, 0.90, 1.00],  // Bright cyan
  [1.00, 0.50, 0.80],  // Bright pink
  [1.00, 0.85, 0.30],  // Bright yellow/gold
  [0.50, 1.00, 0.50],  // Bright green
  [1.00, 0.60, 0.30],  // Bright orange
  [0.80, 0.50, 1.00],  // Bright purple
  [0.30, 0.90, 0.90],  // Bright teal
  [1.00, 0.75, 0.50],  // Bright peach
];

// Substrate - darker, earthy tone
const SUBSTRATE_COLOR: [number, number, number] = [0.55, 0.45, 0.35];

export function buildMaterialStates(
  names: Map<number, string>,
): Map<number, MaterialState> {
  const states = new Map<number, MaterialState>();
  let colorIdx = 0;

  for (const [id, name] of names) {
    if (id === 0) continue;
    const lower = name.toLowerCase();
    let color: [number, number, number];
    let alpha: number;

    if (lower.includes("substrate")) {
      // Substrate gets the darker color
      color = SUBSTRATE_COLOR;
      alpha = 0.95;
    } else {
      // Everything else gets bright, light colors
      color = BRIGHT_COLORS[colorIdx % BRIGHT_COLORS.length];
      colorIdx++;
      alpha = 0.95;
    }

    states.set(id, { id, name, color, alpha, visible: true });
  }

  return states;
}

import * as THREE from "three";

import type { SurfaceSample } from "./SurfaceSample";

export interface StrokeInstance {
  readonly group: THREE.Group;

  update(dt: number, time: number): void;
  finishGrowth(): void;
  applySettings?(settings: unknown): void;
  dispose(): void;
}

export interface PaintMode<Settings> {
  readonly id: string;

  createStroke(
    samples: readonly SurfaceSample[],
    seed: number,
    settings: Settings,
  ): StrokeInstance;
}

export interface StrokeRecord<Settings> {
  readonly id: number;
  readonly seed: number;
  readonly modeId: string;
  readonly samples: readonly SurfaceSample[];
  readonly settings: Settings;
  readonly instance: StrokeInstance;
}

export function updateStrokes(
  strokes: Iterable<StrokeRecord<unknown>>,
  dt: number,
  time: number,
): void {
  for (const stroke of strokes) {
    stroke.instance.update(dt, time);
  }
}

export function disposeStroke(stroke: StrokeRecord<unknown>): void {
  stroke.instance.dispose();
  stroke.instance.group.removeFromParent();
}

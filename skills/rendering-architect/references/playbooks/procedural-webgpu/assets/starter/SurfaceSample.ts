import * as THREE from "three";

export interface SurfaceSample {
  readonly position: THREE.Vector3;
  readonly normal: THREE.Vector3;
  readonly local: THREE.Vector3;
  readonly localNormal: THREE.Vector3;
}

export interface TangentFrame {
  readonly tangent: THREE.Vector3;
  readonly bitangent: THREE.Vector3;
  readonly normal: THREE.Vector3;
}

export function captureSurfaceSample(
  object: THREE.Object3D,
  worldPosition: THREE.Vector3,
  worldNormal: THREE.Vector3,
): SurfaceSample {
  object.updateWorldMatrix(true, false);

  const inverseWorld = new THREE.Matrix4().copy(object.matrixWorld).invert();
  const localNormalMatrix = new THREE.Matrix3().getNormalMatrix(inverseWorld);

  const local = worldPosition.clone().applyMatrix4(inverseWorld);
  const localNormal = worldNormal
    .clone()
    .applyMatrix3(localNormalMatrix)
    .normalize();

  return {
    position: worldPosition.clone(),
    normal: worldNormal.clone().normalize(),
    local,
    localNormal,
  };
}

export function worldSample(
  object: THREE.Object3D,
  sample: SurfaceSample,
): { position: THREE.Vector3; normal: THREE.Vector3 } {
  object.updateWorldMatrix(true, false);

  const normalMatrix = new THREE.Matrix3().getNormalMatrix(object.matrixWorld);
  return {
    position: sample.local.clone().applyMatrix4(object.matrixWorld),
    normal: sample.localNormal.clone().applyMatrix3(normalMatrix).normalize(),
  };
}

export function buildTangentFrame(
  normal: THREE.Vector3,
  epsilon = 1e-5,
): TangentFrame {
  const n = normal.clone().normalize();
  const axes = [
    new THREE.Vector3(1, 0, 0),
    new THREE.Vector3(0, 1, 0),
    new THREE.Vector3(0, 0, 1),
  ];

  axes.sort((a, b) => Math.abs(a.dot(n)) - Math.abs(b.dot(n)));

  let tangent = axes[0].clone().cross(n);
  if (tangent.lengthSq() <= epsilon * epsilon) {
    tangent = axes[1].clone().cross(n);
  }
  if (tangent.lengthSq() <= epsilon * epsilon) {
    throw new Error("Unable to construct a stable tangent frame");
  }

  tangent.normalize();
  const bitangent = n.clone().cross(tangent).normalize();
  return { tangent, bitangent, normal: n };
}

export function resampleByDistance(
  samples: readonly SurfaceSample[],
  spacing: number,
): SurfaceSample[] {
  if (spacing <= 0 || samples.length <= 1) {
    return samples.map(cloneSample);
  }

  const output: SurfaceSample[] = [cloneSample(samples[0])];
  let previous = cloneSample(samples[0]);
  let carry = 0;

  for (let index = 1; index < samples.length; index += 1) {
    const current = samples[index];
    let segmentStart = previous;
    const segmentEnd = current;

    while (true) {
      const distance = segmentStart.local.distanceTo(segmentEnd.local);
      if (distance <= epsilonFor(spacing)) {
        carry += distance;
        break;
      }

      const remaining = spacing - carry;
      if (distance < remaining) {
        carry += distance;
        break;
      }

      const alpha = remaining / distance;
      const emitted = interpolateSample(segmentStart, segmentEnd, alpha);
      output.push(emitted);
      segmentStart = emitted;
      carry = 0;
    }

    previous = cloneSample(segmentEnd);
  }

  const last = samples[samples.length - 1];
  if (output[output.length - 1].local.distanceTo(last.local) > epsilonFor(spacing)) {
    output.push(cloneSample(last));
  }
  return output;
}

function cloneSample(sample: SurfaceSample): SurfaceSample {
  return {
    position: sample.position.clone(),
    normal: sample.normal.clone().normalize(),
    local: sample.local.clone(),
    localNormal: sample.localNormal.clone().normalize(),
  };
}

function interpolateSample(
  from: SurfaceSample,
  to: SurfaceSample,
  alpha: number,
): SurfaceSample {
  return {
    position: from.position.clone().lerp(to.position, alpha),
    normal: from.normal.clone().lerp(to.normal, alpha).normalize(),
    local: from.local.clone().lerp(to.local, alpha),
    localNormal: from.localNormal.clone().lerp(to.localNormal, alpha).normalize(),
  };
}

function epsilonFor(spacing: number): number {
  return Math.max(spacing * 1e-6, 1e-8);
}

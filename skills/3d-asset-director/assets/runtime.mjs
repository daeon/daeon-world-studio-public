// Dependency-free geometry for a right-handed Y-up host. Positions in metres, +Z model front.
export function turn(profile, segments = 24) {
  // Smooth open skin, [height, radius] bottom to top. Duplicate the UV seam.
  if (!Array.isArray(profile) || profile.length < 2 || !Number.isInteger(segments) ||
      segments < 3 || segments > 4096 || profile.length * (segments + 1) > 2e6)
    throw new RangeError("invalid profile or segment budget");
  profile.forEach(([y, r], i) => {
    if (!Number.isFinite(y) || !Number.isFinite(r) || r <= 0 || (i && y <= profile[i - 1][0]))
      throw new RangeError("positive radii and increasing heights required");
  });
  const stride = segments + 1, n = stride * profile.length;
  const position = new Float32Array(n * 3), normal = new Float32Array(n * 3);
  const uv = new Float32Array(n * 2);
  const Index = n > 65535 ? Uint32Array : Uint16Array;
  const index = new Index(6 * segments * (profile.length - 1));
  let write = 0;
  for (let i = 0; i < profile.length; ++i) {
    const [y, r] = profile[i];
    const prev = profile[Math.max(0, i - 1)], next = profile[Math.min(profile.length - 1, i + 1)];
    const slope = (next[1] - prev[1]) / (next[0] - prev[0]);
    const norm = 1 / Math.hypot(1, slope);
    for (let j = 0; j <= segments; ++j) {
      const theta = Math.PI * 2 * (j % segments) / segments;
      const x = Math.cos(theta), z = Math.sin(theta), a = i * stride + j;
      position.set([r * x, y, r * z], 3 * a);
      normal.set([norm * x, -norm * slope, norm * z], 3 * a);
      uv.set([j / segments, (y - profile[0][0]) / (profile.at(-1)[0] - profile[0][0])], 2 * a);
      if (j < segments && i + 1 < profile.length) {
        index.set([a, a + stride, a + stride + 1, a, a + stride + 1, a + 1], write);
        write += 6;
      }
    }
  }
  return {position, normal, uv, index};
}

export function geometry(THREE, buffers) {
  const g = new THREE.BufferGeometry();
  for (const name of ["position", "normal", "uv"]) {
    if (buffers[name]) g.setAttribute(name, new THREE.BufferAttribute(buffers[name], name === "uv" ? 2 : 3));
  }
  if (buffers.index) g.setIndex(new THREE.BufferAttribute(buffers.index, 1));
  g.computeBoundingBox();
  g.computeBoundingSphere();
  return g;
}

export function assemble(THREE, data) {
  if (data.format !== "rigid-1") throw new TypeError("expected meshkit sidecar");
  const root = new THREE.Group(), parts = new Map(), owned = [];
  for (const entry of data.nodes) {
    const parent = entry.parent === null ? root : parts.get(entry.parent);
    if (!parent || parts.has(entry.name)) throw new Error("invalid hierarchy");
    let object;
    if (entry.p) {
      const g = geometry(THREE, {position: Float32Array.from(entry.p.flat()),
                                 normal: Float32Array.from(entry.n.flat())});
      const m = new THREE.MeshStandardMaterial({color: new THREE.Color(...entry.rgb),
                       roughness: entry.rough, metalness: entry.metal});
      owned.push(g, m);
      object = new THREE.Mesh(g, m);
    } else {
      object = new THREE.Group();
    }
    object.name = entry.name;
    object.position.fromArray(entry.at);
    parent.add(object);
    parts.set(entry.name, object);
  }
  return {root, parts, dispose() {
    root.removeFromParent();
    for (const item of owned.splice(0)) item.dispose();
    parts.clear();
  }};
}

// Pure presentation helpers. Angles are radians, time is in seconds.
// Coordinate convention for the small reference camera is right, up, forward (+Z).
const clamp = (x, lo, hi) => Math.max(lo, Math.min(x, hi));
const unit = x => clamp(x, 0, 1);
const angle = a => Math.atan2(Math.sin(a), Math.cos(a));
const finite = (...xs) => {
  if (!xs.every(Number.isFinite)) throw new TypeError('expected finite numbers');
};
const vec = p => {
  if (!Array.isArray(p) || p.length !== 3) throw new TypeError('expected XYZ');
  finite(...p);
};
const sub = (p, q) => p.map((x, i) => x - q[i]);
const add = (p, q) => p.map((x, i) => x + q[i]);
function rotate([x,y,z], yaw) {
  const c = Math.cos(yaw), s = Math.sin(yaw);
  return [c*x + s*z, y, c*z - s*x];
}

// Use source frames for a cut, never feed the seek back to the simulation.
export function shotAt(cuts, frame) {
  if (!Array.isArray(cuts) || !Number.isSafeInteger(frame) || frame < 0)
    throw new RangeError('invalid edit');
  let offset = 0, hit = null;
  for (const {id, first, end} of cuts) {
    if (typeof id !== 'string' || !id.trim() || !Number.isSafeInteger(first) ||
        !Number.isSafeInteger(end) || first < 0 || end <= first) throw new RangeError('bad clip');
    const length = end - first;
    if (frame >= offset && frame < offset + length)
      hit = {id, local: first + (frame - offset), start: offset};
    offset += length;
  }
  return hit;
}

export function lookAhead({heading, bearing, limit, weight, manual = false, visible = true}) {
  finite(heading, bearing, limit, weight);
  if (limit < 0) throw new RangeError('invalid gaze limit');
  const d = angle(bearing - heading);
  if (manual || !visible || Math.abs(d) >= Math.PI/2) return heading;
  return heading + clamp(d * unit(weight), -limit, limit);
}

export function lens({base, spread, speed, previous, dt, reduced = false, reset = false}) {
  finite(base, spread, speed, dt);
  if (dt < 0) throw new RangeError('invalid presentation interval');
  const fov = base + (reduced ? 0 : spread * unit(speed));
  if (!(fov > 0 && fov < Math.PI)) throw new RangeError('invalid field of view');
  if (previous != null) finite(previous);
  const rate = reduced || reset || previous == null || !dt ? 0 : (fov-previous) / dt;
  return {fov, rate, accent: unit(Math.abs(rate)/1.6)};
}

export function project(point, {eye, yaw, fov, width, height, left = 0, top = 0,
                                  near = .05, far = 1e5}, blocker = null) {
  vec(point); vec(eye); finite(yaw,fov,width,height,left,top,near,far);
  if (!(fov > 0 && fov < Math.PI && width > 0 && height > 0 && near > 0 && near < far))
    throw new RangeError('invalid camera');
  if (blocker != null) finite(blocker);
  const [x,y,z] = rotate(sub(point, eye), -yaw);
  if (z < near || z > far || (blocker != null && blocker < z)) return null;
  const scale = height/(2*z*Math.tan(fov/2));
  const u = x*scale, v = y*scale;
  if (Math.abs(u) > width/2 || Math.abs(v) > height/2) return null;
  return [left + width/2 + u, top + height/2 - v, z];
}

// Rigid yaw mounts only. For a general rig use deformed contact points and full transforms.
export function attach(local, mount) {
  vec(local); vec(mount.origin); finite(mount.yaw);
  return add(mount.origin, rotate(local, mount.yaw));
}
export function relative(point, mount) {
  vec(point); vec(mount.origin); finite(mount.yaw);
  return rotate(sub(point,mount.origin), -mount.yaw);
}
export function transfer(point, source, receiver) {
  return relative(attach(point,source), receiver);
}
export function pointVelocity(point, mount, velocity, yawRate) {
  vec(point); vec(mount.origin); vec(velocity); finite(yawRate);
  const [x,,z] = sub(point, mount.origin);
  return add(velocity, [yawRate*z,0,-yawRate*x]);
}

// Incident and displaced samples must both see beyond the same interface.
export function refractOffset({coverage, surface, source, displaced, u, delta}) {
  finite(coverage, surface, source, displaced, u, delta);
  const shift = delta * unit(coverage);
  if (surface <= 0 || Math.min(source,displaced) <= surface ||
      Math.min(u,u+shift) < 0 || Math.max(u,u+shift) > 1) return 0;
  return shift;
}

// Exact area of a periodic stripe for a one-dimensional box footprint.
export function stripe(phase, footprint, duty) {
  finite(phase,footprint,duty);
  if (footprint <= 0 || duty < 0 || duty > 1) throw new RangeError('invalid stripe');
  const integral = x => Math.floor(x)*duty + Math.min(x-Math.floor(x), duty);
  return unit((integral(phase+footprint/2) - integral(phase-footprint/2))/footprint);
}

// Alpha remains the authority for fine holes. Progress may come from any authored path.
export function reveal(alpha, progress, time, feather = .05, reduced = false) {
  finite(alpha,progress,time,feather);
  if (feather <= 0 || feather > 1) throw new RangeError('invalid feather');
  if (reduced || time >= 1) return unit(alpha);
  return unit(alpha)*unit((time - unit(progress)*(1-feather))/feather);
}

// History for one piece. A replacement starts a new interval unless legacy wear is documented.
export function patina({installed, inherited = 0, sheltered = false}, exposures, now) {
  finite(installed,inherited,now);
  let total = inherited;
  for (const {at, amount} of exposures) {
    finite(at,amount);
    if (amount < 0) throw new RangeError('invalid exposure');
    if (!sheltered && installed <= at && at <= now) total += amount;
  }
  return unit(total);
}

// Sample a host event stream over a half-open window on forward playback.
// A fresh seek reconstructs the state with no new one-shot sounds.
export function onsets(events, after, through, seek = false) {
  finite(after,through);
  if (seek || through <= after) return [];
  const ids = new Set();
  for (const e of events) {
    finite(e.tick);
    if (typeof e.id !== 'string' || !e.id.length) throw new TypeError('missing event identity');
    if (e.tick > after && e.tick <= through) ids.add(e.id);
  }
  return [...ids];
}

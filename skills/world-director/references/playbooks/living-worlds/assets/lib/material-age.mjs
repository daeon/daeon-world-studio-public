// Sample in object-space metres, x across the surface, y down the runoff path.
// Cache or bake masks at mesh / texture resolution. No frame clock or RNG state.
// Columns: dry roughness, contact polish, water absorption, patina response, patina colour.
const materials = {
  stone:   [.79,.32,.36,.36,[.75,.71,.59]],
  marble:  [.39,.22,.16,.16,[.87,.78,.63]],
  metal:   [.34,.24,.04,.94,[.49,.25,.10]],
  bronze:  [.35,.27,.06,.95,[.24,.85,.66]],
  ceramic: [.23,.10,.07,.21,[.82,.81,.67]],
  wood:    [.64,.28,.38,.40,[.81,.58,.46]],
  textile: [.89,.17,.48,.10,[.96,.85,.74]],
  glass:   [.10,.05,.01,.04,[.92,.95,.94]]
}
const clamp = n => Math.min(1, Math.max(0, n))
const smooth = n => n*n*(3-2*n)
function seedKey(seed) {
  if (Number.isSafeInteger(seed)) return seed|0
  if (typeof seed !== 'string') throw TypeError('Expected integer or string seed')
  let h = 2166136261
  for (let i=0; i<seed.length; i++) h = Math.imul(h^seed.charCodeAt(i),16777619)
  return h
}
function hash(x,y,key) {
  let h = Math.imul(x,0x9e3779b1)^Math.imul(y,0x85ebca77)^key
  h = Math.imul(h^(h>>>16),0x7feb352d)
  h = Math.imul(h^(h>>>15),0x846ca68b)
  return ((h^(h>>>16))>>>0)/4294967296
}
function noise(x,y,key) {
  const i=Math.floor(x), j=Math.floor(y), fx=smooth(x-i), fy=smooth(y-j)
  return (1-fy)*((1-fx)*hash(i,j,key)+fx*hash(i+1,j,key)) +
    fy*((1-fx)*hash(i,j+1,key)+fx*hash(i+1,j+1,key))
}

// All controls are 0..1. drainage is a history mask for concentrated runoff.
// wetness is the current water film supplied by the host, independent of age.
// Multiply linear albedo by tint, use roughness as a perceptual PBR control.
export function ageSurface({material='stone', seed=1, x=0, y=0, contact=0,
  drainage=0, shelter=0, wetness=0, edge=0, age=1}={}) {
  if (!Object.hasOwn(materials,material)) throw RangeError('Unsupported material: '+material)
  if (![x,y,contact,drainage,shelter,wetness,edge,age].every(Number.isFinite))
    throw RangeError('Expected finite coordinates and mask values')
  contact=clamp(contact); drainage=clamp(drainage); shelter=clamp(shelter)
  wetness=clamp(wetness); edge=clamp(edge); age=clamp(age)
  const [base,polish,absorption,oxidation,colour]=materials[material]
  const key=seedKey(seed), broad=noise(x*2.1,y*2.1,key)
  const grain=noise(x*61,y*61,key^131)
  const trail=noise(18*x+.45*broad,y*1.15,key^211)
  const wear=age*(contact+(1-contact)*edge*.72)*(.62+.22*broad+.16*grain)
  const stain=age*drainage*(.12+.88*smooth(trail))*(1-.8*wear)
  const dust=age*shelter*(.28+.48*broad+.24*grain)*(1-contact)*(1-wetness)*(1-drainage)
  const patina=age*oxidation*(1-contact)*(.2+.45*broad+.35*grain)*(.32+.68*drainage)
  const dry=base-polish*wear+.16*dust+.18*patina+.08*stain
  const roughness=Math.max(.04,clamp(dry*(1-.63*wetness)))
  const tint=colour.map((c,i)=>
    (1-(1-c)*patina)*(1-absorption*wetness)*(1-stain*(.21+.05*i))*(1-dust*(.08+.04*i)))
  return {wear,stain,dust,patina,wetness,tint,roughness}
}

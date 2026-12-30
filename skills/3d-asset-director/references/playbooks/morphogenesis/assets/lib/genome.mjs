// Addressable traits keep a specimen stable across quality changes.
export function gene(seed,key){
 let h=2166136261
 for(const c of JSON.stringify([String(seed),String(key)]))h=Math.imul(h^c.codePointAt(0),16777619)
 h=Math.imul(h^(h>>>16),0x7feb352d);h=Math.imul(h^(h>>>15),0x846ca68b)
 return ((h^(h>>>16))>>>0)/4294967296
}
export function inherit(a,b,seed,mutation=.04){
 return Object.fromEntries(Object.keys(a).map(k=>{
  const v=(gene(seed,k)<.5?a:b)[k]
  if(!Number.isFinite(v)||!Number.isFinite(mutation))throw RangeError(k)
  return [k,Math.min(1,Math.max(0,v+mutation*(2*gene(seed,'mut:'+k)-1)))]
 }))
}

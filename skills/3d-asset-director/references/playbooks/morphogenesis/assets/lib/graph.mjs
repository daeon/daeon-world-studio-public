// Compile trusted functions once. Never evaluate code from a shared link.
export function compile(nodes){
 const order=[],active=new Set(),done=new Set()
 function visit(key){
  if(active.has(key))throw Error('cycle: '+key)
  if(done.has(key))return
  if(!Object.hasOwn(nodes,key))throw Error('missing: '+key)
  active.add(key)
  const [deps,fn]=nodes[key]
  deps.forEach(visit)
  active.delete(key);done.add(key);order.push([key,[...deps],fn])
 }
 Object.keys(nodes).forEach(visit)
 return inputs=>{
  const values=Object.create(null)
  for(const [k,deps,fn] of order)values[k]=fn(inputs,...deps.map(d=>values[d]))
  return values
 }
}

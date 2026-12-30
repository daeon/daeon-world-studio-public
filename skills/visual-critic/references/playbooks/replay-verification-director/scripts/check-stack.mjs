// npm v2/v3 lock preflight scoped to the reviewed snapshots. No installation or network.
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const expected={'@takram/three-geospatial':'0.9.1','@takram/three-atmosphere':'0.19.1',
  '@takram/three-clouds':'0.7.6','postprocessing':'6.39.6','three.quarks':'0.18.0','howler':'2.2.4'}
export function inspect(lock,backend='webgl'){
  if(!lock.packages || !['webgl','webgpu','node-webgl'].includes(backend))throw Error('Use npm v2/3 lock and webgl, webgpu or node-webgl')
  const instances=name=>Object.entries(lock.packages).filter(([p])=>p==='node_modules/'+name||p.endsWith('/node_modules/'+name)).map(([path,x])=>({path,version:x.version??'unknown'}))
  const three=instances('three'),flags=[],nodes=backend!=='webgl'
  const found=Object.fromEntries(Object.keys(expected).map(name=>[name,instances(name)]))
  if(three.length!==1)flags.push('Expected a single resolved Three.js instance for the combined experiment')
  for(const {version} of three){
    if(!/^0\.18[2-7]\.\d+$/.test(version))flags.push('Outside studied combined Three.js peer range: '+version)
  }
  for(const [name,actual] of Object.entries(found)){
    for(const {version} of actual) if(expected[name]!==version)flags.push('Recheck '+name+' '+version+' against the current source')
  }
  if(nodes)flags.push('Use the Quarks node entry point and re-evaluate clouds and post effects on this backend')
  if(found['three.quarks'].length&&!instances('quarks.core').length)flags.push('Inspect quarks.core resolution')
  return {backend,three,found,flags,absent:Object.keys(found).filter(n=>!found[n].length),
    scope:'Study comparison only. Optional packages may be absent. No renderer or API was exercised.'}
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  console.log(JSON.stringify(inspect(JSON.parse(readFileSync(process.argv[2],'utf8')),process.argv[3]),null,2))
}

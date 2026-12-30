import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
import {cubic} from '../assets/lib/curves.mjs'
import {petal,tube,ribbon,grid} from '../assets/lib/surfaces.mjs'
import {mirror,phyllotaxis} from '../assets/lib/symmetry.mjs'
import {branches} from '../assets/lib/growth.mjs'
import {inherit} from '../assets/lib/genome.mjs'
import {bend,spring} from '../assets/lib/deformation.mjs'
import {pulse} from '../assets/lib/oscillators.mjs'
import {sphere,weld,pattern} from '../assets/lib/fields.mjs'
import {compile} from '../assets/lib/graph.mjs'
import {inspect} from '../assets/lib/inspector.mjs'
import {threeGeometry,uploadGPU,uploadGL} from '../assets/lib/adapters.mjs'
import {rosette} from '../assets/lib/specimen.mjs'
const path=cubic([0,0,0],[0,0,1],[1,0,2],[1,1,3])
function verify({position:p,normal:n,index:i}){
 assert(p.every(Number.isFinite)&&n.every(Number.isFinite))
 assert(i.every(x=>3*x<p.length))
 for(let j=0;j<n.length;j+=3)assert(Math.abs(Math.hypot(...n.subarray(j,j+3))-1)<1e-5)
}
const m=petal()
for(const x of [m,mirror(m),tube(path),ribbon(path,()=>.1)])verify(x)
assert(tube(t=>[0,0,t]).normal[1]>.9)
assert.throws(()=>tube(()=>[0,0,0]))
assert.throws(()=>grid(()=>[0,0,0],4000,4000))
assert.throws(()=>pulse(0,0))
assert.equal(phyllotaxis(16).length,16)
assert.equal(branches({depth:5}).length,31)
assert.deepEqual(branches({progress:0}),[])
assert.deepEqual(inherit({a:.2},{a:.3},8),inherit({a:.2},{a:.3},8))
assert.deepEqual(bend({time:1})([1,2,3],0),[1,2,3])
assert(Math.abs(spring(1,0,0,2)[0])<1e-4)
assert(weld(sphere([0,0,1],1),0)<0)
const step=pattern(32);let data
for(let i=0;i<80;i++)data=step()
assert(data.every(Number.isFinite)&&Math.max(...data)>Math.min(...data))
assert.throws(()=>compile({x:[['x'],()=>1]}),/cycle/)
assert.throws(()=>compile({x:[['z'],()=>1]}),/missing/)
const evalShape=rosette(),s={seed:22,choices:['a','b'],time:3,progress:.5,beat:'return'}
const a=evalShape(s),b=evalShape({...s,low:true})
verify(b.geometry)
assert.deepEqual(a.petals,b.petals)
assert(a.geometry.position.length>b.geometry.position.length)
assert.deepEqual(a,evalShape(s))
assert.notDeepEqual(a.petals,evalShape({...s,choices:['b','a']}).petals)
assert.deepEqual(evalShape({...s,still:true}),evalShape({...s,still:true,time:9}))
assert(evalShape({wet:1}).surface.roughness<evalShape({}).surface.roughness)
assert.throws(()=>evalShape({petals:10000}))
console.log('Geometry, fields, graph, replay and quality checks passed')
let destroyed=0
const gpu={createBuffer:({size})=>({getMappedRange:()=>new ArrayBuffer(size),unmap(){},destroy(){destroyed++}})}
const batch=uploadGPU(gpu,m,{INDEX:1,VERTEX:2});batch.dispose();assert.equal(destroyed,3)
const gl=new Proxy({deleteBuffer(){destroyed++}},{get:(o,k)=>o[k]??(()=>1)})
const vao=uploadGL(gl,m);assert.equal(vao.count,m.index.length);vao.dispose();assert.equal(destroyed,6)
const g=threeGeometry({BufferGeometry:class{setAttribute(k,a){this[k]=a}setIndex(a){this.index=a}},BufferAttribute:class{constructor(a){this.array=a}}},m)
assert.equal(g.position.array,m.position)
const el=()=>({children:[],append(...c){this.children.push(...c)},remove(){this.removed=true}})
let paints=0
const ctx=new Proxy({createLinearGradient:()=>({addColorStop(){}}),fill(){paints++}},{get:(o,k)=>o[k]??(()=>{})})
const document={createElement:el,querySelector:()=>({getContext:()=>ctx}),getElementById:id=>elements[id]}
const elements={panel:{...el(),ownerDocument:document},motion:{},choose:{},reset:{}}
const src=readFileSync(new URL('../assets/demo.html',import.meta.url),'utf8').split('<script type="module">')[1].split('</script>')[0].replace(/^import .*$/gm,'')
runInNewContext(src,{document,rosette,inspect,matchMedia:()=>({matches:true}),requestAnimationFrame(){}})
assert.equal(paints,36)
const slider=elements.panel.children[0].children[1].children[1]
slider.valueAsNumber=8;slider.oninput();assert.equal(paints,60)
for(const id of ['choose','motion','reset'])elements[id].onclick()
assert.equal(paints,132)
console.log('Adapter contract and demo interaction checks passed using test doubles')

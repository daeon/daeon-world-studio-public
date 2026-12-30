#!/usr/bin/env node
// Playwright is optional. Only play, capture, inspect and measure launch a browser.
import {createRequire} from 'node:module'
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {parseArgs} from 'node:util'
import {resolve} from 'node:path'
import {imageStats,inspect,compare,compileTape} from './observations.mjs'
import {timings} from './budgets.mjs'

const {positionals:[cmd,...args],values:opts}=parseArgs({allowPositionals:true,options:{
  out:{type:'string'},url:{type:'string'},recipe:{type:'string'},quality:{type:'string',default:'high'},
  machine:{type:'string'},'vary-quality':{type:'boolean',default:false},
  backend:{type:'string'},frames:{type:'string',default:'120'},against:{type:'string'}
}})
const json=async path=>JSON.parse(await readFile(path,'utf8'))
const print=x=>console.log(JSON.stringify(x,null,2))
function validate(r) {
  if(!r.frames?.length || r.frames.length!==r.recipe?.steps?.length) throw Error('missing observations')
  if(r.frames.some((s,i)=>s.tick!==r.recipe.steps[i].tick || s.build!==r.frames[0].build))
    throw Error('checkpoint or build mismatch')
  if(r.timing) {
    const recomputed=timings(r.intervals,r.recipe.hz)
    if(Object.keys(recomputed).some(k=>recomputed[k]!==r.timing[k])) throw Error('timing summary mismatch')
  }
  const checks=r.frames.map(s=>({tick:s.tick,...inspect(s)}))
  if(checks.some(x=>x.errors.length) || r.errors?.length) process.exitCode=1
  return checks
}

async function run() {
  const {chromium}=createRequire(resolve('package.json'))('playwright')
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,
    args:process.env.DAEON_SOFTWARE==='1'?['--enable-unsafe-webgpu','--enable-unsafe-swiftshader','--use-angle=swiftshader','--use-vulkan=swiftshader','--enable-features=Vulkan','--disable-vulkan-surface','--disable-features=VulkanFromANGLE']:[]})
  try {
    const page=await browser.newPage({viewport:{width:1100,height:890},deviceScaleFactor:1})
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('console',m=>{if(m.type()==='error') errors.push(m.text())})
    // Resolve only packaged modules on a secure loopback origin. Never serve a project tree.
    if(!opts.url) await page.route('**/*',async r=>{
      const name=new URL(r.request().url()).pathname.slice(1)
      if(!['ridge.html','ridge.mjs','budgets.mjs','observations.mjs'].includes(name)) return r.abort()
      await r.fulfill({body:await readFile(new URL(name,import.meta.url)),
        contentType:name.endsWith('html')?'text/html':'application/javascript'})
    })
    await page.goto(opts.url??('http://localhost/ridge.html?backend='+(opts.backend??'auto')))
    await page.waitForFunction(()=>!!window.daeonLab,null,{timeout:15000}).catch(e=>{throw Error(errors.join('\n')||e.message)})
    const recipe=opts.recipe?await json(opts.recipe):{seed:12,steps:cmd==='inspect'?[{tick:0}]:
      [0,90,180,300,420,540,600].map(tick=>({tick}))}
    if(!Array.isArray(recipe.steps)||!recipe.steps.length) throw Error('empty recipe')
    if(!opts.recipe && cmd!=='inspect') {
      recipe.steps[1].held=['left']
      recipe.steps[2].held=['right']
    }
    const spans=compileTape(recipe)
    const out=opts.out
    if(out) await mkdir(out,{recursive:false})
    const r={recipe,quality:opts.quality,browser:browser.version(),softwareRequested:process.env.DAEON_SOFTWARE==='1',
      evidence:opts.url?'browser adapter':'reference scene',frames:[],errors}
    await page.evaluate(options=>window.daeonLab.reset(options),{...recipe.initial,seed:recipe.seed,quality:r.quality})
    for(const [i,step] of recipe.steps.entries()) {
      const s=await page.evaluate(async span=>{
        for(const [j,frame] of span.entries()) await window.daeonLab.step(frame,j===span.length-1)
        return window.daeonLab.inspect()
      },spans[i])
      s.drawable=await page.locator(recipe.canvas??'canvas').first().evaluate(c=>({width:c.width,height:c.height}))
      if(s.tick!==step.tick) throw Error('missed checkpoint '+step.tick)
      if(opts.backend && s.backend!==opts.backend) errors.push('expected '+opts.backend+' got '+s.backend+' '+s.reason)
      const png=await page.locator(recipe.canvas??'canvas').first().screenshot()
      if(out) {
        s.capture='frame-'+String(i).padStart(3,'0')+'.png'
        await writeFile(resolve(out,s.capture),png)
      }
      s.image=await page.evaluate(async base64=>{
        const img=new Image();img.src='data:image/png;base64,'+base64;await img.decode()
        const ctx=new OffscreenCanvas(img.width,img.height).getContext('2d')
        ctx.drawImage(img,0,0)
        const a=ctx.getImageData(0,0,img.width,img.height)
        const rgba=[]
        for(let y=0;y<a.height;y+=6)for(let x=0;x<a.width;x+=6){const j=4*(y*a.width+x);rgba.push(a.data[j],a.data[j+1],a.data[j+2],a.data[j+3])}
        return {rgba,width:a.width,height:a.height}
      },png.toString('base64')).then(({rgba,width,height})=>({width,height,...imageStats(rgba)}))
      r.frames.push(s)
    }
    if(cmd==='measure') {
      const n=Number(opts.frames)
      if(!Number.isInteger(n)||n<5||n>10000) throw RangeError('measure frames')
      // Warm-up never consumes the measured route. Always finish whole tapes.
      const tape=spans.flat(), cycles=Math.ceil(n/tape.length)
      const viewport=await page.evaluate(()=>({width:innerWidth,height:innerHeight,dpr:devicePixelRatio}))
      r.timingMeta={...viewport,machine:opts.machine??null,policy:'complete-tape-v1',cycles,warmup:15,verifiedCycles:0}
      const end=r.frames.at(-1)
      const expected={host:end.host,backend:end.backend,quality:end.quality,tick:end.tick,build:end.build}
      r.intervals=await page.evaluate(async ({recipe,tape,cycles,quality,expected})=>{
        const result=[], raf=()=>new Promise(ok=>requestAnimationFrame(ok))
        const lab=window.daeonLab
        const reset=()=>lab.reset({...recipe.initial,seed:recipe.seed,quality})
        await reset()
        for(let i=0;i<15;i++){
          if(i && i%tape.length===0) await reset()
          await lab.step(structuredClone(tape[i%tape.length]),false)
          await raf()
        }
        for(let cycle=0;cycle<cycles;cycle++){
          await reset()
          const frames=structuredClone(tape)
          let prior=await raf()
          for(const frame of frames){
            await lab.step(frame,false)
            const now=await raf()
            if(document.hidden) throw Error('hidden during timing')
            result.push(now-prior)
            prior=now
          }
          // Check the captured endpoint outside the interval sample.
          const end=await lab.inspect()
          for(const key of Object.keys(expected))
            if(JSON.stringify(end[key])!==JSON.stringify(expected[key])) throw Error('timed route mismatch: '+key)
        }
        return result
      },{recipe,tape,cycles,quality:r.quality,expected})
      r.timingMeta.verifiedCycles=cycles
      r.timing=timings(r.intervals,recipe.hz)
    }
    r.checks=validate(r)
    if(opts.against) {
      const baseline=await json(opts.against)
      validate(baseline)
      r.comparison=compare(baseline,r,{varyQuality:opts['vary-quality']})
      if(baseline.timing && r.timing && !r.comparison.timingDelta) process.exitCode=2
      if(r.comparison.firstDivergence!==null) process.exitCode=1
    }
    if(out) await writeFile(resolve(out,'report.json'),JSON.stringify(r,null,2))
    print(out?{out,checks:r.checks,timing:r.timing,comparison:r.comparison,errors,backend:r.frames[0].backend}:r)
  } finally {await browser.close()}
}
if(cmd==='validate') print(validate(await json(args[0])))
else if(cmd==='compare') {
  const [a,b]=await Promise.all(args.map(json))
  validate(a);validate(b)
  const result=compare(a,b,{varyQuality:opts['vary-quality']})
  if(a.timing && b.timing && !result.timingDelta) process.exitCode=2
  if(result.firstDivergence!==null) process.exitCode=1
  print(result)
} else if(['inspect','play','capture','measure'].includes(cmd)) await run()
else throw Error('observe.mjs inspect|play|capture|measure [--recipe JSON --quality low --out NEW_DIR --url URL] or validate FILE or compare FILE FILE')

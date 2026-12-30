import {readFileSync,writeFileSync} from 'node:fs'
import {entries,search,repo} from '../assets/catalog.mjs'
import {kernels} from '../assets/kernels.mjs'
const rows=entries(JSON.parse(readFileSync(new URL('../assets/index.json',import.meta.url))))
const [op,...args]=process.argv.slice(2)
if(op==='search'||op==='picks'){
 const found=search(rows,args.join(' ')).filter(r=>op==='search'||r.group)
 for(const r of found)console.log([r.id,r.title,r.group||'-',r.source,r.preview].join('\t'))
}else if(op==='gallery'){
 const html=readFileSync(new URL('../assets/gallery.html',import.meta.url),'utf8')
 writeFileSync(args[0]||'atlas.html',html.replace('/*DATA*/',()=>JSON.stringify(rows).replaceAll('<','\\u003c')),{flag:'wx'})
}else if(op==='source'){
 const [id,root]=args
 const row=rows.find(r=>r.id===id)
 if(!row||!root)throw Error('source STUDY_ID /path/to/glsl-studies')
 const source=readFileSync(root+'/'+row.path,'utf8')
 console.log('// '+row.source+'\n// Retain LICENSE, credit.md and applicable THIRD_PARTY_NOTICES.md')
 console.log(source)
}else if(op==='emit'){
 const [lang,...names]=args
 if(!['glsl','wgsl'].includes(lang)||!names.length)throw Error('emit glsl|wgsl ID ...')
 for(const id of new Set(names)){
 const k=kernels.find(k=>k.id===id)
 if(!k)throw Error('Unknown local kernel '+id)
 console.log(k[lang])
 }
}else if(op==='list')console.log(kernels.map(k=>k.id).join('\n'))
else if(op==='check'){
 for(const [a,n] of [[rows,1000],[rows.filter(r=>r.group),50],[kernels,50]])
 if(a.length!==n||new Set(a.map(r=>r.id)).size!==n)throw Error('count or ID mismatch')
 if(rows.some(r=>!r.path.endsWith('.glsl')||!r.preview.startsWith(repo+'/releases/download/')))throw Error('bad record')
 console.log('1,000 unique study paths, 50 picks, 50 local kernels')
}else throw Error('search, picks, list, source, emit, gallery or check')

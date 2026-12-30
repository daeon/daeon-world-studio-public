// A synthetic scalar experiment, deliberately not browser or visual evidence.
import {mkdir,writeFile,readFile,realpath} from 'node:fs/promises';
import {resolve,relative,isAbsolute} from 'node:path';
import {createHash} from 'node:crypto';
import {createStage,runComparison} from './stage-lab.mjs';
import {validateManifest} from './evidence-manifest.mjs';
const out=process.argv[2];
if(!out)throw Error('Usage: node scripts/stage-lab-demo.mjs <new-output-directory>');
await mkdir(out,{recursive:false}); // refuses to overwrite an existing run
let distance=0, thrust=0;
const stage=createStage({enabled:true,host:{
 stopLoop(){},startLoop(){},rebaseClock(){},reset(){distance=0;thrust=0;},
 advance(dt){distance+=thrust*dt;},present(){}
},actions:{thrust(n){thrust=n;}},observations:{distance:()=>distance,control:()=>1}});
const result=await runComparison({stage,plan:{
 seed:3,stepSeconds:0.1,frames:[0,1,3],observe:['distance','control'],
 actions:{b:[{frame:1,name:'thrust',args:[2]}]},
 regions:[
 {name:'motion',kind:'positive',observation:'distance',frame:3,changeMin:.59,direction:'increase',driftMax:0},
 {name:'unaffected',kind:'control',observation:'control',changeMax:0,driftMax:0}]
}});
const bytes=JSON.stringify(result,null,2);
const digest=content=>createHash('sha256').update(content).digest('hex');
await writeFile(resolve(out,'comparison.json'),bytes,{flag:'wx'});
const manifest={schema:1,revision:'demo source only',buildId:'synthetic-stage-v1',toolVersion:'1',engine:'synthetic scalar',declaredBackend:'none',actualBackend:'none',device:process.version,viewport:'none',quality:'not visual',command:'node scripts/stage-lab-demo.mjs <new-output-directory>',conditions:'seed 3, fixed 0.1s steps',scope:'synthetic readout only',
 artifacts:[{id:'comparison',path:'comparison.json',sha256:digest(bytes),kind:'synthetic-json'}],
 claims:[
 {id:'motion-and-control',status:result.status,level:'synthetic',requiredLevel:'synthetic',expected:'positive change, unchanged control, A repeat within tolerance',observed:result.status,limitation:'no renderer or physical device',evidence:['comparison']},
 {id:'real-browser-review',status:'UNVERIFIED',level:'synthetic',requiredLevel:'renderer',expected:'actual rendered transition',observed:'not run',limitation:'host has no renderer',evidence:[]}
 ]};
const canonical=await realpath(out);
const check=await validateManifest(manifest,{verifyArtifact:async a=>{
 const file=await realpath(resolve(canonical,a.path));
 const rel=relative(canonical,file);
 if(!rel||rel==='..'||rel.startsWith('../')||isAbsolute(rel))return false;
 return digest(await readFile(file))===a.sha256;
}});
await writeFile(resolve(out,'manifest.json'),JSON.stringify(manifest,null,2),{flag:'wx'});
console.log(JSON.stringify({syntheticComparison:result.status,manifest:check},null,2));
if(result.status!=='PASS'||!check.valid||check.status!=='UNVERIFIED')process.exitCode=1;

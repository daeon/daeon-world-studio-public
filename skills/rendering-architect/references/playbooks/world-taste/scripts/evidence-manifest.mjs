// Original Daeon schema validator, not an authenticator of user or visual evidence.
const levels = new Set(['design','source','synthetic','renderer','exported-build','physical-device','player']);
const states = new Set(['PASS','FAIL','UNVERIFIED']);
const text = value => typeof value==='string' && value.trim().length>0;
const sha = value => typeof value==='string' && /^[0-9a-f]{64}$/i.test(value);
const relative = p => text(p)&&!p.startsWith('/')&&!/^[A-Za-z]:/.test(p)&&!p.includes('\\')&&!p.split('/').some(x=>!x||x==='.'||x==='..');
/** Validate explicit declared coverage. verifyArtifact is caller-side independent
 * checker (hash/path), not an evaluator of aesthetic or behavioral claims. */
export async function validateManifest(m,{verifyArtifact}={}) {
  const errors=[], missing=[];
  const need=(condition,why)=>{if(!condition)errors.push(why);};
  if (!m || typeof m!=='object' || Array.isArray(m))return {valid:false,status:'UNVERIFIED',errors:['manifest object required'],missing};
  need(m.schema===1,'unsupported schema');
  for(const k of ['revision','buildId','toolVersion','engine','declaredBackend','actualBackend','device','viewport','quality','command','conditions','scope']) need(text(m[k]),'missing '+k);
  need(Array.isArray(m.artifacts),'artifacts required');
  const byId=new Map();
  for(const a of Array.isArray(m.artifacts)?m.artifacts:[]) {
    if(!a||!text(a.id)||byId.has(a.id)||!relative(a.path)||!sha(a.sha256)||!text(a.kind)) {errors.push('invalid/duplicate artifact');continue;}
    byId.set(a.id,a);
  }
  need(Array.isArray(m.claims)&&m.claims.length,'claims required');
  const ids=new Set();
  for(const c of Array.isArray(m.claims)?m.claims:[]) {
    if(!c||!text(c.id)||ids.has(c.id)||!states.has(c.status)||!levels.has(c.level)||!levels.has(c.requiredLevel)||!text(c.expected)||!text(c.observed)||!text(c.limitation)||!Array.isArray(c.evidence)) {errors.push('invalid/duplicate claim'); continue;}
    ids.add(c.id);
    const distinct=new Set(c.evidence);
    if(distinct.size!==c.evidence.length||c.evidence.some(id=>!byId.has(id)))errors.push('invalid evidence reference '+c.id);
    if(c.status==='PASS') {
      // These levels are distinct evidence domains, not an ordinal hierarchy.
      // A synthetic test cannot substitute for a renderer test, and screenshots
      // cannot establish player enjoyment or physical-device responsiveness.
      if(c.level!==c.requiredLevel)errors.push('wrong evidence level '+c.id);
      if(!c.evidence.length)errors.push('PASS without artifact '+c.id);
    }
    if(c.status==='UNVERIFIED')missing.push(c.id);
    for(const id of distinct)if(byId.has(id)) {
      if(!verifyArtifact){if(c.status!=='UNVERIFIED')missing.push('artifact unchecked '+id); continue;}
      try {if(!await verifyArtifact(byId.get(id)))missing.push('artifact unavailable/mismatch '+id);}
      catch {missing.push('artifact unavailable/mismatch '+id);}
    }
  }
  const failed=Array.isArray(m.claims)&&m.claims.some(c=>c?.status==='FAIL');
  return {valid:errors.length===0,status:errors.length?'UNVERIFIED':failed?'FAIL':missing.length?'UNVERIFIED':'PASS',errors,missing:[...new Set(missing)]};
}

export const repo='https://github.com/gokayfem/glsl-studies'
export const groups={
 desert:[91,154,92,93,426,427,434,435,164,160],
 textile:[40,70,223,224,226,227,228,230,231,232],
 ocean:[265,182,467,259,260,262,266,267,165,94],
 heritage:[71,351,352,355,356,357,243,244,247,248],
 music:[622,623,624,625,626,627,628,629,630,631]
}
export function entries(data){
 return data.map(([title,preview,path],i)=>{
 const [root,category]=path.split('/')
 const group=Object.keys(groups).find(k=>groups[k].includes(i))
 return {title,id:path.slice(0,-5),category:root==='showcases'?category:root,group,
 path,preview:repo+'/releases/download/'+preview,source:repo+'/blob/main/'+path}
 })
}
export function search(rows,q){
 const words=q.toLowerCase().split(/\s+/).filter(Boolean)
 return rows.filter(r=>words.every(w=>[r.title,r.id,r.group||'',r.category].join(' ').toLowerCase().includes(w)))
}

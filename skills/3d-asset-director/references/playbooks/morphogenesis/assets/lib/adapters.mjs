// Inject the host's Three.js. Dispose returned geometry when finished.
export function threeGeometry(THREE,mesh){
 const g=new THREE.BufferGeometry()
 for(const k of ['position','normal'])g.setAttribute(k,new THREE.BufferAttribute(mesh[k],3))
 g.setIndex(new THREE.BufferAttribute(mesh.index,1))
 return g
}
// WebGL2: caller owns program, uniforms, context restoration and draw ordering.
export function uploadGL(gl,mesh,locations=[0,1]){
 const vao=gl.createVertexArray(),buffers=[],previous=gl.getParameter(gl.VERTEX_ARRAY_BINDING)
 const prevBuffer=gl.getParameter(gl.ARRAY_BUFFER_BINDING)
 function send(target,data){
  const b=gl.createBuffer();buffers.push(b);gl.bindBuffer(target,b)
  gl.bufferData(target,data,gl.STATIC_DRAW)
 }
 gl.bindVertexArray(vao)
 for(const [i,a] of [mesh.position,mesh.normal].entries()){
  send(gl.ARRAY_BUFFER,a);gl.enableVertexAttribArray(locations[i])
  gl.vertexAttribPointer(locations[i],3,gl.FLOAT,false,0,0)
 }
 send(gl.ELEMENT_ARRAY_BUFFER,mesh.index)
 gl.bindVertexArray(previous);gl.bindBuffer(gl.ARRAY_BUFFER,prevBuffer)
 return {vao,count:mesh.index.length,type:mesh.index.BYTES_PER_ELEMENT===2?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT,
 dispose(){buffers.forEach(b=>gl.deleteBuffer(b));gl.deleteVertexArray(vao)}}
}
// WebGPU: bind two float32x3 streams and an index buffer.
export function uploadGPU(device,mesh,usage=globalThis.GPUBufferUsage){
 function send(a,flags){
  const b=device.createBuffer({size:Math.ceil(a.byteLength/4)*4,usage:flags,mappedAtCreation:true})
  new a.constructor(b.getMappedRange()).set(a);b.unmap();return b
 }
 const position=send(mesh.position,usage.VERTEX),normal=send(mesh.normal,usage.VERTEX),index=send(mesh.index,usage.INDEX)
 return {position,normal,index,count:mesh.index.length,format:mesh.index.BYTES_PER_ELEMENT===2?'uint16':'uint32',
 dispose(){for(const b of [position,normal,index])b.destroy()}}
}

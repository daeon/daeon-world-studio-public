// Original scalar masks. p is an unwrapped coordinate in scene units, t is seconds.
// Both targets use single precision. Compose in linear space before display encoding.
const fields={
 dune:'sin(4.0*x+1.4*sin(3.0*y)+0.15*t)',
 drift:'sin(23.0*y+3.0*sin(5.0*x-0.6*t))',
 grit:'sin(171.0*x+sin(147.0*y))*cos(112.0*y-78.0*x)',
 strata:'sin(19.0*y+2.0*sin(x*4.0)+sin(7.0*x+2.0*y))',
 mirage:'sin(9.0*y+t+sin(x*13.0+t))',
 warp:'sin(45.0*x+0.4*cos(13.0*y))',
 weft:'sin(45.0*y+0.4*cos(13.0*x))',
 weave:'sin(28.0*x)*sin(28.0*y)',
 braid:'cos(18.0*x+2.2*sin(10.0*y))',
 silk:'cos(10.0*x+2.0*sin(y*5.0)+t)',
 swell:'sin(6.0*x-1.7*t+sin(4.0*y-t))',
 wake:'cos(28.0*(abs(x)-0.35*y)+t*3.0)*exp(-4.0*abs(abs(x)-0.35*y))',
 ripple:'cos(32.0*r-5.0*t)*exp(-r)',
 foam:'sin(x*21.0+sin(6.0*y+t))*cos(y*17.0+cos(8.0*x-t))',
 glint:'sin(32.0*x+t+sin(21.0*y))*sin(13.0*y-1.7*t)',
 tooth:'cos(x*83.0+sin(47.0*y))*sin(y*77.0+cos(x*53.0))',
 vein:'sin(6.0*x+2.0*sin(6.0*y+sin(7.0*x)))',
 runoff:'cos(x*29.0+0.4*sin(5.0*y))*cos(3.0*y)',
 facets:'cos(13.0*max(abs(x),abs(y)))',
 rosette:'cos(15.0*r)*cos(12.0*x)*cos(12.0*y)',
 plate:'0.5*(cos(9.0*x)*cos(16.0*y)-cos(16.0*x)*cos(9.0*y))',
 beat:'0.5*(sin(15.0*r-3.0*t)+sin(16.0*r-3.4*t))',
 drum:'cos(17.0*r)*cos(t*4.0)',
 string:'sin(9.0*x)*cos(4.0*t)*exp(-20.0*abs(y))',
 interference:'cos(13.0*x+t)*cos(11.0*y-t)'
}
export const kernels=Object.entries(fields).flatMap(([key,f])=>['wave','ridge'].map(mode=>{
 const id=key+'_'+mode
 const value=mode==='wave'?'0.5+0.5*v':'1.0-smoothstep(0.025,0.18,abs(v))'
 return {id,
 glsl:'float sa_'+id+'(vec2 p,float t){float x=p.x,y=p.y,r=length(p);float v='+f+';return '+value+';}',
 wgsl:'fn sa_'+id+'(p:vec2<f32>,t:f32)->f32{let x=p.x;let y=p.y;let r=length(p);let v='+f+';return '+value+';}'}
}))

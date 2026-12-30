// Single-pass analytical WebGL2 study. Distances in metres. Camera looks toward -Z.
// Visibility through the carved left wall is shared by the surface and air integrators.
export const vertex = `#version 300 es
void main(){
  vec2 p = vec2((gl_VertexID<<1)&2,gl_VertexID&2);
  gl_Position=vec4(p*2.-1.,0.,1.);
}`
export const fragment = `#version 300 es
precision highp float;
out vec4 outColor;
uniform vec2 size;
uniform vec3 sun, color, fill, patina;
uniform float ev, time, fov, lens, wet, rough, pitch, yaw, height, travel;
uniform bool bounced, shafts, reflection;
uniform int steps;
const float PI=3.14159265;
float hash(vec2 p){
  vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
  q+=dot(q,q.yzx+33.33);
  return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
  vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float arch(vec2 p){
  return max(max(abs(p.x)-1.19,.66-p.y),length(vec2(abs(p.x)+.40,max(0.,p.y-3.4)))-1.59);
}
float slot(vec2 p){
  float bars=max(.026-abs(mod(p.x+.395,.79)-.395),.028-abs(mod(p.y+.27,1.08)-.54));
  return max(arch(p), bars);
}
vec2 windowAt(vec3 p){return vec2(mod(-p.z+1.1,3.6)-1.8,p.y);}
float visible(vec3 p){
  if(sun.x>=-.01) return 0.;
  vec3 q=p+sun*((-4.-p.x)/sun.x);
  vec2 w=windowAt(q);
  float screen=1.-smoothstep(-.026,.026,slot(w));
  return screen*step(-24.,q.z)*step(q.z,1.);
}
// Filter the repeating screen over the footprint of one marching segment.
// Narrow mullions contribute their average open fraction away from the wall.
float airOpening(vec3 p,float span){
  if(sun.x>=-.01)return 0.;
  vec3 q=p+sun*((-4.-p.x)/sun.x);
  if(q.z>1.||q.z< -24.)return 0.;
  float h=clamp(span,.03,1.);
  return .88*(1.-smoothstep(-h,h,arch(windowAt(q))));
}
vec3 sky(vec3 rd){
  float disc=pow(max(0.,dot(rd,sun)),230.);
  return mix(vec3(2.75,1.77,.88),vec3(.38,.69,1.33),smoothstep(.0,.7,rd.y))+color*disc*9.;
}
mat2 turn(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 tiles(vec2 uv,float grain){
  vec2 cell=floor(uv),q=abs(fract(uv)-.5);
  float k=hash(cell);
  float a=atan(q.y,max(q.x,0.000001)),d=length(q);
  float star=d*(1.+.21*cos(8.*a));
  vec3 base=mix(vec3(.018,.139,.147),vec3(.014,.049,.104),step(.55,k));
  base=mix(base,vec3(.19,.40,.32),1.-smoothstep(.24,.258,star));
  base=mix(base,vec3(.80,.47,.15),1.-smoothstep(.007,.023,abs(star-.32)));
  return mix(base*(.55+grain*.55+k*.25),vec3(.065,.068,.059),smoothstep(.468,.50,max(q.x,q.y)));
}
vec3 hitRoom(vec3 ro,vec3 rd,out float dist,out bool water) {
  vec3 ts=(vec3(rd.x<0.?-4.:4.,rd.y<0.?0.:5.9,-24.)-ro)/(rd+vec3(1e-7));
  if(rd.z>=0.)ts.z=1000.;
  dist=min(min(ts.x,ts.y),ts.z);
  vec3 p=ro+rd*dist;
  bool side=ts.x==dist,ground=ts.y==dist&&rd.y<0.,roof=ts.y==dist&&!ground;
  water=ground&&abs(p.x)<1.85;
  vec3 n=side?vec3(-sign(rd.x),0,0):ts.y==dist?vec3(0,-sign(rd.y),0):vec3(0,0,1);
  vec2 uv=side?p.zy:ts.y==dist?p.xz:p.xy;
  vec2 w=side?windowAt(p):vec2(p.x*.56,p.y);
  float grain=.5*noise(uv*6.)+.34*noise(uv*23.)+.16*noise(uv*97.);
  vec3 mat=vec3(.44,.35,.25)*patina*(.65+grain*.57);
  float ao=.42+.58*smoothstep(.0,.59,side?p.z+24.:(ts.z==dist?4.-abs(p.x):min(4.-abs(p.x),p.z+24.)));
  if(side||ts.z==dist){
    float arc=arch(w);
    bool window=side&&p.x<0.;
    if(window&&slot(w)<0.){
      vec2 pane=floor((w+vec2(.395,.27))/vec2(.79,1.08));
      float k=hash(pane);
      float amber=smoothstep(.49,.84,k);
      vec3 glass=mix(vec3(.56,.78,.79),vec3(1.,.76,.44),amber);
      float ridge=noise(vec2(w.x*2.3,0.))*.26;
      float horizon=smoothstep(-.11,.02,rd.y+.19-ridge);
      return sky(rd)*glass*(.6+.5*grain)*(.24+.76*horizon);
    }
    if(arc<0.){
      mat=window?vec3(.09,.055,.028):tiles(uv*2.6,grain);
      ao*=.65;
    }
    if(arc>=0.&&arc<.22){
      mat=arc<.038||arc>.163?vec3(.11,.07,.04):vec3(.65,.51,.32);
    }
    float column=smoothstep(1.42,1.55,abs(w.x));
    mat*=1.-.54*column;
    if(window && arc<0.) return vec3(.045,.029,.015);
    if(p.y<.64||p.y>5.08) mat=tiles(uv*3.75,grain);
    if(abs(p.y-.67)<.04||abs(p.y-5.05)<.035)mat=vec3(.57,.33,.125);
    ao*=.39+.61*smoothstep(.0,.45,min(p.y,5.9-p.y));
    mat*=1.-.43*noise(vec2(uv.x*12.,uv.y*.71))*(1.-smoothstep(0.,2.2,p.y));
  }
  if(ground||roof){
    if(roof){
      mat=vec3(.132,.081,.05)*(.68+grain);
      if(abs(w.x)>1.55)mat*=.35;
    }else{
      vec2 v=uv*vec2(1.62,1.15),q=abs(fract(v)-.5);
      mat*=.8+.32*hash(floor(v));
      mat*=1.-.55*smoothstep(.478,.5,max(q.x,q.y));
      if(abs(abs(p.x)-2.08)<.16)mat=tiles(uv*3.,grain);
      if(abs(p.x)<1.94)mat=vec3(.09,.072,.035);
    }
  }
  vec3 ambient=vec3(.095,.143,.21)*ao;
  vec3 direct=color*max(dot(n,sun),0.)*visible(p)*4.8;
  vec3 light=ambient+direct;
  if(bounced)light+=fill*.55*ao*(.28+.72*exp(-p.y*.62))*(.6+.4*noise(uv*.4));
  float spec=pow(max(dot(reflect(-sun,n),-rd),0.),mix(180.,9.,rough));
  return mat*light+direct*(.08+.65*wet)*spec;
}
void main(){
  vec2 uv=(2.*gl_FragCoord.xy-size)/size.y;
  vec3 ro=vec3(.68,height,.72-travel);
  vec3 rd=normalize(vec3(uv*tan(.5*fov)*(1.+lens*dot(uv,uv)),-1.));
  rd.yz=turn(pitch)*rd.yz;rd.xz=turn(yaw)*rd.xz;
  float d;bool water;
  vec3 rgb=hitRoom(ro,rd,d,water);
  vec3 p=ro+rd*d;
  if(water){
    vec2 q=p.xz;
    float a=sin(q.y*26.+time+noise(q*3.)*6.);
    vec3 normal=normalize(vec3(.012*cos(q.x*11.+time+q.y),1.,.026*a));
    vec3 reflected=reflect(rd,normal);
    float r;bool unused;
    vec3 pool=vec3(.006,.053,.062)*(.54+1.4*visible(p));
    vec3 mirror=vec3(.21,.35,.36);
    if(reflection&&reflected.y>.001)mirror=hitRoom(p+vec3(0,.003,0),reflected,r,unused);
    rgb=mix(pool,mirror,.09+.88*pow(1.-clamp(dot(normal,-rd),0.,1.),5.));
  }
  float transmission=exp(-d*.017),coverage=0.;
  if(shafts&&steps>0){
    float jitter=.5+.12*(hash(gl_FragCoord.xy)-.5);
    float span=.61*d/float(steps);
    for(int i=0;i<24;i++){
      if(i>=steps)break;
      coverage+=airOpening(ro+rd*d*(float(i)+jitter)/float(steps),span);
    }
    coverage/=float(steps);
  }
  rgb=rgb*transmission+(1.-transmission)*(vec3(.12,.158,.185)+color*coverage*(.65+3.5*pow(max(dot(rd,sun),0.),4.)));
  rgb*=exp2(ev)*max(.48,1.-.11*dot(uv,uv));
  rgb=clamp((rgb*(2.51*rgb+.03))/(rgb*(2.43*rgb+.59)+.14),0.,1.);
  outColor=vec4(mix(12.92*rgb,1.055*pow(rgb,vec3(1./2.4))-.055,step(vec3(.0031308),rgb)),1.);
}`

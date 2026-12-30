// Artist controls for a host shader, not a physical light transport model.
const clamp=x=>Math.max(0,Math.min(1,x))
export function silk({wet=0,stretch=0,facing=1,hue=.48}={}){
 const rim=(1-clamp(Math.abs(facing)))**3
 return {roughness:.55-.39*clamp(wet),transmission:.1+.55*clamp(stretch),
 hue:((hue+.14*rim)%1+1)%1,rim}
}

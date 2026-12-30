import {tau} from './curves.mjs'
export function pulse(t,period,phase=0){
 if(!(period>0&&Number.isFinite(period))) throw RangeError('period')
 return Math.sin(tau*(t/period+phase))
}
export function rhythms(t,{wind=0,still=false}={}){
 return still?{swell:0,sway:0}:{swell:pulse(t,5.3),sway:wind+.6*pulse(t,8.9)+.4*pulse(t,13.1)}
}

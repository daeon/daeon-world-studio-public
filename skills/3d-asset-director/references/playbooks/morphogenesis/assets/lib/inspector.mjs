export function inspect(host,schema,state,change){
 const form=host.ownerDocument.createElement('fieldset')
 for(const [key,[min,max,step]] of Object.entries(schema)){
  const make=tag=>host.ownerDocument.createElement(tag)
  const label=make('label'),input=make('input'),out=make('output')
  Object.assign(input,{type:'range',min,max,step,value:state[key]})
  out.textContent=input.value
  input.oninput=()=>{state[key]=input.valueAsNumber;out.textContent=input.value;change({...state})}
  label.append(key,input,out);form.append(label)
 }
 host.append(form)
 return ()=>form.remove()
}

import {backdrop,pulse,line,text,circle,clamp,gold,aqua,white,grey} from './water'
import type {Cell} from './types'
declare const CELLS:Cell[]
declare const SPANISH:boolean
const es=SPANISH
const t=(en:string,sp:string)=>es?sp:en
const meter=(n:number,d=0)=>n.toFixed(d).replace('.',es?',':'.').replace('-','−')+' m'
const el=<T extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as T
const canvas=(id:string)=>el<HTMLCanvasElement>(id)
const select=(id:string)=>el<HTMLSelectElement>(id)
const cx=(q:HTMLCanvasElement)=>q.getContext('2d')!
const sea=canvas('ocean')
const base=document.createElement('canvas')
base.width=sea.width;base.height=sea.height
backdrop(cx(base))
function intro(start:number){
 function draw(now:number){
  const f=clamp((now-start)/2600)
  pulse(cx(sea),base,f,es)
  if(f<1)requestAnimationFrame(draw)
 }
 requestAnimationFrame(draw)
}
if(matchMedia('(prefers-reduced-motion: reduce)').matches)pulse(cx(sea),base,1,es)
else intro(performance.now())
const cut=el<HTMLInputElement>('cut'),plot=canvas('plot')
const scope=select('scope')
const columns=['far','ice','sonar'] as const
const labels=['Farinotti','IceBoost',t('Boat sonar','Sonar')]
const colors=[gold,'#ffdd91',aqua]
const deeps=CELLS.filter(v=>v.sonar>=500)
if(CELLS.length!==475||deeps.length!==121||CELLS.some(v=>v.far>=500||v.ice>=500))throw Error('Input mismatch')
let pWidth=0,pHeight=0,yStart=0,scale=1
function render(){
 const threshold=Number(cut.value)
 const cells=CELLS.filter(v=>scope.value==='all'||v.site===scope.value||(scope.value==='tight'&&v.tight)||(scope.value==='interior'&&v.interior))
 const totals=columns.map(k=>cells.filter(v=>v[k]>=threshold).length)
 const c=cx(plot)
 const w=pWidth=plot.clientWidth,h=pHeight=plot.clientHeight
 if(w===0||h===0)return
 const dpr=Math.min(3,window.devicePixelRatio||1)
 if(plot.width!==Math.round(w*dpr)||plot.height!==Math.round(h*dpr)){plot.width=Math.round(w*dpr);plot.height=Math.round(h*dpr)}
 c.setTransform(dpr,0,0,dpr,0,0)
 c.clearRect(0,0,w,h)
 const x0=window.innerWidth>=640?56:36
 const unit=(w-x0)/3
 const f=(h-30)/1000
 scale=f;yStart=12+f*100
 const at=(m:number)=>yStart+m*f
 for(let j=0;j<=900;j+=100){
  line(c,x0,at(j),w,at(j),j===0?'#7fa7b8':'#1c3949',1)
  if(Math.abs(j-threshold)>45)text(c,String(j),x0-7,at(j)+4,'11px monospace',grey,'right')
 }
 for(let k=0;k<3;k++){
  const mid=x0+(k+.5)*unit
  const v=columns[k]
  const values=cells.map(r=>r[v]).sort((a,b)=>a-b)
  for(const [j,z] of values.entries()){
   const index=(j*.61803398875)%1
   const xx=mid+(index-.5)*unit*.84
   c.globalAlpha=z>=threshold?.99:.48
   circle(c,xx,at(z),Math.min(3.1,Math.max(1.45,unit/90)),colors[k])
  }
 }
 c.globalAlpha=1
 c.setLineDash([4,5]);line(c,x0,at(threshold),w,at(threshold),white,1.7);c.setLineDash([])
 c.fillStyle=white;c.fillRect(x0-34,at(threshold)-10,33,20)
 text(c,String(threshold),x0-17,at(threshold)+4,'bold 12px monospace','#0c2530','center')
 el('metres').textContent=meter(threshold)
 el('totals').innerHTML=totals.map((n,i)=>'<div style="color:'+colors[i]+'"><div class="text-[11px] sm:text-sm">'+labels[i]+'</div><div class="text-3xl sm:text-5xl mt-1 font-serif tabular-nums">'+n+'</div></div>').join('')
 const desc=scope.value==='tight'?t('Interior cells with at least five readings and one within 25 m of centre.','Celdas interiores con al menos cinco lecturas, una a menos de 25 m del centro.'):scope.value==='interior'?t('All eight neighbours also pass the IceBoost and water screen.','Las ocho celdas vecinas también superan los filtros de IceBoost y de agua.'):t('Each cell counts once. Points above zero imply a bed above lake level.','Cada celda cuenta una vez. Los puntos por encima del cero indican un lecho sobre el nivel del lago.')
 el('explain').textContent=t('Counts at or beyond ','Recuentos a partir de ')+meter(threshold)+t(' in ',' en ')+cells.length+t(' cells. Horizontal position separates dots. ',' celdas. La separación horizontal evita superposiciones. ')+desc
}
cut.oninput=render;scope.onchange=render
new ResizeObserver(render).observe(plot)
el('reset').onclick=()=>{cut.value='500';scope.value='all';render()}
function slide(e:PointerEvent){
 if(pWidth&&pHeight){
 const z=(e.clientY-plot.getBoundingClientRect().top-yStart)/scale
 cut.value=String(Math.max(0,Math.min(900,Math.round(z/5)*5)));render()
 }
}
plot.onpointerdown=e=>{plot.setPointerCapture(e.pointerId);slide(e)}
plot.onpointermove=e=>{if(plot.hasPointerCapture(e.pointerId))slide(e)}
const lake=select('lake'),square=select('square'),map=canvas('sat')
const scenes=['Viedma','Upsala'].map(s=>{const im=new Image();im.onload=()=>drawMap();im.src='atlas/'+s.toLowerCase()+'-2026.jpg';return im})
const id=(r:Cell)=>r.site+'-R'+r.row+'C'+r.col
const focus=CELLS.find(r=>id(r)===new URL(location.href).searchParams.get('cell'))||CELLS.find(r=>id(r)==='Viedma-R518C345')!
let row=focus,subset:Cell[]=[]
function coord(r:Cell){return [143+5*r.east,143+5*r.south]}
const crop=()=>lake.value==='Viedma'?[180,253,255]:[145,146,296]
function drawMap(){
 const c=cx(map)
 const im=scenes[lake.value==='Viedma'?0:1]
 if(!im?.naturalWidth)return
 const [x,y,w]=crop()
 c.drawImage(im,x,y,w,w,0,0,1080,1080)
 c.fillStyle='#0317232d';c.fillRect(0,0,1080,1080)
 const a=1080/w
 for(const q of subset){
  const [u,v]=coord(q)
  const r=5*a
  c.fillStyle=q.sonar>=500?'#14f5d8':'#ecfff8cf';c.strokeStyle='#11394c';c.lineWidth=2
  c.fillRect((u-x)*a-r/2,(v-y)*a-r/2,r,r);c.strokeRect((u-x)*a-r/2,(v-y)*a-r/2,r,r)
 }
 const [p,q]=coord(row)
 const xx=(p-x)*a,yy=(q-y)*a
 for(const [color,n] of [['#091823',12],['#ffb26e',7]] as const){
 c.beginPath();c.arc(xx,yy,25,0,Math.PI*2);c.strokeStyle=color;c.lineWidth=n;c.stroke()
 }
 circle(c,xx,yy,6,'#ff8f45')
 c.fillStyle='#021925dc';c.fillRect(28,970,52+50*a,80)
 line(c,54,1023,54+50*a,1023,white,5)
 text(c,'1 km',54,1008,'bold 26px Arial')
 c.fillStyle='#021925dc';c.fillRect(978,31,70,85);text(c,'↑',1013,73,'bold 41px Arial',white,'center');text(c,'N',1013,103,'bold 25px Arial',white,'center')
}
function show(r:Cell){
 row=r;square.value=id(r)
 el('day').textContent='Sentinel-2 · '+(r.site==='Viedma'?'21.01.2026':'22.03.2026')
 const gps=(-r.lat).toFixed(5)+'° S, '+(-r.lon).toFixed(5)+t('° W','° O')
 const chart=columns.map((k,i)=>'<div><div class="flex justify-between mb-2 text-sm"><span>'+labels[i]+'</span><strong class="tabular-nums">'+meter(r[k],1)+'</strong></div><div class="bg-white/10 relative h-2"><span class="absolute w-px bg-white/60 h-full left-[10%]"></span><span class="absolute h-full" style="background:'+colors[i]+';width:'+Math.abs(r[k])*.1+'%;left:'+Math.min(10,10+r[k]*.1)+'%"></span></div></div>').join('')
 el('metrics').innerHTML='<p class="text-sm mb-4 font-mono text-[#b6e1e1]">'+gps+'</p><div class="space-y-3">'+chart+'</div><p class="text-sm mt-4 leading-6">'+r.n+t(' readings',' lecturas')+' · '+meter(r.min,1)+t(' to ',' a ')+meter(r.max,1)+'. '+t('Survey minus IceBoost','Sonar menos IceBoost')+' '+meter(r.sonar-r.ice,1)+'.</p>'
 el('lang').setAttribute('href',t('profundidad','deep')+'.html?cell='+id(row)+'#map')
 drawMap()
}
function options(r?:Cell){
 subset=CELLS.filter(v=>v.site===lake.value).sort((a,b)=>a.row-b.row||a.col-b.col)
 square.replaceChildren(...subset.map(v=>new Option('R'+v.row+'C'+v.col,id(v))))
 show(r||subset.reduce((x,y)=>x.sonar>y.sonar?x:y))
}
lake.value=row.site
options(row)
el('feature').onclick=()=>{lake.value='Viedma';options(CELLS.find(v=>id(v)==='Viedma-R518C345'))}
lake.onchange=()=>options()
square.onchange=()=>show(subset[square.selectedIndex])
el('other').onclick=()=>{
 const candidates=subset.filter(x=>x.n>=5&&x.interior)
 show(candidates.reduce((a,b)=>Math.abs(a.sonar-a.ice)<Math.abs(b.sonar-b.ice)?a:b))
}
map.onclick=e=>{
 const box=map.getBoundingClientRect(),[x,y,w]=crop()
 const u=x+(e.clientX-box.left)/box.width*w,v=y+(e.clientY-box.top)/box.height*w
 function dist(r:Cell){const [p,q]=coord(r);return Math.hypot(u-p,v-q)}
 const target=subset.reduce((a,b)=>dist(a)<dist(b)?a:b)
 if(dist(target)<=11)show(target);else notify(t('Tap a marked square','Toca una celda marcada'))
}
render()
const dialog=el<HTMLDialogElement>('movie'),film=el<HTMLVideoElement>('film')
el('play').onclick=()=>{dialog.showModal();film.currentTime=0;film.play().catch(()=>notify(t('Use the player controls','Usa los controles del video')))}
el('stop').onclick=()=>{film.pause();dialog.close()}
dialog.onclose=()=>film.pause()
dialog.onclick=e=>{if(e.target===dialog){film.pause();dialog.close()}}
let timer=0
function notify(message:string){el('message').textContent=message;clearTimeout(timer);timer=window.setTimeout(()=>{el('message').textContent=''},3000)}
const root='https://kapersky1337.github.io/vitus-seven/'+t('deep','profundidad')+'.html'
async function copy(url:string){
 try{await navigator.clipboard.writeText(url);notify(t('Link copied','Enlace copiado'))}
 catch{window.prompt(t('Copy the link','Copia el enlace'),url)}
}
el('share').onclick=async()=>{
 if(!navigator.share)return copy(root)
 try{await navigator.share({title:document.title,url:root})}catch(e){if((e as Error).name!=='AbortError')await copy(root)}
}
el('copy').onclick=()=>copy(root+'?cell='+id(row)+'#map')
const ends=[{name:t('Field measurements','Mediciones de campo'),a:631.77,b:-583.14,c:aqua},{name:'IceBoost',a:290.44,b:-132.71,c:gold}]
el('relief').innerHTML=ends.map(({name,a,b,c})=>'<div><div class="flex justify-between gap-2 items-baseline"><p>'+name+'</p><strong class="text-2xl" style="color:'+c+'">'+meter(a-b)+'</strong></div><div class="relative my-3 h-3 bg-white/10"><span class="absolute top-0 bottom-0" style="background:'+c+';left:'+((650+b)/13)+'%;width:'+((a-b)/13)+'%"></span><span class="absolute bg-white left-1/2 h-6 -top-1.5 w-px"></span></div><div class="flex justify-between text-sm"><span>'+t('Boat','Barco')+' '+meter(b)+'</span><span>'+t('Radar','Radar')+' +'+meter(a)+'</span></div></div>').join('')

declare const RUN:[number,number,number,number][]
const track=canvas('sequence'),step=el<HTMLInputElement>('step')
const locations=new Map(CELLS.map(v=>[id(v),v]))
const readings=RUN.map(([ln,r,c,sonar],i)=>{
 const cell=locations.get('Upsala-R'+r+'C'+c)
 if(!cell||ln!==7521+i||sonar<=500)throw Error('Invalid source row '+ln)
 return {ln,cell,sonar,far:cell.far,ice:cell.ice}
})
if(readings.length!==978||new Set(readings.map(x=>x.cell)).size!==27)throw Error('Unexpected sequence')
function plotRun(){
 const index=Number(step.value),row=readings[index]
 const c=cx(track),w=track.clientWidth,h=track.clientHeight
 if(!w||!h)return
 const d=Math.min(3,devicePixelRatio||1)
 if(track.width!==Math.round(w*d)||track.height!==Math.round(h*d)){track.width=Math.round(w*d);track.height=Math.round(h*d)}
 c.setTransform(d,0,0,d,0,0);c.clearRect(0,0,w,h)
 const x=(i:number)=>36+(w-44)*i/(readings.length-1)
 const y=(z:number)=>18+z*(h-30)/600
 for(let z=0;z<=600;z+=100){
  text(c,String(z),28,y(z)+4,'11px monospace',z===500?white:grey,'right')
  if(z===500)c.setLineDash([4,4])
  line(c,36,y(z),w,y(z),z===500?white:'#284555',1)
  c.setLineDash([])
 }
 line(c,x(index),5,x(index),h,white,1)
 for(const [j,k] of columns.entries()){
  c.beginPath()
  readings.forEach((v,i)=>{
    if(!i)c.moveTo(x(0),y(v[k]))
    else if(k==='sonar')c.lineTo(x(i),y(v[k]))
    else {c.lineTo(x(i),y(readings[i-1][k]));c.lineTo(x(i),y(v[k]))}
  })
  c.strokeStyle=colors[j];c.lineWidth=2;c.stroke()
  circle(c,x(index),y(row[k]),6,'#051722');circle(c,x(index),y(row[k]),4.5,colors[j])
 }
 el('values').innerHTML=columns.map((k,j)=>'<div style="color:'+colors[j]+'"><p class="text-xs sm:text-sm">'+labels[j]+'</p><p class="text-sm sm:text-3xl font-serif tabular-nums">'+meter(row[k],1)+'</p></div>').join('')
 el('record').textContent=(index+1)+' / 978 · '+t('Line ','Fila ')+row.ln
 step.setAttribute('aria-valuetext',el('record').textContent)
 el('locate').textContent=t('Map ','Ver en mapa ')+'R'+row.cell.row+'C'+row.cell.col+' ↑'
}
function move(e:PointerEvent){
 step.value=String(Math.round(977*(e.clientX-track.getBoundingClientRect().left-36)/(track.clientWidth-44)))
 plotRun()
}
track.onpointerdown=e=>{track.setPointerCapture(e.pointerId);move(e)}
track.onpointermove=e=>{if(track.hasPointerCapture(e.pointerId))move(e)}
el('locate').onclick=()=>{lake.value='Upsala';options(readings[Number(step.value)].cell)}
step.oninput=plotRun
new ResizeObserver(plotRun).observe(track)
plotRun()

declare const GAPS:[number,number,number|string][]
const extra=el<HTMLInputElement>('extra')
if(GAPS.length!==475)throw Error('Thickness table incomplete')
function bound(){
 const allowance=Number(extra.value)
 el('bonus').textContent='+'+meter(allowance)
 const header='<div class="grid grid-cols-[1.2fr_1fr_1fr] text-center gap-1 items-center text-xs sm:text-sm mt-3"><span></span><span>'+t('All cells','Todas')+'</span><span>≥500 m</span></div>'
 const compare=(col:1|2,label:string)=>{
  const pair=[0,500].map(cut=>{
   const population=GAPS.filter(r=>r[0]>=cut&&typeof r[col]==='number')
   const count=population.filter(r=>Number(r[col])>allowance).length
   return '<div><p class="font-mono tabular-nums"><span class="text-[#8af3df]">'+count+'</span>/'+population.length+'</p><div class="mt-2 bg-white/10 h-1"><div class="bg-[#8af3df] h-1" style="width:'+100*count/population.length+'%"></div></div></div>'
  }).join('')
  return '<div class="grid grid-cols-[1.2fr_1fr_1fr] text-center items-center text-xs sm:text-lg mt-4 gap-1"><p class="text-left sm:text-base">'+label+'</p>'+pair+'</div>'
 }
 el('bounds').innerHTML=header+compare(1,t('First pair','Dos modelos'))+compare(2,t('All three','Los tres'))
}
extra.oninput=bound
el('clear').onclick=()=>{extra.value='0';bound()}
bound()

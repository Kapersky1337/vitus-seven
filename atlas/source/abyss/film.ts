import {backdrop,pulse,clamp,circle,line,text,ink,gold,aqua,white,grey} from './water'
import type {Cell} from './types'
declare const CELLS:Cell[]
const screen=document.querySelector('canvas')!
const ctx=screen.getContext('2d')!
const layer=document.createElement('canvas')
layer.width=1280;layer.height=1344
backdrop(layer.getContext('2d')!)
const plate=document.createElement('canvas')
plate.width=1280;plate.height=1344
const sat=new Image()
const up=new Image()
const ease=(x:number)=>clamp(x)**2*(3-2*clamp(x))
function words(raw:string,y:number,px:number,color=white,ital=false){
 const f=(s:number)=>(ital?'italic ':'')+s+'px Georgia'
 ctx.font=f(px)
 const m=Math.min(px,932/Math.max(1,ctx.measureText(raw).width)*px)
 text(ctx,raw,72,y,f(m),color)
}
function caption(raw:string,y:number,px=37,color=grey){
 const f=(s:number)=>'500 '+s+'px Arial'
 ctx.font=f(px)
 text(ctx,raw,72,y,f(Math.min(px,932/ctx.measureText(raw).width*px)),color)
}
function ring(x:number,y:number,rad:number,alpha:number){
 ctx.save();ctx.globalAlpha=alpha;ctx.beginPath();ctx.arc(x,y,rad,0,Math.PI*2);ctx.strokeStyle=white;ctx.lineWidth=4;ctx.stroke();ctx.restore()
}
function show(time:number,es:boolean){
 if(screen.width!==1080){screen.width=1080;screen.height=1920}
 ctx.fillStyle=ink;ctx.fillRect(0,0,1080,1920)
 const t=(en:string,sp:string)=>es?sp:en
 const index=time<4?0:time<11.5?1:time<16?2:time<23?3:4
 const start=[0,4,11.5,16,23][index],end=[4,11.5,16,23,27][index]
 const sec=time-start
 ctx.save()
 ctx.globalAlpha=Math.min(index===0?1:ease(sec/.24),index===4?1:ease((end-time)/.24))
 const bar=t('PATAGONIA   /   ARGENTINA','PATAGONIA   /   ARGENTINA')
 text(ctx,bar,72,130,'bold 32px monospace',aqua)
 text(ctx,'ZEEL PATEL',1008,130,'bold 32px monospace',white,'right')
 line(ctx,72,171,1008,171,'#43616e',2)
 if(index===0){
  words(t('How deep is','¿Qué profundidad'),307,112)
  words(t('the water here?','tiene el agua aquí?'),425,114,aqua,true)
  const z=1.13+.85*ease(sec/4),size=630/z
  const xx=273,yy=388,px=72+936*.465,py=520+936*.57
  ctx.save();ctx.beginPath();ctx.roundRect(72,520,936,936,26);ctx.clip()
  ctx.drawImage(sat,xx-size*.465,yy-size*.57,size,size,72,520,936,936)
  ctx.fillStyle='#03111a25';ctx.fillRect(72,520,936,936)
  for(let i=0;i<2;i++){const p=(sec*.68+i*.5)%1;ring(px,py,28+p*174,.88*(1-p))}
  circle(ctx,px,py,21,ink);circle(ctx,px,py,13,gold)
  ctx.restore()
  caption('Lago Viedma   ·   49.524° S',1540,47,white)
  caption(t('Sentinel-2   /   21 January 2026','Sentinel-2   /   21 de enero de 2026'),1600)
  caption(t('One square. 100 metres on each side.','Un cuadrado de 100 metros de lado.'),1700,39,aqua)
 }else if(index===1){
  words(t('Two ice models.','Dos modelos.'),310,110)
  words(t('One boat.','Un barco.'),425,115,aqua,true)
  const p=clamp((sec-.40)/4.6)
  pulse(plate.getContext('2d')!,layer,p,es)
  ctx.drawImage(plate,48,497,984,1033)
  caption(t('Estimated water depth from two glacier beds.','Profundidades a partir de dos modelos del lecho.'),1605,39,white)
  if(p>.93){
   caption(t('The boat recorded 811 to 865 metres.','El barco registró de 811 a 865 metros.'),1671,44,aqua)
   caption(t('13 readings. Illustrated depth scale.','13 sondeos. Escala ilustrada.'),1734,33)
  }
 }else if(index===2){
  words(t('Just one spot?','¿Un caso aislado?'),328,109)
  caption(t('Check all 475 matched squares.','Veamos las 475 celdas coincidentes.'),429,51,aqua)
  const labs=['Viedma','Upsala']
  for(let j=0;j<2;j++){
   const y=526+j*579,a=j===0?180:130,b=j===0?239:196
   const scale=936/435
   ctx.save()
   ctx.beginPath();ctx.roundRect(72,y,936,510,23);ctx.clip()
   const xstart=a-81
   ctx.drawImage(j?up:sat,xstart,b,435,510/scale,72,y,936,510)
   ctx.fillStyle='#0816234d';ctx.fillRect(72,y,936,510)
   ctx.fillStyle=ink;ctx.fillRect(72,y,182,60)
   text(ctx,labs[j],91,y+42,'bold 37px Arial')
   const group=CELLS.filter(v=>v.site===labs[j])
   group.forEach((v,i)=>{
    if(sec<.15+i/group.length*1.9)return
    const x=72+scale*(143+v.east*5-xstart),yp=y+scale*(143+v.south*5-b)
    ctx.fillStyle=v.sonar>=500?aqua:'#ffffffb0'
    ctx.fillRect(x-4.75,yp-4.75,9.5,9.5)
   })
   ctx.restore()
  }
  caption(t('11,316 soundings across two lakes.','11.316 sondeos en dos lagos.'),1695,47,white)
  caption(t('Mint squares reach 500 m by sonar.','En verde, sonar de 500 m o más.'),1755,36,aqua)
 }else if(index===3){
  words(t('Half a kilometre','Medio kilómetro'),315,105)
  words(t('down.','hacia abajo.'),423,103,aqua,true)
  const entries=['far','ice','sonar'] as const
  const labs=['Farinotti','IceBoost',t('Sonar','Sonar')]
  const arr=[gold,'#ffdb90',aqua]
  const y=(d:number)=>699+d*.91
  for(const depth of [0,250,500,750]){
    line(ctx,100,y(depth),991,y(depth),depth===500?white:'#274653',depth===500?3:2)
    text(ctx,depth+'',89,y(depth)+10,'28px monospace',white,'right')
  }
  for(let j=0;j<3;j++){
    const mid=253+296*j
    const vals=CELLS.map(v=>v[entries[j]]).sort((a,b)=>a-b)
    const a=ease((sec-.4*j)/2.75)
    text(ctx,labs[j],mid,523,'bold 40px Arial',arr[j],'center')
    text(ctx,a===1?String(vals.filter(v=>v>=500).length):'·',mid,606,'72px Georgia',arr[j],'center')
    for(let i=0;i<vals.length;i++){
      const z=vals[i]
      ctx.globalAlpha=clamp(sec*2)*(z>=500?.98:.55)
      circle(ctx,mid+((i*.61803398875)%1-.5)*262,y(z*a),4.3,arr[j])
    }
    ctx.globalAlpha=1
  }
  if(sec>3.1){
   words(t('121 vs zero.','121 contra cero.'),1620,99)
   caption(t('Survey medians at least 500 m deep.','Medianas de sonar de al menos 500 m.'),1697,42,aqua)
   caption(t('Neither model reaches the line in this sample.','Ningún modelo llega a esa línea en la muestra.'),1760,35)
  }
 }else{
  words(t('Follow the','Explora los'),330,112)
  words(t('soundings.','sondeos.'),444,116,aqua,true)
  const z=417-25*ease(sec/4)
  ctx.save();ctx.beginPath();ctx.roundRect(72,522,936,660,25);ctx.clip()
  ctx.drawImage(sat,265-z*.5,365-z*.355,z,z*.705,72,522,936,660)
  ctx.restore()
  caption('Zeel Patel   /   2026',1310,58,white)
  caption('kapersky1337.github.io/vitus-seven/'+(es?'profundidad':'deep')+'.html',1391,37,aqua)
  caption(t('Sonar   Minowa, Schaefer & Skvarca','Sonar   Minowa, Schaefer y Skvarca'),1517,36)
  caption(t('Models   Farinotti et al. · Maffezzoli et al.','Modelos   Farinotti et al. · Maffezzoli et al.'),1576,36)
  caption(t('Modified Copernicus Sentinel data 2026','Datos modificados de Copernicus Sentinel 2026'),1635,36)
  caption(t('Exploratory study · CC BY-NC-SA 4.0','Estudio exploratorio · CC BY-NC-SA 4.0'),1696,36)
 }
 ctx.restore()
 line(ctx,72,1825,1008,1825,'#1f4250',4)
 line(ctx,72,1825,72+936*time/27,1825,aqua,4)
 return screen.toDataURL('image/jpeg',.93).split(',')[1]
}
function cover(es:boolean){
 screen.width=1200;screen.height=630
 ctx.fillStyle=ink;ctx.fillRect(0,0,1200,630)
 pulse(plate.getContext('2d')!,layer,1,es)
 ctx.drawImage(plate,600,0,600,630)
 text(ctx,'PATAGONIA   /   ARGENTINA',58,92,'bold 23px monospace',aqua)
 const title=es?['A medio','kilómetro de','profundidad.']:['Half a','kilometre','down.']
 title.forEach((s,i)=>text(ctx,s,58,225+i*103,(i===2?'italic ':'')+(es?86:106)+'px Georgia',i===2?aqua:white))
 text(ctx,'Zeel Patel   /   2026',60,554,'30px Arial',white)
 return screen.toDataURL('image/jpeg',.94).split(',')[1]
}
Object.assign(window,{show,cover,setup:async(a:string,b:string)=>{sat.src=a;up.src=b;await Promise.all([sat.decode(),up.decode()])}})

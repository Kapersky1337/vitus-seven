type C=CanvasRenderingContext2D
export const ink='#061621',aqua='#70f6dc',gold='#ffb580',white='#f1f5f1',grey='#a2bbc6'
export function clamp(x:number){return Math.max(0,Math.min(1,x))}
export function line(c:C,x:number,y:number,x2:number,y2:number,color:string,stroke=1){
 c.beginPath();c.moveTo(x,y);c.lineTo(x2,y2);c.strokeStyle=color;c.lineWidth=stroke;c.stroke()
}
export function text(c:C,s:string,x:number,y:number,font:string,color=white,align:CanvasTextAlign='left'){
 c.fillStyle=color;c.font=font;c.textAlign=align;c.fillText(s,x,y)
}
export function circle(c:C,x:number,y:number,r:number,color:string){
 c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=color;c.fill()
}
export function seed(key:number){let n=key;return ()=>{n=(Math.imul(n,1664525)+1013904223)>>>0;return n/4294967296}}
function path(c:C,d:string,col:string|CanvasGradient){c.fillStyle=col;c.fill(new Path2D(d))}
function boat(c:C,x:number,y:number){
 c.save();c.translate(x,y)
 path(c,'M-26 -12 L-10 -12 L-4 -21 L11 -21 L17 -13 L25 -13 L25 -5 L-26 -5 Z','#ffe5c9')
 path(c,'M-1 -19 H4 V-14 H-5 Z M6 -19 H10 L14 -14 H6 Z M-19 -10 H15 V-6 H-19Z',ink)
 path(c,'M-38 -10 Q-21 -6 6 -8 L37 -12 L31 -4 L24 1 H-30 Z','#ed7d46')
 line(c,-26,-2,28,-2,'#982e18',1.5)
 line(c,5,-21,5,-32,ink,1.7);line(c,-1,-26,10,-26,ink,1.5)
 line(c,-23,-10,-23,-24,ink,1.2);line(c,-32,-8,-23,-23,ink,1.1)
 circle(c,5,-33,2,'#ffd79c')
 c.restore()
}
export function backdrop(c:C){
 const {width,height}=c.canvas
 c.save();c.scale(width/640,height/672)
 const rand=seed(246),sky=c.createLinearGradient(0,0,0,111)
 sky.addColorStop(0,'#719ab4');sky.addColorStop(.88,'#ffdfbd');sky.addColorStop(1,'#ffad86')
 c.fillStyle=sky;c.fillRect(0,0,640,114)
 circle(c,370,67,24,'#fff4d9')
 for(let j=0;j<3;j++){
  c.beginPath();c.moveTo(-2,113)
  const heights:number[]=[]
  for(let x=-2;x<=644;x+=2){
   const k=Math.abs(325-x)/323
   const m=(8*Math.sin(.043*x+j*3.5)+6*Math.cos(.096*x-j*8)+2.5*Math.sin(.24*x)+Math.sin(.74*x)*1.6+rand()*3)
   const h=80+j*13-k*(62-j*18)+17*Math.sin(.016*x+j*6.86)+m*(1-j*.1)
   heights.push(h);c.lineTo(x,h)
  }
  c.lineTo(643,114);c.closePath();c.fillStyle=['#84909c','#486479','#133c52'][j];c.fill()
  for(let i=0;i<heights.length;i++){
   const h=heights[i],x=i*2-2
   if(j<2&&h<52+j*4&&i>3&&h<heights[i-3]+1){
    line(c,x,h+1,x+rand()*5,h+(55-h)*rand()*.67+3,'#dbe6e5bb',2.5)
   }
  }
 }
 const water=c.createLinearGradient(0,109,0,672)
 water.addColorStop(0,'#42bfb8');water.addColorStop(.06,'#11657a');water.addColorStop(.26,'#0b435b');water.addColorStop(.62,'#092b40');water.addColorStop(1,'#04111f')
 c.fillStyle=water;c.fillRect(0,109,640,564)
 for(let i=0;i<430;i++){
  const y=110+rand()**4*32,x=rand()*640
  line(c,x,y,x+rand()*39,y,'rgba(211,255,233,'+rand()*.42*(1-(y-110)/32)+')',rand()*1.4)
 }
 for(let i=0;i<85;i++){
  const x=rand()*640,end=110+rand()*340
  const g=c.createLinearGradient(x,110,x,end)
  g.addColorStop(0,'rgba(129,240,220,'+.028*rand()+')');g.addColorStop(1,'#51c9ba00')
  path(c,'M'+x+' 110l'+(rand()*24+2)+' 0 L'+(x-46)+' '+end+' Z',g)
 }
 for(let i=0;i<2200;i++)circle(c,rand()*640,112+rand()*560,rand()**3*1.15,'rgba(216,252,252,'+(rand()*.3)+')')
 for(const side of [1,-1]){
  c.save()
  if(side<0){c.translate(640,0);c.scale(-1,1)}
  for(let layer=0;layer<4;layer++){
   c.beginPath();c.moveTo(0,109)
   for(let y=109;y<678;y+=3){
    const x=Math.max(0,17+(y-100)**1.41*.019+Math.sin(y*.034+side*4+layer)*13+Math.sin(y*.104)*4+rand()*10-layer*37)
    c.lineTo(x,y)
   }
   c.lineTo(0,677);c.closePath();c.fillStyle=['#082a3c60','#0824377c','#071c2d','#041320'][layer];c.fill()
  }
  c.restore()
 }
 const glow=c.createLinearGradient(0,110,0,640)
 glow.addColorStop(0,'#9efff784');glow.addColorStop(.18,'#77fddd45');glow.addColorStop(.97,'#73ffff0a')
 c.fillStyle=glow;c.fill(new Path2D('M319 109L207 650Q320 680 433 650L321 109Z'))
 boat(c,320,109)
 c.restore()
}
export function pulse(c:C,base:CanvasImageSource,progress:number,spanish=false){
 const w=c.canvas.width,h=c.canvas.height
 c.drawImage(base,0,0,w,h)
 c.save();c.scale(w/640,h/672)
 const dy=(z:number)=>109+z*.6
 const z=progress*915
 for(let i=1;i<=9;i++){
  const y=dy(i*100)
  line(c,564,y,577,y,'#aecbd6aa')
  if(i%2===0)text(c,String(i*100),626,y+6,'500 17px monospace','#c9dce2','right')
 }
 line(c,320,110,320,dy(Math.min(z,848.44)),'#cef8ef71',1.4)
 for(let j=0;j<3;j++){
  const r=.6*z-j*15
  if(r<1||r>515)continue
  c.globalAlpha=1-j*.28
  c.beginPath();c.arc(320,109,r,Math.PI*.435,Math.PI*.565);c.strokeStyle=aqua;c.lineWidth=2;c.stroke()
 }
 c.globalAlpha=1
 function label(depth:number,name:string,actual=false){
  if(z<depth)return
  c.save()
  const y=dy(depth),tone=actual?aqua:gold
  c.globalAlpha=clamp(.25+(z-depth)/26)
  c.setLineDash([4,6]);line(c,105,y,545,y,tone,1.4);c.setLineDash([])
  c.shadowColor=tone;c.shadowBlur=15
  circle(c,320,y,6,tone);c.shadowBlur=0;circle(c,320,y,2,ink)
  const mid=depth>100&&depth<800
  const tx=mid?520:48,align=mid?'right':'left',base=y+(depth<100?43:-18)
  text(c,Math.round(depth)+' m',tx,base,'bold 39px Arial',tone,align)
  text(c,name,tx,base+(depth<100?23:-41),'600 19px Arial',white,align)
  c.restore()
 }
 label(18.329,'Farinotti')
 label(398.013,'IceBoost')
 if(z>565){
  c.setLineDash([4,7]);line(c,48,dy(500),557,dy(500),'#d1e3e985',1.2);c.setLineDash([])
  text(c,'500 m',48,dy(500)-10,'500 19px monospace','#d1e3e9')
 }
 label(848.44,spanish?'Mediana del sonar':'Sonar median',true)
 if(progress<.94){
  const y=Math.max(143,dy(z)-8)
  text(c,Math.floor(z)+' m',337,y,'bold 20px monospace',white)
 }
 c.restore()
}

import {chromium} from 'playwright'
import {resolve} from 'node:path'
import {writeFileSync as write,readFileSync as read} from 'node:fs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
const out='../../atlas/'
const browser=await chromium.launch({channel:'chrome',headless:true})
try{
 const page=await browser.newPage()
 await page.goto('file://'+resolve('abyss/render.html'))
 await page.evaluate(([a,b])=>window.setup(a,b),['viedma','upsala'].map(n=>'data:image/jpeg;base64,'+read(out+n+'-2026.jpg').toString('base64')))
 for(const es of [false,true]){
  const name=es?'profundidad':'depth'
  const at=async s=>Buffer.from(await page.evaluate(([a,b])=>window.show(a,b),[s,es]),'base64')
  write(out+(es?'portada':'cover')+'.jpg',Buffer.from(await page.evaluate(a=>window.cover(a),es),'base64'))
  for(const s of [2,7,10,15,21,25])write('abyss/'+name+s+'.jpg',await at(s))
  if(process.argv[2]==='render'){
   const ff=spawn('ffmpeg',['-loglevel','error','-nostdin','-y','-f','image2pipe','-framerate','24','-c:v','mjpeg','-i','pipe:0','-c:v','libx264','-pix_fmt','yuv420p','-profile:v','high','-crf','19','-preset','veryfast','-threads','4','-movflags','+faststart','-metadata','artist=Zeel Patel','-metadata','title='+(es?'A medio kilómetro de profundidad':'Half a kilometre down'),'-an',out+name+'.mp4'],{stdio:['pipe','ignore','inherit']})
   const done=once(ff,'close')
   for(let j=0;j<24*27;j++){
    if(j%96===0)console.log(name,j);if(!ff.stdin.write(await at(j/24)))await once(ff.stdin,'drain')
   }
   ff.stdin.end();if((await done)[0]!==0)throw Error('ffmpeg')
   console.log(name,'done')
  }
 }
}finally{await browser.close()}

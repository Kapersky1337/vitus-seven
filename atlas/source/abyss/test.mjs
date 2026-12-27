import {chromium} from 'playwright'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
const base=process.argv[2]||'file://'+resolve('../..')+'/'
const b=await chromium.launch({channel:'chrome',headless:true})
try{
 for(const name of ['deep','profundidad']){
 const errors=[]
 const p=await b.newPage({reducedMotion:'reduce',viewport:{width:1380,height:870}})
 p.on('pageerror',e=>errors.push(e.message))
 p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+r.url())})
 await p.goto(base+name+'.html',{waitUntil:'networkidle'})
 await p.addScriptTag({path:'node_modules/axe-core/axe.min.js'})
 for(const width of [320,390,768,1024,1380]){
  await p.setViewportSize({width,height:880})
  await p.waitForTimeout(60)
  const over=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
  console.log(name,width,'overflow',over)
  if(width===390||width===1380){
   await p.screenshot({path:'abyss/'+name+width+'.jpg',quality:86})
   console.log('axe',await p.evaluate(async()=> (await window.axe.run()).violations.map(v=>v.id+' '+v.nodes.slice(0,3).map(n=>n.target[0]))))
  }
 }
 for(const sec of ['test','map','readings','geometry'])await p.locator('#'+sec).screenshot({path:'abyss/'+name+sec+'.jpg'})
 const bounds=()=>p.locator('#bounds p.font-mono').allInnerTexts()
 assert.deepEqual(await bounds(),['302/475','121/121','218/472','115/121'])
 await p.locator('#extra').fill('100')
 assert.deepEqual(await bounds(),['189/475','116/121','125/472','100/121'])
 await p.locator('#extra').fill('420')
 assert.deepEqual(await bounds(),['0/475','0/121','0/472','0/121'])
 await p.locator('#clear').click()
 assert.deepEqual(await bounds(),['302/475','121/121','218/472','115/121'])
 const counters=()=>p.locator('#totals>div').allInnerTexts().then(v=>v.map(x=>+x.split('\n').pop()))
 assert.deepEqual(await counters(),[0,0,121])
 await p.locator('#cut').fill('400')
 assert.deepEqual(await counters(),[0,20,208])
 await p.locator('#reset').click()
 await p.locator('#scope').selectOption('tight')
 assert.deepEqual(await counters(),[0,0,68])
 await p.locator('#scope').selectOption('Upsala')
 assert.deepEqual(await counters(),[0,0,83])
 for (const [id,n] of [['Viedma',215],['Upsala',260]]){
  await p.locator('#lake').selectOption(id)
  assert.equal(await p.locator('#square option').count(),n)
  await p.locator('#square').evaluate(s=>{for(let j=0;j<s.length;j++){s.selectedIndex=j;s.dispatchEvent(new Event('change'));if(/undefined|NaN/.test(document.querySelector('#metrics').innerText))throw Error('broken cell')}})
  await p.locator('#other').click();await p.locator('#sat').screenshot({path:'abyss/'+id+'.jpg'})
 }
 for(const [n,cell,depth] of [[0,'R503C214',503],[977,'R490C215',501]]){
  await p.locator('#step').fill(String(n))
  assert.ok((await p.locator('#values').innerText()).includes(String(depth)))
  await p.locator('#locate').click()
  assert.equal(await p.locator('#square').inputValue(),'Upsala-'+cell)
 }
 await p.locator('#feature').click()
 assert.equal(await p.locator('#square').inputValue(),'Viedma-R518C345')
 if(process.argv[3]){
  await p.locator('#play').click()
  await p.waitForFunction(()=>document.querySelector('#film').currentTime>.2,{},{timeout:12000})
  await p.locator('#stop').click()
  assert.equal(await p.locator('#film').evaluate(f=>f.paused),true)
 }
 await p.goto(base+name+'.html?cell=Upsala-R490C215#map',{waitUntil:'load'})
 assert.equal(await p.locator('#lake').inputValue(),'Upsala')
 console.log('errors',errors)
 assert.deepEqual(errors,[])
 }
}finally{await b.close()}

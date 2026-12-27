import {readFileSync as read,writeFileSync as write} from 'node:fs'
import {execFileSync as run} from 'node:child_process'
import {buildSync} from 'esbuild'
const dest='../../'
function csv(n){
 const [row,...lines]=read(dest+n+'.csv','utf8').trim().split(/\r?\n/)
 const keys=row.split(',')
 return lines.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[keys[i],(!v||isNaN(Number(v)))?v:Number(v)])))
}
const data=csv('atlas/comparison')
const esbuild=(f,es)=>buildSync({entryPoints:['abyss/'+f+'.ts'],bundle:true,write:false,minify:true,define:{GAPS:JSON.stringify(csv('othermodel/geometry').map(v=>[v.sonar,v.gap2,v.gap3])),RUN:JSON.stringify(csv('distance/sequences').filter(v=>v.site==='Upsala').map(v=>[v.line,v.row,v.col,v.sonar_m])),CELLS:JSON.stringify(data),SPANISH:JSON.stringify(es)}}).outputFiles[0].text
const template=read('abyss/index.html','utf8')
run('node_modules/.bin/tsc',['--noEmit','--strict','--target','ES2022','--module','ESNext','--moduleResolution','bundler','--skipLibCheck','--ignoreConfig','abyss/main.ts','abyss/film.ts'],{stdio:'inherit'})
const css=run('node_modules/.bin/tailwindcss',['-i','-','--minify'],{input:'@import "tailwindcss" source(none); @source "./abyss/index.html"; @source "./abyss/main.ts"; @theme {--font-sans:system-ui, sans-serif;--font-serif:Georgia,serif;--font-mono:ui-monospace,monospace;}',encoding:'utf8'})
for(const es of [false,true]){
 let html=template.replace(/\{\{([^|]+?)\|([^}]+?)\}\}/g,(_,en,sp)=>es?sp:en)
 if(html.includes('{{'))throw new Error('missing translation')
 write(dest+(es?'profundidad':'deep')+'.html',html.replace('<style></style>',()=>'<style>'+css+'</style>').replace('<script></script>',()=>'<script>'+esbuild('main',es)+'</script>'))
}
write('abyss/render.html','<!doctype html><body style="margin:0"><canvas width="1080" height="1920"></canvas><script>'+esbuild('film',false)+'</script></body>')

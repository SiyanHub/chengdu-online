// Internal QA contact sheet, drawn by the browser from our own application captures.
import {openBrowser} from './shots.mjs'
import fs from 'node:fs'
const [prefix,list,W='330',C='4',output]=''+process.argv[2]===process.argv[2]?process.argv.slice(2):[]
const browser=await openBrowser()
try{
 const files=list.split(',').map(e=>[e,'checks/v2/'+prefix+e+'.jpg']).filter(([,f])=>fs.existsSync(f))
 const h=Math.ceil(+W*.62),page=await browser.newPage({viewport:{width:+W*C,height:h*Math.ceil(files.length/C)}})
 await page.setContent('<meta charset="UTF-8"><style>body{margin:0;display:grid;grid-template-columns:repeat('+C+',1fr);background:#222}div{position:relative}img{display:block;width:'+W+'px;height:'+h+'px;object-fit:contain}b{position:absolute;left:2px;top:2px;padding:1px 4px;background:#141414b3;color:#fff;font:13px sans-serif}</style>'+files.map(([k,f])=>'<div><img src="data:image/jpeg;base64,'+fs.readFileSync(f).toString('base64')+'"><b>'+k+'</b></div>').join(''))
 await page.screenshot({path:'cache/'+output+'.jpg',quality:95})
}finally{await browser.close()}
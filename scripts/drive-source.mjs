// For local QA, serve the edited source in memory without replacing the
// active application, and optionally test an independent Rust build.
import {readFileSync} from 'node:fs'
export async function driveSource(page,viewer){
 const {DEV,TRAFFIC_WASM}=process.env
 if(!DEV&&!TRAFFIC_WASM)return
 if(!['127.0.0.1','localhost','[::1]'].includes(new URL(viewer).hostname))
  throw new Error('Development overrides require a local viewer')
 if(DEV){
  const {build}=await import('esbuild')
  const {outputFiles}=await build({entryPoints:['viewer/next/main.js'],bundle:true,format:'esm',write:false})
  await page.route(/\/(app|candidate)\.js(?:\?.*)?$/,r=>r.fulfill({body:outputFiles[0].text,contentType:'text/javascript'}))
 }
 if(TRAFFIC_WASM){
  const body=readFileSync(TRAFFIC_WASM)
  await page.route(/\/engine\.wasm(?:\?.*)?$/,r=>r.fulfill({body,contentType:'application/wasm'}))
 }
}

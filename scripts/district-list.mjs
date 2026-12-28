import {readFileSync} from 'node:fs'
export const destinations=JSON.parse(readFileSync(new URL('../demo/destinations.json',import.meta.url),'utf8'))
export const sceneIds=destinations.map(d=>d.id)

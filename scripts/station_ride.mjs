// Exercise the packaged episode with the same checks as the full-city ride.
// .venv/Scripts/python.exe scripts/check_demo.py station_ride.mjs [touch]
const url=new URL(process.env.VIEWER)
url.searchParams.set('district','east')
process.env.VIEWER=url.href
if(process.argv.includes('touch'))process.env.TOUCH='1'
// Always run the packaged JS, preserving checks/east for full-city renders.
process.env.DEV='0'
process.env.SHOTS='0'
await import('./east-ride.mjs')

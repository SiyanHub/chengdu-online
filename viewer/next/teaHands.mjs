// Closed hand puzzles. Words use three bits per rank, exactly as in teahouse.rs.
// No concealed opponent state. The player can reason from the fourteen visible tiles.
export const suits=['万','筒','条']
export const title=id=>('一二三四五六七八九'[id%9]+suits[Math.floor(id/9)])
const ranks=Array.from({length:27},(_,i)=>i)
export function occurrences(hand){
 const counts=new Uint8Array(27)
 for(const i of hand)counts[i]++
 return counts
}
const pack=(counts,k)=>{
 let word=0
 for(let j=0;j<9;j++)word|=counts[k*9+j]<<(j*3)
 return word
}
// The file-only version can use this independent test. Once a pair is
// removed, any leftover copies at the lowest rank have to start sequences.
// Three identical sequences are interchangeable with three triplets.
function complete(counts){
 if(counts.every(n=>n%2===0))return true
 pair:for(let i=0;i<27;i++){
  if(counts[i]<2)continue
  const c=new Uint8Array(counts)
  c[i]-=2
  for(let j=0;j<27;j++){
   const left=c[j]%3
   if(!left)continue
   if(j%9>6||c[j+1]<left||c[j+2]<left)continue pair
   c[j+1]-=left;c[j+2]-=left
  }
  return true
 }
 return false
}
export function waitMask(counts,voidSuit,out){
 const c=counts.slice()
 if(!c[out])return 0
 c[out]--
 if(c.subarray(voidSuit*9,voidSuit*9+9).some(Boolean))return 0
 let mask=0
 for(let i=0;i<27;i++){
  if(counts[i]>=4||Math.floor(i/9)===voidSuit)continue
  c[i]++
  if(complete(c))mask|=1<<i
  c[i]--
 }
 return mask
}
export function evaluate(hand,missing,api){
 if(hand.length!==14||!hand.every(id=>Number.isInteger(id)&&id>=0&&id<27)||!suits[missing])throw Error('invalid hand')
 const counts=occurrences(hand)
 if(counts.some(n=>n>4))throw Error('invalid copies')
 const bits=[0,1,2].map(k=>pack(counts,k))
 const results=[]
 for(const discard of new Set(hand)){
  const mask=api?.cd_tea_waits?api.cd_tea_waits(...bits,missing,discard):waitMask(counts,missing,discard)
  const waits=ranks.filter(i=>mask>>i&1).map(id=>({id,count:4-counts[id]}))
  const score=waits.reduce((s,q)=>s+q.count,0)
  results.push({discard,waits,score})
 }
 results.sort((a,b)=>b.score-a.score||a.discard-b.discard)
 const max=results[0].score
 return {hand,missing,results,best:results.filter(r=>r.score===max),max}
}
function random(seed){
 let state=(seed>>>0)||0x475a9e67
 return n=>{
  state^=state<<13;state^=state>>>17;state^=state<<5
  return Math.floor((state>>>0)*n/4294967296)
 }
}
// Build a valid complete hand, replace one tile and check every distinct
// discard. Rounds two and three require comparing at least two real choices.
export function deal(seed,level,api){
 const rnd=random(seed^Math.imul(level+1,0x42536125))
 const missing=rnd(3)
 const colors=[(1+missing)%3*9,(2+missing)%3*9]
 const one=()=>colors[rnd(2)]+rnd(9)
 let backup,rank=-1
 for(let attempt=0;attempt<68;attempt++){
  const hand=[]
  const pair=one()
  hand.push(pair,pair)
  if(level===1&&rnd(8)===0){
   for(let i=0;i<6;i++){const tile=one();hand.push(tile,tile)}
  }else{
   for(let i=0;i<4;i++){
    if(rnd(7)<2){
     const t=one()
     hand.push(t,t,t)
    }else{
     const t=colors[rnd(2)]+rnd(7)
     hand.push(t,t+1,t+2)
    }
   }
  }
  const counts=occurrences(hand)
  if(counts.some(n=>n>4))continue
  const ix=rnd(14),pick=one()
  if(hand[ix]===pick||counts[pick]>=4)continue
  hand[ix]=pick
  if(complete(occurrences(hand)))continue
  hand.sort((a,b)=>a-b)
  const q=evaluate(hand,missing,api)
  if(q.max<2||q.max>30||q.best.length>2)continue
  const viable=q.results.filter(t=>t.score>0)
  const different=new Set(viable.map(t=>t.score)).size
  const breadth=q.best[0].waits.length
  if(!level&&breadth>=2&&q.best.length===1)return q
  if(level===1&&different>=2&&breadth>=2)return q
  if(level===2&&different>=2&&breadth>=3&&viable.length>=3)return q
  const value=different*4+breadth+viable.length-q.best.length
  if(value>rank){backup=q;rank=value}
 }
 if(backup)return backup
 return evaluate([0,1,2,3,4,5,6,7,9,10,10,10,13,13],2,api)
}

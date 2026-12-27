// Vector faces drawn in a 64 × 88 tile, sized down again for the waits.
import {title} from './teaHands.mjs'
const design=[
 [[32,45]],
 [[32,29],[32,62]],
 [[19,23],[32,46],[45,69]],
 [[18,29],[46,29],[18,61],[46,61]],
 [[17,21],[47,21],[32,46],[17,71],[47,71]],
 [[19,22],[45,22],[19,46],[45,46],[19,70],[45,70]],
 [[16,18],[32,26],[48,34],[22,51],[42,51],[22,71],[42,71]],
 [[20,17],[44,17],[20,36],[44,36],[20,55],[44,55],[20,74],[44,74]],
 [0,1,2].flatMap(i=>[0,1,2].map(j=>[13.5+j*18.5,24+i*22]))
]
const blue='#123b60',red='#ba3423',green='#006f5b'
const ink=(num,i)=>[
 [red],[green,green],[blue,red,green],[blue,green,green,blue],[blue,green,red,green,blue],
 [green,green,red,red,red,red],[red,red,red,green,green,green,green],
 Array(8).fill(blue),[green,green,green,red,red,red,blue,blue,blue]
][num-1][i]
const rosette=Array.from({length:8},(_,i)=>'<ellipse ry="4" rx="1.8" cy="-12" transform="rotate('+i*45+')" fill="'+blue+'"/>').join('')
const peacock=`<g transform="translate(0,3)">
<path d="M19 26C7 36 7 54 17 61Q8 63 9 68Q14 69 22 67Q19 73 22 77Q29 73 31 67Q36 75 42 75L40 66Q52 70 56 65L49 58Q56 49 47 34Z" fill="${green}"/>
<path d="M13 49Q20 42 23 36Q21 53 32 62Q47 54 47 35L43 33Q44 47 36 52Q34 33 30 32L19 28L15 40Z" fill="#fff6da"/>
<path d="M33 46Q23 35 27 27Q31 20 39 23L42 20L38 16L45 17L46 11L51 21L47 23L55 30L45 29Q39 28 39 35L39 42L35 49Z" fill="${red}"/>
<circle cx="43" cy="25" r="2.1" fill="#25222b"/><path d="M23 34Q28 29 33 39L28 46Q23 45 23 34Z" fill="${blue}"/>
<path d="M14 52L20 47M43 56L48 49M27 64L23 59M19 56L21 54M42 62L46 59" stroke="#fce0a1" stroke-width="3.5" stroke-linecap="round"/>
</g>`
function dots(rank){
 if(rank===1)return `<g transform="translate(32 45)">
  <circle r="23" fill="${green}"/><circle r="20" fill="#fffadd"/><circle r="18" stroke="${red}" fill="none" stroke-width="1.8"/>
  ${rosette}<circle r="7" fill="${red}"/><circle r="3" fill="#ffde97"/></g>`
 const r=rank<=2?12.8:rank<=4?10.9:rank<=6?10.1:7.88
 return design[rank-1].map(([x,y],i)=>`<g transform="translate(${x} ${y}) scale(${r/10})" fill="${ink(rank,i)}">
  <circle r="10"/><circle r="7.65" stroke="#fff2ce" stroke-width="1.3"/><circle r="4.9" fill="#fff9da"/><circle r="3"/>
 </g>`).join('')
}
function sticks(rank){
 if(rank===1)return peacock
 let list=design[rank-1]
 if(rank===8)list=[[17,22,-29],[27,22,-29],[37,22,29],[47,22,29],[17,61,29],[27,61,29],[37,61,-29],[47,61,-29]]
 const s=rank===8?.71:rank>=6?.8:rank>=4?.85:1.07
 return list.map(([x,y,a=0],i)=>`<g transform="translate(${x} ${rank===8?y+4:y}) rotate(${a}) scale(${s})" fill="${ink(rank,i)}">
 <rect x="-4.2" y="-12" width="8.4" height="24" rx="3.3"/>
 <path d="M-5-10H5M-5 0H5M-5 10H5" stroke="${ink(rank,i)}" stroke-width="3.7" stroke-linecap="round"/>
 <path d="M-1-7V-3M-1 3V7" stroke="#f9f9d6" stroke-width="1.7" stroke-linecap="round"/>
 </g>`).join('')
}
function face(id){
 const rank=id%9+1
 const paint=id<9?`<g font-family="'Noto Serif SC Variable', serif" font-weight="900" text-anchor="middle"><text x="32" y="40" font-size="35" fill="${blue}">${title(id)[0]}</text><text x="32" y="77" font-size="36" fill="${red}">万</text></g>`:id<18?dots(rank):sticks(rank)
 return `<svg viewBox="0 0 64 88" aria-hidden="true"><text x="4" y="12" fill="${id<9?red:id<18?blue:green}" font-size="12" font-weight="800" font-family="Manrope,sans-serif">${rank}</text>${paint}</svg>`
}
const faces=Array.from({length:27},(_,i)=>face(i))
export const tile=id=>'<span class="teaIvory" aria-hidden="true">'+faces[id]+'</span>'
export const chrysanthemum=`<svg viewBox="-75 -75 150 150" fill="none" stroke="currentColor" stroke-width="1.15" aria-hidden="true">
${Array.from({length:12},(_,i)=>'<g transform="rotate('+i*30+')"><path d="M0 -7 C-16 -19 -3 -44 0 -61 C4 -41 16 -25 0 -7ZM0 -7 Q-4 -29 0 -50"/><circle r="2.4" cy="-68"/></g>').join('')}
<circle r="7"/><circle r="71"/></svg>`

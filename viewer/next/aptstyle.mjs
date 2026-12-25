/* Per-block exterior finish. This is a design choice, not a data field.
   Renderer and physical details must use exactly the same selector. */
export function apartmentCode(form,mode,seed,epoch){
 if(mode<2||mode>3||form!==0&&form!==17)return form
 if(form===17){
  // An older court might have exposed masonry, red pilasters, small tiles or limewash.
  return [17,17,24,25,26][(Math.floor(seed/3)+2*seed)%5]
 }
 if(mode===2)return 0
 const i=(Math.floor(seed/9)+seed)%8
 if(epoch===1)return i%3===0?21:0
 if(epoch===2)return [20,0,20,21,0,21,0,20][i]
 if(epoch===3)return [22,23,23,22,20,0,22,23][i]
 return [0,20,21,22,0,23,0,20][i]
}
export const coat=h=>apartmentCode(h.form,h.mode,h.seed,h.epoch)
export const earlier=c=>c===17||c>=24&&c<=26
// facing, profile, rail or mullion, plinth, light colour
export const finishes={
 17:[0x993f42,0xd8cdbd,0x586363,0x807769,0xe2dcd1],
 24:[0xa25237,0xcbb696,0x4c514e,0x745348,0xd4c9b8],
 25:[0x8299ac,0xe1dbbc,0x666864,0x727773,0xccc7ab],
 26:[0x807568,0xc5b9a5,0x52615e,0x696456,0xe5dbcb],
 19:[0xa85a3b,0xe4d1ae,0x424240,0x69635a,0xddccb9],
 20:[0xc99868,0xdbb68a,0x3e392e,0x765333,0xe7bf88],
 21:[0x838a91,0xb3b5b0,0x4d5557,0x4f5358,0xcecebf],
 22:[0x454d52,0xe1ded3,0x333c41,0x54555a,0xdfdbce],
 23:[0x2e3236,0x313536,0x1e282d,0x343b3d,0xe5e2d9]
}

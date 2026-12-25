// Six vertices per plan point. Index layout alone also matches a subset
// of the independently indexed trapezoids in a gabled or hipped roof.
// Require the two jambs to be exactly vertical in tile-local float32.
export function wallIndex(ix,a,p){
 const i=ix[a]
 if(i%6!==2||ix[a+1]!==i+1||ix[a+2]!==i+2||ix[a+3]!==i||ix[a+4]!==i+2||ix[a+5]!==i+3)return -1
 const j=3*i
 return p[j]===p[j+9]&&p[j+2]===p[j+11]&&p[j+3]===p[j+6]&&p[j+5]===p[j+8]?i:-1
}
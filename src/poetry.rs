//! Geometry used by the Du Fu cottage walk and the souvenir seal.
//! Use the same point-on-segment rule for a foot on a stone path and
//! for the centre of a paper cell swept by the brush.
const CELLS: u32 = 24;

#[inline]
fn projection(u: [f64; 3], delta: [f64; 3]) -> f64 {
    let norm = delta[0] * delta[0] + delta[1] * delta[1] + delta[2] * delta[2];
    if norm < 1e-12 {
        return 0.0;
    }
    ((u[0] * delta[0] + u[1] * delta[1] + u[2] * delta[2]) / norm).clamp(0.0, 1.0)
}

/// Project a visitor onto a walk segment. East, north and elevation
/// are metric. The height term separates stairs or a bridge from the
/// ground below. Inputs are relative to the first endpoint.
#[cfg_attr(target_arch = "wasm32", unsafe(no_mangle))]
pub extern "C" fn cd_poem_path(e: f64, n: f64, h: f64, de: f64, dn: f64, dh: f64) -> f64 {
    if [e, n, h, de, dn, dh]
        .iter()
        .any(|v| !v.is_finite() || v.abs() > 1e6)
    {
        return -1.0;
    }
    projection([e, n, h * 1.5], [de, dn, dh * 1.5])
}

/// Return one scanline of the 24 x 24 coverage mask. The paper occupies
/// the unit square; strokes slightly beyond it remain valid. Sweeping a
/// capsule avoids gaps when the pointer delivers very few samples.
#[cfg_attr(target_arch = "wasm32", unsafe(no_mangle))]
pub extern "C" fn cd_ink_row(row: u32, ax: f64, ay: f64, bx: f64, by: f64, radius: f64) -> u32 {
    if row >= CELLS
        || !(0.0..=0.5).contains(&radius)
        || [ax, ay, bx, by].iter().any(|v| !(-1.0..=2.0).contains(v))
    {
        return 0;
    }
    let y = (f64::from(row) + 0.5) / f64::from(CELLS);
    if y < ay.min(by) - radius || y > ay.max(by) + radius {
        return 0;
    }
    let mut bits = 0;
    let dx = bx - ax;
    let dy = by - ay;
    for col in 0..CELLS {
        let x = (f64::from(col) + 0.5) / f64::from(CELLS);
        let u = x - ax;
        let v = y - ay;
        let t = projection([u, v, 0.0], [dx, dy, 0.0]);
        let a = u - dx * t;
        let b = v - dy * t;
        if a * a + b * b <= radius * radius {
            bits |= 1 << col;
        }
    }
    bits
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn path_follows_floors_and_ends() {
        assert_eq!(cd_poem_path(0.0, 0.0, 0.0, 0.0, 0.0, 0.0), 0.0);
        assert_eq!(cd_poem_path(-1.0, 2.0, 0.0, 3.0, 0.0, 0.0), 0.0);
        assert_eq!(cd_poem_path(1.0, 11.0, 1.0, 0.0, 5.0, 1.0), 1.0);
        assert_eq!(cd_poem_path(0.0, 1.0, 1.5, 0.0, 2.0, 3.0), 0.5);
        assert!(cd_poem_path(0.0, 1.0, 2.0, 0.0, 2.0, 3.0) > 0.5);
        assert_eq!(cd_poem_path(f64::INFINITY, 0.0, 0.0, 1.0, 0.0, 0.0), -1.0);
    }

    #[test]
    fn a_stroke_has_no_gaps_even_across_a_slow_frame() {
        for i in 0..CELLS {
            let y = (f64::from(i) + 0.5) / f64::from(CELLS);
            let once = cd_ink_row(i, -0.1, y, 1.1, y, 0.03);
            assert_eq!(once, (1 << CELLS) - 1);
            assert_eq!(once, cd_ink_row(i, 1.1, y, -0.1, y, 0.03));
            assert_eq!(
                once,
                cd_ink_row(i, -0.1, y, 0.64, y, 0.03) | cd_ink_row(i, 0.64, y, 1.1, y, 0.03)
            );
        }
    }

    #[test]
    fn bleed_and_invalid_pointer_data() {
        assert_eq!(cd_ink_row(0, 0., 0., 0., 0., 0.031), 1);
        assert_eq!(cd_ink_row(23, 1., 1., 1., 1., 0.031), 1 << 23);
        assert_eq!(cd_ink_row(3, f64::NAN, 0., 0., 0., 0.3), 0);
        assert_eq!(cd_ink_row(24, 1., 1., 1., 1., 0.4), 0);
        assert_eq!(cd_ink_row(2, 0., 0., 0., 0., 1.), 0);
        assert_eq!(cd_ink_row(2, 0., 0., 0., 0., -0.2), 0);
    }

    #[test]
    fn three_swipes_cover_the_seal() {
        for i in 0..CELLS {
            let mask = [0.16, 0.5, 0.84]
                .iter()
                .fold(0, |m, &y| m | cd_ink_row(i, 0., y, 1., y, 0.181));
            assert_eq!(mask, (1 << CELLS) - 1);
        }
    }
}

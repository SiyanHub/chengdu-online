//! Museum binoculars use a circular reticle on the shorter canvas axis.
//! The vectors are in renderer space, world Y is up and yaw zero faces -Z.
//! A larger animal is easier to centre but a distant silhouette needs zoom.
#[cfg_attr(target_arch = "wasm32", unsafe(no_mangle))]
pub extern "C" fn cd_wing_focus(
    x: f64,
    y: f64,
    z: f64,
    span: f64,
    yaw: f64,
    tilt: f64,
    fov_y: f64,
    aspect: f64,
) -> i32 {
    if ![x, y, z, span, yaw, tilt, fov_y, aspect]
        .iter()
        .all(|v| v.is_finite())
        || span <= 0.
        || aspect <= 0.
        || !(0.01..3.13).contains(&fov_y)
    {
        return 0;
    }
    let (s, c) = yaw.sin_cos();
    let (a, b) = tilt.sin_cos();
    let flat = s * x - c * z;
    let depth = flat * b + y * a;
    if depth < 0.05 {
        return 0;
    }
    let right = c * x + s * z;
    let up = y * b - flat * a;
    let aperture = 2. * depth * (fov_y * 0.5).tan() * aspect.min(1.);
    let cover = span / aperture;
    let miss = right.hypot(up) / aperture;
    let radius = (0.12 * cover).clamp(0.042, 0.092);
    if miss > radius || !miss.is_finite() {
        return 0;
    }
    if cover < 0.20 {
        return -1;
    }
    (100. - 42. * (miss / radius).powi(2)).round() as i32
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::f64::consts::{FRAC_PI_2, FRAC_PI_4, PI};

    #[test]
    fn target_must_face_the_lens() {
        let aim = |yaw| cd_wing_focus(9., 9., 0., 6., yaw, FRAC_PI_4, 1., 1.);
        assert_eq!(aim(FRAC_PI_2), 100);
        assert_eq!(aim(FRAC_PI_2 + PI * 2.), 100);
        assert_eq!(aim(-FRAC_PI_2), 0);
        assert_eq!(aim(0.), 0);
    }

    #[test]
    fn long_lens_and_portrait_both_change_apparent_size() {
        let test = |fov, aspect| cd_wing_focus(0., 0., -24., 4., 0., 0., fov, aspect);
        assert_eq!(test(1., 1.6), -1);
        assert_eq!(test(0.6, 1.6), 100);
        assert_eq!(test(1., 0.52), 100);
    }

    #[test]
    fn small_miss_reduces_score_and_invalid_geometry_never_counts() {
        let test = |offset| cd_wing_focus(offset, 0., -10., 6., 0., 0., 1., 1.);
        assert!((58..100).contains(&test(0.5)));
        assert_eq!(test(2.), 0);
        assert_eq!(test(f64::NAN), 0);
        assert_eq!(cd_wing_focus(0., 0., 0., 5., 0., 0., 1., 1.), 0);
        assert_eq!(cd_wing_focus(0., 0., -5., 5., 0., 0., 1., 0.), 0);
    }
}

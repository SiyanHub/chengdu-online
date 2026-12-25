//! First-person controls for the metric scene. Positions are east, up and south.
//! A positive azimuth is the angle of the camera *from* its orbit target.
//! Use the same equations at 30 and 144 Hz, including when a key is released.
#[derive(Debug, Default, Copy, Clone)]
pub struct Controls {
    pub forward: f64,
    pub strafe: f64,
    pub rise: f64,
    pub factor: f64,
}

#[derive(Debug, Default, Copy, Clone)]
pub struct Travel {
    pub azimuth: f64,
    pub pitch: f64,
    pub clearance: f64,
    pub velocity: [f64; 3],
    pub depth: f64,
}

#[derive(Debug, PartialEq)]
pub struct Increment {
    pub offset: [f64; 3],
    pub velocity: [f64; 3],
    pub depth: f64,
    pub speed: f64,
}

/// Ground-relative speed. Individual changes in street height should not cause
/// a jump between a few metres per second and hundreds of metres per second.
pub fn speed(altitude: f64, factor: f64) -> f64 {
    let h = altitude.clamp(1., 780_000.);
    ((6.1 + 0.341 * h) * factor.clamp(0.002, 128.)).clamp(0.36, 285_000.)
}

pub fn integrate(state: &Travel, key: &Controls, dt: f64) -> Increment {
    let dt = dt.clamp(0., 0.105);
    let (sin, cos) = state.azimuth.sin_cos();
    let (down, horizontal) = state.pitch.sin_cos();
    let f = key.forward;
    let s = key.strafe;
    let u = key.rise;
    let moving = f != 0. || s != 0. || u != 0.;
    let input = [
        s * cos - f * horizontal * sin,
        u - f * down,
        -s * sin - f * horizontal * cos,
    ];
    let rate = speed(state.clearance, key.factor);
    let norm = input.iter().map(|a| a * a).sum::<f64>().sqrt().max(1.);
    // Integrate the exponential analytically over the interval. Very short
    // stopping time to prevent drift in narrow courtyards.
    let tau = if moving { 0.048 } else { 0.025 };
    let ease = -(-dt / tau).exp_m1();
    let mut velocity = state.velocity;
    let mut offset = [0.; 3];
    for i in 0..3 {
        let desired = input[i] * rate / norm;
        let dv = desired - velocity[i];
        offset[i] = desired * dt - dv * tau * ease;
        velocity[i] += dv * ease;
        if !moving && velocity[i].abs() < 0.012 {
            velocity[i] = 0.;
        }
    }
    // The focus point is used for map streaming, never for rotating the eye.
    let target = ((state.clearance + 1.5) / down.max(0.49)).clamp(12., 750000.);
    let weight = if moving { -(-dt * 3.8).exp_m1() } else { 0. };
    let depth = (state.depth + (target - state.depth) * weight).clamp(3.2, 750000.);
    Increment { offset, velocity, speed: rate, depth }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn looking_down_moves_north_and_down() {
        let v = Travel { pitch: std::f64::consts::FRAC_PI_4, clearance: 44., ..Travel::default() };
        let step = integrate(&v, &Controls { forward:1., factor:1., ..Default::default() }, 0.04);
        assert!(step.offset[1] < 0.);
        assert!((step.offset[1]-step.offset[2]).abs() < 1e-11);
        assert_eq!(step.offset[0],0.);
    }
    #[test]
    fn independent_vertical_lift() {
        let t = Travel { azimuth: 2.98, pitch: -1.4, clearance:33., ..Default::default() };
        let delta = integrate(&t, &Controls { rise: -1., factor: 1., ..Default::default() }, 0.031);
        assert_eq!(delta.offset[0], 0.);
        assert!(delta.offset[1]<0.);
        assert_eq!(delta.offset[2], 0.);
    }
    #[test]
    fn frame_rate_and_diagonal_speed() {
        let path = |frames: u32, strafe: f64| {
            let mut t=Travel { clearance: 40., azimuth: 0.928, ..Default::default() };
            let mut x:f64=0.;
            let mut z:f64=0.;
            for i in 0..2*frames {
                let k = if i < frames {Controls { forward:1., strafe, factor:1., ..Default::default() }} else { Controls::default() };
                let step=integrate(&t, &k, 1./f64::from(frames));
                x+=step.offset[0];z+=step.offset[2];
                t.velocity=step.velocity;
            }
            assert_eq!(t.velocity,[0.;3]);
            x.hypot(z)
        };
        assert!((path(24,0.)-path(165,1.)).abs() < 0.001);
        // Exact integral of one second of input and one second of braking.
        // The rise and braking constants deliberately differ.
        let cruise = speed(40.,1.);
        let terminal = cruise * (1. - (-1_f64/0.048).exp());
        let expected = cruise - (0.048 - 0.025) * terminal;
        assert!((path(60,0.)-expected).abs() < 0.001);
    }
}

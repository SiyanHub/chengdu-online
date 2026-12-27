//! Station-local train movement, stopping and passenger view constraints.
//!
//! Coordinates are metres in the existing Chengdu East model. Positive y
//! follows rail w503095773 to the north. This is a fictional demonstration,
//! not a railway control algorithm or a real timetable.

const START: f64 = -231.;
const STOP: f64 = -127.;
const END: f64 = 438.;
const APPROACH: f64 = 14.8;
const OPEN: f64 = 1.3;
const RAMP: f64 = 19.;
const CRUISE: f64 = 18.2;

pub const ARRIVE: u32 = 1;
pub const DEPART: u32 = 2;

fn smooth(t: f64) -> f64 {
    let u = t.clamp(0., 1.);
    u * u * (3. - 2. * u)
}

// Analytic integral of smoothstep velocity. The end velocities and
// accelerations match the adjacent stationary and constant-speed states.
fn distance(u: f64) -> f64 {
    u * u * u * (1. - u * 0.5)
}

/// Front coupler station, speed, door opening, boarding bridge, fraction
/// complete, finished flag. The bridge deploys only while the train is still.
pub fn schedule(phase: u32, elapsed: f64) -> [f64; 6] {
    let t = if elapsed.is_finite() {
        elapsed.max(0.)
    } else {
        0.
    };
    match phase {
        ARRIVE => {
            let u = (t / APPROACH).clamp(0., 1.);
            let end = APPROACH + 1.1 + OPEN;
            let v = 2. * (STOP - START) / APPROACH;
            [
                START + v * APPROACH * (u - distance(u)),
                v * (1. - smooth(u)),
                smooth((t - APPROACH - 1.1) / OPEN),
                smooth((t - APPROACH - 0.23) / 0.77),
                (t / end).min(1.),
                u8::from(t >= end) as f64,
            ]
        }
        DEPART => {
            let dt = (t - OPEN - 1.15).max(0.);
            let u = (dt / RAMP).min(1.);
            let s = CRUISE * (RAMP * distance(u) + (dt - RAMP).max(0.));
            [
                STOP + s.min(END - STOP),
                CRUISE * smooth(u),
                1. - smooth(t / OPEN),
                1. - smooth((t - OPEN - 0.12) / 0.79),
                (s / (END - STOP)).min(1.),
                u8::from(s >= END - STOP) as f64,
            ]
        }
        _ => [START, 0., 0., 0., 0., 0.],
    }
}

/// The island in scripts/east_station.py spans x=24.4..33.2, with yellow
/// stripes 0.64 m from its edges. Keep a visitor fully inside the markings.
/// The post carrying the southern platform sign occupies (28.8, -155).
pub fn platform(x: f64, y: f64, dx: f64, dy: f64) -> [f64; 2] {
    if ![x, y, dx, dy].iter().all(|v| v.is_finite()) {
        return [29.6, -168.];
    }
    let mut a = x.clamp(25.52, 32.08);
    let mut b = y.clamp(-196.2, -145.5);
    let scale = (dx * dx + dy * dy).sqrt().max(0.68) / 0.68;
    for _ in 0..6 {
        a = (a + dx / scale / 6.).clamp(25.52, 32.08);
        b = (b + dy / scale / 6.).clamp(-196.2, -145.5);
        let (u, v) = (a - 28.8, b + 155.);
        let d = (u * u + v * v).sqrt();
        if d < 0.62 {
            if d < 0.0001 {
                a = 29.42;
            } else {
                a = 28.8 + u * 0.62 / d;
                b = -155. + v * 0.62 / d;
            }
        }
    }
    [a, b]
}

#[cfg(target_arch = "wasm32")]
thread_local! {
    static STATE: std::cell::Cell<[f64;6]>=const {std::cell::Cell::new([0.;6])};
}

#[cfg(target_arch = "wasm32")]
#[unsafe(no_mangle)]
pub extern "C" fn cd_east_train(phase: u32, t: f64) -> *const f64 {
    STATE.with(|r| {
        r.set(schedule(phase, t));
        r.as_ptr().cast()
    })
}

#[cfg(target_arch = "wasm32")]
#[unsafe(no_mangle)]
pub extern "C" fn cd_east_platform(x: f64, y: f64, dx: f64, dy: f64) -> *const f64 {
    let [a, b] = platform(x, y, dx, dy);
    STATE.with(|r| {
        r.set([a, b, 0., 0., 0., 0.]);
        r.as_ptr().cast()
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn speed_and_position_agree_and_train_only_opens_while_docked() {
        for phase in [ARRIVE, DEPART] {
            let mut last = schedule(phase, 0.);
            for j in 1..=6000 {
                let state = schedule(phase, j as f64 / 120.);
                let [front, v, door, bridge, frac, done] = state;
                assert!(front >= last[0] - 1e-8 && frac >= last[4]);
                assert!((v - last[1]).abs() * 120. < 1.51);
                if done == 0. {
                    assert!(((front - last[0]) * 120. - v).abs() < 0.014);
                }
                if door > 1e-8 {
                    assert_eq!(bridge, 1.);
                }
                if bridge > 1e-8 {
                    assert!((front - STOP).abs() < 1e-7 && v == 0.);
                }
                last = state;
            }
            assert_eq!(last[5], 1.);
        }
        assert_eq!(schedule(ARRIVE, 90.)[0], STOP);
        assert_eq!(schedule(DEPART, 90.)[0], END);
    }
    #[test]
    fn restricted_platform_cannot_step_through_a_sign_or_onto_a_track() {
        for a in 0..64 {
            let yaw = a as f64 * 0.1;
            let (mut x, mut y) = (28.8, -157.);
            for _ in 0..300 {
                [x, y] = platform(x, y, yaw.sin() * 4., yaw.cos() * 4.);
                assert!((25.52..=32.08).contains(&x) && (-196.2..=-145.5).contains(&y));
                assert!((x - 28.8).hypot(y + 155.) > 0.619);
            }
        }
    }
}

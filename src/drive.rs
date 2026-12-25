//! One bounded kinematic bicycle step. The caller commits it only after
//! testing the new body pose against the streamed three-dimensional street.
//! Metres, seconds, radians. Positive steering is a right turn.

#[derive(Default, Clone, Copy)]
pub struct Motion {
    pub speed: f64,
    pub rack: f64,
    pub hold: f64,
}

#[derive(Clone, Copy)]
pub struct Controls {
    pub pedal: f64,
    pub turn: f64,
    pub handbrake: bool,
    pub road: bool,
    pub grade: f64,
    pub wheelbase: f64,
}

/// speed, wheel angle, gear hold time, signed travel, yaw increment, slip,
/// lateral acceleration, brake light. Contains no position or global clock.
pub fn step(dt: f64, state: Motion, input: Controls) -> [f64; 8] {
    let dt = dt.clamp(0.0, 0.05);
    let pedal = input.pedal.clamp(-1.0, 1.0);
    let turn = input.turn.clamp(-1.0, 1.0);
    let length = input.wheelbase.clamp(2.4, 3.1);
    let v = state.speed;
    let speed = v.abs();
    let mut hold = (state.hold - dt).max(0.0);
    let mut next = v;
    let braking = input.handbrake || pedal * v < 0.0;
    let reverse = pedal < 0.0;
    let max = if reverse {
        7.0
    } else if input.road {
        32.0
    } else {
        10.0
    };
    let drag = 0.57 + speed * (0.021 + 0.00335 * speed) + if input.road { 0.0 } else { 1.14 };
    let grade = input.grade.clamp(-0.25, 0.25);

    if braking {
        // An opposite pedal brakes to rest before engaging the other gear.
        let force = if input.handbrake {
            12.2
        } else {
            9.5 * pedal.abs()
        };
        next = (speed - dt * (drag + force)).max(0.0).copysign(v);
        if next == 0.0 && speed > 0.0 {
            hold = if input.handbrake { 0.0 } else { 0.22 };
        }
    } else if pedal != 0.0 && hold <= 0.0 {
        let torque = if reverse { 4.25 } else { 6.14 };
        let motor = torque * (1.0 - 0.29 * (speed / max).min(1.0).powi(2));
        let a = pedal.abs() * motor - drag - 9.81 * grade * pedal.signum();
        // Crossing a verge must slow the car over a distance, not in one frame.
        let target = if speed > max { speed - 5.5 * dt } else { max };
        next = (speed + dt * a).clamp(0.0, target).copysign(pedal);
    } else if speed > 0.0 {
        let coast = (drag + 9.81 * grade * v.signum()).max(0.19);
        next = (speed - dt * coast).max(0.0).copysign(v);
    }
    let travel = (next + v) * 0.5 * dt;
    // Full lock is available in a car park. At speed, reduce the rack travel
    // and cap the cornering force even when steering at full lock on launch.
    let limit = 0.61 / (1.0 + 0.0195 * speed * speed);
    let response = if turn == 0.0 || turn * state.rack < 0.0 {
        11.0
    } else {
        6.0
    };
    let rack = state.rack + (turn * limit - state.rack) * (1.0 - (-response * dt).exp());
    let grip = if input.road { 8.65 } else { 5.3 };
    let bound = grip / (speed * speed).max(1.0);
    let curvature = (rack.tan() / length).clamp(-bound, bound);
    let slip = (curvature * length * 0.51).atan();
    let yaw = travel * curvature * slip.cos();
    [
        next,
        rack,
        hold,
        travel,
        yaw,
        slip,
        next * next * curvature,
        braking as u8 as f64,
    ]
}

// A dedicated result slot. It never takes ownership of the shared scene,
// parcel, or mesh buffers. JS copies the eight scalars before the next call.
#[cfg(target_arch = "wasm32")]
thread_local! {
    static OUTPUT: std::cell::Cell<[f64; 8]> = const { std::cell::Cell::new([0.0; 8]) };
}

#[cfg(target_arch = "wasm32")]
#[unsafe(no_mangle)]
pub extern "C" fn cd_drive(
    dt: f64,
    speed: f64,
    rack: f64,
    hold: f64,
    pedal: f64,
    turn: f64,
    handbrake: bool,
    road: bool,
    grade: f64,
    wheelbase: f64,
) -> *const f64 {
    let values = step(
        dt,
        Motion { speed, rack, hold },
        Controls {
            pedal,
            turn,
            handbrake,
            road,
            grade,
            wheelbase,
        },
    );
    OUTPUT.with(|out| {
        out.set(values);
        out.as_ptr().cast()
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    fn run(m: &mut Motion, pedal: f64, turn: f64, handbrake: bool, road: bool) -> [f64; 8] {
        let a = step(
            1.0 / 90.0,
            *m,
            Controls {
                pedal,
                turn,
                handbrake,
                road,
                grade: 0.0,
                wheelbase: 2.785,
            },
        );
        (m.speed, m.rack, m.hold) = (a[0], a[1], a[2]);
        a
    }
    #[test]
    fn braking_and_reversing() {
        let mut m = Motion::default();
        for _ in 0..180 {
            run(&mut m, 1., 0., false, true);
        }
        assert!((9.5..11.4).contains(&m.speed));
        while m.speed > 0.0 {
            assert_eq!(run(&mut m, -1., 0., false, true)[7], 1.0);
        }
        for _ in 0..18 {
            assert_eq!(run(&mut m, -1., 0., false, true)[0], 0.0);
        }
        for _ in 0..290 {
            run(&mut m, -1., 1., false, true);
        }
        assert_eq!(m.speed, -7.0);
        assert!(run(&mut m, -1., 1., false, true)[4] < 0.0);
        for _ in 0..90 {
            run(&mut m, 0., 0., true, true);
        }
        assert_eq!(m.speed, 0.0);
    }
    #[test]
    fn road_grip_and_verge() {
        let mut m = Motion::default();
        for _ in 0..1800 {
            let a = run(&mut m, 1., 1., false, true);
            assert!((0.0..8.8).contains(&a[6]));
        }
        assert!((29.0..=32.0).contains(&m.speed));
        let before = m.speed;
        run(&mut m, 1., 0., false, false);
        assert!(m.speed > before - 0.1);
        for _ in 0..450 {
            run(&mut m, 1., 0., false, false);
        }
        assert!((9.9..=10.0).contains(&m.speed));
        assert!(m.rack.abs() < 1e-10);
    }
}

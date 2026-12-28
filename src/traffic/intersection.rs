//! Group crossings on the same road deck before assigning right of way.
//! All timings are gameplay timings. A mapped traffic signal is a point
//! observation, not a source of direction, timing or movement permissions.

use super::{Body, Car, Lane, Plan, Point, SIGNAL, STOP_MARK, Stop, YIELD, light};
#[cfg(any(target_arch = "wasm32", test))]
use super::{GO, RED};

#[derive(Clone, Copy, Debug, Default)]
pub(super) struct Clock {
    pub axis: u8,
    pub offset: u8,
}
impl Clock {
    pub fn phase(self, seconds: f64) -> u8 {
        light(seconds + self.offset as f64 * 0.5, self.axis)
    }
}

#[derive(Clone, Copy, Debug)]
pub(super) struct Fixture {
    pub at: Point,
    pub u: f64,
    pub v: f64,
    pub width: f64,
    pub clock: Clock,
    pub junction: Option<usize>,
}

impl Fixture {
    pub fn new(at: Point, u: f64, v: f64, width: f64) -> Self {
        Self {
            at,
            u,
            v,
            width,
            clock: Clock {
                axis: u8::from(v.abs() > u.abs()),
                offset: 0,
            },
            junction: None,
        }
    }
}

#[derive(Clone, Copy, Debug)]
pub(super) struct Passage {
    pub junction: usize,
    pub axis: u8,
    pub line: f64,
    pub first: f64,
    pub last: f64,
}

#[derive(Clone, Copy)]
struct Arm {
    lane: usize,
    u: f64,
    v: f64,
    first: f64,
    last: f64,
    axis: u8,
}
impl Arm {
    fn new(id: usize, lane: &Lane, s: f64) -> Self {
        let a = lane.point(s - 2.);
        let b = lane.point(s + 2.);
        let d = a.distance(b).max(0.01);
        Self {
            lane: id,
            u: (b.x - a.x) / d,
            v: (b.z - a.z) / d,
            first: s,
            last: s,
            axis: 0,
        }
    }
}

#[derive(Default)]
pub(super) struct Junction {
    center: Point,
    arms: Vec<Arm>,
    offset: u8,
    pub signal: bool,
    pub occupied: u8,
    grant: u8,
    grant_since: f64,
    eta: [f64; 2],
}

impl Junction {
    #[cfg(any(target_arch = "wasm32", test))]
    fn display(&self, clock: Clock, time: f64) -> u8 {
        let normal = clock.phase(time);
        if self.occupied & (1 << (1 - clock.axis)) != 0 {
            RED
        } else {
            normal
        }
    }
    fn add(&mut self, arm: Arm) {
        if let Some(q) = self.arms.iter_mut().find(|q| q.lane == arm.lane) {
            q.first = q.first.min(arm.first);
            q.last = q.last.max(arm.last);
        } else {
            self.arms.push(arm)
        }
    }
    fn shares(&self, arm: Arm) -> bool {
        self.arms
            .iter()
            .any(|q| q.lane == arm.lane && arm.first <= q.last + 33.0 && arm.last >= q.first - 33.0)
    }

    fn configure(&mut self, lanes: &mut [Lane]) {
        // Use one local pair of axes even on a diagonal boulevard. Merely
        // testing the dominant component of each signal independently can
        // give two crossing approaches the same green.
        let Some(reference) = self
            .arms
            .iter()
            .max_by(|a, b| a.u.abs().total_cmp(&b.u.abs()))
            .copied()
        else {
            return;
        };
        let mut center = Point::default();
        let mut n = 0.;
        for a in &mut self.arms {
            a.axis = u8::from((a.u * reference.u + a.v * reference.v).abs() < 0.72);
            let p = lanes[a.lane].point((a.last + a.first) * 0.5);
            n += 1.;
            center = center.mix(p, 1. / n);
        }
        self.center = center;
        // Half-second offsets vary by neighbourhood and do not depend on
        // lane insertion order, camera position, or the lifetime of a car.
        self.offset =
            ((center.x / 96.).round() + 5. * (center.z / 96.).round()).rem_euclid(19.) as u8;
    }
    pub fn controls(&self, other: usize) -> bool {
        self.arms.iter().any(|q| q.lane == other)
    }
}

fn add_hit(areas: &mut Vec<Junction>, a: Arm, b: Arm) {
    let belongs = |j: &Junction| j.shares(a) || j.shares(b);
    let mut merged = Junction::default();
    merged.add(a);
    merged.add(b);
    let mut k = 0;
    while k < areas.len() {
        if belongs(&areas[k]) {
            for arm in areas.swap_remove(k).arms {
                merged.add(arm)
            }
        } else {
            k += 1
        }
    }
    areas.push(merged)
}

fn crossings(lanes: &[Lane]) -> Vec<Junction> {
    let mut out = Vec::new();
    for (i, a) in lanes.iter().enumerate() {
        for (j, b) in lanes.iter().enumerate().skip(i + 1) {
            if a.max_x < b.min_x || a.min_x > b.max_x || a.max_z < b.min_z || a.min_z > b.max_z {
                continue;
            }
            for w in a.nodes.windows(2) {
                // The post-merge tail is only an axle sampling overlap.
                if a.turn.is_some_and(|t| w[0].s >= t.hand_off) {
                    break;
                }
                let p = w[0].p;
                let at = w[1].p;
                if p.x.min(at.x) > b.max_x
                    || p.x.max(at.x) < b.min_x
                    || p.z.min(at.z) > b.max_z
                    || p.z.max(at.z) < b.min_z
                {
                    continue;
                }
                let len = w[1].s - w[0].s;
                let u = (at.x - p.x) / len;
                let v = (at.z - p.z) / len;
                for z in b.nodes.windows(2) {
                    if b.turn.is_some_and(|t| z[0].s >= t.hand_off) {
                        break;
                    }
                    let q = z[0].p;
                    let bt = z[1].p;
                    if p.x.min(at.x) > q.x.max(bt.x)
                        || p.x.max(at.x) < q.x.min(bt.x)
                        || p.z.min(at.z) > q.z.max(bt.z)
                        || p.z.max(at.z) < q.z.min(bt.z)
                    {
                        continue;
                    }
                    let d = z[1].s - z[0].s;
                    let f = (bt.x - q.x) / d;
                    let g = (bt.z - q.z) / d;
                    let det = u * g - v * f;
                    if det.abs() < 0.66 {
                        continue;
                    }
                    let dx = q.x - p.x;
                    let dz = q.z - p.z;
                    let s = (dx * g - dz * f) / det;
                    let t = (dx * v - dz * u) / det;
                    if s < -0.001 || s > len + 0.001 || t < -0.001 || t > d + 0.001 {
                        continue;
                    }
                    if (p.mix(at, s / len).y - q.mix(bt, t / d).y).abs() > 1.24 {
                        continue;
                    }
                    add_hit(
                        &mut out,
                        Arm::new(i, a, w[0].s + s),
                        Arm::new(j, b, z[0].s + t),
                    );
                }
            }
        }
    }
    out
}

// A drawn stop bar has priority. A mapped crossing in front of it can
// move the stop back so the front bumper stays off the stripes.
fn stop_bar(lane: &Lane, first: f64, zebras: &[Fixture]) -> f64 {
    let mut line = None;
    for w in lane.nodes.windows(2) {
        let a = w[0];
        let b = w[1];
        if a.p.cut < STOP_MARK || b.p.cut >= STOP_MARK {
            continue;
        }
        let s = a.s + (b.s - a.s) * (a.p.cut - STOP_MARK) / (a.p.cut - b.p.cut);
        if (3.1..29.0).contains(&(first - s)) {
            line = Some(s)
        }
    }
    for zebra in zebras {
        if let Some(k) = lane.project(zebra.at, zebra.width * 0.56 + 0.75) {
            if (k.u * zebra.u + k.v * zebra.v).abs() < 0.84 || !(1.5..37.).contains(&(first - k.s))
            {
                continue;
            }
            let s = k.s - (zebra.width * 0.177).clamp(1.48, 2.5) - 0.65;
            line = Some(line.unwrap_or(first - 4.5).min(s));
        }
    }
    line.unwrap_or(first - 6.2).max(0.)
}

pub(super) fn layout(
    lanes: &mut [Lane],
    lamps: &mut [Fixture],
    zebras: &[Fixture],
) -> Vec<Junction> {
    let mut areas = crossings(lanes);
    for lane in lanes.iter_mut() {
        lane.stops.clear();
        lane.passes.clear();
    }
    for (id, j) in areas.iter_mut().enumerate() {
        j.configure(lanes);
        for a in &j.arms {
            let lane = &mut lanes[a.lane];
            let line = stop_bar(lane, a.first, zebras);
            lane.passes.push(Passage {
                junction: id,
                axis: a.axis,
                line,
                first: a.first,
                last: a.last,
            });
        }
    }
    for lamp in lamps.iter_mut() {
        let mut nearest = None;
        let mut best = f64::INFINITY;
        for lane in lanes.iter() {
            let Some(k) = lane.project(lamp.at, lamp.width + 4.5) else {
                continue;
            };
            let align = k.u * lamp.u + k.v * lamp.v;
            if align.abs() < 0.83 {
                continue;
            }
            for p in &lane.passes {
                let along = (p.first - k.s).max(k.s - p.last).max(0.);
                if along > 48. {
                    continue;
                }
                let cost = along + 0.63 * k.ds + (1. - align.abs()) * 27.;
                if cost < best {
                    best = cost;
                    nearest = Some(*p)
                }
            }
        }
        if let Some(p) = nearest {
            let area = &mut areas[p.junction];
            lamp.clock = Clock {
                axis: p.axis,
                offset: area.offset,
            };
            lamp.junction = Some(p.junction);
            area.signal = true;
        } else {
            // A standalone crossing can legitimately control just one
            // surviving lane near a crop, a ramp or an incomplete junction.
            for lane in lanes.iter_mut() {
                lane.signal(lamp.at, lamp.u, lamp.v, lamp.width);
            }
        }
    }
    for lane in lanes {
        lane.passes.sort_by(|a, b| a.line.total_cmp(&b.line));
        for i in 0..lane.passes.len() {
            let mut p = lane.passes[i];
            let j = &areas[p.junction];
            if !j.signal {
                continue;
            }
            // Keep the nearest approach-facing head in the driver's view.
            // Some supplied arms extend past a zebra crossing but are still
            // on the approach, far short of the opposite curb.
            for lamp in lamps
                .iter()
                .filter(|l| l.junction == Some(p.junction) && l.clock.axis == p.axis)
            {
                let Some(k) = lane.project(lamp.at, lamp.width + 2.) else {
                    continue;
                };
                if k.u * lamp.u + k.v * lamp.v > 0.88
                    && (2.0..48.).contains(&(p.first - k.s))
                    && (lamp.at.z - k.p.z) * k.u - (lamp.at.x - k.p.x) * k.v > -0.75
                {
                    p.line = p.line.min((k.s - 3.5).max(0.));
                }
            }
            lane.passes[i].line = p.line;
            lane.stops
                .retain(|s| s.line < p.line - 9. || s.line > p.last + 12.);
            lane.stops.push(Stop {
                line: p.line,
                clock: Clock {
                    axis: p.axis,
                    offset: j.offset,
                },
            });
        }
        lane.stops.sort_by(|a, b| a.line.total_cmp(&b.line));
    }
    areas
}

impl Passage {
    fn entered(self, car: &Car) -> bool {
        car.s + car.body.a > self.line + 0.025 && car.s - car.body.a < self.last + 1.84
    }
    fn box_clear(self, car: &Car, lane: &Lane, user: Body, others: &[Car]) -> bool {
        // Do not follow a queue across the box unless there is enough
        // standing room beyond the final crossing to store another car.
        let clear_at = self.last + 1.55 + 2. * car.body.a;
        if car.s + lane.room(car.s) < clear_at + 1.9 {
            return false;
        }
        for b in others {
            if b.id == car.id || b.lane != car.lane || b.s < car.s {
                continue;
            }
            let tail = b.s - b.body.a;
            if tail + b.speed * ((self.last - car.s) / 9.6).clamp(1.1, 3.6) < clear_at + 2.42 {
                return false;
            }
        }
        if let Some(t) = lane.project(user.p, 4.) {
            let tail = t.s - user.hood(t.u, t.v);
            let side = user.hood(-t.v, t.u);
            if t.ds < car.body.b + side + 0.5
                && t.s > self.line
                && tail + (user.vx * t.u + user.vz * t.v).max(0.) < clear_at + 3.
            {
                return false;
            }
        }
        true
    }
    pub fn close_to(self, car: &Car) -> bool {
        car.s - car.body.a < self.last + 2. && car.s + car.body.a + 57. > self.line
    }
    pub fn guard(
        self,
        j: &Junction,
        car: &Car,
        lane: &Lane,
        user: Body,
        others: &[Car],
        plan: &mut Plan,
    ) {
        let gap = self.line - car.s - car.body.a;
        if !self.close_to(car) || gap < -0.01 {
            return;
        }
        let denied =
            j.occupied & (1 << (1 - self.axis)) != 0 || (!j.signal && j.grant != self.axis);
        if denied || !self.box_clear(car, lane, user, others) {
            plan.limit(
                gap,
                0.,
                1.02,
                if denied && j.signal { SIGNAL } else { YIELD },
            );
        } else if !j.signal && gap < 22. {
            plan.slow(7.0 + 0.12 * gap, YIELD);
        }
    }
}

/// The reservation is derived only from the stable pre-step snapshot.
/// A car that has passed the stop bar may clear the box during all-red.
/// With no light a close, waiting approach gets priority in turn.
pub(super) fn reserve(areas: &mut [Junction], lanes: &[Lane], cars: &[Car], user: Body, time: f64) {
    if areas.is_empty() {
        return;
    }
    for j in areas.iter_mut() {
        j.occupied = 0;
        j.eta = [f64::INFINITY; 2];
    }
    for c in cars {
        let lane = &lanes[c.lane];
        for p in &lane.passes {
            if !p.close_to(c) {
                continue;
            }
            let j = &mut areas[p.junction];
            if p.entered(c) {
                j.occupied |= 1 << p.axis;
            } else if !j.signal && p.box_clear(c, lane, user, cars) {
                let eta =
                    (p.line - c.s - c.body.a).max(0.) / c.speed.max(4.) - 0.64 * c.still.min(5.);
                let slot = &mut j.eta[p.axis as usize];
                *slot = slot.min(eta);
            }
        }
    }
    for j in areas {
        if j.signal {
            continue;
        }
        let own = j.grant as usize;
        let opposite = 1 - own;
        let expiry = time - j.grant_since > 4.6 && j.eta[opposite] < 1.25;
        let leading = j.eta[opposite] + 0.34 < j.eta[own];
        if j.eta[opposite].is_finite()
            && (!j.eta[own].is_finite()
                || expiry
                || (leading && time - j.grant_since > 1.15 && j.eta[own] > 1.3))
        {
            j.grant = opposite as u8;
            j.grant_since = time;
        }
    }
}

#[cfg(any(target_arch = "wasm32", test))]
impl Fixture {
    pub fn matches(self, x: f64, y: f64, z: f64) -> bool {
        (self.at.x - x).abs() < 0.06 && (self.at.z - z).abs() < 0.06 && (self.at.y - y).abs() < 0.15
    }
    pub fn lamps(self, time: f64, areas: &[Junction]) -> u32 {
        let stage = self.junction.map_or_else(
            || self.clock.phase(time),
            |k| areas[k].display(self.clock, time),
        );
        // The lower head faces across this leg. Only show walk while the
        // cross movement has green and the previous vehicles have cleared.
        let walk = stage == RED
            && self.junction.is_some_and(|k| {
                let clock = Clock {
                    axis: 1 - self.clock.axis,
                    ..self.clock
                };
                areas[k].display(clock, time) == GO
                    && areas[k].occupied & (1 << self.clock.axis) == 0
            });
        stage as u32 | ((walk as u32) << 2)
    }
}

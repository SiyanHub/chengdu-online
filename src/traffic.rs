//! Local, lane-constrained ambient traffic. Distances in metres and time in seconds.
//!
//! Roads are reconstructed from the current street mesh, including its actual
//! deck height and lane paint. Only strips approved by the renderer reach this
//! module. The graph, integration, signal clock and collision tests are shared
//! by the WebAssembly build and native regression tests.

use std::collections::BTreeMap;
mod intersection;
mod turn;
use intersection::{Clock, Fixture, Junction, Passage};

pub const CAPACITY: usize = 14;
pub const STRIDE: usize = 16;
const MIN_ROUTE: f64 = 76.0;
const STOP_MARK: f64 = 7.24; // pavement.js uses this distance to the junction.
const GO: u8 = 2;
const AMBER: u8 = 1;
const RED: u8 = 0;

/// Phase 0 is approximately east-west. Opposing approaches change together.
/// One second of clearance follows amber before any crossing traffic is released.
pub fn light(seconds: f64, axis: u8) -> u8 {
    let time = (seconds + 18.5 * (axis & 1) as f64).rem_euclid(37.0);
    if time < 14.5 {
        GO
    } else if time < 17.5 {
        AMBER
    } else {
        RED
    }
}

#[derive(Clone, Copy, Default, Debug)]
pub struct Point {
    pub x: f64,
    pub y: f64,
    pub z: f64,
    pub bank: f64,
    pub cut: f64,
}

impl Point {
    fn mix(self, b: Self, t: f64) -> Self {
        let lerp = |x, y| x + (y - x) * t;
        Self {
            x: lerp(self.x, b.x),
            y: lerp(self.y, b.y),
            z: lerp(self.z, b.z),
            bank: lerp(self.bank, b.bank),
            cut: lerp(self.cut, b.cut),
        }
    }
    fn distance(self, p: Self) -> f64 {
        ((p.x - self.x).powi(2) + (p.z - self.z).powi(2)).sqrt()
    }
    fn valid(self) -> bool {
        self.x.abs() < 500_000.
            && self.z.abs() < 500_000.
            && self.y.abs() < 12_000.
            && self.bank.abs() < 0.133
            && self.cut.is_finite()
    }
}

#[derive(Clone, Copy)]
struct Strip {
    a: Point,
    b: Point,
    u: f64,
    v: f64,
    rank: u8,
    outer: bool,
}

#[derive(Clone, Copy, Debug)]
struct Knot {
    p: Point,
    s: f64,
}

#[derive(Clone, Copy, Default, Debug)]
pub struct Body {
    pub p: Point,
    pub u: f64,
    pub v: f64,
    pub a: f64,
    pub b: f64,
    pub vx: f64,
    pub vz: f64,
}

impl Body {
    fn hood(self, u: f64, v: f64) -> f64 {
        self.a * (self.u * u + self.v * v).abs() + self.b * (self.v * u - self.u * v).abs()
    }
    fn overlaps(self, b: Self, margin: f64) -> bool {
        if (self.p.y - b.p.y).abs() > 1.81 {
            return false;
        }
        let x = b.p.x - self.p.x;
        let z = b.p.z - self.p.z;
        if x.abs() > 10. || z.abs() > 10. {
            return false;
        }
        for (u, v) in [(self.u, self.v), (-self.v, self.u), (b.u, b.v), (-b.v, b.u)] {
            if (x * u + z * v).abs() >= self.hood(u, v) + b.hood(u, v) + margin {
                return false;
            }
        }
        true
    }
}

#[derive(Clone, Copy, Debug)]
struct Station {
    s: f64,  // metres along a particular lane
    ds: f64, // unsigned lateral distance
    p: Point,
    u: f64,
    v: f64,
}

#[derive(Clone, Copy, Debug)]
struct Stop {
    line: f64,
    clock: Clock,
}

#[derive(Default, Clone)]
struct Lane {
    nodes: Vec<Knot>,
    rank: u8,
    outer: bool,
    turn: Option<turn::Turn>,
    length: f64,
    min_x: f64,
    max_x: f64,
    min_z: f64,
    max_z: f64,
    stops: Vec<Stop>,
    passes: Vec<Passage>,
    blocks: Vec<(f64, f64)>,
    seeds: Vec<(f64, f64)>,
}

impl Lane {
    fn push(&mut self, p: Point) {
        if let Some(k) = self.nodes.last() {
            let gap = p.distance(k.p);
            if gap < 0.015 {
                return;
            }
            self.length += gap;
            self.min_x = self.min_x.min(p.x);
            self.max_x = self.max_x.max(p.x);
            self.min_z = self.min_z.min(p.z);
            self.max_z = self.max_z.max(p.z);
        } else {
            self.min_x = p.x;
            self.max_x = p.x;
            self.min_z = p.z;
            self.max_z = p.z;
        }
        self.nodes.push(Knot { p, s: self.length })
    }

    fn point(&self, s: f64) -> Point {
        let i = self
            .nodes
            .partition_point(|n| n.s < s)
            .clamp(1, self.nodes.len() - 1);
        let a = self.nodes[i - 1];
        let b = self.nodes[i];
        a.p.mix(b.p, ((s - a.s) / (b.s - a.s)).clamp(0., 1.))
    }

    // Fit the orientation to the two axles so that short tile boundaries
    // do not snap the chassis to one triangle at a time.
    fn pose(&self, s: f64, seed: f64, speed: f64) -> (Body, f64) {
        let mut p = self.point(s);
        let x = self.point(s - 1.415);
        let y = self.point(s + 1.38);
        let d = x.distance(y).max(0.01);
        let u = (y.x - x.x) / d;
        let v = (y.z - x.z) / d;
        let scale = 0.929 + 0.112 * (seed * 9.845).fract();
        p.y = p.y.max(x.y * 0.494 + y.y * 0.506 - 0.02);
        (
            Body {
                p,
                u,
                v,
                a: 2.30 * scale,
                b: 0.97 * (scale * 0.54 + 0.45),
                vx: u * speed,
                vz: v * speed,
            },
            (y.y - x.y) / d,
        )
    }

    /// Find the projection on this deck. Observations on a road below or
    /// next to it are deliberately ignored, including at grade separations.
    fn project(&self, p: Point, radius: f64) -> Option<Station> {
        if p.x < self.min_x - radius
            || p.x > self.max_x + radius
            || p.z < self.min_z - radius
            || p.z > self.max_z + radius
        {
            return None;
        }
        let mut best = None;
        let mut d2 = radius * radius;
        for w in self.nodes.windows(2) {
            let (a, b) = (w[0], w[1]);
            let len = b.s - a.s;
            let u = (b.p.x - a.p.x) / len;
            let v = (b.p.z - a.p.z) / len;
            let along = ((p.x - a.p.x) * u + (p.z - a.p.z) * v).clamp(0., len);
            let x = a.p.x + along * u - p.x;
            let z = a.p.z + along * v - p.z;
            let distance = x * x + z * z;
            if distance >= d2 {
                continue;
            }
            let q = a.p.mix(b.p, along / len);
            if (q.y - p.y).abs() > 1.62 {
                continue;
            }
            d2 = distance;
            best = Some(Station {
                s: a.s + along,
                ds: d2.sqrt(),
                p: q,
                u,
                v,
            });
        }
        best
    }

    fn signal(&mut self, p: Point, u: f64, v: f64, width: f64) {
        let Some(t) = self.project(p, width + 2.) else {
            return;
        };
        if t.u * u + t.v * v < 0.82 || (p.z - t.p.z) * t.u - (p.x - t.p.x) * t.v < -0.75 {
            return;
        }
        let axis = u8::from(v.abs() > u.abs());
        let mut best = 36.;
        let mut stop = (t.s - 3.5).max(0.);
        for w in self.nodes.windows(2) {
            let a = w[0];
            let b = w[1];
            if a.p.cut < STOP_MARK || b.p.cut >= STOP_MARK {
                continue;
            }
            let s = a.s + (b.s - a.s) * (a.p.cut - STOP_MARK) / (a.p.cut - b.p.cut);
            let d = t.s - s;
            if (-1.5..best).contains(&d) {
                best = d;
                stop = s;
            }
        }
        if !self.stops.iter().any(|s| (s.line - stop).abs() < 8.) {
            self.stops.push(Stop {
                line: stop,
                clock: Clock { axis, offset: 0 },
            });
        }
    }

    fn room(&self, s: f64) -> f64 {
        let mut end = self.length;
        for &(p, r) in &self.blocks {
            if p + r >= s {
                end = end.min(p - r);
            }
        }
        end - s
    }
}

// Only match unambiguous continuations, never turn into a cross street or
// jump over the separation between two carriageways.
fn close_parallel(a: Strip, b: Strip) -> bool {
    let dot = a.u * b.u + a.v * b.v;
    if dot.abs() < 0.94 {
        return false;
    }
    // Mitered road ends on a bend can project a few centimetres into
    // their own continuation. They are not two competing traffic lanes.
    if dot > 0.954 && (a.a.distance(b.b) < 0.55 || a.b.distance(b.a) < 0.55) {
        return false;
    }
    // A pair of one-way centre lines can be closer than the lane counts
    // suggest. Compare only where their longitudinal intervals overlap.
    let project = |p: Point| (p.x - a.a.x) * a.u + (p.z - a.a.z) * a.v;
    let s = project(b.a);
    let t = project(b.b);
    let l = s.min(t).max(0.);
    let h = s.max(t).min(a.a.distance(a.b));
    if h - l < 0.13 {
        return false;
    }
    for d in [l, h] {
        let p = a.a.mix(a.b, d / a.a.distance(a.b));
        let q = b.a.mix(b.b, (d - s) / (t - s));
        if p.distance(q) < 2.55 && (p.y - q.y).abs() < 1.72 {
            return true;
        }
    }
    false
}

fn assemble(segments: &[Strip]) -> Vec<Lane> {
    let n = segments.len();
    let mut starts: BTreeMap<(i32, i32), Vec<usize>> = BTreeMap::new();
    let mut bins: BTreeMap<(i32, i32), Vec<usize>> = BTreeMap::new();
    let mut narrow = vec![false; n];
    let key = |p: Point| ((p.x / 2.21).floor() as i32, (p.z / 2.21).floor() as i32);
    for (i, r) in segments.iter().enumerate() {
        let x = ((r.a.x + r.b.x) / 40.).floor() as i32;
        let z = ((r.a.z + r.b.z) / 40.).floor() as i32;
        for ix in x - 1..=x + 1 {
            for iz in z - 1..=z + 1 {
                let Some(list) = bins.get(&(ix, iz)) else {
                    continue;
                };
                for &j in list {
                    if close_parallel(*r, segments[j]) {
                        narrow[j] = true;
                        narrow[i] = true;
                    }
                }
            }
        }
        bins.entry((x, z)).or_default().push(i);
    }
    for (i, r) in segments.iter().enumerate() {
        if narrow[i] {
            continue;
        }
        starts.entry(key(r.a)).or_default().push(i);
    }
    let mut next = vec![n; n];
    let mut previous = vec![n; n];
    let mut best = vec![f64::INFINITY; n];
    for (i, a) in segments.iter().enumerate() {
        if narrow[i] {
            continue;
        }
        let (x, z) = key(a.b);
        let mut pick = (n, f64::INFINITY);
        for ix in x - 1..=x + 1 {
            for iz in z - 1..=z + 1 {
                let Some(list) = starts.get(&(ix, iz)) else {
                    continue;
                };
                for &j in list {
                    let b = segments[j];
                    let d = a.b.distance(b.a);
                    let dot = a.u * b.u + a.v * b.v;
                    if i == j || d > 2.16 || dot < 0.954 || (a.b.y - b.a.y).abs() > 0.14 {
                        continue;
                    }
                    // A 3-to-4 lane transition moves the selected lane by
                    // half a lane width. Accept this only where the two arms
                    // meet at the same junction and are almost collinear.
                    if d > 0.89 {
                        let along = (b.a.x - a.b.x) * a.u + (b.a.z - a.b.z) * a.v;
                        if dot < 0.984
                            || along.abs() > 0.48
                            || (a.b.cut - b.a.cut).abs() > 1.4
                            || a.b.cut > 9.
                            || b.a.cut > 9.
                        {
                            continue;
                        }
                    }
                    let cost = d + 4. * (1. - dot);
                    if cost < pick.1 {
                        pick = (j, cost);
                    }
                }
            }
        }
        let (j, cost) = pick;
        if j == n || cost >= best[j] {
            continue;
        }
        if previous[j] != n {
            next[previous[j]] = n;
        }
        best[j] = cost;
        next[i] = j;
        previous[j] = i;
    }
    let mut used = vec![false; n];
    let mut lanes = vec![];
    for i in 0..n {
        if previous[i] != n || used[i] || narrow[i] {
            continue;
        }
        let mut index = i;
        let mut lane = Lane {
            rank: segments[i].rank,
            outer: segments[i].outer,
            ..Lane::default()
        };
        let mut joins = Vec::new();
        lane.push(segments[i].a);
        while index != n && !used[index] {
            let q = segments[index];
            let end = lane.nodes.last().unwrap().p;
            if end.distance(q.a) > 0.14 {
                joins.push((lane.length, q.a.x - end.x, q.a.z - end.z, q.a.y - end.y));
            }
            lane.push(q.b);
            lane.rank = lane.rank.min(q.rank);
            lane.outer &= q.outer;
            used[index] = true;
            index = next[index];
        }
        if lane.length < MIN_ROUTE {
            continue;
        }
        if !joins.is_empty() {
            // Ease the small lateral shift over both sides of the join
            // instead of aiming diagonally across a single six metre edge.
            for (at, x, z, y) in joins {
                for k in &mut lane.nodes {
                    let t = 1. - (k.s - at).abs() / 13.;
                    if t <= 0. {
                        continue;
                    }
                    let w = t * t * (3. - 2. * t) * if k.s <= at { 0.5 } else { -0.5 };
                    k.p.x += x * w;
                    k.p.z += z * w;
                    k.p.y += y * w;
                }
            }
            let points = std::mem::take(&mut lane.nodes);
            lane.length = 0.;
            for k in points {
                lane.push(k.p);
            }
        }
        if lane.length >= MIN_ROUTE {
            lanes.push(lane);
        }
    }
    lanes
}

#[derive(Default, Clone, Copy, Debug)]
struct Car {
    id: u32,
    lane: usize,
    s: f64,
    speed: f64,
    acceleration: f64,
    seed: f64,
    still: f64,
    body: Body,
    grade: f64,
    reason: u8,
    travelled: f64,
    requesting_gap: bool,
    leaving_gap: bool,
}

#[derive(Clone, Copy, Default)]
pub struct Observer {
    pub body: Body,
    pub camera: Point,
    pub fx: f64,
    pub fz: f64,
    pub cone: f64,
}

impl Observer {
    fn outside(&self, p: Point) -> bool {
        let d = self.camera.distance(p);
        d > 23.
            && (p.x - self.camera.x) * self.fx + (p.z - self.camera.z) * self.fz
                < self.cone * d - 6.0
    }
}

const CRUISE: u8 = 0;
const END: u8 = 1;
const SIGNAL: u8 = 2;
const QUEUE: u8 = 3;
const PLAYER: u8 = 4;
const YIELD: u8 = 5;
const CAUTION: u8 = 6;

#[derive(Clone, Copy)]
struct Plan {
    target: f64,
    room: f64,
    reason: u8,
    leave_gap: bool,
}

impl Plan {
    fn slow(&mut self, speed: f64, reason: u8) {
        if speed < self.target {
            self.target = speed;
            self.reason = reason;
        }
    }
    /// Solve v*t + v²/(2*b) <= free space + leader braking distance.
    /// The second bound prevents a late obstacle from being stepped through
    /// on a slow frame, even if the comfortable braking rule is infeasible.
    fn limit(&mut self, gap: f64, front_speed: f64, space: f64, reason: u8) {
        let brake = if reason == PLAYER { 3.55 } else { 2.65 };
        let lag = if reason == QUEUE { 1.17 } else { 0.72 };
        let lead = front_speed.max(0.);
        let speed =
            ((brake * lag) * (brake * lag) + 2. * brake * (gap - space).max(0.) + lead * lead)
                .sqrt()
                - brake * lag;
        if speed.max(0.) < self.target {
            self.target = speed.max(0.);
            self.reason = reason;
        }
        self.room = self.room.min((gap - 0.22).max(0.));
    }
}

impl Car {
    fn set_pose(&mut self, lane: &Lane) {
        (self.body, self.grade) = lane.pose(self.s, self.seed, self.speed);
    }

    fn free_speed(&self, lane: &Lane) -> f64 {
        let base = match lane.rank {
            4 => 6.85,
            5 => 8.45,
            6 => 10.3,
            7 => 11.95,
            _ => 13.7,
        };
        let a = lane.point(self.s + 5.);
        let b = lane.point(self.s + 13.);
        let d = a.distance(b);
        let cross = ((b.x - a.x) * self.body.v - (b.z - a.z) * self.body.u).abs() / d.max(0.1);
        let corner = (15.0 / cross.max(0.01)).sqrt();
        (base * (0.87 + 0.22 * self.seed)).min(corner)
    }

    fn player(&self, plan: &mut Plan, lane: &Lane, player: Body) {
        if self.body.p.distance(player.p) > 55. {
            return;
        }
        // A pedestrian moving towards the kerb matters before they overlap the
        // lane. Use actual velocity and a short finite horizon for crossings.
        let pedestrian = player.a < 0.6;
        let moving = player.vx.abs() + player.vz.abs() > 0.12;
        for dt in [0., 0.34, 0.7, 1.08, 1.48, 1.93, 2.33] {
            if dt > 0. && !moving {
                break;
            }
            let mut p = player.p;
            p.x += player.vx * dt;
            p.z += player.vz * dt;
            let Some(at) = lane.project(p, 5.) else {
                continue;
            };
            let along = player.hood(at.u, at.v);
            let width = player.hood(-at.v, at.u);
            let gap = at.s - self.s - self.body.a - along;
            let shoulder = at.ds - width - self.body.b;
            // A person close to the strip merits a careful pass, even
            // while facing the curb. Keep traffic on the adjacent road free.
            if dt == 0.
                && pedestrian
                && (0.61..2.36).contains(&shoulder)
                && (-2.5..29.).contains(&gap)
            {
                plan.slow(2.3 + 2.71 * shoulder + 0.19 * gap.max(0.), CAUTION);
            }
            if shoulder > 0.61 || at.s <= self.s || gap > 50. {
                continue;
            }
            // A foot already behind the rear axle cannot require a stop.
            if dt > 0. && gap + self.body.a * 2. + 2. < dt * self.speed * 0.8 {
                continue;
            }
            let speed = at.u * player.vx + at.v * player.vz;
            if dt > 0. && speed.abs() > 2. && (player.vx * at.v - player.vz * at.u).abs() < 0.25 {
                continue;
            }
            plan.limit(
                gap,
                if pedestrian || dt > 0. { 0. } else { speed },
                if pedestrian {
                    3.15
                } else {
                    2.55 + (-speed).clamp(0., 15.) * 0.72
                },
                PLAYER,
            );
        }
    }

    fn other(&self, plan: &mut Plan, lane: &Lane, b: Car, areas: &[Junction]) {
        let a = self.body;
        let c = b.body;
        let dx = c.p.x - a.p.x;
        let dz = c.p.z - a.p.z;
        if dx * dx + dz * dz > 62. * 62. {
            return;
        }
        if self.lane == b.lane {
            if b.s > self.s {
                plan.limit(b.s - self.s - a.a - c.a, b.speed, 2.35, QUEUE);
            }
            return;
        }
        let det = a.u * c.v - a.v * c.u;
        if let Some(at) = lane.project(c.p, 4.5) {
            let side = c.hood(-at.v, at.u);
            if at.s > self.s && at.ds < side + a.b + 0.30 {
                plan.limit(
                    at.s - self.s - a.a - c.hood(at.u, at.v),
                    if det.abs() < 0.2 { b.speed } else { 0. },
                    2.2,
                    QUEUE,
                );
            }
        }
        if det.abs() < 0.2
            || lane
                .passes
                .iter()
                .any(|p| p.close_to(self) && areas[p.junction].controls(b.lane))
        {
            return;
        }
        let x = (dx * c.v - dz * c.u) / det;
        let z = (dx * a.v - dz * a.u) / det;
        if !(-0.5..42.).contains(&x) || !(-5.0..42.).contains(&z) {
            return;
        }
        if (a.p.y + self.grade * x - c.p.y - b.grade * z).abs() > 1.7 {
            return;
        }
        let ta = x / self.speed.max(1.75);
        let tb = z / b.speed.max(1.75);
        // A vehicle already on the crossing clears it first. Allow stations
        // with a large time separation to proceed without phantom braking.
        let owns = z < 4.8
            || (b.speed > 0.25 && (tb + 0.55 < ta || ((ta - tb).abs() <= 0.55 && b.id < self.id)));
        if owns && x > 2.2 && ((ta - tb).abs() < 2.25 || z < 4.8) {
            plan.limit(x - a.a - 1.65, 0., 3.2, YIELD);
        }
    }

    fn plan(
        &self,
        lanes: &[Lane],
        user: Body,
        others: &[Car],
        time: f64,
        areas: &[Junction],
    ) -> Plan {
        let lane = &lanes[self.lane];
        let mut plan = Plan {
            target: self.free_speed(lane),
            room: f64::INFINITY,
            reason: CRUISE,
            leave_gap: false,
        };
        plan.limit(lane.room(self.s) - self.body.a, 0., 1.7, END);
        for stop in &lane.stops {
            let gap = stop.line - self.s - self.body.a;
            if !(-0.07..60.).contains(&gap) {
                continue;
            }
            let phase = stop.clock.phase(time);
            if phase == RED || (phase == AMBER && gap >= self.speed * self.speed / 8.6) {
                plan.limit(gap, 0., 0.82, SIGNAL);
            }
        }
        for p in &lane.passes {
            p.guard(&areas[p.junction], self, lane, user, others, &mut plan);
        }
        if let Some(turn) = lane.turn {
            turn.guide(self, lanes, user, others, &mut plan);
        }
        self.player(&mut plan, lane, user);
        for b in others {
            if b.id != self.id {
                if let Some(t) = lane.turn.filter(|t| t.to == b.lane) {
                    if t.committed(self) && b.s > t.join - 11. {
                        plan.limit(
                            t.hand_off - self.s + b.s - t.join - self.body.a - b.body.a,
                            b.speed,
                            2.35,
                            QUEUE,
                        );
                    }
                    continue;
                }
                if let Some(t) = lanes[b.lane].turn.filter(|t| t.to == self.lane) {
                    t.leave_space(self, b, &mut plan);
                    continue;
                }
                self.other(&mut plan, lane, *b, areas);
            }
        }
        plan
    }

    fn advance(&mut self, lane: &Lane, plan: Plan, dt: f64) {
        let old = self.speed;
        let desired = ((plan.target - old) * 1.91).clamp(-6.25, 2.05 + 0.25 * self.seed);
        let soft = self.acceleration + (desired - self.acceleration).clamp(-7. * dt, 4.8 * dt);
        let minimum = if old > plan.target && plan.room > 0.01 {
            (plan.target * plan.target - old * old) / (2. * plan.room)
        } else {
            0.
        };
        self.acceleration = if minimum < -3.35 {
            minimum.max(-9.2).min(soft)
        } else {
            soft
        };
        self.speed = (old + dt * self.acceleration).max(0.);
        if self.speed < 0.035 && plan.target <= 0.035 {
            self.speed = 0.;
            self.acceleration = 0.;
        }
        let mut d = (old + self.speed) * 0.5 * dt;
        if d >= plan.room {
            d = plan.room;
            self.speed = 0.;
            self.acceleration = 0.;
        }
        self.s += d;
        self.travelled += d;
        self.reason = plan.reason;
        self.still = if self.speed < 0.15 {
            self.still + dt
        } else {
            0.
        };
        self.set_pose(lane);
    }
}

#[derive(Default)]
pub struct Traffic {
    strips: Vec<Strip>,
    lanes: Vec<Lane>,
    bends: Vec<Option<turn::Candidate>>,
    areas: Vec<Junction>,
    lamps: Vec<Fixture>,
    zebras: Vec<Fixture>,
    cars: Vec<Car>,
    people: Vec<Body>,
    reserved: Vec<u32>,
    elapsed: f64,
    spawn_in: f64,
    first: bool,
    serial: u32,
    limit: usize,
    range: f64,
}

impl Traffic {
    pub fn walker(&mut self, p: Point, vx: f64, vz: f64) {
        if self.people.len() < 24 && p.valid() && vx.is_finite() && vz.is_finite() {
            self.people.push(Body {
                p,
                u: 1.,
                v: 0.,
                a: 0.28,
                b: 0.28,
                vx,
                vz,
            });
        }
    }
    pub fn begin(&mut self, limit: usize) {
        self.strips.clear();
        self.bends.clear();
        self.areas.clear();
        self.lamps.clear();
        self.zebras.clear();
        self.reserved.clear();
        self.limit = limit.clamp(1, CAPACITY);
        self.range = if self.limit >= 10 { 168. } else { 124. };
        self.first = self.lanes.is_empty();
    }

    pub fn strip(&mut self, rank: u8, a: Point, b: Point) {
        self.strip_with_turns(rank, a, b, false)
    }
    fn strip_with_turns(&mut self, rank: u8, a: Point, b: Point, outer: bool) {
        let d = a.distance(b);
        if self.strips.len() >= 5_000
            || !(4..=9).contains(&rank)
            || !a.valid()
            || !b.valid()
            || !(0.085..=16.).contains(&d)
            || (a.y - b.y).abs() > d * 0.147
        {
            return;
        }
        self.strips.push(Strip {
            a,
            b,
            u: (b.x - a.x) / d,
            v: (b.z - a.z) / d,
            rank,
            outer,
        });
    }

    pub fn connect(&mut self) {
        self.lanes = assemble(&self.strips);
        self.bends = turn::candidates(&self.lanes);
    }

    /// Only called after the renderer has checked the tyre paths against
    /// asphalt, buildings and furniture. Older clients stay on straight roads.
    pub fn allow_bend(&mut self, index: usize) -> bool {
        let Some(proposal) = self.bends.get_mut(index).and_then(Option::take) else {
            return false;
        };
        proposal.accept(index, &mut self.lanes, &self.lamps)
    }

    /// 32 poses in renderer coordinates, each [x,y,z,u,v,grade,bank].
    pub fn bend_samples(&self, index: usize) -> Option<&[[f64; 7]]> {
        self.bends.get(index)?.as_ref().map(|b| b.samples())
    }

    /// The renderer supplies every nearby source prop, including objects
    /// behind its view plane. An ID of zero protects parked or mission cars.
    pub fn observe(&mut self, id: u32, kind: u8, at: Point, t: f64, width: f64, seed: f64) {
        if !at.valid() || !t.is_finite() || !width.is_finite() || !seed.is_finite() {
            return;
        }
        let (v, u) = t.sin_cos();
        if kind == 11 || kind == 10 {
            let list = if kind == 11 {
                &mut self.lamps
            } else {
                &mut self.zebras
            };
            if list.len() < 1024 {
                list.push(Fixture::new(at, u, v, width.abs().min(28.)));
            }
        }
        // Pier records are anchored on the deck. Their shafts start below
        // it. A multi-column span leaves the middle of the lower road free.
        if kind == 6 {
            let count = if width > 12. { 2 } else { 1 };
            for i in 0..count {
                let offset = if count == 1 {
                    0.
                } else {
                    (i as f64 - 0.5) * width * 0.495
                };
                let p = Point {
                    x: at.x - v * offset,
                    y: at.y - seed + 0.34,
                    z: at.z + u * offset,
                    ..at
                };
                self.observe(0, 24, p, t, width, 0.);
            }
            return;
        }
        let (a, b) = match kind {
            1 => (2.4, 0.99),
            2 => (5.8, 1.3),
            3 => (4.0, 1.25),
            4 | 7 | 11 | 13 | 15 | 16 | 22 | 23 => (0.22, 0.22),
            5 => (width.abs() * 0.5, 0.18),
            24 => (
                (width.abs() * 0.088).clamp(0.35, 1.55),
                (width.abs() * 0.079).clamp(0.31, 1.40),
            ),
            12 | 19 => (3.94, 1.15),
            21 => (0.42, 2.25),
            _ => return,
        };
        let mut owned = None;
        if id > 0 && (1..=3).contains(&kind) {
            let mut best = 1.18;
            for (index, lane) in self.lanes.iter().enumerate() {
                if let Some(k) = lane.project(at, best) {
                    if lane.turn.is_some_and(|t| k.s > t.entry) {
                        continue;
                    }
                    if k.u * u + k.v * v > 0.93 && (at.y - k.p.y).abs() < 0.68 {
                        best = k.ds;
                        owned = Some((index, k.s));
                    }
                }
            }
        }
        if let Some((i, s)) = owned {
            self.reserved.push(id);
            self.lanes[i].seeds.push((s, seed.clamp(0., 0.999999)));
            return;
        }
        for proposal in self.bends.iter_mut().flatten() {
            proposal.obstacle(Body {
                p: at,
                u,
                v,
                a,
                b,
                ..Body::default()
            });
        }
        for lane in &mut self.lanes {
            if let Some(k) = lane.project(at, a + b + 1.36) {
                let c = (k.u * u + k.v * v).abs();
                let h = (k.u * v - k.v * u).abs();
                if k.ds < 1.24 + h * a + c * b {
                    lane.blocks.push((k.s, 0.25 + c * a + h * b));
                }
            }
        }
    }

    pub fn reserved(&self) -> &[u32] {
        &self.reserved
    }

    /// Reproject survivors onto the new local graph. A camera turn or an
    /// adjoining 4096 metre tile arriving must not reset the cars to spawn.
    pub fn commit(&mut self) {
        self.bends.clear();
        self.areas = intersection::layout(&mut self.lanes, &mut self.lamps, &self.zebras);
        let lanes = &self.lanes;
        self.cars.retain_mut(|car| {
            let mut best = 0.79;
            let mut pick = None;
            for (i, lane) in lanes.iter().enumerate() {
                let Some(k) = lane.project(car.body.p, best) else {
                    continue;
                };
                if k.u * car.body.u + k.v * car.body.v > 0.91
                    && k.s > 1.
                    && k.s < lane.length - 1.
                    && !lane.turn.is_some_and(|t| k.s >= t.hand_off)
                {
                    best = k.ds;
                    pick = Some((i, k.s));
                }
            }
            if let Some((i, s)) = pick {
                car.lane = i;
                car.s = s;
                car.requesting_gap = false;
                car.leaving_gap = false;
                car.set_pose(&lanes[i]);
                lanes[i].room(s) > car.body.a
            } else {
                false
            }
        });
        self.spawn_in = 0.;
    }

    fn spawn(&mut self, view: Observer) {
        let mut candidates = vec![];
        let mut offer = |index: usize, mut s: f64, seed: f64, source: bool| {
            let lane = &self.lanes[index];
            if lane.turn.is_some_and(|turn| s > turn.entry - 10.) {
                return;
            }
            // A decorative source can be on the wrong side of an active
            // signal. Start it behind the stop line or wait for a clear phase.
            for stop in &lane.stops {
                if stop.clock.phase(self.elapsed) != GO && (-2.85..39.).contains(&(s - stop.line)) {
                    if self.first && source && s - stop.line < 4. {
                        s = stop.line - 3.28;
                    } else {
                        return;
                    }
                }
            }
            if s < 3.2
                || lane.room(s) < 27.
                || lane.blocks.iter().any(|&(p, r)| (s - p).abs() < r + 3.5)
            {
                return;
            }
            let p = lane.point(s);
            if p.cut < 2.8
                || lane
                    .passes
                    .iter()
                    .any(|j| s > j.line - 2.76 && s < j.last + 5.0)
            {
                return;
            }
            // A partial corridor ending against a pier, parked car or
            // missing strip cannot serve as a through route in full view.
            let end = if let Some(turn) = lane.turn.filter(|t| s + lane.room(s) > t.hand_off) {
                let other = &self.lanes[turn.to];
                other.point(turn.join + other.room(turn.join) - 3.65)
            } else {
                lane.point(s + lane.room(s) - 3.65)
            };
            if end.distance(view.body.p) < self.range * 0.71 && !view.outside(end) {
                return;
            }
            let distance = view.body.p.distance(p);
            if distance >= self.range - 2.
                || (view.outside(p) && distance > self.range * 0.73)
                || (view.body.p.y - p.y).abs() > 19.
            {
                return;
            }
            if self.first && source {
                if distance < 6.4 {
                    return;
                }
            } else if distance < 35. || (!view.outside(p) && distance < self.range * 0.69) {
                return;
            }
            if self
                .cars
                .iter()
                .any(|c| c.lane == index && (c.s - s).abs() < 33.)
            {
                return;
            }
            // Replenish upstream corridors first. Cars already leaving
            // the neighbourhood should not starve inbound approaches.
            let incoming = lane
                .point((s + 55.).min(s + lane.room(s)))
                .distance(view.body.p)
                < distance;
            let merit = (if view.outside(p) { 37. } else { 0. })
                + (if incoming || self.first { 0. } else { 125. })
                + distance
                + (if source { 0. } else { 18. })
                + seed * 8.;
            candidates.push((merit, index, s, seed));
        };
        for (i, lane) in self.lanes.iter().enumerate() {
            for &(s, seed) in &lane.seeds {
                offer(i, s, seed, true);
            }
            // A road may have few source props, especially outside the centre.
            let mut s = 6.;
            while s < lane.length - 30. {
                let seed = ((s * 0.00371 + i as f64 * 0.468 + self.serial as f64 * 0.064).fract()
                    * 81.73)
                    .fract();
                offer(i, s, seed, false);
                s += 28.;
            }
        }
        candidates.sort_by(|a, b| a.0.total_cmp(&b.0));
        for (_, index, s, seed) in candidates {
            if self.cars.len() >= self.limit {
                break;
            }
            let lane = &self.lanes[index];
            let mut count = 0;
            for c in &self.cars {
                if c.lane == index {
                    count += 1;
                }
            }
            if count >= 4
                || self
                    .cars
                    .iter()
                    .any(|c| c.lane == index && (c.s - s).abs() < 35.)
            {
                continue;
            }
            let mut car = Car {
                id: self.serial,
                lane: index,
                s,
                seed,
                ..Car::default()
            };
            car.set_pose(lane);
            if car.body.overlaps(view.body, 3.)
                || self.people.iter().any(|&p| car.body.overlaps(p, 2.))
                || self.cars.iter().any(|c| c.body.overlaps(car.body, 0.85))
            {
                continue;
            }
            let plan = car.plan(
                &self.lanes,
                view.body,
                &self.cars,
                self.elapsed,
                &self.areas,
            );
            car.speed = plan
                .target
                .min(plan.room * 0.36)
                .min(car.free_speed(lane) * 0.89);
            car.set_pose(lane);
            self.cars.push(car);
            self.serial = self.serial.wrapping_add(1);
            if !self.first {
                break;
            }
        }
        self.first = false;
        self.spawn_in = 0.59;
    }

    fn integrate(&mut self, view: Observer, dt: f64) {
        // Plan from one coherent snapshot, then sweep in front-to-back
        // substeps. Neither a late pedestrian nor a crossing car can be
        // skipped by a 90 ms frame.
        let mut old = [Car::default(); CAPACITY];
        let n = self.cars.len();
        old[..n].copy_from_slice(&self.cars);
        intersection::reserve(
            &mut self.areas,
            &self.lanes,
            &old[..n],
            view.body,
            self.elapsed,
        );
        for (i, a) in old[..n].iter().enumerate() {
            let lane = &self.lanes[a.lane];
            let mut plan = a.plan(&self.lanes, view.body, &old[..n], self.elapsed, &self.areas);
            for &person in &self.people {
                if (a.body.p.x - person.p.x).abs() < 34. && (a.body.p.z - person.p.z).abs() < 34. {
                    a.player(&mut plan, lane, person);
                }
            }
            let mut trial = *a;
            trial.advance(lane, plan, dt);
            if let Some(turn) = lane.turn.filter(|t| trial.s >= t.hand_off) {
                trial.lane = turn.to;
                trial.s = turn.join + trial.s - turn.hand_off;
                trial.set_pose(&self.lanes[trial.lane]);
            }
            if trial.body.overlaps(view.body, 0.19)
                || self.people.iter().any(|&p| trial.body.overlaps(p, 0.25))
                || self
                    .cars
                    .iter()
                    .any(|b| b.id != a.id && trial.body.overlaps(b.body, 0.22))
            {
                trial = *a;
                trial.speed = 0.;
                trial.acceleration = 0.;
                trial.reason = if trial.body.overlaps(view.body, 0.19) {
                    PLAYER
                } else {
                    YIELD
                };
                trial.still += dt;
            }
            trial.requesting_gap = trial.lane == a.lane
                && lane.turn.is_some_and(|turn| {
                    turn.request(&trial, lane, view.body, &self.people, &old[..n])
                });
            trial.leaving_gap = trial.lane == a.lane && plan.leave_gap;
            self.cars[i] = trial;
        }
        self.elapsed += dt;
    }

    pub fn tick(&mut self, dt: f64, view: Observer) {
        if self.lanes.is_empty() || !dt.is_finite() || !view.body.p.valid() {
            self.people.clear();
            return;
        }
        self.cars.retain(|car| {
            let d = car.body.p.distance(view.body.p);
            let beyond = d > self.range || (d > self.range * 0.74 && view.outside(car.body.p));
            let unseen = d > self.range * 0.69 || view.outside(car.body.p);
            let near_end = self.lanes[car.lane].room(car.s) < 12.;
            !beyond && !(unseen && (near_end || car.still > 21.))
        });
        let dt = dt.clamp(0., 0.13);
        self.spawn_in -= dt;
        if self.spawn_in <= 0. && self.cars.len() < self.limit {
            self.spawn(view);
        }
        let cycles = (dt * 30.).ceil() as usize;
        for _ in 0..cycles {
            self.integrate(view, dt / cycles as f64);
        }
        self.people.clear();
    }

    pub fn output(&self, dst: &mut [f64]) -> usize {
        let count = self.cars.len().min(dst.len() / STRIDE);
        for (i, c) in self.cars[..count].iter().enumerate() {
            let b = c.body;
            dst[i * STRIDE..(i + 1) * STRIDE].copy_from_slice(&[
                b.p.x,
                b.p.y,
                b.p.z,
                b.u,
                b.v,
                c.grade,
                b.p.bank,
                c.seed,
                c.speed,
                c.acceleration,
                c.id as f64,
                c.reason as f64,
                c.travelled,
                c.lane as f64,
                c.s,
                self.lanes[c.lane].room(c.s),
            ]);
        }
        count
    }
}

// Keep a separate world and result buffer. These calls never take a pointer to
// JS-owned memory or mutate the shared building and relief upload buffers.
#[cfg(target_arch = "wasm32")]
mod web {
    use super::*;
    use std::cell::RefCell;

    thread_local! {
        static SCENE: RefCell<Traffic> = RefCell::new(Traffic::default());
        static OUTPUT: RefCell<[f64;CAPACITY*STRIDE]> =
            const {RefCell::new([0.;CAPACITY*STRIDE])};
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_clear() {
        SCENE.with_borrow_mut(|t| *t = Traffic::default());
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_begin(limit: u32) {
        SCENE.with_borrow_mut(|t| t.begin(limit as usize));
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_strip(
        rank: u8,
        x: f64,
        y: f64,
        z: f64,
        bank: f64,
        cut: f64,
        bx: f64,
        by: f64,
        bz: f64,
        b_bank: f64,
        b_cut: f64,
    ) {
        SCENE.with_borrow_mut(|t| {
            t.strip(
                rank,
                Point { x, y, z, bank, cut },
                Point {
                    x: bx,
                    y: by,
                    z: bz,
                    bank: b_bank,
                    cut: b_cut,
                },
            )
        });
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_outer(
        rank: u8,
        x: f64,
        y: f64,
        z: f64,
        bank: f64,
        cut: f64,
        bx: f64,
        by: f64,
        bz: f64,
        b_bank: f64,
        b_cut: f64,
    ) {
        SCENE.with_borrow_mut(|t| {
            t.strip_with_turns(
                rank,
                Point { x, y, z, bank, cut },
                Point {
                    x: bx,
                    y: by,
                    z: bz,
                    bank: b_bank,
                    cut: b_cut,
                },
                true,
            )
        });
    }
    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_connect() -> u32 {
        SCENE.with_borrow_mut(|t| {
            t.connect();
            t.lanes.len() as u32
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_bend(index: usize) -> *const f64 {
        SCENE.with_borrow(|t| {
            t.bend_samples(index)
                .map_or(std::ptr::null(), |b| b.as_ptr().cast::<f64>())
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_allow_bend(index: usize) -> u32 {
        SCENE.with_borrow_mut(|t| t.allow_bend(index) as u32)
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_observe(
        id: u32,
        kind: u8,
        x: f64,
        y: f64,
        z: f64,
        angle: f64,
        width: f64,
        seed: f64,
    ) {
        SCENE.with_borrow_mut(|t| {
            t.observe(
                id,
                kind,
                Point {
                    x,
                    y,
                    z,
                    ..Point::default()
                },
                angle,
                width,
                seed,
            )
        });
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_commit() -> u32 {
        SCENE.with_borrow_mut(|t| {
            t.commit();
            t.reserved().len() as u32
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_reserved() -> *const u32 {
        SCENE.with_borrow(|t| t.reserved().as_ptr())
    }

    /// Match only a nearby fixture. Distant decorative lamps or older JS
    /// clients retain the global two-axis fallback word from cd_traffic_tick.
    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_lamp(x: f64, y: f64, z: f64, angle: f64) -> u32 {
        SCENE.with_borrow(|t| {
            let (v, u) = angle.sin_cos();
            t.lamps
                .iter()
                .find(|f| f.matches(x, y, z) && f.u * u + f.v * v > 0.99)
                .map_or(255, |f| f.lamps(t.elapsed, &t.areas))
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_signal_state() -> u32 {
        SCENE.with_borrow(|t| {
            t.areas
                .iter()
                .fold((2. * t.elapsed).floor() as u32, |stamp, j| {
                    if j.signal {
                        stamp.wrapping_mul(5).wrapping_add(j.occupied as u32)
                    } else {
                        stamp
                    }
                })
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_walker(x: f64, y: f64, z: f64, vx: f64, vz: f64) {
        SCENE.with_borrow_mut(|t| {
            t.walker(
                Point {
                    x,
                    y,
                    z,
                    ..Point::default()
                },
                vx,
                vz,
            )
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_tick(
        dt: f64,
        x: f64,
        y: f64,
        z: f64,
        u: f64,
        v: f64,
        a: f64,
        b: f64,
        vx: f64,
        vz: f64,
        cx: f64,
        cz: f64,
        fx: f64,
        fz: f64,
        cone: f64,
    ) -> u32 {
        let body = Body {
            p: Point {
                x,
                y,
                z,
                ..Point::default()
            },
            u,
            v,
            a,
            b,
            vx,
            vz,
        };
        let camera = Point {
            x: cx,
            z: cz,
            ..Point::default()
        };
        SCENE.with_borrow_mut(|t| {
            t.tick(
                dt,
                Observer {
                    body,
                    camera,
                    fx,
                    fz,
                    cone,
                },
            );
            let count = OUTPUT.with_borrow_mut(|buf| t.output(&mut buf[..]));
            count as u32
                | ((light(t.elapsed, 0) as u32) << 8)
                | ((light(t.elapsed, 1) as u32) << 10)
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_traffic_result() -> *const f64 {
        OUTPUT.with_borrow(|data| data.as_ptr())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn point(x: f64, y: f64, z: f64) -> Point {
        Point {
            x,
            y,
            z,
            bank: 0.,
            cut: STOP_MARK - x,
        }
    }
    fn body(x: f64, y: f64, z: f64) -> Body {
        Body {
            p: point(x, y, z),
            a: 0.24,
            b: 0.24,
            u: 1.,
            ..Body::default()
        }
    }
    fn view(x: f64, y: f64, z: f64) -> Observer {
        Observer {
            body: body(x, y, z),
            camera: point(x, y, z),
            fx: 1.,
            fz: 0.,
            cone: 0.6,
        }
    }
    fn street(flow: &mut Traffic, across: bool, y: f64) {
        for i in -16..16 {
            let x = i as f64 * 8.;
            let end = x + 8.;
            if across {
                flow.strip(6, point(0., y, x), point(0., y, end));
            } else {
                flow.strip(7, point(x, y, 0.), point(end, y, 0.));
            }
        }
    }
    fn network(second: bool) -> Traffic {
        let mut t = Traffic::default();
        t.begin(14);
        street(&mut t, false, 0.);
        if second {
            street(&mut t, true, 0.);
        }
        t.connect();
        t.commit();
        t.first = false;
        t.spawn_in = 1e8;
        t
    }
    fn put(t: &mut Traffic, lane: usize, x: f64, speed: f64) {
        let mut car = Car {
            lane,
            id: t.cars.len() as u32,
            s: 128. + x,
            speed,
            seed: 0.381,
            ..Car::default()
        };
        car.set_pose(&t.lanes[lane]);
        t.cars.push(car);
    }
    fn simulate(t: &mut Traffic, count: usize, dt: f64, user: Observer) {
        for _ in 0..count {
            t.tick(dt, user);
        }
    }

    #[test]
    fn opposing_phases_do_not_both_have_right_of_way() {
        for step in 0..1500 {
            let now = step as f64 / 20.;
            assert!(light(now, 0) == RED || light(now, 1) == RED);
        }
        assert_eq!(light(15., 0), AMBER);
        assert_eq!(light(18., 0), RED);
        assert_eq!(light(18., 1), RED);
    }
    #[test]
    fn stops_before_paint_and_restarts_in_green_at_any_frame_rate() {
        for frames in [10, 30, 60, 120] {
            let mut flow = network(false);
            put(&mut flow, 0, -49., 10.5);
            flow.observe(0, 11, point(14., 0., 6.), 0., 10.9, 0.);
            flow.commit();
            flow.spawn_in = 1e8;
            flow.elapsed = 18.6;
            let user = view(4., 0., 9.);
            let dt = 1. / frames as f64;
            simulate(&mut flow, 16 * frames, dt, user);
            let c = flow.cars[0];
            let gap = -c.body.p.x - c.body.a;
            assert!((0.18..1.7).contains(&gap), "{gap} {c:?}");
            assert!(c.speed < 0.035, "{c:?}");
            simulate(&mut flow, 7 * frames, dt, user);
            assert!(flow.cars[0].body.p.x > 6., "{:?}", flow.cars);
        }
    }
    #[test]
    fn hard_braking_preserves_spacing_and_does_not_hit_a_pedestrian() {
        let mut flow = network(false);
        put(&mut flow, 0, -41., 12.);
        put(&mut flow, 0, -67., 12.7);
        let user = view(0., 0., 0.);
        for _ in 0..165 {
            flow.tick(0.092, user);
            let (a, b) = (flow.cars[0], flow.cars[1]);
            assert!(!a.body.overlaps(user.body, 0.15));
            assert!(a.s - b.s - a.body.a - b.body.a > 0.19);
        }
        let (a, b) = (flow.cars[0], flow.cars[1]);
        assert!(a.speed < 0.12 && b.speed < 0.12 && a.body.p.x < -4.);
        assert_eq!(a.reason, PLAYER);
        assert_eq!(b.reason, QUEUE);
        simulate(&mut flow, 120, 0.05, view(0., 0., 6.));
        assert!(flow.cars[0].body.p.x > 12.);
    }
    #[test]
    fn crossing_people_trigger_yield_but_a_different_deck_does_not() {
        let mut flow = network(false);
        put(&mut flow, 0, -22., 10.);
        let mut crossing = body(0., 0., 3.);
        crossing.vz = -1.6;
        let c = flow.cars[0];
        let plan = c.plan(&flow.lanes, crossing, &[], 0., &flow.areas);
        assert_eq!(plan.reason, PLAYER);
        crossing.p.y = 6.4;
        assert_eq!(
            c.plan(&flow.lanes, crossing, &[], 0., &flow.areas).reason,
            CRUISE
        );
        let user = view(0., 6., 0.);
        for _ in 0..100 {
            flow.walker(point(0., 0., 0.), 0., 0.);
            flow.tick(0.065, user);
        }
        assert!(flow.cars[0].speed < 0.2 && flow.cars[0].body.p.x < -4.);
        simulate(&mut flow, 100, 0.065, user);
        assert!(flow.cars[0].body.p.x > 10.);
    }
    #[test]
    fn crossing_vehicles_separate_then_both_leave() {
        let mut flow = network(true);
        put(&mut flow, 0, -31., 9.);
        put(&mut flow, 1, -31., 9.);
        for _ in 0..125 {
            flow.tick(0.08, view(-11., 0., 6.));
            assert!(!flow.cars[0].body.overlaps(flow.cars[1].body, 0.15));
        }
        assert!(flow.cars.iter().all(|c| c.s > 142.), "{:?}", flow.cars);
    }
    #[test]
    fn preserve_mission_parked_cars_and_the_position_of_live_cars() {
        let mut flow = network(false);
        flow.observe(0, 1, point(44., 0., 0.), 0., 3.5, 0.4);
        flow.observe(11, 1, point(4., 0., 3.6), 0., 3.5, 0.3);
        flow.observe(55, 1, point(-30., 0., 0.), 0., 3.5, 0.65);
        assert_eq!(flow.reserved(), &[55]);
        assert!(flow.lanes[0].room(128.) < 42.);
        put(&mut flow, 0, -33., 9.5);
        simulate(&mut flow, 30, 0.04, view(-3., 0., 7.));
        let original = flow.cars[0];
        flow.begin(14);
        street(&mut flow, true, 0.);
        street(&mut flow, false, 0.);
        flow.connect();
        flow.commit();
        let after = flow.cars[0];
        assert_eq!(after.lane, 1);
        assert_eq!(after.id, original.id);
        assert!(after.body.p.distance(original.body.p) < 1e-5);
        assert_eq!(after.speed, original.speed);
    }
    #[test]
    fn rejects_tight_turns_bad_grades_nan_and_disconnected_segments() {
        let mut flow = Traffic::default();
        flow.begin(10);
        flow.strip(6, point(f64::NAN, 0., 0.), point(1., 0., 0.));
        flow.strip(5, point(0., 0., 0.), point(8., 5., 0.));
        for i in 0..8 {
            let p = i as f64 * 8.;
            flow.strip(7, point(p, 0., 0.), point(p + 8., 0., 0.));
            flow.strip(7, point(64., 0., p), point(64., 0., p + 8.));
        }
        flow.connect();
        assert!(flow.lanes.is_empty());
        assert_eq!(flow.strips.len(), 16);
    }
    #[test]
    fn bridge_piers_do_not_block_their_own_deck() {
        let mut flow = Traffic::default();
        flow.begin(10);
        street(&mut flow, false, 0.);
        street(&mut flow, false, 7.);
        flow.connect();
        flow.observe(0, 6, point(0., 7., 0.), 0., 9., 7.);
        assert!(flow.lanes[0].room(100.) < 28.);
        assert_eq!(flow.lanes[1].room(100.), 156.);
    }
    #[test]
    fn skip_parallel_carriageways_that_are_too_close() {
        let mut flow = Traffic::default();
        flow.begin(10);
        street(&mut flow, false, 0.);
        for i in -16..16 {
            let x = i as f64 * 8.;
            flow.strip(6, point(x + 8., 0., 2.), point(x, 0., 2.));
        }
        flow.connect();
        assert!(flow.lanes.is_empty());
    }
    #[test]
    fn crossed_diagonal_arms_share_a_clock_without_sharing_green() {
        let mut t = Traffic::default();
        t.begin(14);
        for (i, angle) in [49_f64, 130.].into_iter().enumerate() {
            let (v, u) = angle.to_radians().sin_cos();
            for index in -14..14 {
                let at = |s: f64| point(36. + s * u, 0., 26. + s * v);
                t.strip(6, at(index as f64 * 6.), at(index as f64 * 6. + 6.));
            }
            t.observe(
                0,
                11,
                point(36. - 4. * v, 0., 26. + 4. * u),
                angle.to_radians(),
                10.9,
                i as f64,
            );
        }
        t.connect();
        t.commit();
        assert_eq!(t.areas.len(), 1);
        assert_ne!(t.lamps[0].clock.axis, t.lamps[1].clock.axis);
        assert!(t.lamps[0].matches(t.lamps[0].at.x, 0., t.lamps[0].at.z));
        for i in 0..800 {
            let now = i as f64 * 0.05;
            let a = t.lamps[0].lamps(now, &t.areas);
            let b = t.lamps[1].lamps(now, &t.areas);
            assert!(a & 3 == 0 || b & 3 == 0);
            assert_eq!(a & 3, t.lanes[0].stops[0].clock.phase(now) as u32);
            assert_eq!(b & 3, t.lanes[1].stops[0].clock.phase(now) as u32);
            if a & 4 != 0 {
                assert_eq!(b & 3, GO as u32);
            }
        }
    }

    #[test]
    fn a_single_mapped_fixture_also_stops_cross_traffic_before_the_zebra() {
        let mut t = network(true);
        t.observe(0, 11, point(3., 0., 4.), 0., 10., 0.);
        t.observe(
            0,
            10,
            point(0., 0., -11.5),
            std::f64::consts::FRAC_PI_2,
            10.,
            0.,
        );
        t.commit();
        t.spawn_in = 1e8;
        assert_eq!(t.lanes[1].stops.len(), 1);
        let line = t.lanes[1].stops[0].line - 128.;
        assert!(line < -13.5 && line > -15.);
        put(&mut t, 1, -45., 10.);
        let observer = view(-16., 0., -7.);
        simulate(&mut t, 135, 0.1, observer);
        let c = t.cars[0];
        assert_eq!(c.reason, SIGNAL);
        assert!(c.body.p.z + c.body.a < line && c.speed < 0.05);
        simulate(&mut t, 126, 0.1, observer);
        assert!(t.cars[0].body.p.z > 3.);
    }

    #[test]
    fn all_red_holds_until_the_previous_car_leaves_the_box() {
        let mut t = network(true);
        t.observe(0, 11, point(-4., 0., 5.), 0., 10., 0.);
        t.observe(
            0,
            11,
            point(-5., 0., -4.),
            std::f64::consts::FRAC_PI_2,
            10.,
            0.,
        );
        t.commit();
        t.spawn_in = 1e8;
        put(&mut t, 1, -1.2, 1.);
        put(&mut t, 0, -14., 3.);
        let view = view(-16., 0., -9.);
        t.tick(0.05, view);
        assert_eq!(t.lamps[0].clock.phase(t.elapsed), GO);
        assert_eq!(t.lamps[0].lamps(t.elapsed, &t.areas), 0);
        assert_eq!(t.lamps[1].lamps(t.elapsed, &t.areas), 0);
        assert_eq!(t.cars[1].reason, SIGNAL);
        simulate(&mut t, 66, 0.05, view);
        assert!(t.cars[0].body.p.z > 5.);
        assert_eq!(t.lamps[0].lamps(t.elapsed, &t.areas), GO as u32);
        assert_eq!(t.lamps[1].lamps(t.elapsed, &t.areas), 4);
    }

    #[test]
    fn a_blocked_exit_cannot_trap_the_crossing_direction() {
        let mut t = network(true);
        put(&mut t, 0, -45., 10.);
        put(&mut t, 1, -43., 8.);
        simulate(&mut t, 100, 0.1, view(7., 0., 0.));
        assert!(t.cars[0].body.p.x < -6. && t.cars[0].speed < 0.1);
        assert!(t.cars[1].body.p.z > 10.);
        simulate(&mut t, 50, 0.1, view(7., 0., 8.));
        assert!(t.cars[0].body.p.x > 0.);
    }

    #[test]
    fn no_signal_or_conflict_is_transferred_to_the_overpass() {
        let mut t = Traffic::default();
        t.begin(14);
        street(&mut t, false, 0.);
        street(&mut t, true, 6.);
        t.connect();
        t.observe(0, 11, point(2., 0., 4.), 0., 10., 0.);
        t.commit();
        assert!(t.areas.is_empty() && t.lanes[1].stops.is_empty());
        assert_eq!(t.lanes[0].stops.len(), 1);
    }

    #[test]
    fn curbside_players_get_a_slower_pass_and_can_leave_without_a_hard_stop() {
        let mut t = network(false);
        put(&mut t, 0, -29., 11.5);
        let mut slowest: f64 = 100.;
        for _ in 0..120 {
            t.tick(0.05, view(0., 0., 2.52));
            slowest = slowest.min(t.cars[0].speed);
        }
        assert!((3.1..7.9).contains(&slowest), "{slowest}");
        assert!(t.cars[0].body.p.x > 5. && t.cars[0].speed > 8.);
    }

    #[test]
    fn a_lane_count_change_continues_across_the_intersection() {
        let mut flow = Traffic::default();
        flow.begin(12);
        for i in -10..10 {
            let x = i as f64 * 8.;
            let z = if i < 0 { 0. } else { 1.75 };
            flow.strip(7, point(x, 0., z), point(x + 8., 0., z));
        }
        flow.connect();
        assert_eq!(flow.lanes.len(), 1);
        let q = &flow.lanes[0];
        assert!(q.length > 159.);
        assert!((q.point(80.).z - 0.875).abs() < 0.1);
    }

    fn side_street(height: f64, eligible: bool) -> Traffic {
        let mut flow = Traffic::default();
        flow.begin(14);
        let p = |x: f64| Point {
            cut: -x - 6.,
            ..point(x, 0., 0.)
        };
        let q = |z: f64| Point {
            cut: z.abs() - 7.,
            ..point(0., height, z)
        };
        for i in -16..0 {
            let s = 8. * i as f64;
            flow.strip_with_turns(5, p(s), p(s + 8.), eligible);
        }
        flow.strip_with_turns(5, p(0.), p(2.63), eligible);
        for i in -16..16 {
            let s = 8. * i as f64;
            flow.strip_with_turns(5, q(s), q(s + 8.), true);
        }
        flow.connect();
        flow
    }

    #[test]
    fn turns_require_a_continuous_approved_surface_on_one_deck() {
        for (height, eligible) in [(5., true), (0.4, true), (0., false)] {
            let mut flow = side_street(height, eligible);
            assert!(flow.bend_samples(0).is_none());
            assert!(!flow.allow_bend(0));
        }
        let mut flow = side_street(0., true);
        let poses = flow.bend_samples(0).unwrap();
        assert_eq!(poses.len(), 32);
        assert!(
            poses
                .windows(2)
                .all(|p| (p[0][0] - p[1][0]).hypot(p[0][2] - p[1][2]) < 0.62
                    && p[0][3] * p[1][3] + p[0][4] * p[1][4] > 0.99)
        );
        // Missing consent from a legacy viewer must preserve the original route.
        flow.commit();
        assert!(flow.lanes[0].turn.is_none());
        assert!((flow.lanes[0].length - 130.63).abs() < 1e-6);
        assert!(!flow.allow_bend(0));
    }

    #[test]
    fn a_parked_vehicle_fixture_or_signal_prevents_an_unsafe_turn() {
        for (kind, x, z) in [(1, -3.3, 3.25), (2, 0., 24.), (13, -2.1, 2.2), (11, 9., 3.)] {
            let mut flow = side_street(0., true);
            flow.observe(
                0,
                kind,
                point(x, 0., z),
                -std::f64::consts::FRAC_PI_4,
                10.5,
                0.33,
            );
            assert!(!flow.allow_bend(0), "{kind}");
            flow.commit();
            assert!(flow.lanes[0].turn.is_none());
            assert!(flow.reserved().is_empty());
        }
        let mut elevated = side_street(0., true);
        elevated.observe(0, 1, point(-2., 5., 2.), 0., 0., 0.);
        elevated.observe(0, 11, point(-2., 5., 2.), 0., 10.5, 0.);
        assert!(elevated.allow_bend(0));
    }

    fn turning_street() -> Traffic {
        let mut flow = side_street(0., true);
        assert!(flow.allow_bend(0));
        flow.commit();
        flow.spawn_in = 1e8;
        flow
    }

    #[test]
    fn a_streamed_overlap_never_moves_a_car_back_onto_the_turn() {
        let mut t = turning_street();
        let bend = t.lanes[0].turn.unwrap();
        put(&mut t, 0, bend.entry + 3.6 - 128., 3.6);
        put(&mut t, 1, bend.join + 5. - 128., 6.);
        let mut next = side_street(0., true);
        next.cars = t.cars.clone();
        assert!(next.allow_bend(0));
        next.commit();
        assert_eq!(next.cars.len(), 2);
        for (a, b) in t.cars.iter().zip(next.cars.iter()) {
            assert_eq!((a.id, a.lane), (b.id, b.lane));
            assert!(a.body.p.distance(b.body.p) < 0.0001);
            assert!(a.body.u * b.body.u + a.body.v * b.body.v > 0.9999);
        }
    }

    #[test]
    fn turning_driver_waits_for_people_and_resumes_with_the_same_id() {
        for fps in [8, 30, 90] {
            let mut t = turning_street();
            let viewer = view(-12., 0., 6.);
            put(&mut t, 0, -37., 8.);
            let person = point(-1.7, 0., 1.6);
            let mut before = t.cars[0];
            for frame in 0..22 * fps {
                if frame < 8 * fps {
                    t.walker(person, 0., 0.)
                }
                t.tick(1. / fps as f64, viewer);
                let c = t.cars[0];
                assert_eq!(c.id, before.id);
                assert!(c.travelled >= before.travelled);
                assert!(c.body.p.distance(before.body.p) < 11. / fps as f64);
                assert!(c.body.u * before.body.u + c.body.v * before.body.v > 0.99);
                if frame == 8 * fps - 1 {
                    assert!(c.speed < 0.05 && c.body.p.x < -4.3);
                    assert!(!c.body.overlaps(body(-1.7, 0., 1.6), 0.25));
                }
                if c.lane != before.lane {
                    assert!((c.speed - before.speed).abs() < 0.3);
                    assert!(c.body.v > 0.999);
                }
                before = c;
            }
            assert_eq!(before.lane, 1);
            assert!(before.body.p.z > 35.);
        }
    }

    #[test]
    fn a_busy_merge_eventually_gives_one_safe_gap() {
        let mut t = turning_street();
        put(&mut t, 0, -11., 1.2);
        for i in 0..6 {
            put(&mut t, 1, -8. - 21. * i as f64, 8.)
        }
        let observer = view(-12., 0., 6.);
        let mut yielded = false;
        // An uninterrupted procession occupies the corner for over 14 s.
        // Require a real hand-off ahead of a waiting car in that procession.
        for _ in 0..400 {
            t.tick(0.05, observer);
            for (i, a) in t.cars.iter().enumerate() {
                for b in t.cars.iter().skip(i + 1) {
                    assert!(!a.body.overlaps(b.body, 0.11))
                }
                yielded |= a.leaving_gap;
            }
            if t.cars[0].lane == 1 {
                break;
            }
        }
        assert!(yielded);
        assert_eq!(t.cars[0].lane, 1);
        assert!(t.cars.iter().any(|c| c.id != 0 && c.body.p.z > 27.));
        assert!(t.cars.iter().any(|c| c.lane == 1 && c.body.p.z < -5.));
    }
}

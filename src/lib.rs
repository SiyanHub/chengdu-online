//! Chengdu Online. Native tools and browser code use identical geometry routines.
#![deny(unsafe_op_in_unsafe_fn)]
pub const TILE_METRES:f64=4096.0;pub mod geo;
pub mod fields;
pub mod navigator;
pub mod grid;

pub mod shell;
pub mod parcel;
pub mod paving;
pub mod flight;
pub mod drive;
pub mod traffic;
pub mod east_ride;
pub mod ride;
pub mod teahouse;
pub mod wing_watch;
pub mod poetry;
#[cfg(target_arch="wasm32")]
mod web;


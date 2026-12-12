// SPDX-License-Identifier: GPL-2.0-only
pub mod hal;
pub mod ipc;
pub mod sys;

pub use hal as hardware;
pub use ipc::{protocol, router, shm, telemetry};

pub fn model_temp_from_telemetry(cpu: Option<f64>, gpu: Option<f64>, board: Option<f64>) -> Option<f64> {
    [cpu, gpu, board]
        .into_iter()
        .flatten()
        .reduce(f64::max)
}

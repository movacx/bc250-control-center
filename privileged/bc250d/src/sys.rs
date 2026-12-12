// SPDX-License-Identifier: GPL-2.0-only
//! Minimal Linux FFI bindings using standard libc symbols (zero external crates).

#![allow(non_camel_case_types)]

use std::ffi::CString;
use std::os::unix::io::RawFd;
use std::path::Path;

pub const PROT_READ: i32 = 1;
pub const PROT_WRITE: i32 = 2;
pub const MAP_SHARED: i32 = 1;
pub const SOL_SOCKET: i32 = 1;
pub const SO_PEERCRED: i32 = 17;
pub const LOCK_SH: i32 = 1;
pub const LOCK_EX: i32 = 2;
pub const LOCK_NB: i32 = 4;
pub const LOCK_UN: i32 = 8;
pub const MNT_DETACH: i32 = 2;
pub const POLLIN: i16 = 1;

#[repr(C)]
#[derive(Debug, Clone, Copy, Default)]
pub struct PollFd {
    pub fd: i32,
    pub events: i16,
    pub revents: i16,
}

#[repr(C)]
#[derive(Debug, Clone, Copy, Default)]
pub struct UCred {
    pub pid: i32,
    pub uid: u32,
    pub gid: u32,
}

extern "C" {
    pub fn mmap(
        addr: *mut core::ffi::c_void,
        len: usize,
        prot: i32,
        flags: i32,
        fd: i32,
        offset: i64,
    ) -> *mut core::ffi::c_void;
    pub fn munmap(addr: *mut core::ffi::c_void, len: usize) -> i32;
    pub fn ftruncate(fd: i32, length: i64) -> i32;
    pub fn pread(fd: i32, buf: *mut core::ffi::c_void, count: usize, offset: i64) -> isize;
    pub fn pwrite(fd: i32, buf: *const core::ffi::c_void, count: usize, offset: i64) -> isize;
    pub fn getsockopt(
        sockfd: i32,
        level: i32,
        optname: i32,
        optval: *mut core::ffi::c_void,
        optlen: *mut u32,
    ) -> i32;
    pub fn flock(fd: i32, operation: i32) -> i32;
    pub fn chmod(pathname: *const core::ffi::c_char, mode: u32) -> i32;
    pub fn geteuid() -> u32;
    pub fn getuid() -> u32;
    pub fn kill(pid: i32, sig: i32) -> i32;
    pub fn ioctl(fd: i32, request: usize, ...) -> i32;
    pub fn umount2(target: *const core::ffi::c_char, flags: i32) -> i32;
    pub fn poll(fds: *mut PollFd, nfds: usize, timeout: i32) -> i32;
}

pub const MAP_FAILED: *mut core::ffi::c_void = !0usize as *mut core::ffi::c_void;

pub fn peer_credentials(fd: RawFd) -> std::io::Result<UCred> {
    let mut cred = UCred::default();
    let mut len = std::mem::size_of::<UCred>() as u32;
    let rc = unsafe {
        getsockopt(
            fd,
            SOL_SOCKET,
            SO_PEERCRED,
            (&mut cred as *mut UCred).cast(),
            &mut len,
        )
    };
    if rc != 0 {
        return Err(std::io::Error::last_os_error());
    }
    Ok(cred)
}

pub fn set_mode(path: &Path, mode: u32) -> std::io::Result<()> {
    let cstr = CString::new(path.to_string_lossy().as_bytes())
        .map_err(|_| std::io::Error::new(std::io::ErrorKind::InvalidInput, "NUL in path"))?;
    let rc = unsafe { chmod(cstr.as_ptr(), mode) };
    if rc != 0 {
        return Err(std::io::Error::last_os_error());
    }
    Ok(())
}

pub fn pread_u32(fd: RawFd, offset: i64) -> std::io::Result<u32> {
    let mut buf = [0u8; 4];
    let n = unsafe { pread(fd, buf.as_mut_ptr().cast(), 4, offset) };
    if n != 4 {
        return Err(std::io::Error::last_os_error());
    }
    Ok(u32::from_le_bytes(buf))
}

pub fn pwrite_u32(fd: RawFd, offset: i64, value: u32) -> std::io::Result<()> {
    let buf = value.to_le_bytes();
    let n = unsafe { pwrite(fd, buf.as_ptr().cast(), 4, offset) };
    if n != 4 {
        return Err(std::io::Error::last_os_error());
    }
    Ok(())
}

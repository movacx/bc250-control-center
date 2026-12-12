// SPDX-License-Identifier: GPL-2.0-only
//! Pure-Rust D-Bus system-bus client over `/run/dbus/system_bus_socket`.
//! Eliminates spawning `/usr/bin/busctl` (saves ~4-15 ms per call and avoids
//! 8x Mutex<Governor> round-trips).

use std::io::{Read, Write};
use std::os::unix::net::UnixStream;
use std::sync::Mutex;
use std::time::Duration;

const SYSTEM_BUS_SOCKET: &str = "/run/dbus/system_bus_socket";
const CYAN_BUS: &str = "com.cyanskillfish.Governor";
const CYAN_PERF_PATH: &str = "/com/cyanskillfish/Governor";
const CYAN_PERF_IFACE: &str = "com.cyanskillfish.Governor.PerformanceMode";
const CYAN_CUR_RANGE_PATH: &str = "/com/cyanskillfish/Governor/Range/Current";
const CYAN_ALLOWED_RANGE_PATH: &str = "/com/cyanskillfish/Governor/Range/Allowed";
const CYAN_RANGE_IFACE: &str = "com.cyanskillfish.Governor.Range";

#[derive(Debug, Clone)]
pub enum DbusVal {
    Bool(bool),
    Uint32(u32),
    String(String),
}

pub struct SystemBusClient {
    conn: Mutex<Option<BusConn>>,
}

struct BusConn {
    stream: UnixStream,
    next_serial: u32,
}

impl SystemBusClient {
    pub const fn new() -> Self {
        Self {
            conn: Mutex::new(None),
        }
    }

    fn with_conn<T>(&self, f: impl FnOnce(&mut BusConn) -> Result<T, String>) -> Result<T, String> {
        let mut guard = self.conn.lock().map_err(|_| "dbus lock poisoned".to_string())?;
        if guard.is_none() {
            *guard = Some(BusConn::connect()?);
        }
        let res = f(guard.as_mut().unwrap());
        if res.is_err() {
            // Drop potentially broken connection so next call reconnects cleanly.
            *guard = None;
        }
        res
    }

    pub fn cyan_get_u32(&self, path: &str, iface: &str, prop: &str) -> Result<u32, String> {
        match self.with_conn(|c| c.get_property(CYAN_BUS, path, iface, prop))? {
            DbusVal::Uint32(v) => Ok(v),
            other => Err(format!("Unexpected property type: {other:?}")),
        }
    }

    pub fn cyan_get_bool(&self, path: &str, iface: &str, prop: &str) -> Result<bool, String> {
        match self.with_conn(|c| c.get_property(CYAN_BUS, path, iface, prop))? {
            DbusVal::Bool(v) => Ok(v),
            other => Err(format!("Unexpected property type: {other:?}")),
        }
    }

    pub fn cyan_current_range(&self) -> Result<(u32, u32), String> {
        self.with_conn(|c| {
            let min = match c.get_property(CYAN_BUS, CYAN_CUR_RANGE_PATH, CYAN_RANGE_IFACE, "Min")? {
                DbusVal::Uint32(v) => v,
                _ => return Err("Expected u32 Min".into()),
            };
            let max = match c.get_property(CYAN_BUS, CYAN_CUR_RANGE_PATH, CYAN_RANGE_IFACE, "Max")? {
                DbusVal::Uint32(v) => v,
                _ => return Err("Expected u32 Max".into()),
            };
            Ok((min, max))
        })
    }

    pub fn cyan_allowed_range(&self) -> Result<(u32, u32), String> {
        self.with_conn(|c| {
            let min = match c.get_property(CYAN_BUS, CYAN_ALLOWED_RANGE_PATH, CYAN_RANGE_IFACE, "Min")? {
                DbusVal::Uint32(v) => v,
                _ => return Err("Expected u32 Min".into()),
            };
            let max = match c.get_property(CYAN_BUS, CYAN_ALLOWED_RANGE_PATH, CYAN_RANGE_IFACE, "Max")? {
                DbusVal::Uint32(v) => v,
                _ => return Err("Expected u32 Max".into()),
            };
            Ok((min, max))
        })
    }

    pub fn cyan_set_range(&self, min: u32, max: u32) -> Result<(), String> {
        self.with_conn(|c| {
            let mut body = Vec::with_capacity(8);
            body.extend_from_slice(&min.to_le_bytes());
            body.extend_from_slice(&max.to_le_bytes());
            c.call_method(
                CYAN_BUS,
                CYAN_PERF_PATH,
                CYAN_PERF_IFACE,
                "SetRange",
                "uu",
                &body,
            )?;
            Ok(())
        })
    }

    pub fn cyan_set_fixed(&self, freq: u32) -> Result<(), String> {
        self.with_conn(|c| {
            let body = freq.to_le_bytes();
            c.call_method(
                CYAN_BUS,
                CYAN_PERF_PATH,
                CYAN_PERF_IFACE,
                "SetFixedFrequency",
                "u",
                &body,
            )?;
            Ok(())
        })
    }

    pub fn cyan_performance_enabled(&self) -> Result<bool, String> {
        self.cyan_get_bool(CYAN_PERF_PATH, CYAN_PERF_IFACE, "Enabled")
    }

    /// Check Polkit authorization via D-Bus `org.freedesktop.PolicyKit1.Authority.CheckAuthorization`
    /// using the peer PID (`unix-process`), avoiding spawning `pkexec`.
    pub fn polkit_check_pid(&self, pid: u32, start_time: u64, uid: u32, action_id: &str) -> Result<bool, String> {
        self.with_conn(|c| {
            let mut body = Vec::with_capacity(128);
            // Subject struct: (sa{sv})
            write_dbus_str(&mut body, "unix-process");
            align(&mut body, 4);
            let mut dict = Vec::new();
            // dict entry: "pid" -> variant("u", pid)
            append_dict_u32(&mut dict, "pid", pid);
            append_dict_u64(&mut dict, "start-time", start_time);
            append_dict_u32(&mut dict, "uid", uid);
            body.extend_from_slice(&(dict.len() as u32).to_le_bytes());
            align(&mut body, 8);
            body.extend_from_slice(&dict);

            // action_id: s
            write_dbus_str(&mut body, action_id);
            // details: a{ss} (empty)
            align(&mut body, 4);
            body.extend_from_slice(&0u32.to_le_bytes());
            // flags: u (1 = AllowUserInteraction)
            align(&mut body, 4);
            body.extend_from_slice(&1u32.to_le_bytes());
            // cancellation_id: s ("")
            write_dbus_str(&mut body, "");

            let reply = c.call_method(
                "org.freedesktop.PolicyKit1",
                "/org/freedesktop/PolicyKit1/Authority",
                "org.freedesktop.PolicyKit1.Authority",
                "CheckAuthorization",
                "(sa{sv})sa{ss}us",
                &body,
            )?;
            // Reply signature is (bba{ss}); first u32 at offset 0 is is_authorized (0 or 1).
            if reply.len() < 4 {
                return Err("Short Polkit reply".into());
            }
            let is_authorized = u32::from_le_bytes([reply[0], reply[1], reply[2], reply[3]]) != 0;
            Ok(is_authorized)
        })
    }
}

impl BusConn {
    fn connect() -> Result<Self, String> {
        let mut stream = UnixStream::connect(SYSTEM_BUS_SOCKET)
            .map_err(|e| format!("Failed to connect {SYSTEM_BUS_SOCKET}: {e}"))?;
        let _ = stream.set_read_timeout(Some(Duration::from_secs(5)));
        let _ = stream.set_write_timeout(Some(Duration::from_secs(5)));

        // SASL EXTERNAL authentication
        let uid = unsafe { crate::sys::getuid() };
        let hex_uid: String = uid
            .to_string()
            .as_bytes()
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        let auth = format!("\0AUTH EXTERNAL {hex_uid}\r\n");
        stream.write_all(auth.as_bytes()).map_err(|e| format!("dbus auth write: {e}"))?;
        let line = read_crlf_line(&mut stream)?;
        if !line.starts_with("OK ") {
            return Err(format!("dbus SASL auth failed: {line}"));
        }
        stream
            .write_all(b"BEGIN\r\n")
            .map_err(|e| format!("dbus BEGIN write: {e}"))?;

        let mut conn = Self {
            stream,
            next_serial: 1,
        };
        let _ = conn.call_method(
            "org.freedesktop.DBus",
            "/org/freedesktop/DBus",
            "org.freedesktop.DBus",
            "Hello",
            "",
            &[],
        )?;
        Ok(conn)
    }

    fn get_property(&mut self, dest: &str, path: &str, iface: &str, prop: &str) -> Result<DbusVal, String> {
        let mut body = Vec::with_capacity(64);
        write_dbus_str(&mut body, iface);
        write_dbus_str(&mut body, prop);
        let reply = self.call_method(
            dest,
            path,
            "org.freedesktop.DBus.Properties",
            "Get",
            "ss",
            &body,
        )?;
        parse_variant(&reply)
    }

    fn call_method(
        &mut self,
        dest: &str,
        path: &str,
        iface: &str,
        member: &str,
        sig: &str,
        body: &[u8],
    ) -> Result<Vec<u8>, String> {
        let serial = self.next_serial;
        self.next_serial = self.next_serial.wrapping_add(1).max(1);
        let msg = build_method_call(serial, dest, path, iface, member, sig, body);
        self.stream
            .write_all(&msg)
            .map_err(|e| format!("dbus write: {e}"))?;

        loop {
            let (msg_type, reply_serial, err_name, payload) = read_dbus_message(&mut self.stream)?;
            if msg_type == 4 {
                // Signal — ignore while waiting for our method return
                continue;
            }
            if reply_serial != Some(serial) {
                continue;
            }
            if msg_type == 3 {
                let err_msg = parse_first_string(&payload).unwrap_or_default();
                return Err(format!(
                    "D-Bus error {}: {}",
                    err_name.unwrap_or_else(|| "Unknown".into()),
                    err_msg
                ));
            }
            if msg_type == 2 {
                return Ok(payload);
            }
        }
    }
}

fn read_crlf_line(stream: &mut UnixStream) -> Result<String, String> {
    let mut buf = Vec::with_capacity(64);
    let mut byte = [0u8; 1];
    loop {
        stream.read_exact(&mut byte).map_err(|e| format!("dbus line read: {e}"))?;
        buf.push(byte[0]);
        if buf.ends_with(b"\r\n") {
            return Ok(String::from_utf8_lossy(&buf[..buf.len() - 2]).into_owned());
        }
        if buf.len() > 512 {
            return Err("dbus SASL line too long".into());
        }
    }
}

fn align(buf: &mut Vec<u8>, n: usize) {
    while buf.len() % n != 0 {
        buf.push(0);
    }
}

fn write_dbus_str(buf: &mut Vec<u8>, s: &str) {
    align(buf, 4);
    buf.extend_from_slice(&(s.len() as u32).to_le_bytes());
    buf.extend_from_slice(s.as_bytes());
    buf.push(0);
}

fn write_dbus_sig(buf: &mut Vec<u8>, s: &str) {
    buf.push(s.len() as u8);
    buf.extend_from_slice(s.as_bytes());
    buf.push(0);
}

fn append_header_str(fields: &mut Vec<u8>, code: u8, sig: &str, val: &str) {
    align(fields, 8);
    fields.push(code);
    write_dbus_sig(fields, sig);
    write_dbus_str(fields, val);
}

fn append_dict_u32(dict: &mut Vec<u8>, key: &str, val: u32) {
    align(dict, 8);
    write_dbus_str(dict, key);
    write_dbus_sig(dict, "u");
    align(dict, 4);
    dict.extend_from_slice(&val.to_le_bytes());
}

fn append_dict_u64(dict: &mut Vec<u8>, key: &str, val: u64) {
    align(dict, 8);
    write_dbus_str(dict, key);
    write_dbus_sig(dict, "t");
    align(dict, 8);
    dict.extend_from_slice(&val.to_le_bytes());
}

pub fn build_method_call(
    serial: u32,
    dest: &str,
    path: &str,
    iface: &str,
    member: &str,
    sig: &str,
    body: &[u8],
) -> Vec<u8> {
    let mut fields = Vec::with_capacity(128);
    // 1=PATH ('o'), 2=INTERFACE ('s'), 3=MEMBER ('s'), 6=DESTINATION ('s'), 8=SIGNATURE ('g')
    append_header_str(&mut fields, 1, "o", path);
    append_header_str(&mut fields, 2, "s", iface);
    append_header_str(&mut fields, 3, "s", member);
    append_header_str(&mut fields, 6, "s", dest);
    if !sig.is_empty() {
        align(&mut fields, 8);
        fields.push(8);
        write_dbus_sig(&mut fields, "g");
        write_dbus_sig(&mut fields, sig);
    }

    let mut msg = Vec::with_capacity(16 + fields.len() + 8 + body.len());
    msg.push(b'l'); // little-endian
    msg.push(1);    // METHOD_CALL
    msg.push(0);    // flags
    msg.push(1);    // protocol version 1
    msg.extend_from_slice(&(body.len() as u32).to_le_bytes());
    msg.extend_from_slice(&serial.to_le_bytes());
    msg.extend_from_slice(&(fields.len() as u32).to_le_bytes());
    msg.extend_from_slice(&fields);
    align(&mut msg, 8);
    msg.extend_from_slice(body);
    msg
}

fn read_dbus_message(stream: &mut UnixStream) -> Result<(u8, Option<u32>, Option<String>, Vec<u8>), String> {
    let mut hdr = [0u8; 16];
    stream.read_exact(&mut hdr).map_err(|e| format!("dbus hdr read: {e}"))?;
    if hdr[0] != b'l' {
        return Err("Unsupported D-Bus endianness".into());
    }
    let msg_type = hdr[1];
    let body_len = u32::from_le_bytes([hdr[4], hdr[5], hdr[6], hdr[7]]) as usize;
    let fields_len = u32::from_le_bytes([hdr[12], hdr[13], hdr[14], hdr[15]]) as usize;
    if body_len > 4 * 1024 * 1024 || fields_len > 64 * 1024 {
        return Err("Oversized D-Bus message".into());
    }
    let padded_fields = (fields_len + 7) & !7;
    let mut fields_buf = vec![0u8; padded_fields];
    if padded_fields > 0 {
        stream.read_exact(&mut fields_buf).map_err(|e| format!("dbus fields read: {e}"))?;
    }
    let mut body = vec![0u8; body_len];
    if body_len > 0 {
        stream.read_exact(&mut body).map_err(|e| format!("dbus body read: {e}"))?;
    }

    let (reply_serial, err_name) = parse_header_fields(&fields_buf[..fields_len]);
    Ok((msg_type, reply_serial, err_name, body))
}

fn parse_header_fields(fields: &[u8]) -> (Option<u32>, Option<String>) {
    let mut idx = 0usize;
    let mut reply_serial = None;
    let mut err_name = None;
    while idx < fields.len() {
        idx = (idx + 7) & !7;
        if idx + 2 > fields.len() {
            break;
        }
        let code = fields[idx];
        let sig_len = fields[idx + 1] as usize;
        idx += 2;
        if idx + sig_len + 1 > fields.len() {
            break;
        }
        let sig = std::str::from_utf8(&fields[idx..idx + sig_len]).unwrap_or("");
        idx += sig_len + 1;
        match sig {
            "u" => {
                idx = (idx + 3) & !3;
                if idx + 4 > fields.len() { break; }
                let val = u32::from_le_bytes([fields[idx], fields[idx + 1], fields[idx + 2], fields[idx + 3]]);
                idx += 4;
                if code == 5 { reply_serial = Some(val); }
            }
            "s" | "o" => {
                idx = (idx + 3) & !3;
                if idx + 4 > fields.len() { break; }
                let slen = u32::from_le_bytes([fields[idx], fields[idx + 1], fields[idx + 2], fields[idx + 3]]) as usize;
                idx += 4;
                if idx + slen + 1 > fields.len() { break; }
                if code == 4 {
                    err_name = Some(String::from_utf8_lossy(&fields[idx..idx + slen]).into_owned());
                }
                idx += slen + 1;
            }
            "g" => {
                if idx >= fields.len() { break; }
                let glen = fields[idx] as usize;
                idx += 1 + glen + 1;
            }
            _ => break,
        }
    }
    (reply_serial, err_name)
}

fn parse_variant(body: &[u8]) -> Result<DbusVal, String> {
    if body.is_empty() {
        return Err("Empty variant".into());
    }
    let sig_len = body[0] as usize;
    if 1 + sig_len + 1 > body.len() {
        return Err("Truncated variant signature".into());
    }
    let sig = std::str::from_utf8(&body[1..1 + sig_len]).map_err(|_| "Bad sig UTF-8")?;
    let mut off = 1 + sig_len + 1;
    match sig {
        "u" => {
            off = (off + 3) & !3;
            if off + 4 > body.len() { return Err("Truncated u32".into()); }
            Ok(DbusVal::Uint32(u32::from_le_bytes([body[off], body[off + 1], body[off + 2], body[off + 3]])))
        }
        "b" => {
            off = (off + 3) & !3;
            if off + 4 > body.len() { return Err("Truncated bool".into()); }
            Ok(DbusVal::Bool(u32::from_le_bytes([body[off], body[off + 1], body[off + 2], body[off + 3]]) != 0))
        }
        "s" => {
            off = (off + 3) & !3;
            if off + 4 > body.len() { return Err("Truncated str len".into()); }
            let slen = u32::from_le_bytes([body[off], body[off + 1], body[off + 2], body[off + 3]]) as usize;
            off += 4;
            if off + slen > body.len() { return Err("Truncated str".into()); }
            Ok(DbusVal::String(String::from_utf8_lossy(&body[off..off + slen]).into_owned()))
        }
        other => Err(format!("Unsupported variant sig: {other}")),
    }
}

fn parse_first_string(body: &[u8]) -> Option<String> {
    if body.len() < 4 { return None; }
    let slen = u32::from_le_bytes([body[0], body[1], body[2], body[3]]) as usize;
    if 4 + slen > body.len() { return None; }
    Some(String::from_utf8_lossy(&body[4..4 + slen]).into_owned())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn builds_valid_method_call_alignment() {
        let mut body = Vec::new();
        body.extend_from_slice(&1000u32.to_le_bytes());
        body.extend_from_slice(&1850u32.to_le_bytes());
        let msg = build_method_call(
            7,
            CYAN_BUS,
            CYAN_PERF_PATH,
            CYAN_PERF_IFACE,
            "SetRange",
            "uu",
            &body,
        );
        assert_eq!(msg[0], b'l');
        assert_eq!(msg[1], 1);
        assert_eq!(u32::from_le_bytes([msg[4], msg[5], msg[6], msg[7]]), 8);
        assert_eq!(u32::from_le_bytes([msg[8], msg[9], msg[10], msg[11]]), 7);
        assert!(msg.ends_with(&body));
    }
}

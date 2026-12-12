// SPDX-License-Identifier: GPL-2.0-only
//! Minimal JSON request/response helpers for the finite IPC protocol (no external crates).

use std::collections::BTreeMap;

#[derive(Debug, Clone)]
pub struct Request {
    pub op: String,
    pub args: BTreeMap<String, String>,
}

pub fn parse_request_line(line: &str) -> Result<Request, String> {
    let trimmed = line.trim();
    if trimmed.is_empty() {
        return Err("Empty request".to_string());
    }
    if !trimmed.starts_with('{') {
        // Also support simple space-separated CLI commands: "gpu-profile gaming"
        let mut parts = trimmed.split_whitespace();
        let op = parts.next().ok_or("Missing op")?.to_string();
        let mut args = BTreeMap::new();
        for (idx, val) in parts.enumerate() {
            args.insert(format!("arg{idx}"), val.to_string());
        }
        return Ok(Request { op, args });
    }
    let map = parse_flat_json_object(trimmed)?;
    let op = map
        .get("op")
        .filter(|s| !s.is_empty())
        .ok_or("Missing 'op' field")?
        .clone();
    Ok(Request { op, args: map })
}

fn parse_flat_json_object(input: &str) -> Result<BTreeMap<String, String>, String> {
    let bytes = input.as_bytes();
    let mut idx = 0usize;
    skip_ws(bytes, &mut idx);
    if bytes.get(idx) != Some(&b'{') {
        return Err("Expected JSON object".to_string());
    }
    idx += 1;
    let mut map = BTreeMap::new();
    loop {
        skip_ws(bytes, &mut idx);
        if bytes.get(idx) == Some(&b'}') {
            return Ok(map);
        }
        let key = parse_json_string(bytes, &mut idx)?;
        skip_ws(bytes, &mut idx);
        if bytes.get(idx) != Some(&b':') {
            return Err("Expected ':'".to_string());
        }
        idx += 1;
        skip_ws(bytes, &mut idx);
        let value = parse_json_scalar(bytes, &mut idx)?;
        map.insert(key, value);
        skip_ws(bytes, &mut idx);
        match bytes.get(idx) {
            Some(b',') => idx += 1,
            Some(b'}') => return Ok(map),
            _ => return Err("Expected ',' or '}'".to_string()),
        }
    }
}

fn skip_ws(bytes: &[u8], idx: &mut usize) {
    while *idx < bytes.len() && bytes[*idx].is_ascii_whitespace() {
        *idx += 1;
    }
}

fn parse_json_string(bytes: &[u8], idx: &mut usize) -> Result<String, String> {
    if bytes.get(*idx) != Some(&b'"') {
        return Err("Expected string".to_string());
    }
    *idx += 1;
    let mut out = String::new();
    while *idx < bytes.len() {
        let ch = bytes[*idx];
        *idx += 1;
        match ch {
            b'"' => return Ok(out),
            b'\\' => {
                let esc = *bytes.get(*idx).ok_or("Unexpected EOF in escape")?;
                *idx += 1;
                match esc {
                    b'"' => out.push('"'),
                    b'\\' => out.push('\\'),
                    b'/' => out.push('/'),
                    b'n' => out.push('\n'),
                    b'r' => out.push('\r'),
                    b't' => out.push('\t'),
                    _ => out.push(esc as char),
                }
            }
            other => out.push(other as char),
        }
    }
    Err("Unterminated string".to_string())
}

fn parse_json_scalar(bytes: &[u8], idx: &mut usize) -> Result<String, String> {
    if bytes.get(*idx) == Some(&b'"') {
        return parse_json_string(bytes, idx);
    }
    let start = *idx;
    while *idx < bytes.len() && !matches!(bytes[*idx], b',' | b'}' | b']') {
        *idx += 1;
    }
    let raw = std::str::from_utf8(&bytes[start..*idx])
        .map_err(|_| "Invalid UTF-8")?
        .trim();
    if raw.is_empty() {
        return Err("Empty value".to_string());
    }
    Ok(raw.to_string())
}

pub fn json_escape(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

pub fn json_err(code: &str, message: &str) -> String {
    format!(
        "{{\"ok\":false,\"error_code\":{},\"error\":{}}}",
        json_escape(code),
        json_escape(message)
    )
}

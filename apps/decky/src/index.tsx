import {
  DialogHeader,
  ConfirmModal,
  Focusable,
  ModalRoot,
  NavEntryPositionPreferences,
  Router,
  showModal,
  SliderField,
  staticClasses,
} from "@decky/ui";
import { callable, definePlugin, toaster } from "@decky/api";
import {
  type CSSProperties,
  type ReactNode,
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { FaMicrochip } from "react-icons/fa";
import { LuActivity, LuTriangleAlert, LuArrowLeft, LuCpu, LuFan, LuGamepad2, LuGrid3X3, LuLibrary, LuListStart, LuMemoryStick,
  LuMicrochip, LuMonitor, LuMoon, LuSettings, LuSlidersHorizontal } from "react-icons/lu";
import { accentStyle, Action, ActionRow, Choice, KeepNativeFocus, ListButton, PadButton, PanelStyles, Reading, SectionTabs, SwitchRow } from "./panel";

import { tokens } from "./theme";
import { BootParameters } from "./boot_parameters";
import { activeAccount, changeSteamPreset, mastagGraphicsOption, presetStatus, selectedSteamProton, type PresetChoice, type PresetRPC, type SteamValues } from "./steam_presets";
// Generated from sdk/bc250cc/shared/error_catalog.py; rollup inlines it.
import errorCatalog from "./generated/error_catalog.json";
import {
  type QuickAccessLanguageSetting,
  getQuickAccessLanguageSetting,
  setQuickAccessLanguageSetting,
  subscribeQuickAccessLanguage,
  text,
} from "./i18n";

type CpuProfile = { frequency: number; scale: number; temperature: number };
type CpuDetectedProfile = CpuProfile & {
  ready: true;
  same_boot: true;
  applied_live: true;
  requested_frequency: number;
  requested_vid: number;
  requested_temperature: number;
  observed_at: number;
  active_profile?: CpuActiveProfile;
  manual_scale_ready?: boolean;
};
type CpuActiveProfile = CpuProfile & {
  mode: "automatic" | "manual" | "boot";
  estimated_vid: number;
  reference_scale: number;
  observed_at?: number;
  persistable: boolean;
};
type GpuPoint = { frequency: number; voltage: number };
type GpuProfile = { key: string; name: string; min: number; max: number; unavailable_reason?: string };
type CpuPreset = { key: string; name: string; frequency: number; vid: number; temperature?: number; default?: boolean };
type FanOption = {
  channel: number;
  label?: string;
  available: boolean;
  duty?: number;
  mode?: string | number;
  percent?: number;
  rpm?: number | null;
  rpm_observed?: boolean;
  wiring?: string;
  wiring_uncertain?: boolean;
  // Fan control v2: the desktop's setting for this header and what its root
  // fan service does with it (published by the helper from the service files).
  header?: string | null;
  bios_fan?: number | null;
  policy_mode?: "firmware" | "fixed" | "curve" | "mix";
  policy_preset?: "quiet" | "balanced" | "maximum" | null;
  policy_percent?: number | null;
  policy_points?: number | null;
  policy_curves?: { source: "cpu" | "gpu" | "vrm" | "board" | "hottest"; points: [number, number][] }[];
  role?: "fan" | "pump";
  service_state?: string | null;
  service_fault?: string | null;
  service_percent?: number | null;
};
// Every bound the controls use, published with the state by the helper so the
// panel keeps none of its own.
type ContractLimits = {
  revision?: number;
  cpu?: {
    frequency_range?: [number, number];
    frequency_step?: number;
    vid_range?: [number, number];
    vid_step?: number;
    scale_range?: [number, number];
    vid_model?: CpuVidModel;
  };
  cu?: { targets?: number[] };
  fan?: { channels?: number[]; percent_range?: [number, number]; percent_step?: number };
  vram?: { presets?: number[] };
};
type VramState = {
  supported: boolean; reason: string; uma_size_mb: number | null; boot_id: string | null;
  // Protocol 21: what the firmware booted with, and whether CMOS now holds
  // another size -- written here or by the desktop, it does not matter.
  active_mb?: number | null; reboot_pending?: boolean;
};
// The GPU memory limit (TTM pages_limit) as the desktop's own system-setup
// helper reports it. The panel keeps no copy of its own: desktop and panel
// read and change this one state.
type TtmState = {
  supported: boolean; backend: string; reason: string; page_size: number | null;
  presets_gib: number[]; manual_arguments: Record<string, string>;
  physical_ram_bytes: number | null; next_boot_ram_bytes: number | null;
  live_pages: number | null; boot_pages: number | null; configured_pages: number | null;
  managed: boolean; managed_pages: number | null; external: boolean; external_pages: number | null;
  gtt_total_bytes: number | null; gtt_override: number | null; legacy_pages: number | null;
  reboot_required: boolean;
};

// What the backend's ERROR_CODES table says about one failure: the stable
// code, the locale keys of its title and next step, and the Desktop's code.
type Diagnosis = { code: string; title: string; hint: string; desktop_code?: string; exit_code?: number };
type Failed = { error?: string; error_code?: string; diagnosis?: Diagnosis };
type Result = Failed & {
  operation_in_progress?: { action: string; arguments?: string[]; started_at: number } | null;
  ok?: boolean;
  protocol?: number;
  message?: string;
  contract?: ContractLimits;
  gpu_range?: [number, number];
  gpu_allowed_range?: [number, number];
  gpu_profiles?: GpuProfile[];
  gpu_core_mhz?: number;
  gpu_voltage_mv?: number;
  gpu_busy_percent?: number;
  gpu_performance_enabled?: boolean;
  gpu_temperature_c?: number;
  gpu_safe_point_ceilings?: GpuPoint[];
  gpu_voltage_points?: VoltagePoint[];
  gpu_voltage_level?: number | null;
  gpu_compatibility?: GpuCompatibility | null;
  cpu_frequency_mhz?: number;
  cpu_temperature_c?: number;
  observed_at?: number;
  cpu_saved_profile?: CpuProfile | null;
  cpu_detected_profile?: CpuDetectedProfile | null;
  cpu_active_profile?: CpuActiveProfile | null;
  cpu_manual_scale_ready?: boolean;
  cpu_service_installed?: boolean;
  cpu_service_enabled?: boolean;
  cpu_service_active?: boolean;
  cpu_tuning_ready?: boolean;
  cpu_tuning_temperature?: number | null;
  cpu_tuning_source?: "qam-detected" | "detector-required" | "stress-unavailable" | "helper-unavailable";
  cpu_tuning_error?: string;
  cpu_tuning_diagnosis?: Diagnosis;
  cyan_active?: boolean;
  oberon_active?: boolean;
  gpu_governor?: "cyan" | "oberon" | "conflict" | "none";
  gpu_governor_label?: string;
  gpu_governor_active?: boolean;
  gpu_service_target?: "cyan" | "oberon" | "";
  gpu_service_installed?: boolean;
  gpu_service_enabled?: boolean;
  gpu_service_active?: boolean;
  gpu_service_starting?: boolean;
  gpu_dbus_responsive?: boolean;
  gpu_dbus_diagnosis?: Diagnosis;
  gpu_service_conflict?: boolean;
  cu_backend_ready?: boolean;
  cu_kernel_managed?: boolean;
  cu_total_cus?: number;
  cu_masks?: number[];
  cu_driver_masks?: number[];
  cu_saved_masks?: number[] | null;
  cu_service_installed?: boolean;
  cu_service_enabled?: boolean;
  helper_protected?: boolean;
  cu_snapshot_published?: boolean;
  cu_snapshot_warning?: string;
  system_fan_channels?: number[];
  fan_channel_options?: FanOption[];
  bazzite?: boolean;
  gpu_memory_clock_mhz?: number | null;
  gpu_vram_used_mib?: number | null;
  gpu_vram_total_mib?: number | null;
  memory_zram_active?: boolean;
  memory_zram_total_bytes?: number | null;
  memory_backing_swap_active?: boolean;
  memory_backing_swap_total_bytes?: number | null;
  memory_zswap_enabled?: boolean | null;
  memory_ttm_pages_limit?: number | null;
  memory_ttm_limit_bytes?: number | null;
  memory_ram_total_bytes?: number | null;
  memory_ram_available_bytes?: number | null;
  memory_swap_total_bytes?: number | null;
  memory_swap_free_bytes?: number | null;
  storage_total_bytes?: number | null;
  storage_used_bytes?: number | null;
  vrm_available?: boolean;
  vrm_driver_present?: boolean;
  vrm_display_present?: boolean;
  vrm_waiting?: boolean;
  vrm_input_voltage_v?: number | null;
  vrm_total_power_w?: number | null;
  vrm_cpu_temperature_c?: number | null;
  vrm_cpu_voltage_v?: number | null;
  vrm_cpu_current_a?: number | null;
  vrm_cpu_power_w?: number | null;
  vrm_gpu_temperature_c?: number | null;
  vrm_gpu_voltage_v?: number | null;
  vrm_gpu_current_a?: number | null;
  vrm_gpu_power_w?: number | null;
  gpu_soc_clock_mhz?: number | null;
  gpu_fabric_clock_mhz?: number | null;
  gpu_gtt_used_mib?: number | null;
  gpu_gtt_total_mib?: number | null;
  gpu_pcie_link?: string;
  gpu_vbios_version?: string;
  cpu_voltage_mv?: number | null;
  cpu_usage_percent?: number | null;
  cpu_core_mhz?: (number | null)[];
  cpu_core_usage_percent?: (number | null)[];
  cpu_cores?: { core: number; core_id?: number | null; percent: number | null; frequency_mhz: number | null }[];
  cpu_physical_slots?: number;
  board_temperature_c?: number | null;
  vrm_mos_temperature_c?: number | null;
  nvme_temperature_c?: number | null;
  nvme_hotspot_temperature_c?: number | null;
  cu_active_cus?: number | null;
  cpu_profiles?: CpuPreset[];
  system_fan_preset?: string;
  system_fan_duty?: number | null;
  gddr6_available?: boolean;
  gddr6_display_present?: boolean;
  gddr6_waiting?: boolean;
  gddr6_reason?: string;
  gddr6_patch_failure?: Failed | null;
  gddr6_chips?: { chip: number; temperature_c: number }[];
  gddr6_average_c?: number | null;
  gddr6_hotspot_c?: number | null;
  gddr6_hotspot_chip?: number | null;
  gddr6_bios_version?: string;
  gddr6_firmware_supported?: boolean;
  vram?: VramState;
  fan_profiles?: FanPreset[];
  system_fan_policy?: boolean;
  system_fan_override?: boolean;
  system_fan_override_source?: "decky" | "desktop" | null;
  system_fan_external?: boolean;
  system_fan_shared_profiles?: boolean;
  fan_desktop_mode?: string;
  fan_channel_labels?: Record<string, string>;
  fan_samples?: { channel: number; duty: number | null; rpm: number | null; mode: string | null }[];
  ace_available?: boolean;
  ace_busy_percent?: number | null;
  ace_process?: string;
  gpu_resets?: GpuResets | null;
};
// GPU hangs this boot, from the kernel log; null when the log cannot be read.
type GpuResets = { full_resets: number; ring_timeouts: number; ring_resets_failed: number; vram_lost: boolean; last_at: string; last_process: string; last_ring: string; label: string };
type FanPreset = { key: string; name: string; percent: number; shared?: boolean; desktop_percent?: number };
type GameProfile = { app_id: string; name: string; gpu: string | null; fan: string | null };
type GameSession = { app_id: string; name: string; applied: { gpu: string | null; fan: string | null } };
type GameStore = Failed & { ok?: boolean; enabled?: boolean; games?: GameProfile[]; session?: GameSession | null };
type GameEvent = Failed & { ok?: boolean; applied?: boolean; restored?: boolean; name?: string; gpu?: string | null; fan?: string | null; reason?: string };
type CommunityEntry = {
  index?: number;
  label?: string;
  stability?: string;
  compat_tool?: string;
  proton?: string;
  proton_branch?: string;
  proton_note?: string;
  launch_options?: string;
  notes?: string;
  tested_on?: string;
  requires?: { uma_min_mb?: number; gttsize?: number; note?: string };
  radv?: { match: string; options: Record<string, string | number | boolean> };
};
type MastagDetails = {
  compat?: string;
  proxy?: string[];
  fg_advice?: { advice?: string; input?: string; upscaler_input?: string }[];
  has_frame_gen?: boolean;
  settings_detail?: { key: string; value: string }[];
  settings?: string[];
};
type InstalledPresetMatch = {
  app_id: string;
  name: string;
  mastag?: boolean;
  community_count?: number;
  applied_variant?: string | null;
  has_radv?: boolean;
  mastag_mode?: string;
};
type CommunityPresetResult = Failed & {
  ok?: boolean;
  loaded?: boolean;
  found?: boolean;
  app_id?: string;
  name?: string;
  mastag?: boolean;
  graphics_supported?: boolean;
  coach_graphics?: boolean;
  coach_proton?: string[];
  coach_mastag?: string[];
  installed_game?: boolean;
  mastag_details?: MastagDetails | null;
  settings?: string[];
  community?: CommunityEntry[];
  installed_matches?: InstalledPresetMatch[];
  current?: {
    backup?: Record<string, unknown>;
    pending?: boolean;
    mastag_mode?: string;
    scaler?: string;
    frame_generation?: string;
    applied_variant?: string | null;
    variant_index?: number | null;
    radv?: { match: string; options: Record<string, string | number | boolean> } | null;
  };
  refresh_failed?: string[];
  counts?: { mastag?: number; community?: number };
};
// Cyan's kernel compatibility, as the helper reads it from the protected TOML.
type GpuCompatibility = {
  set_method: "smu" | "kernel";
  usage_method: "busy-flag" | "process" | "kernel";
  fix_metrics: boolean;
  fix_frequency: boolean;
  temp_read: "drm" | "sysfs";
};
type KernelSensor = {
  key: string; group: string; device: string; label: string; kind: string; unit: string;
  value: number | null; fields: [string, number][];
};
const getSensorInventory = callable<[], Failed & { ok?: boolean; sensors?: KernelSensor[] }>("sensor_inventory");

type Status = Result;

const SENSOR_DISPLAY_GRACE_MS = 10000;
const VRM_VALUES = [
  "vrm_input_voltage_v", "vrm_total_power_w",
  "vrm_cpu_temperature_c", "vrm_cpu_voltage_v", "vrm_cpu_current_a", "vrm_cpu_power_w",
  "vrm_gpu_temperature_c", "vrm_gpu_voltage_v", "vrm_gpu_current_a", "vrm_gpu_power_w",
] as const;
const MEMORY_VALUES = ["gddr6_chips", "gddr6_average_c", "gddr6_hotspot_c", "gddr6_hotspot_chip"] as const;

type SensorSample = { at: number; fields: Partial<Status> };

function displaySensorSample(keys: readonly (keyof Status)[], sample: SensorSample | null): Partial<Status> {
  return sample && performance.now() - sample.at <= SENSOR_DISPLAY_GRACE_MS
    ? sample.fields
    : Object.fromEntries(keys.map((key) => [key, undefined]));
}

function rememberSensorSample(keys: readonly (keyof Status)[], fields: Partial<Status>): SensorSample {
  return { at: performance.now(), fields: Object.fromEntries(keys.map((key) => [key, fields[key]])) };
}
type VoltagePoint = { frequency: number; voltage: number; default: number };
type DraftKind = "cu" | "fan" | "gpu" | "cpu" | "none";

const getStatus = callable<[], Status>("status");
const getCpuTelemetry = callable<[], Result>("cpu_telemetry");
const getMonitorSnapshot = callable<[], Result>("monitor_snapshot");
const getGddr6Sensors = callable<[], Result>("gddr6_sensors");
const applyGddr6Patch = callable<[], Result>("apply_gddr6_patch");
const applyGpuProfile = callable<[profile: string], Result>("apply_gpu_profile");
const applyGpuSafePoint = callable<[frequency: number], Result>("apply_gpu_safe_point");
const setGpuHighFrequencyPoints = callable<[enabled: boolean], Result>("set_gpu_high_frequency_points");
const setGpuGovernorService = callable<[enabled: boolean], Result>("set_gpu_governor_service");
const restartGpuGovernorService = callable<[], Result>("restart_gpu_governor_service");
const applyGpuVoltageLevel = callable<[level: number], Result>("apply_gpu_voltage_level");
const applyGpuVoltagePoints = callable<[points: { frequency: number; voltage: number }[]], Result>("apply_gpu_voltage_points");
const applyGpuCompatibility = callable<[setMethod: string, usageMethod: string, fixMetrics: boolean, fixFrequency: boolean, tempRead: string], Result>("apply_gpu_compatibility");
const applyCuTable = callable<[masks: number[]], Result>("apply_cu_table");
const saveCuTable = callable<[masks: number[]], Result>("save_cu_table");
const installCuService = callable<[], Result>("install_cu_service");
const removeCuService = callable<[], Result>("remove_cu_service");
const applyFanChannel = callable<[channel: number, target: number | "automatic"], Result>("apply_fan_channel");
const applyCpuTuning = callable<[frequency: number, vid: number, temperature: number], Result>("apply_cpu_tuning");
const applyCpuScale = callable<[frequency: number, scale: number], Result>("apply_cpu_scale");
const installCpuService = callable<[], Result>("install_cpu_service");
const removeCpuService = callable<[], Result>("remove_cpu_service");
const applyVramSize = callable<[sizeMb: number], Result>("apply_vram_size");
type CouchResult = Failed & {
  ok?: boolean; available?: boolean;
  status?: { profile?: string; pending_profile?: string; reboot_required?: boolean };
  profiles?: { id: string; label?: string; summary?: string; description?: string }[];
};
const couchMemory = callable<[action: string, profile: string], CouchResult>("couch_memory");
const getTtmState = callable<[], Result & { ttm?: TtmState }>("ttm_state");
const applyTtmLimit = callable<[value: string], Result & { ttm?: TtmState }>("apply_ttm_limit");
const applySystemFanPreset = callable<[preset: string], Result>("apply_system_fan_preset");
const resumeFanService = callable<[], Result>("resume_fan_service");
const getGameProfiles = callable<[], GameStore>("game_profiles");
const saveGameProfile = callable<[appId: string, name: string, gpu: string | null, fan: string | null], GameStore>("save_game_profile");
const removeGameProfile = callable<[appId: string], GameStore>("remove_game_profile");
const setGameProfilesEnabled = callable<[enabled: boolean], GameStore>("set_game_profiles_enabled");
const gameStarted = callable<[appId: string, name: string, refresh: boolean], GameEvent>("game_started");
const gameStopped = callable<[appId: string], GameEvent>("game_stopped");
const getCommunityPresets = callable<[appId: string, name: string, refresh: boolean], CommunityPresetResult>("game_community_presets");
const communityTransaction = callable("community_preset_transaction") as PresetRPC;

const MASTAG_PREFIX_RE = /^BC250_GAME_PRESET=(?:matching|everything|0)(?:\s+|$)/;

function composeDeckyLaunchOptions(existing: string, opts: { mastagMode?: string; communityLaunch?: string }): string {
  let body = existing.trim();
  const prevMatch = MASTAG_PREFIX_RE.exec(body);
  const prevModeToken = prevMatch ? prevMatch[0].trim().split("=")[1] : "";
  if (opts.communityLaunch !== undefined) {
    body = opts.communityLaunch.trim();
  } else {
    body = body.replace(MASTAG_PREFIX_RE, "").trim();
  }
  const mode = opts.mastagMode;
  const token = mode === undefined
    ? prevModeToken
    : mode === "automatic" ? "" : mode === "off" ? "0" : mode;
  body = body.replace(MASTAG_PREFIX_RE, "").trim();
  if (/\bBC250_GAME_PRESET\s*=/.test(body)) throw new Error("Edit the existing BC250_GAME_PRESET in Steam first.");
  if (!token) return body;
  if (!body) return `BC250_GAME_PRESET=${token} %command%`;
  const cmd = body.includes("%command%") ? body : `%command% ${body}`;
  return `BC250_GAME_PRESET=${token} ${cmd}`;
}

type NativeSleepState = {
  provider?: "movacx" | "superkeka";
  ok?: boolean;
  available?: boolean;
  version?: string;
  board_bc250?: boolean;
  bios?: string;
  installed?: boolean;
  mode?: "s3" | "hibernate" | "pause";
  shutdown_mode?: "default" | "wake";
  hibernate_disk_mode?: "platform" | "shutdown";
  s3_ready?: boolean;
  hibernate_ready?: boolean;
  pause_active?: boolean;
  bc250_pm_loaded?: boolean;
  reboot_required?: boolean;
  unlocked_8_cores?: boolean;
  cpu_threads_present?: number;
  cpu_threads_online?: string;
  problems?: string[];
  error?: string;
};

type DiagnosticEntry = { at?: number; module?: string; target?: string; code?: string; error?: string };
const getDiagnostics = callable<[], Result & { items?: DiagnosticEntry[] }>("diagnostics_list");
const clearDiagnostics = callable<[], Result>("diagnostics_clear");
const sendDiagnosticReport = callable<[index: number, at?: number], Result & { id?: string }>("send_diagnostic_report");
const getSleepStatus = callable<[], NativeSleepState>("sleep_status");
const setSleepMode = callable<[mode: string], Result>("set_sleep_mode");
const setSleepShutdownMode = callable<[mode: string], Result>("set_sleep_shutdown_mode");
const setSleepHibernateMode = callable<[mode: string], Result>("set_sleep_hibernate_mode");
const triggerSleep = callable<[], Result>("trigger_sleep");
const triggerHibernate = callable<[], Result>("trigger_hibernate");
const triggerPause = callable<[], Result>("trigger_pause");
const triggerWake = callable<[], Result>("trigger_wake");

const fanChannels = [1, 2, 3, 4, 5] as const;
const PUMP_FLOOR_PERCENT = 30;
// The desktop's per-channel mode and role, the same words as its Fans page.
function fanModeText(option?: FanOption): string {
  const mode = option?.policy_mode ?? "firmware";
  const name = mode === "fixed" ? text.fanModeFixed : mode === "curve" ? text.fanModeCurve : mode === "mix" ? text.fanModeMix : text.fanModeFirmware;
  return option?.role === "pump" && mode !== "firmware" ? `${name} · ${text.fanPump}` : name;
}
function fanFault(option?: FanOption): string {
  if (!option?.service_fault) return "";
  return option.service_fault === "pump-stalled" || option.service_fault === "stalled" ? text.fanStopped : option.service_fault;
}
const fanTitle = (channel: number, option?: FanOption) => option?.bios_fan ? `PWM ${channel} · BIOS ${option.bios_fan}` : `PWM ${channel}`;
function fanReadings(state: Status) {
  return (state.fan_channel_options ?? []).map((option) => {
    const sample = state.fan_samples?.find(({ channel }) => channel === option.channel);
    if (!sample) return option;
    return {
      ...option,
      rpm: sample.rpm ?? option.rpm,
      rpm_observed: sample.rpm == null ? option.rpm_observed : sample.rpm > 0,
      percent: sample.duty == null ? option.percent : Math.round(sample.duty * 100 / 255),
      mode: sample.mode ?? option.mode,
    };
  });
}
const cuRows = ["SE0.SH0", "SE0.SH1", "SE1.SH0", "SE1.SH1"] as const;
// Same ladder the desktop's own VRAM control offers; used only until the
// first status() reply carries the contract-sourced list, so the dropdown
// never renders empty on first paint.
const VRAM_PRESETS_FALLBACK = [256, 512, 1024, 3072, 4096, 5120, 6144, 7168, 8192, 12288];
function vramSizeLabel(sizeMb: number): string {
  return sizeMb < 1024 ? `${sizeMb} MiB` : `${Math.round(sizeMb / 1024 * 10) / 10} GiB`;
}
const GIB = 1024 ** 3;
// Whole GiB of a TTM page count, the unit the choices are offered in.
function ttmGib(pages: number | null | undefined, pageSize: number): number | null {
  return pages != null && pageSize > 0 ? Math.round(pages * pageSize / GIB * 10) / 10 : null;
}

// Which code a failure carries is decided by the generated catalogue, not
// here. This used to be a chain of substring guesses that disagreed with
// sdk/bc250cc/shared/error_catalog.py on eight of thirty-two markers, so the
// same fault reported one id in Game Mode and another on the Desktop and a
// user quoting a code to support was quoting the wrong one.
//
// The marker table below is generated by scripts/development/generate_contract.py
// and is already sorted longest-first, so a short marker cannot shadow a
// longer one that contains it. Only the *wording* stays local, because it is
// already translated in this plugin's own catalogs.
type ErrorDiagnosis = { code: string; summary: string; cause: string; action: string };

const wordingFor: Record<string, () => Omit<ErrorDiagnosis, "code">> = {
  "BC250-PROTOCOL-001": () => ({ summary: text.protocolFailed, cause: text.protocolCause, action: text.protocolAction }),
  "BC250-HELPER-001": () => ({ summary: text.helperFailed, cause: text.helperCause, action: text.helperAction }),
  "BC250-BUSY-001": () => ({ summary: text.busyFailed, cause: text.busyCause, action: text.busyAction }),
  "BC250-TIMEOUT-001": () => ({ summary: text.timeoutFailed, cause: text.timeoutCause, action: text.timeoutAction }),
  "BC250-DBUS-001": () => ({ summary: text.gpuDbusFailed, cause: text.gpuDbusCause, action: text.gpuDbusAction }),
  "BC250-RANGE-001": () => ({ summary: text.gpuRangeFailed, cause: text.gpuRangeCause, action: text.gpuRangeAction }),
  "BC250-GPU-001": () => ({ summary: text.gpuOperationFailed, cause: text.gpuCause, action: text.gpuAction }),
  "BC250-CU-001": () => ({ summary: text.cuOperationFailed, cause: text.cuCause, action: text.cuGuidance }),
  "BC250-FAN-001": () => ({ summary: text.fanOperationFailed, cause: text.fanCause, action: text.fanGuidance }),
  "BC250-CPU-001": () => ({ summary: text.cpuOperationFailed, cause: text.cpuCause, action: text.cpuGuidance }),
  "BC250-CPUTOOL-001": () => ({ summary: text.cpuVerifyFailed, cause: text.cpuVerifyCause, action: text.cpuVerifyAction }),
  "BC250-CMD-001": () => ({ summary: text.helperFailed, cause: text.helperCause, action: text.helperAction }),
  "BC250-CONFIG-001": () => ({ summary: text.gpuOperationFailed, cause: text.gpuCause, action: text.gpuAction }),
  "BC250-SERVICE-003": () => ({ summary: text.gpuOperationFailed, cause: text.gpuCause, action: text.gpuAction }),
  "BC250-HW-001": () => ({ summary: text.error, cause: text.unknownCause, action: text.retryGuidance }),
  "BC250-PERM-001": () => ({ summary: text.helperFailed, cause: text.helperCause, action: text.helperAction }),
  "BC250-AUTH-002": () => ({ summary: text.helperFailed, cause: text.helperCause, action: text.helperAction }),
  "BC250-TTM-001": () => ({ summary: text.ttmFailed, cause: text.ttmCause, action: text.ttmAction }),
};

const codeByMarker = new Map<string, string>();
for (const entry of errorCatalog.codes) for (const marker of entry.markers) codeByMarker.set(marker, entry.code);

function diagnoseError(value: string): ErrorDiagnosis {
  const raw = String(value ?? "");
  let code = "";
  for (const marker of errorCatalog.markers_longest_first) {
    if (raw.includes(marker)) { code = codeByMarker.get(marker) ?? ""; break; }
  }
  if (!code) {
    // No marker: the message came from something other than our helpers.
    const lower = raw.toLowerCase();
    if (lower.includes("timed out") || lower.includes("timeout")) code = "BC250-TIMEOUT-001";
    else if (lower.includes("protocol") && lower.includes("incompat")) code = "BC250-PROTOCOL-001";
    else if (lower.includes("helper") && (lower.includes("missing") || lower.includes("protected") || lower.includes("ownership") || lower.includes("permission"))) code = "BC250-HELPER-001";
    else if (lower.includes("already") && (lower.includes("running") || lower.includes("operation"))) code = "BC250-BUSY-001";
    else if (lower.includes("d-bus")) code = "BC250-DBUS-001";
    else if (lower.includes("governor")) code = "BC250-GPU-001";
    else if (lower.includes("umr") || lower.includes("wgp") || lower.includes("cu table")) code = "BC250-CU-001";
    else if (lower.includes("pwm") || lower.includes("nct")) code = "BC250-FAN-001";
    else if (lower.includes("bc250-detect") || lower.includes("stress")) code = "BC250-CPU-001";
  }
  const wording = wordingFor[code];
  if (!wording) return { code: code || "BC250-GENERAL-001", summary: text.error, cause: text.unknownCause, action: text.retryGuidance };
  return { code, ...wording() };
}
// What the player sees for one failure. The backend's ERROR_CODES table decides
// it; the catalogue above only covers a backend from before that table, which
// Decky can keep running after an update until it restarts.
type FailureView = { code: string; title: string; hint: string; desktopCode: string; exitCode?: number; raw: string };
const CODE_TOKEN = /\b(QUICK_ACCESS_[A-Z0-9_]+|HARDWARE_CONTEXT)(?=:)/;
const localized = (key: string, fallback: string) => (text as Record<string, string>)[key] || fallback;
function describeFailure(failure: Failed): FailureView {
  const raw = String(failure.error ?? "");
  const given = failure.diagnosis;
  if (given?.code) {
    return { code: given.code, title: localized(given.title, text.error), hint: localized(given.hint, text.retryGuidance), desktopCode: given.desktop_code ?? "", exitCode: given.exit_code, raw };
  }
  const legacy = diagnoseError(raw);
  return { code: failure.error_code || CODE_TOKEN.exec(raw)?.[1] || "QUICK_ACCESS_OPERATION_FAILED", title: legacy.summary, hint: legacy.action, desktopCode: legacy.code, raw };
}
// One line for a toast or a compact note: what failed and the code to quote.
const failureLine = (failure: Failed) => { const view = describeFailure(failure); return `${view.title} · ${view.code}`; };
function failureDetails(view: FailureView): string {
  const lines = [`${text.diagnosticCode}: ${view.code}`];
  if (view.desktopCode) lines.push(`${text.desktopCode}: ${view.desktopCode}`);
  if (view.exitCode != null) lines.push(`${text.exitStatus}: ${view.exitCode}`);
  return `${lines.join("\n")}\n\n${view.raw}`;
}
// A call that never came back as a result: the backend crashed, Decky
// restarted it, or the panel gave up waiting. The backend turns its own
// exceptions into QUICK_ACCESS_BACKEND, so a rejection always means this.
// Mirrors QUICK_ACCESS_NO_RESPONSE in main.py's ERROR_CODES (a test compares).
const NO_RESPONSE: Diagnosis = { code: "QUICK_ACCESS_NO_RESPONSE", title: "noResponseFailed", hint: "noResponseAction", desktop_code: "BC250-GENERAL-001" };
const failed = (error: unknown): Result => ({ ok: false, error: error instanceof Error ? error.message : String(error ?? text.error), error_code: NO_RESPONSE.code, diagnosis: NO_RESPONSE });
// status() can wait behind a long write, but a call that never settles must
// not stop polling for the rest of the session.
const STATUS_TIMEOUT_MS = 60000;
function withTimeout<T>(promise: Promise<T>, ms: number): Promise<T> {
  return new Promise<T>((resolve, reject) => {
    const timer = globalThis.setTimeout(() => reject(new Error(`No answer within ${ms / 1000} s`)), ms);
    promise.then(
      (value) => { globalThis.clearTimeout(timer); resolve(value); },
      (error) => { globalThis.clearTimeout(timer); reject(error); },
    );
  });
}
async function copyText(value: string): Promise<boolean> {
  try { await globalThis.navigator.clipboard.writeText(value); return true; } catch { /* Steam's browser may refuse; try the older route */ }
  try {
    const area = document.createElement("textarea");
    area.value = value; area.style.position = "fixed"; area.style.opacity = "0";
    document.body.appendChild(area); area.select();
    const copied = document.execCommand("copy");
    area.remove();
    return copied;
  } catch { return false; }
}
const validMasks = (value: number[] | undefined): value is number[] => Array.isArray(value) && value.length === 4 && value.every((mask) => Number.isInteger(mask) && mask >= 0 && mask <= 31);
const countWgps = (masks: number[]) => masks.reduce((total, mask) => total + [0, 1, 2, 3, 4].filter((bit) => Boolean(mask & (1 << bit))).length, 0);
const sameMasks = (a: number[], b: number[]) => a.length === b.length && a.every((mask, index) => mask === b[index]);
const BYTE_UNITS = ["B", "KB", "MB", "GB", "TB"] as const;
function formatBytes(value: number | null | undefined): string {
  if (value == null || !Number.isFinite(value) || value < 0) return "—";
  let amount = value; let unit = 0;
  while (amount >= 1024 && unit < BYTE_UNITS.length - 1) { amount /= 1024; unit += 1; }
  return `${amount.toFixed(unit === 0 ? 0 : 1)} ${BYTE_UNITS[unit]}`;
}
function masksFromTarget(target: number, targets?: number[]) {
  const masks = [7, 7, 7, 7];
  // 12 WGPs are always on; the ladder decides how many more there can be.
  const lowest = targets && targets.length ? Math.min(...targets) : 24;
  const highest = targets && targets.length ? Math.max(...targets) : 40;
  let extra = Math.max(0, Math.min((highest - lowest) / 2, target / 2 - lowest / 2));
  for (let wgp = 3; wgp < 5 && extra > 0; wgp += 1) for (let row = 0; row < 4 && extra > 0; row += 1) { masks[row] |= 1 << wgp; extra -= 1; }
  return masks;
}
// ---------------------------------------------------------------- per game
// The game Steam says is running, shared by the lifetime listener registered
// when the plugin loads and by the panel, which only exists while the Quick
// Access menu is open. Applying and restoring a game's profile therefore
// never depends on the player opening this panel.
type RunningGame = { appId: string; name: string } | null;
let runningGame: RunningGame = null;
const runningGameListeners = new Set<(game: RunningGame) => void>();
const gameStoreListeners = new Set<() => void>();
const runningInstances = new Map<string, Set<number>>();

function setRunningGame(game: RunningGame) {
  runningGame = game;
  runningGameListeners.forEach((listener) => listener(game));
}
function notifyGameStore() { gameStoreListeners.forEach((listener) => listener()); }
function useRunningGame(): RunningGame {
  const [game, setGame] = useState<RunningGame>(runningGame);
  useEffect(() => { runningGameListeners.add(setGame); return () => { runningGameListeners.delete(setGame); }; }, []);
  return game;
}
type AppStoreGlobals = typeof globalThis & { appStore?: { GetAppOverviewByAppID?: (appId: number) => { display_name?: string } | null } };
function appName(appId: number): string {
  try {
    const name = (globalThis as AppStoreGlobals).appStore?.GetAppOverviewByAppID?.(appId)?.display_name;
    if (name) return String(name);
  } catch { /* the Steam store can be unavailable for a moment */ }
  return `App ${appId}`;
}
// The desktop Fans page's default names (DEFAULT_FAN_PROFILES), by Decky preset key.
const SHIPPED_FAN_NAMES: Record<string, string> = { quiet: "Quiet", balanced: "Balanced", boost: "Maximum" };
function presetLabel(key: string | null | undefined, presets?: FanPreset[]): string {
  if (!key) return text.unchanged;
  if (key === "automatic") return text.automatic;
  const exported = presets?.find((preset) => preset.key === key)?.name;
  // A Fans-page name left at its default arrives in English: use the panel's own.
  if (exported && SHIPPED_FAN_NAMES[key] !== exported) return exported;
  return key === "quiet" ? text.fanQuiet : key === "balanced" ? text.fanBalanced : key === "boost" ? text.fanBoost : key;
}
// The built-in ladder arrives with English names; a name the player gave a card on
// the desktop is shown as written, the built-in ones in the panel's language.
const BUILT_IN_GPU_NAMES: Record<string, () => string> = {
  Balanced: () => text.profileBalanced, Gaming: () => text.profileGaming, Benchmark: () => text.profileBenchmark,
};
function gpuProfileName(profile: GpuProfile): string {
  const builtIn = /^(oberon-\d+|balanced|gaming|benchmark)$/.test(profile.key) ? BUILT_IN_GPU_NAMES[profile.name] : undefined;
  return builtIn ? builtIn() : profile.name;
}
function gpuLabel(key: string | null | undefined, profiles?: GpuProfile[]): string {
  if (!key) return text.unchanged;
  const found = profiles?.find((profile) => profile.key === key);
  if (found) return gpuProfileName(found);
  if (key === "balanced") return text.profileBalanced;
  if (key === "gaming") return text.profileGaming;
  if (key === "benchmark") return text.profileBenchmark;
  return key.startsWith("oberon-") ? `${key.slice(7)} MHz` : key;
}
async function onGameStart(appId: string, name: string, refresh = false) {
  setRunningGame({ appId, name });
  try {
    const result = await gameStarted(appId, name, refresh);
    if (result.ok === false) toaster.toast({ title: `BC250 · ${name}`, body: `${text.gameProfileNotApplied}: ${failureLine(result)}` });
    else if (result.applied) toaster.toast({ title: `BC250 · ${name}`, body: `${text.gameProfileApplied}${result.gpu ? ` · GPU ${gpuLabel(result.gpu)}` : ""}${result.fan ? ` · ${text.fans} ${presetLabel(result.fan)}` : ""}` });
  } catch (error) {
    toaster.toast({ title: `BC250 · ${name}`, body: `${text.gameProfileNotApplied}: ${failureLine(failed(error))}` });
  } finally { notifyGameStore(); }
}
async function restoreGameProfile(appId: string) {
  try {
    const result = await gameStopped(appId);
    if (result.ok === false) toaster.toast({ title: "BC250", body: failureLine(result) });
    else if (result.restored) toaster.toast({ title: `BC250 · ${result.name || appName(Number(appId))}`, body: text.gameProfileRestored });
  } catch (error) {
    toaster.toast({ title: "BC250", body: failureLine(failed(error)) });
  } finally { notifyGameStore(); }
}
async function onGameStop(appId: string) {
  if (runningGame?.appId === appId) setRunningGame(null);
  await restoreGameProfile(appId);
}
function onAppLifetime(update: { unAppID: number; nInstanceID: number; bRunning: boolean }) {
  const appId = String(update.unAppID ?? "");
  if (!appId || appId === "0") return;
  // A launcher and its game can be two instances of one app: the profile
  // stays on until the last of them ends.
  const instances = runningInstances.get(appId) ?? new Set<number>();
  if (update.bRunning) {
    const first = instances.size === 0;
    instances.add(update.nInstanceID);
    runningInstances.set(appId, instances);
    if (first) {
      const name = appName(update.unAppID);
      void onGameStart(appId, name);
      void offerLaunchCoach(appId, name);
    }
    return;
  }
  instances.delete(update.nInstanceID);
  if (instances.size === 0) { runningInstances.delete(appId); void onGameStop(appId); }
}

// ---------------------------------------------------------------- settings
// Purely cosmetic, per-device preferences (focus ring color, poll cadence,
// sensor tile layout). None of this reaches the privileged helper or affects
// a hardware decision, so it is stored client-side rather than round-tripped
// through the root-owned contract that everything else in this file answers
// to. localStorage on this origin survives plugin reloads and Steam restarts
// on this one Deck, which is exactly the durability a look-and-feel choice
// needs and no more.
type AccentKey = "orange" | "cyan" | "white" | "blue" | "purple" | "green";
type SensorLayout = "grid" | "list";
type EntryView = "home" | "last" | "monitor";
type QuickAccessSettings = {
  accent: AccentKey; refreshIntervalMs: number; sensorLayout: SensorLayout; launchCoach: boolean;
  entryView: EntryView; monitorSection: MonitorSection; gddr6Minutes: number;
};

const ACCENT_KEYS: AccentKey[] = ["blue", "orange", "cyan", "white", "purple", "green"];
const ACCENT_SWATCHES: Record<AccentKey, { focus: string; focus_soft: string; label: string }> = {
  blue: { focus: tokens.colors.blue, focus_soft: tokens.colors.blue_soft, label: text.accentBlue },
  orange: { focus: tokens.colors.orange, focus_soft: tokens.colors.orange_soft, label: text.accentOrange },
  cyan: { focus: tokens.colors.cyan, focus_soft: tokens.colors.cyan_soft, label: text.accentCyan },
  white: { focus: "#b5c1d0", focus_soft: "#2a3541", label: text.accentWhite },
  purple: { focus: tokens.colors.purple, focus_soft: tokens.colors.purple_soft, label: text.accentPurple },
  green: { focus: tokens.colors.green, focus_soft: tokens.colors.green_soft, label: text.accentGreen },
};
const REFRESH_INTERVAL_OPTIONS = [500, 1000, 2000] as const;
const GDDR6_TIMEOUT_OPTIONS = [2, 5, 10] as const;
const ENTRY_VIEW_OPTIONS: { key: EntryView; label: string }[] = [
  { key: "home", label: text.panelHome }, { key: "last", label: text.panelLastView }, { key: "monitor", label: text.monitoring },
];
const MONITOR_SECTIONS: { key: MonitorSection; label: string }[] = [
  { key: "cpu", label: "CPU" }, { key: "gpu", label: "GPU" },
  { key: "all", label: text.allSensors },
];
const DEFAULT_SETTINGS: QuickAccessSettings = {
  accent: "blue", refreshIntervalMs: 1000, sensorLayout: "list", launchCoach: false,
  entryView: "last", monitorSection: "cpu", gddr6Minutes: 10,
};
// GDDR6 monitoring as on the desktop: nothing is read until the player asks,
// and each live session is limited to the selected duration. The SMU it reads
// through is shared with the GPU governor and the CPU overclock, so it is not
// a setting that stays on. Module scope: the panel remounts with Quick Access.
let gddr6LiveUntil = 0;
type Gddr6Session = { live: boolean; minutesLeft: number; setLive: (on: boolean) => void; merge: (fields: Partial<Status>) => void };
const SETTINGS_STORAGE_KEY = "bc250-quick-access:settings";

function loadSettings(): QuickAccessSettings {
  try {
    const raw = globalThis.localStorage?.getItem(SETTINGS_STORAGE_KEY);
    if (!raw) return DEFAULT_SETTINGS;
    const parsed = JSON.parse(raw) as Partial<QuickAccessSettings>;
    return {
      accent: ACCENT_KEYS.includes(parsed.accent as AccentKey) ? (parsed.accent as AccentKey) : DEFAULT_SETTINGS.accent,
      refreshIntervalMs: REFRESH_INTERVAL_OPTIONS.includes(parsed.refreshIntervalMs as typeof REFRESH_INTERVAL_OPTIONS[number])
        ? (parsed.refreshIntervalMs as number) : DEFAULT_SETTINGS.refreshIntervalMs,
      sensorLayout: parsed.sensorLayout === "grid" ? "grid" : "list",
      launchCoach: parsed.launchCoach === true,
      entryView: ENTRY_VIEW_OPTIONS.find(({ key }) => parsed.entryView === key)?.key ?? DEFAULT_SETTINGS.entryView,
      monitorSection: MONITOR_SECTIONS.find(({ key }) => parsed.monitorSection === key)?.key ?? DEFAULT_SETTINGS.monitorSection,
      gddr6Minutes: GDDR6_TIMEOUT_OPTIONS.find((value) => value === parsed.gddr6Minutes) ?? DEFAULT_SETTINGS.gddr6Minutes,
    };
  } catch { return DEFAULT_SETTINGS; }
}
function saveSettings(settings: QuickAccessSettings) {
  try { globalThis.localStorage?.setItem(SETTINGS_STORAGE_KEY, JSON.stringify(settings)); } catch { /* best-effort only */ }
}

// A record of "the last VRAM size this browser asked CMOS to hold, and the
// boot it asked during" -- a plain useRef does not survive this: the Memory
// tab remounts every time the player leaves and returns to it (see
// the conditional page render below), which was silently dropping the
// pending-reboot notice the moment someone switched tabs. localStorage plus
// the backend's boot_id survives that, survives a Decky reload, and clears
// itself correctly the moment a real reboot changes the boot id.
type VramPendingRecord = { mb: number; bootId: string };
const VRAM_PENDING_STORAGE_KEY = "bc250-quick-access:vram-pending";

function loadVramPending(): VramPendingRecord | null {
  try {
    const raw = globalThis.localStorage?.getItem(VRAM_PENDING_STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as Partial<VramPendingRecord>;
    return typeof parsed.mb === "number" && typeof parsed.bootId === "string" ? (parsed as VramPendingRecord) : null;
  } catch { return null; }
}
function saveVramPending(record: VramPendingRecord | null) {
  try {
    if (record) globalThis.localStorage?.setItem(VRAM_PENDING_STORAGE_KEY, JSON.stringify(record));
    else globalThis.localStorage?.removeItem(VRAM_PENDING_STORAGE_KEY);
  } catch { /* best-effort only */ }
}

const SettingsContext = createContext<{ settings: QuickAccessSettings; gddr6: Gddr6Session }>({
  settings: DEFAULT_SETTINGS,
  gddr6: { live: false, minutesLeft: 0, setLive: () => {}, merge: () => {} },
});

// The player's accent, for the surfaces that used to be a fixed green.
function useAccent() {
  return ACCENT_SWATCHES[useContext(SettingsContext).settings.accent];
}

function SectionTitle({ title, trailing }: { title: string; trailing?: ReactNode }) {
  return <div className="bc250-heading"><h3>{title}</h3>{trailing}</div>;
}

function Notice({ failure, dismiss }: { failure: Failed; dismiss: () => void }) {
  const [open, setOpen] = useState(false);
  const view = describeFailure(failure);
  const details = failureDetails(view);
  const copy = async () => { toaster.toast({ title: view.code, body: await copyText(details) ? text.copied : text.copyFailed }); };
  return <div role="alert" style={{ borderLeft: `2px solid ${tokens.colors.red}`, margin: "8px 0", padding: "4px 8px" }}>
    <div style={{ display: "flex", gap: 7 }}>
      <div style={{ minWidth: 0 }}>
        <b style={{ fontSize: 13 }}>{view.title}</b>
        <div style={{ color: tokens.colors.red, fontFamily: "monospace", fontSize: 13, marginTop: 3, overflowWrap: "anywhere" }}>{view.code}</div>
        <div style={{ color: tokens.colors.muted, fontSize: 13, marginTop: 4 }}><b>{text.next}:</b> {view.hint}</div>
      </div>
    </div>
    <div className="bc250-profile-actions">
      <ActionRow>
        <Action label={open ? text.hide : text.details} disabled={false} onActivate={() => setOpen(!open)} />
        {open ? <Action label={text.copyDetails} disabled={false} onActivate={() => void copy()} /> : null}
        <Action label={text.close} disabled={false} onActivate={dismiss} />
      </ActionRow>
    </div>
    {open ? <pre style={{ background: tokens.colors.console_bg, color: tokens.colors.red, fontSize: 13, margin: "7px 0 0", overflowWrap: "anywhere", padding: 6, whiteSpace: "pre-wrap" }}>{details}</pre> : null}
  </div>;
}

// The same failure where a full notice would crowd a card: title and code,
// optionally the helper's own reason, and the next step. Details stay in the
// notice at the top of the panel.
function InlineError({ failure, reason = false }: { failure: Failed; reason?: boolean }) {
  const view = describeFailure(failure);
  const said = reason ? view.raw.replace(/^(?:ERR\s+)?(?:(?:QUICK_ACCESS_[A-Z0-9_]+|HARDWARE_CONTEXT):\s*)+/, "") : "";
  return <div style={{ background: tokens.colors.red_soft, border: `1px solid ${tokens.colors.red}`, borderRadius: 6, color: tokens.colors.red, fontSize: 13, lineHeight: 1.35, marginBottom: 7, overflowWrap: "anywhere", padding: "6px 8px" }}>
    <b>{view.title}</b> · <span style={{ fontFamily: "monospace" }}>{view.code}</span>
    {said ? <div style={{ color: tokens.colors.muted, marginTop: 3 }}>{said}</div> : null}
    <div style={{ color: tokens.colors.muted, marginTop: 3 }}>{view.hint}</div>
  </div>;
}

function InlineConfirm({ message, confirmLabel, disabled, danger, confirm, cancel }: {
  message: string; confirmLabel: string; disabled: boolean; danger?: boolean; confirm: () => void; cancel: () => void;
}) {
  return <Focusable className="bc250-callout" flow-children="down" onCancel={(event) => {
    event.preventDefault();
    event.stopPropagation();
    cancel();
  }}>
    <p className="bc250-note" role="status">{message}</p>
    <ActionRow>
      <Action label={text.cancel} disabled={false} focusOnMount onActivate={cancel} />
      <Action label={confirmLabel} primary danger={danger} disabled={disabled} onActivate={confirm} />
    </ActionRow>
  </Focusable>;
}

// The installed governor's service, under the frequency controls it serves.
// Every change is confirmed first and read back by the root helper, which
// picks the unit itself and refuses while both governors run.
function GovernorServiceRow({ state, busy, execute }: {
  state: Status; busy: boolean;
  execute: (title: string, operation: () => Promise<Result>, kind?: DraftKind) => Promise<void>;
}) {
  const target = state.gpu_service_target ?? "";
  const name = target === "oberon" ? "Oberon" : target === "cyan" ? "Cyan Skillfish" : "";
  const installed = Boolean(state.gpu_service_installed && target);
  const running = Boolean(state.gpu_service_active);
  const atBoot = Boolean(state.gpu_service_enabled);
  const conflict = Boolean(state.gpu_service_conflict);
  const [review, setReview] = useState<{ enable: boolean; target: string } | null>(null);
  const pending = review?.target === target ? review.enable : null;
  const mayEnable = installed && !conflict && !(running && atBoot);
  const mayDisable = installed && !conflict && (running || atBoot);
  const mayRestart = installed && !conflict;
  const confirmAction = () => {
    if (pending === null) return;
    setReview(null);
    void execute(`GPU · ${text.governorService}`, () => setGpuGovernorService(pending), "gpu");
  };
  return <section>
    <SectionTitle title={text.governorService} />
    <ActionRow>
      <Action label={text.enableService} disabled={busy || !mayEnable} onActivate={() => setReview({ enable: true, target })} />
      <Action label={text.disableService} disabled={busy || !mayDisable} onActivate={() => setReview({ enable: false, target })} />
      <Action label={text.restartService} fullWidth disabled={busy || !mayRestart} onActivate={() => void execute(`GPU · ${text.restartService}`, restartGpuGovernorService, "gpu")} />
    </ActionRow>
    {pending === null ? null : <InlineConfirm
      message={(pending ? text.enableServiceHint : text.disableServiceHint).replace("{name}", name)}
      confirmLabel={pending ? text.enableService : text.disableService}
      disabled={busy || !(pending ? mayEnable : mayDisable)} danger={!pending}
      confirm={confirmAction} cancel={() => setReview(null)}
    />}
  </section>;
}

// Cyan's commented TOML points above 2000 MHz, as the switch it is. It sits at
// the top of "More frequencies", next to the points it unlocks. It asks first,
// and a cancelled question puts the switch back where the file is.
function HighPointsSwitch({ state, busy, execute }: {
  state: Status; busy: boolean;
  execute: (title: string, operation: () => Promise<Result>, kind?: DraftKind) => Promise<void>;
}) {
  const cyanActive = state.gpu_governor === "cyan";
  const enabled = (state.gpu_safe_point_ceilings ?? []).length > 0;
  const [revision, setRevision] = useState(0);
  const request = (next: boolean) => {
    if (next === enabled) return;
    showModal(<ConfirmModal
      strTitle={next ? text.enableHighPoints : text.disableHighPoints}
      strDescription={text.highFrequencyPointsHint}
      strOKButtonText={next ? text.enableHighPoints : text.disableHighPoints}
      bDestructiveWarning={next}
      onOK={() => void execute(text.highFrequencyPoints, () => setGpuHighFrequencyPoints(next), "gpu")}
      onCancel={() => setRevision((value) => value + 1)}
    />);
  };
  return <SwitchRow key={`${revision}-${enabled}`} label={text.unlockFrequencies} description={cyanActive ? text.highFrequencyPoints : text.highFrequencyCyanOnly} checked={enabled} danger disabled={busy || !cyanActive} onChange={request} />;
}



function CompactSlider({ label, value, suffix, min, max, step, disabled, onChange }: {
  label: string; value: number; suffix: string; min: number; max: number; step: number; disabled: boolean; onChange: (value: number) => void;
}) {
  return <div className="bc250-slider">
    <div style={{ alignItems: "baseline", display: "flex", justifyContent: "space-between", marginBottom: -2 }}><span style={{ color: tokens.colors.subtle, fontSize: 13 }}>{label}</span><b style={{ color: tokens.colors.text, fontSize: 13 }}>{value}{suffix}</b></div>
    <SliderField label="" layout="below" childrenContainerWidth="max" bottomSeparator="none" highlightOnFocus value={value} min={min} max={max} step={step} minimumDpadGranularity={step} validValues="steps" showValue={false} disabled={disabled} onChange={onChange} />
  </div>;
}

// Coefficients come from the shared contract, with the floor this copy used
// to drop: below it the upstream fit is not meaningful, and reporting a
// confident number there was a second disagreement with the Desktop.
type CpuVidModel = { square: number; p_base: number; p_scale: number; q_base: number; q_scale: number; floor_mhz: number };
function estimateCpuVid(frequency: number, scale: number, model?: CpuVidModel) {
  if (!model) return null;
  if (frequency < model.floor_mhz) return null;
  const p = model.p_base + scale * model.p_scale;
  const q = model.q_base + scale * model.q_scale;
  return Math.round(model.square * frequency * frequency + p * frequency + q);
}

function CuMatrix({ live, driver, draft, disabled, change, minimum }: { live: number[]; driver: number[]; draft: number[]; disabled: boolean; change: (masks: number[]) => void; minimum: () => void }) {
  const active = countWgps(draft);
  const cells = cuRows.flatMap((rowName, row) => [0, 1, 2, 3, 4].map((wgp) => {
    const selected = Boolean(draft[row] & (1 << wgp)); const routed = Boolean(live[row] & (1 << wgp)); const inDriver = Boolean(driver[row] & (1 << wgp)); const pending = selected !== routed;
    const token = selected ? inDriver ? "D+" : "S+" : inDriver ? "D!" : "—";
    const color = pending ? tokens.colors.amber : selected ? inDriver ? tokens.colors.green : tokens.colors.cyan : inDriver ? tokens.colors.red : tokens.colors.disabled_text;
    const background = pending ? tokens.colors.amber_soft : selected ? inDriver ? tokens.colors.green_soft : tokens.colors.cyan_soft : inDriver ? tokens.colors.red_soft : tokens.colors.panel_raised;
    return <PadButton key={`${rowName}-${wgp}`} label={`${rowName} WGP ${wgp} ${token}`} disabled={disabled} preferredFocus={row === 0 && wgp === 0}
      onActivate={() => { if (selected && active <= 12) { minimum(); return; } const next = draft.slice(); next[row] = selected ? next[row] & ~(1 << wgp) : next[row] | (1 << wgp); change(next); }}
      style={{ alignItems: "center", background, border: `1px solid ${pending ? tokens.colors.amber : tokens.colors.border}`, color, display: "flex", flexDirection: "column", fontSize: 13, fontWeight: 700, height: 30, justifyContent: "center", lineHeight: 1, minWidth: 0, padding: 0, width: "100%" }}>
      <span style={{ color: tokens.colors.muted, fontSize: 13, opacity: .72 }}>{row}.{wgp}</span><span style={{ color, marginTop: 2 }}>{token}</span>
    </PadButton>;
  }));
  return <><Focusable flow-children="grid" navEntryPreferPosition={NavEntryPositionPreferences.PREFERRED_CHILD} style={{ boxSizing: "border-box", display: "grid", gap: 4, gridTemplateColumns: "repeat(5,minmax(0,1fr))", padding: 7, width: "100%" }}>{cells}</Focusable>
    <div style={{ color: tokens.colors.muted, display: "flex", fontSize: 13, gap: 8, margin: "6px 0" }}>{[[tokens.colors.green,"D+"],[tokens.colors.cyan,"S+"],[tokens.colors.amber,text.pending],[tokens.colors.red,"D!"]].map(([color,label]) => <span key={label} style={{ alignItems: "center", display: "flex", gap: 3 }}><i style={{ background: color, borderRadius: 2, height: 7, width: 7 }} />{label}</span>)}</div></>;
}

function SensorReadings({ children }: { children: ReactNode }) {
  const { settings } = useContext(SettingsContext);
  return <div className="bc250-sensor-readings" data-layout={settings.sensorLayout}>{children}</div>;
}

function MetricGrid({ tiles, status }: { tiles: { label: string; value: string }[]; status?: string }) {
  return <div style={{ marginBottom: 8 }}>
    {status ? <p className="bc250-note" role="status">{status}</p> : null}
    <SensorReadings>
      {tiles.map(({ label, value }) => <Reading key={label} label={label} value={value} />)}
    </SensorReadings>
  </div>;
}

function SensorLayoutSelector({ value, onChange }: { value: SensorLayout; onChange: (value: SensorLayout) => void }) {
  return <div className="bc250-layout-control">
    <span>{text.sensorLayout}</span>
    <SectionTabs label={text.sensorLayout} value={value} onChange={onChange} items={[
      { key: "list", label: text.layoutList }, { key: "grid", label: text.layoutGrid },
    ]} />
  </div>;
}

function UsageBar({ label, used, total, color }: { label: string; used: number | null; total: number | null; color: string }) {
  const percent = used != null && total != null && total > 0 ? Math.min(100, Math.round((used / total) * 100)) : null;
  return <div className="bc250-usage">
    <Reading label={label} value={`${formatBytes(used)} / ${formatBytes(total)}${percent == null ? "" : ` · ${percent}%`}`} />
    {percent != null ? <div className="bc250-meter" role="progressbar" aria-label={label} aria-valuenow={percent}>
      <span style={{ backgroundColor: color, width: `${percent}%` }} />
    </div> : null}
  </div>;
}

function StatusRow({ label, value, active }: { label: string; value: string; active: boolean | null }) {
  return <Reading label={label} value={value} tone={active === true ? tokens.colors.green : undefined} />;
}

type CoreEntry = { core: number; core_id?: number | null; percent: number | null; frequency_mhz: number | null };

// Logical CPUs grouped by physical core. The panel used to draw every SMT
// thread as its own "core" (12 tiles for 6 cores), and the die's two locked
// cores not at all. A core's id is its die position, so a missing id is a
// locked core.
function physicalCores(cores: CoreEntry[], slots?: number | null) {
  const known = cores.some((entry) => typeof entry.core_id === "number");
  if (!known) return cores.map((entry, index) => ({ id: index, threads: [entry] }));
  const total = Math.max(slots ?? 8, ...cores.map((entry) => (entry.core_id ?? 0) + 1));
  return Array.from({ length: total }, (_unused, id) => ({ id, threads: cores.filter((entry) => entry.core_id === id) }));
}

function CoreGrid({ cores, slots }: { cores: CoreEntry[]; slots?: number | null }) {
  if (!cores.length) return null;
  const groups = physicalCores(cores, slots);
  const active = groups.filter((group) => group.threads.length > 0).length;
  // An idle thread reports the nominal clock, not a live one: a core shows
  // the clock of its busier thread, or the lower one when both idle.
  const busiest = (threads: CoreEntry[]) => {
    const lead = threads.reduce((best, entry) => (entry.percent ?? -1) > (best?.percent ?? -1) ? entry : best, threads[0]);
    if ((lead?.percent ?? 0) >= 1) return lead;
    return threads.reduce((low, entry) => (entry.frequency_mhz ?? Infinity) < (low?.frequency_mhz ?? Infinity) ? entry : low, threads[0]);
  };
  return <div style={{ padding: "2px 0 4px" }}>
    <div style={{ color: tokens.colors.subtle, fontSize: 13, marginBottom: 4 }}>{text.cpuCoresSummary.replace("{active}", String(active)).replace("{total}", String(groups.length)).replace("{threads}", String(cores.length))}</div>
    <SensorReadings>
      {groups.map((group) => {
        const locked = !group.threads.length;
        const lead = locked ? undefined : busiest(group.threads);
        const usage = group.threads.filter((entry) => entry.percent != null);
        const load = usage.length ? Math.round(usage.reduce((sum, entry) => sum + (entry.percent ?? 0), 0) / usage.length) : null;
        const clock = lead?.frequency_mhz != null ? `${(lead.frequency_mhz / 1000).toFixed(2)} GHz` : "—";
        const value = locked ? text.cpuCoreLocked : `${clock} · ${load == null ? "—" : `${load}%`}`;
        const tone = !locked && load != null && load >= 85 ? tokens.colors.red : !locked && load != null && load >= 60 ? tokens.colors.amber : tokens.colors.text;
        return <Reading key={group.id} label={`Core ${group.id + 1}`} value={value} tone={locked ? tokens.colors.subtle : tone} />;
      })}
    </SensorReadings>
  </div>;
}

type MonitorSection = "cpu" | "gpu" | "all";



function Gddr6Switch() {
  const { gddr6 } = useContext(SettingsContext);
  return <div style={{ margin: "2px 0 6px" }}><SwitchRow label={text.memoryMonitoring} description={gddr6.live ? text.panelMinutesLeft.replace("{minutes}", String(gddr6.minutesLeft)) : undefined} checked={gddr6.live} onChange={gddr6.setLive} /></div>;
}

// The switch sits OUTSIDE any ScrollStop: a ScrollStop is a Focusable with a
// no-op activate, and wrapped in one the controller landed on it and swallowed
// A -- the switch could be selected but never toggled. Only the read-only
// temperatures below it are a scroll stop.
function resolvedCpuCores(state: Status): CoreEntry[] {
  if (state.cpu_cores?.length) return state.cpu_cores;
  const mhz = state.cpu_core_mhz ?? [];
  const usage = state.cpu_core_usage_percent ?? [];
  const count = Math.max(mhz.length, usage.length);
  if (!count) return [];
  return Array.from({ length: count }, (_, index) => ({
    core: index,
    frequency_mhz: mhz[index] ?? null,
    percent: usage[index] ?? null,
  }));
}

function Gddr6Panel({ state }: { state: Status }) {
  const panelContext = useContext(SettingsContext);
  const chips = new Map(state.gddr6_chips?.map((chip) => [chip.chip, chip.temperature_c]));
  const hasReadings = state.gddr6_display_present || chips.size > 0;
  if (!panelContext.gddr6.live && !hasReadings) {
    return <div style={{ marginBottom: 6 }}><Gddr6Switch /></div>;
  }
  return <div style={{ marginBottom: 6 }}>
    <Gddr6Switch />
    <ScrollStop>
      {!hasReadings
        ? state.gddr6_patch_failure
          ? <InlineError failure={state.gddr6_patch_failure} reason />
          : <div style={{ color: tokens.colors.subtle, fontSize: 13, margin: "0 2px 6px" }}>{state.gddr6_reason === "GDDR6_PATCH_INACTIVE" ? text.gddr6Patching : text.gddr6Unavailable}</div>
        : <>
          <MetricGrid status={state.gddr6_waiting ? text.waitingForSample : undefined} tiles={[
            { label: "AVG", value: state.gddr6_average_c != null ? `${state.gddr6_average_c.toFixed(1)} °C` : "—" },
            { label: "HOTSPOT", value: state.gddr6_hotspot_c != null ? `${state.gddr6_hotspot_c.toFixed(1)} °C` : "—" },
          ]} />
          <MetricGrid tiles={Array.from({ length: 8 }, (_, chip) => {
            const temperature = chips.get(chip);
            return { label: `Chip ${chip}`, value: temperature != null ? `${temperature.toFixed(1)} °C` : "—" };
          })} />
        </>}
    </ScrollStop>
  </div>;
}

// Give read-only groups a focus target so Steam scrolls them into view with the D-pad.
function ScrollStop({ children }: { children: ReactNode }) {
  return <Focusable tabIndex={0} onActivate={() => undefined} style={{ marginBottom: 6 }}>
    {children}
  </Focusable>;
}

function ProfileRow({ title, detail, current, disabled, preferredFocus, onActivate }: {
  title: string; detail: string; current: boolean; disabled: boolean; preferredFocus?: boolean; onActivate: () => void;
}) {
  return <ListButton label={title} detail={detail} value={current ? text.panelSelected : undefined}
    current={current} disabled={disabled} preferredFocus={preferredFocus} onActivate={onActivate} />;
}

// 500 -> "0.5", 1850 -> "1.85", 2000 -> "2": gigahertz without trailing zeros.
const ghz = (mhz: number) => String(Number((mhz / 1000).toFixed(2)));


function Drawer({ children }: { children: ReactNode }) {
  return <div className="bc250-drawer">{children}</div>;
}

function Divider() {
  return <hr style={{ border: 0, borderTop: "1px solid var(--bc250-divider)", margin: "8px 0" }} />;
}

function DisclosureRow({ label, value, open, onActivate, disabled = false, warn = false, className }: {
  label: string; value?: string; open: boolean; onActivate: () => void; disabled?: boolean; warn?: boolean; className?: string;
}) {
  return <ListButton label={label} value={value} className={["bc250-disclosure-button", className].filter(Boolean).join(" ")}
    warning={warn} expanded={open} disabled={disabled} onActivate={onActivate} />;
}

const VOLTAGE_LEVELS = [0, 1, 2, 3] as const;
const VOLTAGE_STEP_MV = 5;
const VOLTAGE_MAX_ABOVE_DEFAULT_MV = 60;

// The desktop's "Cyan kernel compatibility", for the same reason it is there:
// on a kernel without the BC-250 patches the way Cyan reads GPU usage decides
// whether it keeps answering. The "process" reading walks every open file of
// every program, so with a game open Cyan stops answering and the range, the
// high points and the voltage lab stop working with it. Switching to
// busy-flag from here is how it recovers without leaving Game Mode.
const COMPAT_SET_METHODS = ["smu", "kernel"] as const;
const COMPAT_USAGE_METHODS = ["busy-flag", "process", "kernel"] as const;
const COMPAT_TEMP_READ_METHODS = ["drm", "sysfs"] as const;

function CyanCompatibility({ state, busy, execute }: { state: Status; busy: boolean; execute: (title: string, operation: () => Promise<Result>, kind?: DraftKind) => Promise<void> }) {
  const current = state.gpu_compatibility ?? null;
  const [open, setOpen] = useState(false);
  const [draft, setDraft] = useState<GpuCompatibility | null>(null);
  const [reviewedSignature, setReviewedSignature] = useState<string | null>(null);
  const keyOf = (value: GpuCompatibility) => `${value.set_method}:${value.usage_method}:${value.fix_metrics}:${value.fix_frequency}:${value.temp_read}`;
  const signature = current ? keyOf(current) : "";
  useEffect(() => { setDraft(null); }, [signature]);
  if (state.gpu_governor === "oberon" || !current) return null;
  const value = draft ?? current;
  const changed = keyOf(value) !== signature;
  // Editable while Cyan is stopped, as on the desktop: a "kernel" choice this
  // kernel cannot serve is exactly what stops Cyan, so requiring it to run
  // made that choice impossible to undo from Game Mode.
  const cyanActive = state.gpu_governor !== "conflict" && state.gpu_service_target === "cyan" && Boolean(state.gpu_service_installed);
  const cyanRunningNow = state.gpu_governor === "cyan";
  const choose = (patch: Partial<GpuCompatibility>) => {
    setReviewedSignature(null);
    setDraft({ ...value, ...patch });
  };
  const confirming = reviewedSignature === `${signature}/${keyOf(value)}`;
  const apply = () => {
    setReviewedSignature(null);
    void execute(`GPU · ${text.compatTitle}`, () => applyGpuCompatibility(value.set_method, value.usage_method, value.fix_metrics, value.fix_frequency, value.temp_read), "gpu");
  };
  return <Focusable flow-children="down" onCancel={open ? (event) => {
    event.preventDefault();
    event.stopPropagation();
    setReviewedSignature(null);
    setOpen(false);
  } : undefined}>
    <DisclosureRow label={text.compatTitle} value={`${current.set_method === "smu" ? "SMU" : "Kernel"} · ${current.usage_method}`} open={open} warn={current.usage_method === "process"} onActivate={() => { setReviewedSignature(null); setOpen(!open); }} />
    {open ? <Drawer>
      {!cyanActive ? <div style={{ color: tokens.colors.amber, fontSize: 13, margin: "0 2px 6px" }}>{text.compatNeedsCyan}</div> : null}
      {cyanActive && !cyanRunningNow ? <div style={{ color: tokens.colors.amber, fontSize: 13, margin: "0 2px 6px" }}>{text.compatStaged}</div> : null}
      <Choice label={text.compatSetMethod} disabled={busy || !cyanActive} value={value.set_method} onChange={(method) => choose({ set_method: method as GpuCompatibility["set_method"] })}
        options={COMPAT_SET_METHODS.map((method) => ({ key: method, label: method === "smu" ? "SMU" : "Kernel" }))} />
      <Choice label={text.compatUsage} disabled={busy || !cyanActive} value={value.usage_method} onChange={(method) => choose({ usage_method: method as GpuCompatibility["usage_method"] })}
        options={COMPAT_USAGE_METHODS.map((method) => ({ key: method, label: method }))} />
      <Choice label={text.compatTemperature} disabled={busy || !cyanActive} value={value.temp_read} onChange={(method) => choose({ temp_read: method as GpuCompatibility["temp_read"] })}
        options={COMPAT_TEMP_READ_METHODS.map((method) => ({ key: method, label: method === "drm" ? "DRM" : "sysfs" }))} />
      {value.usage_method === "process" ? <div style={{ color: tokens.colors.amber, fontSize: 13, lineHeight: 1.35, margin: "-2px 2px 6px" }}>{text.compatProcessWarning}</div> : null}
      <Divider />
      <SwitchRow label={text.compatFixMetrics} checked={value.fix_metrics} disabled={busy || !cyanActive} onChange={(checked) => choose({ fix_metrics: checked })} />
      <SwitchRow label={text.compatFixFrequency} checked={value.fix_frequency} disabled={busy || !cyanActive} onChange={(checked) => choose({ fix_frequency: checked })} />
      <div style={{ color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.35, margin: "2px 8px 8px" }}>{text.compatHint}</div>
      {confirming ? <InlineConfirm message={text.compatConfirm} confirmLabel={text.compatApply}
        disabled={busy || !cyanActive || !changed} confirm={apply} cancel={() => setReviewedSignature(null)} />
      : <ActionRow marginBottom={2}>
        <Action label={text.compatApply} primary disabled={busy || !cyanActive || !changed}
          onActivate={() => setReviewedSignature(`${signature}/${keyOf(value)}`)} />
        <Action label={text.voltageDiscard} disabled={busy || !changed} onActivate={() => setDraft(null)} />
      </ActionRow>}
    </Drawer> : null}
  </Focusable>;
}

// The desktop voltage drawer, cut down to what a controller can do safely:
// the governor curve or +10/+20/+30 mV on the points from 2000 MHz up, and a
// per-point nudge in 5 mV steps that can never go below the governor value
// or more than 60 mV above it. The helper re-checks every bound.
function VoltageLab({ state, busy, execute }: { state: Status; busy: boolean; execute: (title: string, operation: () => Promise<Result>, kind?: DraftKind) => Promise<void> }) {
  const accent = ACCENT_SWATCHES[useContext(SettingsContext).settings.accent];
  const [open, setOpen] = useState(false);
  const points = (state.gpu_voltage_points ?? []).filter((point) => point.frequency >= 2000);
  const [draft, setDraft] = useState<Record<number, number>>({});
  const signature = points.map((point) => `${point.frequency}:${point.voltage}`).join(",");
  useEffect(() => { setDraft({}); }, [signature]);
  const cyanRunning = state.gpu_governor === "cyan" && Boolean(state.gpu_service_active ?? state.cyan_active);
  const level = state.gpu_voltage_level;
  const levelLabel = level == null ? text.voltageCustom : level === 0 ? text.voltageGovernor : `+${level * 10} mV`;
  if (state.gpu_governor === "oberon") return null;
  const valueOf = (point: VoltagePoint) => draft[point.frequency] ?? point.voltage;
  const floorOf = (point: VoltagePoint) => point.default || point.voltage;
  const nudge = (point: VoltagePoint, delta: number) => {
    const index = points.indexOf(point);
    const below = index > 0 ? valueOf(points[index - 1]) : 0;
    const above = index < points.length - 1 ? valueOf(points[index + 1]) : 1210;
    const next = Math.max(floorOf(point), below, Math.min(floorOf(point) + VOLTAGE_MAX_ABOVE_DEFAULT_MV, above, valueOf(point) + delta));
    setDraft({ ...draft, [point.frequency]: next });
  };
  const changed = points.filter((point) => valueOf(point) !== point.voltage);
  const confirmLevel = (value: number) => showModal(<ConfirmModal
    strTitle={text.voltageLab}
    strDescription={text.voltageConfirm}
    strOKButtonText={value === 0 ? text.voltageGovernor : `+${value * 10} mV`}
    onOK={() => void execute(`GPU · ${text.voltageLab}`, () => applyGpuVoltageLevel(value), "gpu")} />);
  const confirmPoints = () => showModal(<ConfirmModal
    strTitle={text.voltageLab}
    strDescription={text.voltageConfirm}
    strOKButtonText={text.voltageApplyPoints}
    onOK={() => void execute(`GPU · ${text.voltageLab}`, () => applyGpuVoltagePoints(changed.map((point) => ({ frequency: point.frequency, voltage: valueOf(point) }))), "gpu")} />);
  return <Focusable flow-children="down" onCancel={open ? (event) => {
    event.preventDefault();
    event.stopPropagation();
    setOpen(false);
  } : undefined}>
    <DisclosureRow label={text.voltageLab} value={points.length ? levelLabel : text.unavailable} open={open} disabled={!points.length} onActivate={() => setOpen(!open)} />
    {open ? <Drawer>
      {!cyanRunning ? <div style={{ color: tokens.colors.amber, fontSize: 13, margin: "0 2px 6px" }}>{text.voltageNeedsCyan}</div> : null}
      <Choice label={text.voltageLab} disabled={busy || !cyanRunning} value={level == null ? null : String(level)} onChange={(key) => { if (Number(key) !== level) confirmLevel(Number(key)); }}
        options={VOLTAGE_LEVELS.map((value) => ({ key: String(value), label: value === 0 ? text.voltageGovernor : `+${value * 10} mV` }))} />
      <div style={{ padding: "2px 8px" }}>
        <Focusable flow-children="down">
          {points.map((point, index) => {
            const value = valueOf(point);
            const moved = value !== point.voltage;
            const below = index > 0 ? valueOf(points[index - 1]) : 0;
            const above = index < points.length - 1 ? valueOf(points[index + 1]) : 1210;
            return <Focusable key={point.frequency} flow-children="row" style={{ alignItems: "center", borderTop: index ? `1px solid ${tokens.colors.border_soft}` : "none", display: "grid", gap: 6, gridTemplateColumns: "minmax(0, 1fr) 32px max-content 32px", padding: "5px 0" }}>
              <span style={{ color: tokens.colors.muted, fontSize: 13, fontWeight: 650 }}>{ghz(point.frequency)} GHz</span>
              <PadButton label="-5 mV" disabled={busy || !cyanRunning || value <= Math.max(floorOf(point), below)} onActivate={() => nudge(point, -VOLTAGE_STEP_MV)} className="bc250-nudge">−</PadButton>
              <span style={{ color: moved ? accent.focus : tokens.colors.text, fontSize: 13, fontWeight: 650, textAlign: "center" }}>{value} mV</span>
              <PadButton label="+5 mV" disabled={busy || !cyanRunning || value >= Math.min(floorOf(point) + VOLTAGE_MAX_ABOVE_DEFAULT_MV, above)} onActivate={() => nudge(point, VOLTAGE_STEP_MV)} className="bc250-nudge">+</PadButton>
            </Focusable>;
          })}
        </Focusable>
      </div>
      <ActionRow marginBottom={2}><Action label={text.voltageApplyPoints} primary disabled={busy || !cyanRunning || !changed.length} onActivate={confirmPoints} /><Action label={text.voltageDiscard} disabled={busy || !changed.length} onActivate={() => setDraft({})} /></ActionRow>
    </Drawer> : null}
  </Focusable>;
}

// Desktop defaults arrive with an English name, built in or exported with the
// card's name left untouched; show them in the panel's language.
const SHIPPED_CPU_NAMES: Record<string, string> = { board_average: "Average board", mid_point: "Mid point", safe_maximum: "Safe maximum" };
const cpuPresetName = (preset: CpuPreset) => preset.default || SHIPPED_CPU_NAMES[preset.key] === preset.name ? ({ board_average: text.cpuPresetBoardAverage, mid_point: text.cpuPresetMidPoint, safe_maximum: text.cpuPresetSafeMaximum } as Record<string, string>)[preset.key] ?? preset.name : preset.name;

// Monitoring › CPU: what a CPU run is doing while it runs, then the result on top.
// The player is not moved here; the run's progress is also in the CPU settings.
function cpuRunNotice(state: Status, cpuRun: { target: number; elapsed: number } | null | undefined) {
  const box: CSSProperties = { alignItems: "center", background: tokens.colors.green_soft, border: `1px solid ${tokens.colors.green}`, borderRadius: 6, display: "flex", fontSize: 13, gap: 6, justifyContent: "space-between", marginBottom: 7, padding: "6px 8px" };
  if (cpuRun) return <div role="status" aria-live="polite" style={box}><span style={{ color: tokens.colors.green, lineHeight: 1.35 }}>{text.cpuMonitorApplying.replace("{target}", String(cpuRun.target))}</span><b style={{ color: tokens.colors.green, whiteSpace: "nowrap" }}>{cpuRun.elapsed}s</b></div>;
  const detected = state.cpu_detected_profile;
  if (!detected?.ready) return null;
  const active = state.cpu_active_profile ?? detected.active_profile;
  const frequency = active?.frequency ?? detected.frequency;
  const scale = active?.scale ?? detected.scale;
  return <div style={box}><span style={{ color: tokens.colors.subtle }}>{text.cpuDetected}</span><b style={{ color: tokens.colors.green }}>{`${frequency} MHz · scale ${scale}`}</b></div>;
}

// The live voltage and the overclock's estimated VID are separate readings.
function heatTone(celsius: number | null | undefined, normal: string = tokens.colors.green) {
  if (celsius == null) return tokens.colors.text;
  return celsius >= 85 ? tokens.colors.red : celsius >= 75 ? tokens.colors.amber : normal;
}

function ChipOverview({ mhz, celsius, usage, millivolts }: { mhz: number | null | undefined; celsius: number | null | undefined; usage: number | null | undefined; millivolts: number | null | undefined }) {
  return <SensorReadings>
    <Reading label={text.cpuNow} value={mhz == null ? "—" : `${(mhz / 1000).toFixed(2)} GHz`} />
    <Reading label={text.cpuTemperature} value={celsius == null ? "—" : `${celsius.toFixed(1)} °C`}
      tone={heatTone(celsius, tokens.colors.text)} />
    <Reading label={text.usage} value={usage == null ? "—" : `${usage}%`} />
    <Reading label={text.gpuVoltage} value={millivolts == null ? "—" : `${millivolts} mV`} />
  </SensorReadings>;
}

function CpuOverview({ state }: { state: Status }) {
  return <ChipOverview mhz={state.cpu_frequency_mhz} celsius={state.cpu_temperature_c} usage={state.cpu_usage_percent} millivolts={state.cpu_voltage_mv} />;
}

function DetailSection({ title, status, statusOn, rows, children }: { title: string; status?: string; statusOn?: boolean; rows: [string, string][]; children?: ReactNode }) {
  return <div>
    <SectionTitle title={title} trailing={status ? <small style={{ color: statusOn ? tokens.colors.green : undefined }}>{status}</small> : undefined} />
    <SensorReadings>{rows.map(([name, value]) => <Reading key={name} label={name} value={value} />)}</SensorReadings>
    {children}
  </div>;
}

function CpuOcCard({ state }: { state: Status }) {
  const active = state.cpu_active_profile ?? state.cpu_detected_profile?.active_profile;
  const mode = !active ? "—" : active.mode === "manual" ? text.cpuManual : active.mode === "boot" ? text.cpuModeBoot : text.automatic;
  const rows: [string, string][] = [
    [text.mode, mode],
    ["OC", active ? `${active.frequency} MHz` : "—"],
    [active?.mode === "manual" ? text.cpuScale : text.cpuEstimatedVid, !active ? "—" : active.mode === "manual" ? String(active.scale) : `${active.estimated_vid} mV`],
    // "persistable" only means it may be installed; the boot service decides.
    [text.cpuOnBoot, state.cpu_service_enabled === true ? text.enabled : text.disabled],
    [text.cpuThermalLimit, `${active?.temperature ?? state.cpu_tuning_temperature ?? "—"} °C`],
  ];
  return <DetailSection title={text.cpuOcTitle} status={active ? text.enabled : text.disabled} statusOn={Boolean(active)} rows={rows} />;
}

// A missing or unavailable sensor gets one line instead of four empty rows.
function RailVrm({ state, label, tiles }: { state: Status; label: string; tiles: { label: string; value: string }[] }) {
  if (state.vrm_display_present) return <MetricGrid tiles={tiles} status={state.vrm_waiting ? text.waitingForSample : undefined} />;
  return <Reading label={label} value={text.vrmUnavailable} />;
}

function AceReading({ state }: { state: Status }) {
  const game = useRunningGame();
  const percent = state.ace_busy_percent;
  const process = (percent ?? 0) > 0 ? game?.name || state.ace_process : "";
  const value = !state.ace_available ? "—"
    : percent == null ? text.aceMeasuring
    : `${percent}%${process ? ` · ${process}` : ""}`;
  return <Reading label={text.aceInUse} value={value} />;
}

// How many hangs the kernel log shows this boot: a full reset is the one that
// loses the VRAM; without one, the ring timeouts and failed ring resets.
const resetCount = (resets?: GpuResets | null) => resets ? (resets.full_resets || resets.ring_timeouts + resets.ring_resets_failed) : 0;

function resetsText(resets?: GpuResets | null): string {
  if (!resets) return "—";
  return resetCount(resets) ? resets.label : text.gpuResetsNone;
}

// Shown only after a hang, in the amber reserved for "needs attention".
function GpuResetNotice({ state }: { state: Status }) {
  const resets = state.gpu_resets;
  const count = resetCount(resets);
  if (!resets || !count) return null;
  return <div title={`${text.gpuResetsHint}\n${resets.label}`} style={{ alignItems: "center", background: tokens.colors.amber_soft, borderRadius: 6, color: tokens.colors.amber, display: "flex", fontSize: 13, gap: 8, justifyContent: "space-between", marginBottom: 8, padding: "6px 10px" }}>
    <span>{text.gpuResets}</span>
    <b>{count}</b>
  </div>;
}

function GpuMemoryBars({ state }: { state: Status }) {
  const accent = useAccent();
  const mib = 1024 * 1024;
  return <div style={{ paddingTop: 4 }}>
    <UsageBar label="VRAM" used={state.gpu_vram_used_mib != null ? state.gpu_vram_used_mib * mib : null} total={state.gpu_vram_total_mib != null ? state.gpu_vram_total_mib * mib : null} color={accent.focus} />
    <UsageBar label="GTT" used={state.gpu_gtt_used_mib != null ? state.gpu_gtt_used_mib * mib : null} total={state.gpu_gtt_total_mib != null ? state.gpu_gtt_total_mib * mib : null} color={tokens.colors.cyan} />
  </div>;
}

function GpuDetails({ state }: { state: Status }) {
  const [open, setOpen] = useState(false);
  const mhz = (value: number | null | undefined) => value != null ? `${value} MHz` : "—";
  const range = (pair: [number, number] | null | undefined) => pair ? `${pair[0]}–${pair[1]} MHz` : "—";
  const rows: [string, string][] = [
    [text.governor, state.gpu_governor_label || "—"],
    [text.gpuActiveRange, range(state.gpu_range)],
    [text.gpuValidatedRange, range(state.gpu_allowed_range)],
    ["CU", state.cu_active_cus != null && state.cu_total_cus != null ? `${state.cu_active_cus} / ${state.cu_total_cus}` : "—"],
    [text.gpuMemoryClock, mhz(state.gpu_memory_clock_mhz)],
    [text.gpuSocClock, mhz(state.gpu_soc_clock_mhz)],
    [text.gpuFabricClock, mhz(state.gpu_fabric_clock_mhz)],
    ["PCIe", state.gpu_pcie_link || "—"],
    ["VBIOS", state.gpu_vbios_version || "—"],
    [text.gpuResets, resetsText(state.gpu_resets)],
  ];
  return <Focusable flow-children="down" onCancel={open ? (event) => {
    event.preventDefault();
    event.stopPropagation();
    setOpen(false);
  } : undefined}>
    <DisclosureRow label={text.gpuDetails} value={state.gpu_governor_label || undefined} open={open} onActivate={() => setOpen(!open)} />
    {open ? <Drawer>
      <SensorReadings>{rows.map(([label, value]) => <Reading key={label} label={label} value={value} />)}</SensorReadings>
    </Drawer> : null}
  </Focusable>;
}

function GpuOverview({ state }: { state: Status }) {
  return <ChipOverview mhz={state.gpu_core_mhz} celsius={state.gpu_temperature_c} usage={state.gpu_busy_percent} millivolts={state.gpu_voltage_mv} />;
}

function FanReadings({ state, showCurves = false }: { state: Status; showCurves?: boolean }) {
  const [expanded, setExpanded] = useState<number | null>(null);
  const options = fanReadings(state);
  const presets = state.fan_profiles ?? [];
  const rows = fanChannels.map((channel) => {
    const option = options.find((item) => item.channel === channel);
    const fault = fanFault(option);
    const policyPreset = option?.policy_preset === "maximum" ? "boost" : option?.policy_preset;
    const mode = option ? fanModeText(option) : text.unavailable;
    const configured = policyPreset ? presetLabel(policyPreset, presets) : mode;
    const curve = option?.policy_points != null && option.policy_points > 0
      ? text.fanCurvePoints.replace("{count}", String(option.policy_points)) : undefined;
    const reading = option?.available
      ? [option.percent != null ? `${option.percent}%` : null, option.rpm != null ? `${option.rpm} RPM` : null].filter(Boolean).join(" · ")
      : option?.rpm != null ? `${option.rpm} RPM` : "";
    const title = state.fan_channel_labels?.[String(channel)] || fanTitle(channel, option);
    const description = option?.available ? [
      option.header, state.system_fan_policy ? configured : option.mode === "manual" ? text.fanModeFixed
        : option.mode === "automatic" ? text.fanModeFirmware : undefined,
      state.system_fan_policy && option.policy_percent != null ? `${option.policy_percent}%` : null,
      state.system_fan_policy ? curve : null,
    ].filter(Boolean).join(" · ") : undefined;
    const curves = showCurves ? option?.policy_curves ?? [] : [];
    return <div className="bc250-fan-channel" key={channel}>
      {curves.length ? <ListButton label={title} detail={description} value={reading || "—"} expanded={expanded === channel}
        onActivate={() => setExpanded(expanded === channel ? null : channel)} />
      : <>
        <Reading label={title} value={reading || "—"} />
        {description ? <p className="bc250-note">{description}</p> : null}
      </>}
      {fault ? <p className="bc250-note" role="status" style={{ color: tokens.colors.red }}>{fault}</p> : null}
      {curves.length && expanded === channel ? <Drawer>
        {curves.map(({ source, points }, index) => <ScrollStop key={index}>
          <p className="bc250-note">{source === "hottest" ? text.fanHottest : source === "board" ? text.board : source.toUpperCase()}</p>
          {points.map(([temp, speed]) => <Reading key={temp} label={`${temp} °C`} value={`${speed}%`} />)}
        </ScrollStop>)}
      </Drawer> : null}
    </div>;
  });
  return <section>
    <SectionTitle title={text.fanPwmChannel} />
    {showCurves ? rows : <SensorReadings>{rows}</SensorReadings>}
  </section>;
}

function BoardReadings({ state }: { state: Status }) {
  const rows: [string, number | null | undefined][] = [
    [text.board, state.board_temperature_c],
    ["M.2", state.nvme_temperature_c],
    ["M.2 hotspot", state.nvme_hotspot_temperature_c],
    ["VRM MOS", state.vrm_mos_temperature_c],
  ];
  return <div>
    <SectionTitle title={text.board} />
    <SensorReadings>{rows.map(([label, temperature]) => <Reading key={label} label={label}
      value={temperature == null ? "—" : `${temperature.toFixed(1)} °C`}
      tone={heatTone(temperature, tokens.colors.text)} />)}</SensorReadings>
  </div>;
}

function SystemMemoryReadings({ state }: { state: Status }) {
  const ramTotal = state.memory_ram_total_bytes ?? null;
  const ramAvailable = state.memory_ram_available_bytes ?? null;
  const ramUsed = ramTotal != null && ramAvailable != null ? Math.max(0, ramTotal - ramAvailable) : null;
  const swapTotal = state.memory_swap_total_bytes ?? null;
  const swapFree = state.memory_swap_free_bytes ?? null;
  const swapUsed = swapTotal != null && swapFree != null ? Math.max(0, swapTotal - swapFree) : null;
  const compression = state.memory_zswap_enabled == null ? "—" : state.memory_zswap_enabled ? text.enabled : text.disabled;
  return <div>
    <SectionTitle title="RAM / Swap" />
    <UsageBar label="RAM" used={ramUsed} total={ramTotal} color={tokens.colors.green} />
    <UsageBar label="Swap" used={swapUsed} total={swapTotal} color={tokens.colors.amber} />
    <UsageBar label={text.storage} used={state.storage_used_bytes ?? null} total={state.storage_total_bytes ?? null} color={tokens.colors.blue} />
    <SensorReadings>
      <Reading label={text.memoryFree} value={formatBytes(ramAvailable)} />
      <Reading label="zram" value={formatBytes(state.memory_zram_total_bytes)} />
      <Reading label="zswap" value={compression} />
    </SensorReadings>
  </div>;
}

function CollapsibleSection({ label, value, open, onToggle, children }: {
  label: string; value?: string; open: boolean; onToggle: () => void; children: ReactNode;
}) {
  return <Focusable flow-children="down" onCancel={open ? (event) => {
    event.preventDefault();
    event.stopPropagation();
    onToggle();
  } : undefined}>
    <DisclosureRow label={label} value={value} open={open} onActivate={onToggle} />
    {open ? <Drawer>{children}</Drawer> : null}
  </Focusable>;
}

function matchesSensorFilter(sensor: KernelSensor, filter: MonitorSection): boolean {
  if (filter === "all") return true;
  const hay = `${sensor.group} ${sensor.device}`.toLowerCase();
  if (filter === "cpu") return hay.includes("cpu") || hay.includes("bc-250") || hay.includes("k10temp") || hay.includes("zen");
  return hay.includes("gpu") || hay.includes("amdgpu") || hay.includes("skillfish") || hay.includes("cyan") || hay.includes("vram");
}

function SensorInventoryPanel({ interval, filter }: { interval: number; filter: MonitorSection }) {
  const [devices, setDevices] = useState<KernelSensor[]>([]);
  const [error, setError] = useState("");
  const [device, setDevice] = useState<string | null>(null);
  useEffect(() => {
    let current = true;
    let pending = false;
    const sample = async () => {
      if (pending) return;
      pending = true;
      try {
        const result = await withTimeout(getSensorInventory(), STATUS_TIMEOUT_MS);
        if (!current) return;
        if (result.ok === false) setError(failureLine(result));
        else {
          setDevices(result.sensors ?? []);
          setError("");
        }
      } catch (failure) {
        if (current) setError(failureLine(failed(failure)));
      } finally {
        pending = false;
      }
    };
    void sample();
    const timer = globalThis.setInterval(() => void sample(), interval);
    return () => { current = false; globalThis.clearInterval(timer); };
  }, [interval]);
  const groups = new Map<string, KernelSensor[]>();
  for (const sensor of devices) {
    if (!matchesSensorFilter(sensor, filter)) continue;
    const key = `${sensor.group}/${sensor.device}`;
    const group = groups.get(key);
    if (group) group.push(sensor);
    else groups.set(key, [sensor]);
  }
  if (!groups.size && !error) return null;
  return <Focusable flow-children="down" onCancel={device ? (event) => {
    event.preventDefault();
    event.stopPropagation();
    setDevice(null);
  } : undefined}>
    {error ? <p className="bc250-note" role="status">{error}</p> : null}
    {[...groups.entries()].map(([key, rows]) => <div key={key}>
      <DisclosureRow label={rows[0].device} value={String(rows.length)} open={device === key}
        onActivate={() => setDevice(device === key ? null : key)} />
      {device === key ? <Drawer>
        {Array.from({ length: Math.ceil(rows.length / 6) }, (_, index) => <ScrollStop key={index}>
          <SensorReadings>{rows.slice(index * 6, (index + 1) * 6).map((row) => <Reading key={row.key}
            label={row.fields.reduce((label, [field, value]) => label.replace(`{${field}}`, String(value)), row.label)}
            value={row.value == null ? "—" : row.unit === "B" ? formatBytes(row.value) :
              `${new Intl.NumberFormat(undefined, { maximumFractionDigits: 3 }).format(row.value)} ${row.unit}`} />)}</SensorReadings>
        </ScrollStop>)}
      </Drawer> : null}
    </div>)}
  </Focusable>;
}

function MonitorTab({ state, cpuRun, onLayoutChange }: {
  state: Status; cpuRun?: { target: number; elapsed: number } | null; onLayoutChange: (layout: SensorLayout) => void;
}) {
  const { settings } = useContext(SettingsContext);
  const [section, setSection] = useState<MonitorSection>(settings.monitorSection);
  const [openKey, setOpenKey] = useState<string | null>(() => settings.monitorSection === "gpu" ? "gpu" : settings.monitorSection === "cpu" ? "cpu" : null);
  const toggle = (key: string) => setOpenKey((current) => current === key ? null : key);
  const switchSection = (next: MonitorSection) => {
    setSection(next);
    setOpenKey(next === "gpu" ? "gpu" : next === "cpu" ? "cpu" : null);
  };
  const cpuVrmTiles = [
    { label: "VRM CPU · TEMP", value: state.vrm_cpu_temperature_c != null ? `${state.vrm_cpu_temperature_c.toFixed(1)} °C` : "—" },
    { label: `VRM CPU · ${text.gpuVoltage.toUpperCase()}`, value: state.vrm_cpu_voltage_v != null ? `${state.vrm_cpu_voltage_v.toFixed(2)} V` : "—" },
    { label: "VRM CPU · A", value: state.vrm_cpu_current_a != null ? `${state.vrm_cpu_current_a.toFixed(2)} A` : "—" },
    { label: "VRM CPU · W", value: state.vrm_cpu_power_w != null ? `${state.vrm_cpu_power_w.toFixed(1)} W` : "—" },
  ];
  const gpuVrmTiles = [
    { label: "VRM GPU · TEMP", value: state.vrm_gpu_temperature_c != null ? `${state.vrm_gpu_temperature_c.toFixed(1)} °C` : "—" },
    { label: `VRM GPU · ${text.gpuVoltage.toUpperCase()}`, value: state.vrm_gpu_voltage_v != null ? `${state.vrm_gpu_voltage_v.toFixed(2)} V` : "—" },
    { label: "VRM GPU · A", value: state.vrm_gpu_current_a != null ? `${state.vrm_gpu_current_a.toFixed(2)} A` : "—" },
    { label: "VRM GPU · W", value: state.vrm_gpu_power_w != null ? `${state.vrm_gpu_power_w.toFixed(1)} W` : "—" },
  ];
  const powerTiles = [
    { label: text.inputVoltage.toUpperCase(), value: state.vrm_input_voltage_v != null ? `${state.vrm_input_voltage_v.toFixed(2)} V` : "—" },
    { label: text.totalPower.toUpperCase(), value: state.vrm_total_power_w != null ? `${state.vrm_total_power_w.toFixed(1)} W` : "—" },
  ];
  const cpuSummary = [
    state.cpu_frequency_mhz != null ? `${(state.cpu_frequency_mhz / 1000).toFixed(2)} GHz` : null,
    state.cpu_temperature_c != null ? `${state.cpu_temperature_c.toFixed(0)}°C` : null,
  ].filter(Boolean).join(" · ") || undefined;
  const gpuSummary = [
    state.gpu_core_mhz != null ? `${(state.gpu_core_mhz / 1000).toFixed(2)} GHz` : null,
    state.gpu_temperature_c != null ? `${state.gpu_temperature_c.toFixed(0)}°C` : null,
  ].filter(Boolean).join(" · ") || undefined;
  const powerSummary = state.vrm_total_power_w != null ? `${state.vrm_total_power_w.toFixed(1)} W` : undefined;
  const cores = resolvedCpuCores(state);
  const coreGroups = physicalCores(cores, state.cpu_physical_slots);
  const activeCoreCount = coreGroups.filter((group) => group.threads.length > 0).length;
  const gddr6Summary = state.gddr6_hotspot_c != null
    ? `${state.gddr6_hotspot_c.toFixed(0)}°C`
    : state.gddr6_available ? text.enabled : undefined;
  const ramSummary = state.memory_ram_total_bytes != null && state.memory_ram_available_bytes != null
    ? `${formatBytes(Math.max(0, state.memory_ram_total_bytes - state.memory_ram_available_bytes))} / ${formatBytes(state.memory_ram_total_bytes)}`
    : undefined;

  return <>
    <SectionTitle title={text.monitoring} />
    <SectionTabs label={text.panelSensorGroup} items={MONITOR_SECTIONS} value={section} onChange={switchSection} />
    <SensorLayoutSelector value={settings.sensorLayout} onChange={onLayoutChange} />

    <Focusable flow-children="down">
      {section === "cpu" || section === "all" ? <>
        {cpuRunNotice(state, cpuRun)}
        <CollapsibleSection label="CPU" value={cpuSummary} open={openKey === "cpu"} onToggle={() => toggle("cpu")}>
          <CpuOverview state={state} />
          <CpuOcCard state={state} />
        </CollapsibleSection>
        <CollapsibleSection label="CPU Cores" value={activeCoreCount ? `${activeCoreCount} / ${coreGroups.length}` : undefined} open={openKey === "cores"} onToggle={() => toggle("cores")}>
          {cores.length
            ? <CoreGrid cores={cores} slots={state.cpu_physical_slots} />
            : <p className="bc250-note">{text.unavailable}</p>}
        </CollapsibleSection>
      </> : null}

      {section === "gpu" || section === "all" ? <>
        <CollapsibleSection label="GPU" value={gpuSummary} open={openKey === "gpu"} onToggle={() => toggle("gpu")}>
          <GpuOverview state={state} />
          <AceReading state={state} />
          <GpuResetNotice state={state} />
          <GpuMemoryBars state={state} />
        </CollapsibleSection>
        <CollapsibleSection label={text.memoryMonitoring} value={gddr6Summary} open={openKey === "gddr6"} onToggle={() => toggle("gddr6")}>
          <Gddr6Panel state={state} />
        </CollapsibleSection>
      </> : null}

      {section === "all" ? <>
        <CollapsibleSection label={text.power} value={powerSummary} open={openKey === "power"} onToggle={() => toggle("power")}>
          <RailVrm state={state} label="VRM" tiles={powerTiles} />
          <RailVrm state={state} label="VRM CPU" tiles={cpuVrmTiles} />
          <RailVrm state={state} label="VRM GPU" tiles={gpuVrmTiles} />
        </CollapsibleSection>
        <CollapsibleSection label={`${text.fans} & ${text.board}`} open={openKey === "cooling"} onToggle={() => toggle("cooling")}>
          <FanReadings state={state} />
          <BoardReadings state={state} />
        </CollapsibleSection>
        <CollapsibleSection label="RAM / Swap" value={ramSummary} open={openKey === "memory"} onToggle={() => toggle("memory")}>
          <SystemMemoryReadings state={state} />
        </CollapsibleSection>
      </> : null}

      {section === "cpu" ? (
        <CollapsibleSection label="VRM CPU" value={state.vrm_cpu_power_w != null ? `${state.vrm_cpu_power_w.toFixed(1)} W` : undefined} open={openKey === "vrm-cpu"} onToggle={() => toggle("vrm-cpu")}>
          <RailVrm state={state} label="VRM CPU" tiles={cpuVrmTiles} />
        </CollapsibleSection>
      ) : null}

      {section === "gpu" ? <>
        <CollapsibleSection label="VRM GPU" value={state.vrm_gpu_power_w != null ? `${state.vrm_gpu_power_w.toFixed(1)} W` : undefined} open={openKey === "vrm-gpu"} onToggle={() => toggle("vrm-gpu")}>
          <RailVrm state={state} label="VRM GPU" tiles={gpuVrmTiles} />
        </CollapsibleSection>
        <GpuDetails state={state} />
      </> : null}

      {section === "all" ? <GpuDetails state={state} /> : null}

      <SensorInventoryPanel interval={settings.refreshIntervalMs} filter={section} />
    </Focusable>
  </>;
}

function GpuMemoryLimit({ ttm, error, busy, execute, onState }: {
  ttm: TtmState | null; error: string | null; busy: boolean;
  execute: (title: string, operation: () => Promise<Result>, kind?: DraftKind) => Promise<void>;
  onState: (next: TtmState) => void;
}) {
  const pageSize = ttm?.page_size ?? 4096;
  const managedChoice = ttm?.managed ? String(ttmGib(ttm.managed_pages, pageSize) ?? "") : null;
  // "Kernel default" is only a choice when there is something of ours to take off.
  const restorable = Boolean(ttm?.managed || ttm?.legacy_pages != null);
  const choices = useMemo(
    () => [...(restorable ? ["default"] : []), ...(ttm?.presets_gib ?? []).map(String)],
    [restorable, ttm?.presets_gib],
  );
  // The choice is kept by value, not by position: "Kernel default" appears and
  // disappears from the front of the list as the limit is set and restored.
  const [selected, setSelected] = useState<string | null>(null);
  const choice = selected != null && choices.includes(selected)
    ? selected
    : managedChoice && choices.includes(managedChoice) ? managedChoice : choices[0] ?? null;
  const choiceLabel = (value: string | null) => value == null ? "—" : value === "default" ? text.ttmKernelDefault : `${value} GiB`;
  // amdgpu.gttsize would make a new limit do nothing: only taking ours off is allowed.
  const blockedByGttsize = ttm?.gtt_override != null && choice !== "default";
  const unchanged = choice == null || blockedByGttsize
    || (choice === "default" ? !restorable : choice === managedChoice && ttm?.legacy_pages == null);
  const note = (body: string, key: string) => <div key={key} style={{ color: tokens.colors.amber, fontSize: 13, lineHeight: 1.4, margin: "0 2px 6px" }}>{body}</div>;
  const confirm = () => {
    if (choice == null) return;
    showModal(<ConfirmModal
      strTitle={text.ttmApply}
      strDescription={`${choiceLabel(choice)}. ${text.ttmApplyDescription} ${text.vramRebootRequired}`}
      strOKButtonText={text.ttmApply}
      onOK={() => {
        void execute(text.ttmTitle, async () => {
          const reply = await applyTtmLimit(choice);
          if (reply.ok !== false && reply.ttm) onState(reply.ttm);
          return reply;
        });
      }}
    />);
  };
  if (!ttm) return error ? note(error, "error") : <div style={{ color: tokens.colors.subtle, fontSize: 13, margin: "0 2px 6px" }}>{text.ttmReading}</div>;
  const nextBoot = ttm.configured_pages != null
    ? `${formatBytes(ttm.configured_pages * pageSize)}${ttm.managed ? "" : ` · ${text.ttmSetElsewhereShort}`}`
    : text.ttmKernelDefault;
  const notes: ReactNode[] = [];
  if (!ttm.supported) {
    notes.push(note(ttm.reason || text.ttmUnavailable, "reason"));
    const manual = Object.entries(ttm.manual_arguments ?? {});
    if (manual.length && ttm.backend === "unsupported" && !/steamos/i.test(ttm.reason)) {
      notes.push(<div key="manual" style={{ color: tokens.colors.subtle, fontFamily: "monospace", fontSize: 13, lineHeight: 1.5, margin: "0 2px 6px" }}>
        {manual.map(([gib, argument]) => <div key={gib}>{gib} GiB · {argument}</div>)}
      </div>);
    }
  }
  if (ttm.gtt_override != null) notes.push(note(text.ttmGttOverride.replace("{value}", String(ttm.gtt_override)), "override"));
  if (ttm.external) notes.push(note(text.ttmSetElsewhere, "external"));
  if (ttm.legacy_pages != null) notes.push(note(text.ttmLegacy, "legacy"));
  if (ttm.next_boot_ram_bytes != null) notes.push(note(text.ttmVramPending.replace("{size}", formatBytes(ttm.next_boot_ram_bytes)), "vram"));
  // Somebody else's limit is reported, never replaced; amdgpu.gttsize would make a new one do nothing.
  const canChoose = ttm.supported && choices.length > 0 && !(ttm.external && !ttm.managed);
  return <>
    <div style={{ color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.4, margin: "0 2px 6px" }}>{text.ttmHelp}</div>
    <StatusRow label={text.ttmNow} active={null} value={formatBytes(ttm.gtt_total_bytes)} />
    <StatusRow label={text.ttmNextBoot} active={null} value={nextBoot} />
    {ttm.reboot_required ? <div style={{ alignItems: "center", background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.border_soft}`, borderRadius: 6, display: "flex", fontSize: 13, gap: 6, justifyContent: "space-between", marginBottom: 6, padding: "6px 8px" }}><span style={{ color: tokens.colors.subtle }}>{text.vramPending}</span><b style={{ color: tokens.colors.amber }}>{text.vramRebootRequired}</b></div> : null}
    {notes}
    {canChoose ? <>
      <Choice label={text.ttmTitle} value={choice} disabled={busy}
        options={choices.map((key) => ({ key, label: choiceLabel(key) }))} onChange={setSelected} />
      <div style={{ marginTop: 6, marginBottom: 10 }}>
        <ActionRow><Action label={text.ttmApply} primary disabled={busy || unchanged} onActivate={confirm} /></ActionRow>
      </div>
    </> : null}
  </>;
}

function CouchMemory({ busy }: { busy: boolean }) {
  const [data, setData] = useState<CouchResult | null>(null);
  const [error, setError] = useState<string>("");
  const [selected, select] = useState("");
  const [working, setWorking] = useState(false);
  const workingRef = useRef(false);
  const mountedRef = useRef(true);
  useEffect(() => {
    mountedRef.current = true;
    void couchMemory("status", "")
      .then((snapshot) => {
        if (!mountedRef.current) return;
        if (snapshot.ok === false) setError(failureLine(snapshot));
        else { setError(""); setData(snapshot); }
      })
      .catch((failure) => { if (mountedRef.current) setError(failureLine(failed(failure))); });
    return () => { mountedRef.current = false; };
  }, []);
  if (error && !data) {
    return <section style={{ marginBottom: 12 }}>
      <SectionTitle title={text.couchMemoryTitle} />
      <p className="bc250-note" role="alert" style={{ color: tokens.colors.red }}>{error}</p>
    </section>;
  }
  if (!data?.available) return null;
  const entries = data.profiles ?? [];
  const choice = entries.find((entry) => entry.id === selected);
  const currentProfile = data.status?.profile;
  const pendingProfile = data.status?.reboot_required ? data.status.pending_profile : undefined;
  const change = (action: "apply" | "restore") => {
    if (workingRef.current) return;
    showModal(<ConfirmModal strTitle={text.couchMemoryTitle}
      strDescription={action === "apply" ? choice?.summary || choice?.description || choice?.id || "" : text.couchRestore}
      onOK={() => {
        if (workingRef.current) return;
        workingRef.current = true;
        setWorking(true);
        void couchMemory(action, choice?.id ?? "").then((result) => {
          if (result.ok === false) throw new Error(result.error || text.couchMemoryTitle);
          if (mountedRef.current) { setError(""); setData(result); }
        }).catch((failure) => toaster.toast({ title: text.couchMemoryTitle, body: failureLine(failed(failure)) }))
          .finally(() => { workingRef.current = false; if (mountedRef.current) setWorking(false); });
      }} />);
  };
  return <section style={{ marginBottom: 12 }}>
    <SectionTitle title={text.couchMemoryTitle} />
    <StatusRow label={text.current} active={null} value={currentProfile || "—"} />
    {pendingProfile ? <StatusRow label={text.vramPending} active={null} value={pendingProfile} /> : null}
    {error ? <p className="bc250-note" role="alert" style={{ color: tokens.colors.red }}>{error}</p> : null}
    <Choice label={text.couchApply} options={entries.map((entry) => ({ key: entry.id, label: entry.label || entry.id }))}
      value={selected} onChange={select} disabled={busy || working} />
    <ActionRow>
      <Action label={text.couchApply} primary disabled={!choice || busy || working} onActivate={() => change("apply")} />
      <Action label={text.couchRestore} disabled={busy || working} onActivate={() => change("restore")} />
    </ActionRow>
  </section>;
}

function MemoryTab({ state, busy, execute }: { state: Status; busy: boolean; execute: (title: string, operation: () => Promise<Result>, kind?: DraftKind) => Promise<void> }) {
  const vram = state.vram;
  const [memoryView, setMemoryView] = useState<"usage" | "graphics" | "allocation">("usage");
  // Read when the tab opens and after every change: it can ask rpm-ostree,
  // so it is not part of the regular status poll.
  const [ttm, setTtm] = useState<TtmState | null>(null);
  const [ttmError, setTtmError] = useState<string | null>(null);
  const loadTtm = useCallback(async () => {
    try {
      const reply = await getTtmState();
      if (reply.ok === false || !reply.ttm) { setTtmError(failureLine(reply)); return; }
      setTtmError(null); setTtm(reply.ttm);
    } catch (error) { setTtmError(failureLine(failed(error))); }
  }, []);
  // Once on mount, and again when the VRAM size changes: a new size changes how
  // much memory the next boot has left for the limit. One read, not two.
  const vramSizeKey = vram?.uma_size_mb ?? null;
  useEffect(() => { if (memoryView === "allocation") void loadTtm(); }, [loadTtm, memoryView, vramSizeKey]);
  const vramPresets = state.contract?.vram?.presets?.length ? state.contract.vram.presets : VRAM_PRESETS_FALLBACK;
  const vramSupported = Boolean(vram?.supported);
  // An index into vramPresets, not the megabyte value itself: this drives a
  // SliderField, the same discrete-step control CPU/fan already use in this
  // panel. A native Dropdown was tried first and dropped -- opening its
  // context menu inside the Quick Access Menu unmounted this whole panel, so
  // picking a size silently threw the player back to the Board/GPU tab.
  const [vramIndex, setVramIndex] = useState(0);
  const vramInitialized = useRef(false);
  useEffect(() => {
    if (vramInitialized.current || vram?.uma_size_mb == null) return;
    const matched = vramPresets.indexOf(vram.uma_size_mb);
    if (matched >= 0) setVramIndex(matched);
    vramInitialized.current = true;
    // vramPresets only changes shape once, right after the first status()
    // reply -- excluding it keeps this effect from re-snapping the slider
    // back onto the current size while the player is still dragging it.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [vram?.uma_size_mb]);
  const vramTarget = vramPresets[Math.min(vramIndex, vramPresets.length - 1)] ?? vramPresets[0];
  const vramUnchanged = vram?.uma_size_mb != null && vramTarget === vram.uma_size_mb;
  // Persisted, not a plain ref: a ref is lost the instant the player leaves
  // this tab (it remounts every time), which is exactly what made the
  // pending-reboot notice disappear right after a successful apply. This
  // record is written the moment the player confirms and cleared once
  // vram.boot_id shows a real reboot happened -- see loadVramPending().
  const [vramPending, setVramPending] = useState<VramPendingRecord | null>(() => loadVramPending());
  useEffect(() => {
    if (!vramPending || !vram?.boot_id) return;
    if (vramPending.bootId !== vram.boot_id) { saveVramPending(null); setVramPending(null); }
  }, [vramPending, vram?.boot_id]);
  // The helper compares CMOS with what the firmware booted with, so a size
  // written from the desktop shows up here too; the local record covers an
  // older helper that does not report it.
  const helperPending = Boolean(vram?.reboot_pending);
  const vramRebootPending = helperPending || Boolean(
    vramPending && vram?.boot_id === vramPending.bootId && vram?.uma_size_mb === vramPending.mb,
  );
  const pendingSize = helperPending && vram?.uma_size_mb != null ? vram.uma_size_mb : vramPending?.mb ?? vramTarget;
  // A limit already set for the next boot that this VRAM size would no longer leave room for.
  const ttmBytes = ttm?.configured_pages != null ? ttm.configured_pages * (ttm.page_size ?? 4096) : null;
  const activeVramBytes = vram?.active_mb != null ? vram.active_mb * 1024 * 1024 : null;
  const ramAfterVram = ttm?.physical_ram_bytes != null && activeVramBytes != null
    ? ttm.physical_ram_bytes + activeVramBytes - vramTarget * 1024 * 1024 : null;
  const vramTtmConflict = ttmBytes != null && ramAfterVram != null && ttmBytes > ramAfterVram;
  const confirmVram = () => showModal(<ConfirmModal
    strTitle={text.vramApply}
    strDescription={`${vramSizeLabel(vramTarget)}. ${text.vramApplyDescription} ${text.vramRebootRequired}${vramTtmConflict ? ` ${text.vramTtmConflict.replace("{limit}", formatBytes(ttmBytes)).replace("{size}", formatBytes(ramAfterVram))}` : ""}`}
    strOKButtonText={text.vramApply}
    onOK={() => {
      void execute("BC250 VRAM", async () => {
        const result = await applyVramSize(vramTarget);
        if (result.ok !== false && vram?.boot_id) {
          const record = { mb: vramTarget, bootId: vram.boot_id };
          saveVramPending(record);
          setVramPending(record);
        }
        return result;
      });
    }}
  />);
  const ramTotal = state.memory_ram_total_bytes ?? null;
  const ramAvailable = state.memory_ram_available_bytes ?? null;
  const ramUsed = ramTotal != null && ramAvailable != null ? Math.max(0, ramTotal - ramAvailable) : null;
  const swapTotal = state.memory_swap_total_bytes ?? null;
  const swapFree = state.memory_swap_free_bytes ?? null;
  const swapUsed = swapTotal != null && swapFree != null ? Math.max(0, swapTotal - swapFree) : null;
  const mib = (value: number | null | undefined) => value == null ? null : value * 1048576;
  const mhz = (value: number | null | undefined) => value == null ? "—" : `${value} MHz`;
  const compression = state.memory_zswap_enabled == null ? "—" : state.memory_zswap_enabled ? text.enabled : text.disabled;
  return <section>
    <SectionTitle title={text.memoryAndVideo} />
    <SectionTabs label={text.memoryAndVideo} value={memoryView} onChange={setMemoryView} items={[
      { key: "usage", label: text.usage, icon: <LuMemoryStick /> },
      { key: "graphics", label: text.memoryVideo, icon: <LuMonitor /> },
      { key: "allocation", label: text.memoryAllocation, icon: <LuSlidersHorizontal /> },
    ]} />
    {memoryView === "usage" ? <Focusable flow-children="down">
      <ScrollStop>
        <SectionTitle title="RAM" />
        <UsageBar label={text.usage} used={ramUsed} total={ramTotal} color={tokens.colors.green} />
        <Reading label={text.memoryFree} value={formatBytes(ramAvailable)} />
      </ScrollStop>
      <ScrollStop>
        <SectionTitle title="Swap" />
        <UsageBar label={text.usage} used={swapUsed} total={swapTotal} color={tokens.colors.amber} />
        <Reading label="zram" value={formatBytes(state.memory_zram_total_bytes)} />
        <Reading label="zswap" value={compression} />
        <Reading label={text.memoryBackingSwap} value={formatBytes(state.memory_backing_swap_total_bytes)} />
      </ScrollStop>
      <ScrollStop>
        <SectionTitle title={text.storage} />
        <UsageBar label={text.usage} used={state.storage_used_bytes ?? null} total={state.storage_total_bytes ?? null} color={tokens.colors.blue} />
      </ScrollStop>
    </Focusable> : null}
    {memoryView === "graphics" ? <Focusable flow-children="down">
      <ScrollStop>
        <SectionTitle title={text.memoryVideo} />
        <UsageBar label="VRAM" used={mib(state.gpu_vram_used_mib)} total={mib(state.gpu_vram_total_mib)} color={tokens.colors.cyan} />
        <UsageBar label="GTT" used={mib(state.gpu_gtt_used_mib)} total={mib(state.gpu_gtt_total_mib)} color={tokens.colors.blue} />
        <Reading label={text.ttmLimit} value={formatBytes(state.memory_ttm_limit_bytes)} />
      </ScrollStop>
      <ScrollStop>
        <SectionTitle title={text.gpuDetails} />
        <Reading label={text.gpuMemoryClock} value={mhz(state.gpu_memory_clock_mhz)} />
        <Reading label={text.gpuSocClock} value={mhz(state.gpu_soc_clock_mhz)} />
        <Reading label={text.gpuFabricClock} value={mhz(state.gpu_fabric_clock_mhz)} />
        <Reading label="PCIe" value={state.gpu_pcie_link || "—"} />
        <Reading label="VBIOS" value={state.gpu_vbios_version || "—"} />
      </ScrollStop>
      <Gddr6Panel state={state} />
    </Focusable> : null}
    {memoryView === "allocation" ? <>
      <section className="bc250-compact-section">
        <SectionTitle title={text.vramPartition} />
        <Reading label={text.vramCurrentSize}
          value={vram?.active_mb != null ? vramSizeLabel(vram.active_mb) : vram?.uma_size_mb != null ? vramSizeLabel(vram.uma_size_mb) : "—"} />
        {vramRebootPending ? <Reading label={text.vramPending}
          value={`${vramSizeLabel(pendingSize)} · ${text.vramRebootRequired}`} tone={tokens.colors.amber} /> : null}
        {!vramSupported ? <p className="bc250-note">{vram?.reason || text.vramUnavailable}</p> : <>
          <Choice label={text.vramPartition} value={String(vramTarget)} disabled={busy}
            options={vramPresets.map((mb) => ({ key: String(mb), label: vramSizeLabel(mb) }))}
            onChange={(value) => setVramIndex(vramPresets.indexOf(Number(value)))} />
          <div className="bc250-profile-actions"><ActionRow>
            <Action label={text.vramApply} primary disabled={busy || vramUnchanged} onActivate={confirmVram} />
          </ActionRow></div>
        </>}
      </section>
      <section>
        <SectionTitle title={text.ttmTitle} />
        <GpuMemoryLimit ttm={ttm} error={ttmError} busy={busy} execute={execute}
          onState={(next) => { setTtm(next); setTtmError(null); }} />
      </section>
      <CouchMemory busy={busy} />
    </> : null}
  </section>;
}

type PanelPage = "home" | "monitor" | "gpu" | "cpu" | "cu" | "fan" | "game" | "sleep" | "memory" | "boot" | "reports" | "settings";

const panelPages: { readonly key: Exclude<PanelPage, "home">; readonly label: string; readonly icon: ReactNode; readonly separated?: boolean }[] = [
  { key: "monitor", get label() { return text.monitoring; }, icon: <LuActivity /> },
  { key: "game", get label() { return text.perGameProfiles; }, icon: <LuGamepad2 /> },
  { key: "sleep", get label() { return text.sleepTab; }, icon: <LuMoon /> },
  { key: "gpu", label: "GPU", separated: true, icon: <LuMicrochip /> },
  { key: "cpu", label: "CPU", icon: <LuCpu /> },
  { key: "fan", get label() { return text.fans; }, icon: <LuFan /> },
  { key: "cu", get label() { return text.compute; }, icon: <LuGrid3X3 /> },
  { key: "memory", get label() { return text.memoryAndVideo; }, icon: <LuMemoryStick /> },
  { key: "boot", get label() { return text.bootParameters; }, icon: <LuListStart /> },
  { key: "reports", get label() { return text.reportsTab; }, separated: true, icon: <LuTriangleAlert /> },
  { key: "settings", get label() { return text.settingsTab; }, icon: <LuSettings /> },
];

// Remember the last page for users who choose to resume where they left off.
let rememberedPage: PanelPage = "home";

function PanelMenu({ previous, restoreFocus, open }: {
  previous: PanelPage; restoreFocus: boolean; open: (page: PanelPage) => void;
}) {
  const game = useRunningGame();
  return <nav aria-label={text.panelQuick}>
    <Focusable flow-children="down" className="bc250-menu"
      navEntryPreferPosition={NavEntryPositionPreferences.PREFERRED_CHILD}>
      {panelPages.map(({ key, label, icon, separated }) => <ListButton key={key} label={label} icon={icon}
        className={separated ? "bc250-menu-button bc250-menu-start" : "bc250-menu-button"}
        detail={key === "game" ? game?.name : undefined}
        preferredFocus={key === previous} focusOnMount={restoreFocus && key === previous}
        onActivate={() => open(key)} />)}
    </Focusable>
  </nav>;
}

function Content() {
  const [, setLanguageTick] = useState(0);
  useEffect(() => subscribeQuickAccessLanguage(() => setLanguageTick((n) => n + 1)), []);
  const [state, setState] = useState<Status>({});
  const [settings, setSettingsState] = useState<QuickAccessSettings>(() => loadSettings());
  const setSettings = useCallback((next: QuickAccessSettings) => { setSettingsState(next); saveSettings(next); }, []);
  const accent = ACCENT_SWATCHES[settings.accent];
  const [page, setPage] = useState<PanelPage>(() => settings.entryView === "last" ? rememberedPage : settings.entryView);
  const previousPage = useRef<PanelPage>("monitor");
  const navigated = useRef(false);
  const openPage = (next: PanelPage) => {
    if (next === page) return;
    if (page !== "home") previousPage.current = page;
    navigated.current = true;
    rememberedPage = next;
    setPage(next);
  };

  const [loaded, setLoaded] = useState(false);
  const [busyLocal, setBusy] = useState(false);
  // An operation this mounted panel did not start (it began before a
  // remount) still blocks every control until the backend reports it done.
  const busy = busyLocal || Boolean(state.operation_in_progress);
  const [stale, setStale] = useState(false);
  const [feedback, setFeedback] = useState<Failed | null>(null);
  // Why the last refresh failed, so "stale" can say which code it is.
  const [staleFailure, setStaleFailure] = useState<Failed | null>(null);
  const [highOpen, setHighOpen] = useState(false);
  const [highSelection, setHighSelection] = useState(0);
  const [cuDraft, setCuDraft] = useState<number[]>(masksFromTarget(24));
  const [cuConflict, setCuConflict] = useState(false);
  const [fanChannel, setFanChannel] = useState(2);
  const [fanDuty, setFanDuty] = useState(50);
  const [fanView, setFanView] = useState<"overview" | "manual">("overview");
  const [cpuFrequency, setCpuFrequency] = useState(3100);
  const [cpuVid, setCpuVid] = useState(1150);
  const [cpuTemperature, setCpuTemperature] = useState(90);
  const [cpuScale, setCpuScale] = useState(-30);
  const [cpuManual, setCpuManual] = useState(false);
  const [cpuError, setCpuError] = useState<Failed | null>(null);
  const [cpuOperation, setCpuOperation] = useState<{ target: number; manual: boolean; startedAt: number } | null>(null);
  // A CPU run started before a remount: show its progress again.
  const running = state.operation_in_progress;
  useEffect(() => {
    if (busyRef.current) return;
    if (running && (running.action === "cpu-detect" || running.action === "cpu-scale")) {
      setCpuOperation((current) => current ?? { target: Number(running.arguments?.[0]) || 0, manual: running.action === "cpu-scale", startedAt: running.started_at });
    } else { setCpuOperation(null); }
  }, [running?.action, running?.started_at]);
  const [cpuElapsed, setCpuElapsed] = useState(0);
  const busyRef = useRef(false); const refreshing = useRef(false);
  const cpuTelemetryRefreshing = useRef(false);
  const monitorSensorsRefreshing = useRef(false);
  const gddr6Refreshing = useRef(false);
  const lastVrmSample = useRef<SensorSample | null>(null);
  const lastGddr6Sample = useRef<SensorSample | null>(null);
  const dirty = useRef({ cu: false, fan: false, gpu: false, cpu: false });
  const selectionRef = useRef({ fan: 2 });
  useEffect(() => { selectionRef.current.fan = fanChannel; }, [fanChannel]);

  const refresh = useCallback(async (reason: "initial" | "poll" | "after" = "initial") => {
    if (refreshing.current || (reason === "poll" && busyRef.current)) return;
    refreshing.current = true;
    try {
      const result = await withTimeout(getStatus(), STATUS_TIMEOUT_MS);
      if (result.ok === false) { setLoaded(true); setStale(true); setStaleFailure(result); if (reason === "initial") setFeedback(result); return; }
      // A merge, not a replace: status() no longer carries cpu_cores,
      // cpu_usage_percent or vrm_* (moved to monitor_snapshot() so a long
      // operation can't freeze them — see sampleMonitorSensors). Replacing
      // the whole state object here wiped those fields out again every 5 s,
      // which is exactly what made the CPU core grid blink in and out.
      // gpu_busy_percent is the one passive sensor both calls report: status() has
      // only the kernel's counter (absent on most kernels) while monitor_snapshot()
      // fills it in from the clients' engine time, so a null here must not wipe it.
      setState((current) => ({ ...current, ...result, gpu_busy_percent: result.gpu_busy_percent ?? current.gpu_busy_percent })); setLoaded(true); setStale(false); setStaleFailure(null);
      if (validMasks(result.cu_masks)) setCuDraft((existing) => { if (dirty.current.cu && reason !== "after") { if (!sameMasks(existing, result.cu_masks!)) setCuConflict(true); return existing; } dirty.current.cu = false; setCuConflict(false); return result.cu_masks!.slice(); });
      const points = result.gpu_safe_point_ceilings ?? [];
      if (!dirty.current.gpu || reason === "after") {
        // A high point is orange only after Cyan has verified it as the live
        // range. Do not preselect the first TOML point while Benchmark (or
        // another <=2000 MHz profile) is active: that made a controller focus
        // ring look like a second selected frequency.
        const liveHigh = result.gpu_range?.[0] === 1000 && (result.gpu_range?.[1] ?? 0) > 2000
          ? result.gpu_range![1]
          : 0;
        setHighSelection(points.some((point) => point.frequency === liveHigh) ? liveHigh : 0);
        dirty.current.gpu = false;
      }
      // Bounds from the payload, never from a copy kept here. Clamping a
      // saved profile against the wrong floor is not a display problem: the
      // clamped value is what the panel then re-applies, so a Desktop profile
      // saved at 3200 MHz used to come back as an unrequested 3500.
      const cpuLimits = result.contract?.cpu;
      const lowFreq = cpuLimits?.frequency_range?.[0] ?? 3100;
      const highFreq = cpuLimits?.frequency_range?.[1] ?? 4200;
      const freqStep = cpuLimits?.frequency_step ?? 50;
      const lowVid = cpuLimits?.vid_range?.[0] ?? 950;
      const highVid = cpuLimits?.vid_range?.[1] ?? 1325;
      const lowScale = cpuLimits?.scale_range?.[0] ?? -50;
      const highScale = cpuLimits?.scale_range?.[1] ?? 0;
      const lowFan = result.contract?.fan?.percent_range?.[0] ?? 20;
      const highFan = result.contract?.fan?.percent_range?.[1] ?? 100;
      const fan = result.fan_channel_options?.find((option) => option.channel === selectionRef.current.fan); const duty = fan?.percent;
      if (duty != null && (!dirty.current.fan || reason === "after")) { setFanDuty(Math.max(lowFan, Math.min(highFan, duty))); dirty.current.fan = false; }
      if (!dirty.current.cpu && result.cpu_detected_profile?.ready) {
        const active = result.cpu_active_profile ?? result.cpu_detected_profile.active_profile;
        const selectedFrequency = active?.mode === "manual" ? active.frequency : result.cpu_detected_profile.requested_frequency;
        setCpuFrequency(Math.max(lowFreq, Math.min(highFreq, selectedFrequency)));
        setCpuVid(Math.max(lowVid, Math.min(highVid, result.cpu_detected_profile.requested_vid)));
        setCpuTemperature(result.cpu_detected_profile.requested_temperature);
        setCpuScale(Math.max(lowScale, Math.min(highScale, active?.scale ?? result.cpu_detected_profile.scale)));
        setCpuManual(active?.mode === "manual");
      } else if (!dirty.current.cpu && result.cpu_saved_profile) {
        setCpuFrequency(Math.max(lowFreq, Math.min(highFreq, Math.round(result.cpu_saved_profile.frequency / freqStep) * freqStep)));
        setCpuScale(Math.max(lowScale, Math.min(highScale, result.cpu_saved_profile.scale)));
        setCpuTemperature(result.cpu_saved_profile.temperature);
      }
    } catch (error) { const failure = failed(error); if (reason === "initial") setLoaded(true); setStale(true); setStaleFailure(failure); if (reason === "initial") setFeedback(failure); }
    finally { refreshing.current = false; }
  }, []);
  useEffect(() => { void refresh("initial"); const timer = globalThis.setInterval(() => void refresh("poll"), settings.refreshIntervalMs); return () => globalThis.clearInterval(timer); }, [refresh, settings.refreshIntervalMs]);

  const sampleCpuTelemetry = useCallback(async () => {
    if (cpuTelemetryRefreshing.current) return;
    cpuTelemetryRefreshing.current = true;
    try {
      const result = await withTimeout(getCpuTelemetry(), STATUS_TIMEOUT_MS);
      if (result.ok !== false) setState((current) => ({
        ...current,
        ...(typeof result.cpu_frequency_mhz === "number" ? { cpu_frequency_mhz: result.cpu_frequency_mhz } : {}),
        ...(typeof result.cpu_temperature_c === "number" ? { cpu_temperature_c: result.cpu_temperature_c } : {}),
        ...(typeof result.cpu_tuning_ready === "boolean" ? { cpu_tuning_ready: result.cpu_tuning_ready } : {}),
        ...(typeof result.cpu_tuning_temperature === "number" ? { cpu_tuning_temperature: result.cpu_tuning_temperature } : {}),
        ...(typeof result.observed_at === "number" ? { observed_at: result.observed_at } : {}),
      }));
    } catch {
      // A missed read-only sample is passive: the next sample retries and an
      // explicit OC result remains the authoritative success/failure signal.
    } finally { cpuTelemetryRefreshing.current = false; }
  }, []);

  useEffect(() => {
    if (!cpuOperation) setCpuElapsed(0);
    const tick = () => {
      if (cpuOperation) setCpuElapsed(Math.max(0, Math.floor((Date.now() - cpuOperation.startedAt) / 1000)));
    };
    void sampleCpuTelemetry();
    if (cpuOperation) tick();
    const telemetryTimer = globalThis.setInterval(() => void sampleCpuTelemetry(), cpuOperation ? 1000 : 3000);
    const elapsedTimer = cpuOperation ? globalThis.setInterval(tick, 1000) : undefined;
    return () => { globalThis.clearInterval(telemetryTimer); if (elapsedTimer !== undefined) globalThis.clearInterval(elapsedTimer); };
  }, [cpuOperation, sampleCpuTelemetry]);

  const sampleMonitorSensors = useCallback(async () => {
    if (monitorSensorsRefreshing.current) return;
    monitorSensorsRefreshing.current = true;
    let received = false;
    let fields: Partial<Status> = {};
    let legacyProfiles: FanPreset[] | undefined;
    try {
      const { ok, protocol: _protocol, error: _error, error_code: _code, diagnosis: _diagnosis,
        fan_profiles: helperProfiles, ...snapshot } = await withTimeout(getMonitorSnapshot(), STATUS_TIMEOUT_MS);
      if (ok !== false) { received = true; fields = snapshot; legacyProfiles = helperProfiles; }
    } catch {
      // Same trade-off as sampleCpuTelemetry: a missed passive sample just
      // retries on the next tick, so it fails silently rather than surfacing a toast.
    } finally { monitorSensorsRefreshing.current = false; }
    if (!received) return;
    if (fields.vrm_available) lastVrmSample.current = rememberSensorSample(VRM_VALUES, fields);
    const readings = displaySensorSample(VRM_VALUES, lastVrmSample.current);
    setState((current) => {
      const present = Boolean(current.vrm_display_present || fields.vrm_available || fields.vrm_driver_present);
      return {
        ...current, ...fields, ...readings,
        fan_profiles: !current.system_fan_shared_profiles && legacyProfiles ? legacyProfiles : current.fan_profiles,
        fan_samples: fields.fan_samples, vrm_display_present: present, vrm_waiting: present && !fields.vrm_available,
      };
    });
  }, []);

  // Independent of busy/cpuOperation on purpose: this is what keeps
  // Monitorización and Memoria y Video alive while a long board operation
  // (e.g. a ~920 s cpu-detect) holds status()'s own helper lock. Without
  // this, both tabs simply froze on stale "—" values for that whole time.
  const needsMonitorPolling = page === "monitor" || page === "memory" || page === "cpu" || page === "fan";
  useEffect(() => {
    if (!needsMonitorPolling) return;
    void sampleMonitorSensors();
    const timer = globalThis.setInterval(() => void sampleMonitorSensors(), settings.refreshIntervalMs);
    return () => globalThis.clearInterval(timer);
  }, [sampleMonitorSensors, settings.refreshIntervalMs, needsMonitorPolling]);

  // Everything on screen predates a suspend, and the timers above only fire
  // again on their next tick: flag it stale and read the board now.
  useEffect(() => {
    const registration = (globalThis as SteamGlobals).SteamClient?.System?.RegisterForOnResumeFromSuspend?.(() => {
      setStale(true);
      void refresh("poll");
      void sampleMonitorSensors();
    });
    return () => { registration?.unregister?.(); };
  }, [refresh, sampleMonitorSensors]);

  const [gddr6Now, setGddr6Now] = useState(() => Date.now());
  const gddr6Live = gddr6Now < gddr6LiveUntil;
  // A CPU run holds the SMU: the session waits instead of queuing behind it.
  const gddr6Paused = Boolean(cpuOperation) || Boolean(state.operation_in_progress && String(state.operation_in_progress.action).startsWith("cpu-"));
  const setGddr6Live = useCallback((on: boolean) => {
    gddr6LiveUntil = on ? Date.now() + settings.gddr6Minutes * 60_000 : 0;
    lastGddr6Sample.current = null;
    setState((current) => ({
      ...current, ...displaySensorSample(MEMORY_VALUES, null), gddr6_display_present: false, gddr6_waiting: false,
    }));
    setGddr6Now(Date.now());
  }, [settings.gddr6Minutes]);
  useEffect(() => {
    if (!gddr6Live) return;
    const timer = globalThis.setInterval(() => setGddr6Now(Date.now()), 15000);
    return () => globalThis.clearInterval(timer);
  }, [gddr6Live]);
  const gddr6Session = useMemo<Gddr6Session>(() => ({ live: gddr6Live, minutesLeft: Math.max(1, Math.ceil((gddr6LiveUntil - gddr6Now) / 60000)), setLive: setGddr6Live, merge: (fields: Partial<Status>) => setState((current) => ({ ...current, ...fields })) }), [gddr6Live, gddr6Now, setGddr6Live]);
  const sampleGddr6 = useCallback(async () => {
    if (gddr6Refreshing.current) return;
    gddr6Refreshing.current = true;
    const session = gddr6LiveUntil;
    let received = false;
    let fields: Partial<Status> = {};
    try {
      const { ok, protocol: _protocol, error: _error, error_code: _code, diagnosis: _diagnosis, ...snapshot } = await withTimeout(getGddr6Sensors(), STATUS_TIMEOUT_MS);
      if (ok !== false) { received = true; fields = snapshot; }
    } catch {
      // Same trade-off as sampleMonitorSensors: a missed passive sample just
      // retries on the next tick.
    } finally { gddr6Refreshing.current = false; }
    if (session !== gddr6LiveUntil || Date.now() >= session || !received) return;
    const available = Boolean(fields.gddr6_available && fields.gddr6_chips?.length);
    if (available) lastGddr6Sample.current = rememberSensorSample(MEMORY_VALUES, fields);
    const present = lastGddr6Sample.current !== null;
    const readings = displaySensorSample(MEMORY_VALUES, lastGddr6Sample.current);
    setState((current) => ({
      ...current, ...fields, ...readings, gddr6_display_present: present, gddr6_waiting: present && !available,
    }));
  }, []);

  // Its own, slower cadence: unlike qam-sensors this walks /home looking for
  // the desktop's reviewed checkout and shells out to a second reader binary,
  // so it costs more than the other passive reads for a value that changes
  // far more slowly than clocks or usage.
  useEffect(() => {
    if (!gddr6Live || gddr6Paused) return;
    void sampleGddr6();
    const timer = globalThis.setInterval(() => void sampleGddr6(), settings.refreshIntervalMs);
    return () => globalThis.clearInterval(timer);
  }, [sampleGddr6, settings.refreshIntervalMs, gddr6Live, gddr6Paused]);
  // Turning GDDR6 on applies this boot's SMU patch when it is missing,
  // quietly and once per session; a refusal shows in the panel.
  const gddr6PatchTried = useRef(false);
  useEffect(() => { if (!gddr6Live) gddr6PatchTried.current = false; }, [gddr6Live]);
  useEffect(() => {
    if (!gddr6Live || gddr6Paused || gddr6PatchTried.current) return;
    if (state.gddr6_reason !== "GDDR6_PATCH_INACTIVE" || state.gddr6_firmware_supported === false) return;
    gddr6PatchTried.current = true;
    void (async () => {
      try {
        const result = await applyGddr6Patch();
        if (result.ok === false) setState((current) => ({ ...current, gddr6_patch_failure: result }));
        else { const { ok: _ok, protocol: _protocol, error: _error, ...fields } = result; setState((current) => ({ ...current, ...fields, gddr6_patch_failure: null })); }
      } catch (error) { setState((current) => ({ ...current, gddr6_patch_failure: failed(error) })); }
    })();
  }, [gddr6Live, gddr6Paused, state.gddr6_reason, state.gddr6_firmware_supported]);

  const execute = async (title: string, operation: () => Promise<Result>, kind: DraftKind = "none", cpuProgress?: { target: number; manual: boolean }) => {
    if (busyRef.current) return; busyRef.current = true; setBusy(true);
    if (kind === "cpu") setCpuError(null);
    if (cpuProgress) setCpuOperation({ ...cpuProgress, startedAt: Date.now() });
    try { const result = await operation(); if (result.ok === false) { if (kind === "cpu") setCpuError(result); setFeedback(result); toaster.toast({ title, body: failureLine(result) }); } else { setState((current) => ({ ...current, ...result })); const rangeWrite = kind === "gpu" && Array.isArray(result.gpu_range); if (rangeWrite) setHighSelection(result.gpu_range![0] === 1000 && result.gpu_range![1] > 2000 ? result.gpu_range![1] : 0); setFeedback(null); if (kind !== "none") dirty.current[kind] = false; toaster.toast({ title, body: text.success }); if (!rangeWrite) await refresh("after"); } }
    catch (error) { const result = failed(error); if (kind === "cpu") setCpuError(result); setFeedback(result); toaster.toast({ title, body: failureLine(result) }); }
    finally { void sampleCpuTelemetry(); busyRef.current = false; setBusy(false); setCpuOperation(null); }
  };

  const topology = validMasks(state.cu_masks); const liveMasks = useMemo(() => topology ? state.cu_masks!.slice() : [0,0,0,0], [topology, state.cu_masks]); const driverMasks = useMemo(() => validMasks(state.cu_driver_masks) ? state.cu_driver_masks!.slice() : [0,0,0,0], [state.cu_driver_masks]);
  const draftCUs = countWgps(cuDraft) * 2;
  const detectedFans = state.fan_channel_options?.filter((option) => option.available).map((option) => option.channel) ?? state.system_fan_channels ?? []; const fanDetected = detectedFans.includes(fanChannel); const liveFan = fanReadings(state).find((option) => option.channel === fanChannel);
  const points = state.gpu_safe_point_ceilings ?? [];
  const liveHighPoint = points.find((point) => point.frequency === highSelection);
  const gpuReady = Boolean(state.gpu_governor_active ?? state.cyan_active);
  const governorName = state.gpu_governor === "oberon" ? "Oberon" : state.gpu_governor === "cyan" ? "Cyan" : "";
  const activeGpuProfiles = state.gpu_profiles ?? [];
  const cpuReady = Boolean(state.cpu_tuning_ready);
  const detectedCpu = state.cpu_detected_profile;
  // The cap the next run uses: the card's own, or the detection's for a manual scale.
  const cpuLimit = cpuManual ? (detectedCpu?.temperature ?? cpuTemperature) : cpuTemperature;
  const activeCpu = state.cpu_active_profile ?? detectedCpu?.active_profile;
  const manualReady = Boolean(detectedCpu?.ready && detectedCpu.same_boot && (state.cpu_manual_scale_ready ?? detectedCpu.manual_scale_ready));
  const manualFrequencyReady = Boolean(manualReady && detectedCpu?.frequency === cpuFrequency);
  // While the player is dragging the manual scale slider, this banner should
  // track what they are about to apply, not the last automatic detection —
  // otherwise "detected configuration" kept showing a stale scale the panel
  // was no longer staging.
  const detectedCpuSummary = cpuManual
    ? `${cpuFrequency} MHz · scale ${cpuScale}`
    : detectedCpu
      ? detectedCpu.requested_frequency === detectedCpu.frequency
        ? `${detectedCpu.frequency} MHz · scale ${detectedCpu.scale}`
        : `${text.cpuTarget} ${detectedCpu.requested_frequency} → ${detectedCpu.frequency} MHz · scale ${detectedCpu.scale}`
      : "";
  const manualScaleDescription = !manualReady
    ? text.runAutomaticFirst
    : manualFrequencyReady
      ? text.cpuManualHelp
      : `${text.cpuManualHelp} · ${detectedCpu?.frequency ?? "—"} MHz`;
  // Every bound the controls below use comes from the helper with the state.
  // The panel used to declare its own, and its CPU floor was 3500 against a
  // real 3100 — so 3100-3450 MHz was unreachable in Game Mode, and a profile
  // saved at 3200 on the Desktop was rounded up before being re-applied.
  const limits = state.contract;
  const cpuBounds = limits?.cpu;
  const cpuMin = cpuBounds?.frequency_range?.[0] ?? 3100;
  const cpuMax = cpuBounds?.frequency_range?.[1] ?? 4200;
  const cpuStep = cpuBounds?.frequency_step ?? 50;
  const vidMin = cpuBounds?.vid_range?.[0] ?? 950;
  const vidMax = cpuBounds?.vid_range?.[1] ?? 1325;
  const vidStep = cpuBounds?.vid_step ?? 5;
  const scaleMin = cpuBounds?.scale_range?.[0] ?? -50;
  const scaleMax = cpuBounds?.scale_range?.[1] ?? 0;
  const fanPump = liveFan?.role === "pump";
  const fanWritesBlocked = Boolean(state.system_fan_external) || state.system_fan_override_source === "desktop";
  const fanMin = Math.max(limits?.fan?.percent_range?.[0] ?? 20, fanPump ? PUMP_FLOOR_PERCENT : 0);
  const fanMax = limits?.fan?.percent_range?.[1] ?? 100;
  const fanStep = limits?.fan?.percent_step ?? 5;
  const selectedEstimatedVid = estimateCpuVid(cpuFrequency, cpuScale, cpuBounds?.vid_model);
  const activeMatchesTarget = cpuManual
    ? Boolean(activeCpu?.persistable && activeCpu.mode === "manual" && activeCpu.frequency === cpuFrequency && activeCpu.scale === cpuScale)
    : Boolean(activeCpu?.persistable && activeCpu.mode === "automatic" && detectedCpu?.requested_frequency === cpuFrequency && detectedCpu.requested_vid === cpuVid && detectedCpu.requested_temperature === cpuTemperature);
  const confirmCpu = (mode: "detect" | "install") => showModal(<ConfirmModal
    strTitle={mode === "detect" ? (cpuManual ? text.cpuApplyManual : text.cpuApplyAuto) : text.install}
    strDescription={mode === "detect"
      ? cpuManual
        ? `${cpuFrequency} MHz · ${text.cpuScale} ${cpuScale} · VID ${text.estimated} ${selectedEstimatedVid ?? "—"} mV · ${cpuLimit}°C. ${text.manualApplyWarning}`
        : `${cpuFrequency} MHz · ${text.cpuVoltage} ${cpuVid} mV · ${cpuLimit}°C. ${text.automaticApplyWarning}`
      : `${activeCpu?.frequency ?? "—"} MHz · ${text.cpuScale} ${activeCpu?.scale ?? "—"} · ${activeCpu?.estimated_vid ?? "—"} mV ${text.estimated} · ${activeCpu?.temperature ?? cpuLimit}°C. ${text.installExactProfile}`}
    strOKButtonText={mode === "detect" ? (cpuManual ? text.cpuApplyManual : text.cpuApplyAuto) : text.install}
    onOK={() => {
      // The player stays where they are: this tab shows the run's progress itself.
      void execute("BC250 CPU", mode === "detect" ? (cpuManual ? () => applyCpuScale(cpuFrequency, cpuScale) : () => applyCpuTuning(cpuFrequency, cpuVid, cpuTemperature)) : installCpuService, "cpu", mode === "detect" ? { target: cpuFrequency, manual: cpuManual } : undefined);
    }}
  />);

  const subBackRef = useRef<(() => boolean) | null>(null);
  const goBack = () => {
    if (subBackRef.current?.()) return;
    openPage("home");
  };
  return <Focusable flow-children="down" className={page === "cu" ? "bc250-panel bc250-cu" : "bc250-panel"} style={accentStyle(accent)} onCancel={page === "home" ? undefined : (event) => {
    event.preventDefault();
    event.stopPropagation();
    goBack();
  }}>
    <PanelStyles />
    <KeepNativeFocus.Provider value={page === "cu"}>
    <SettingsContext.Provider value={{ settings, gddr6: gddr6Session }}>
    {stale ? <p role="status" className="bc250-note" style={{ color: tokens.colors.amber }}>{text.stale}{staleFailure ? ` · ${describeFailure(staleFailure).code}` : ""}</p> : null}
    {feedback ? <Notice failure={feedback} dismiss={() => setFeedback(null)} /> : null}

    {page === "home" ? <PanelMenu open={openPage} previous={previousPage.current} restoreFocus={navigated.current} /> : <>
    <ListButton className="bc250-back" icon={<LuArrowLeft />} label={text.panelBack} preferredFocus focusOnMount={navigated.current} onActivate={goBack} />
    {busy && page !== "settings" && !(page === "cpu" && cpuOperation) ? <p className="bc250-note" role="status">{text.operationInProgress}</p> : null}
    </>}
    {page === "monitor" ? <MonitorTab state={state} onLayoutChange={(sensorLayout) => setSettings({ ...settings, sensorLayout })} cpuRun={cpuOperation ? { target: cpuOperation.target, elapsed: cpuElapsed } : null} /> : null}
    {page === "memory" ? <MemoryTab state={state} busy={busy} execute={execute} /> : null}
    {page === "boot" ? <BootParameters busy={busy} /> : null}
    {page === "sleep" ? <SleepTab /> : null}
    {page === "game" ? <GameProfiles state={state} busy={busy} registerBack={(fn) => { subBackRef.current = fn; }} /> : null}
    {page === "reports" ? <ReportsTab /> : null}
    {page === "settings" ? <SettingsTab settings={settings} setSettings={setSettings} /> : null}

    {page === "gpu" ? <section style={{ marginBottom: 12 }}><SectionTitle title="GPU" trailing={governorName ? <span style={{ color: tokens.colors.subtle, fontSize: 13 }}>{governorName}</span> : undefined} />
    {!loaded ? <div style={{ color: tokens.colors.subtle, fontSize: 13, marginBottom: 6 }}>{text.loadingGpu}</div> : <>
    {gpuReady && state.gpu_dbus_responsive === false ? <div style={{ color: tokens.colors.amber, fontSize: 13, marginBottom: 6 }}>{text.governorUnresponsive} <span style={{ fontFamily: "monospace" }}>{state.gpu_dbus_diagnosis?.code ?? "QUICK_ACCESS_GPU_DBUS"}</span></div> : null}
    {!gpuReady ? <div style={{ color: state.gpu_governor === "conflict" ? tokens.colors.red : tokens.colors.amber, fontSize: 13, marginBottom: 6 }}>{state.gpu_governor === "conflict" ? text.governorConflict : state.gpu_service_installed ? text.governorStopped : text.governorMissing}</div> : null}
    <Focusable flow-children="down" navEntryPreferPosition={NavEntryPositionPreferences.PREFERRED_CHILD} style={{ marginBottom: 6 }}>
      {activeGpuProfiles.map((profile) => {
        const current = state.gpu_range?.[0] === profile.min && state.gpu_range?.[1] === profile.max && (state.gpu_governor !== "cyan" || state.gpu_performance_enabled === false);
        const unavailable = profile.unavailable_reason ?? (!state.gpu_allowed_range || state.gpu_allowed_range[0] > profile.min || profile.max > state.gpu_allowed_range[1] ? "QUICK_ACCESS_GPU_ALLOWED" : undefined);
        return <ProfileRow key={profile.key} title={gpuProfileName(profile)} detail={`${ghz(profile.min)}–${ghz(profile.max)} GHz${unavailable ? ` · ${text.unavailable} (${unavailable})` : ""}`}
          current={current} disabled={busy || !gpuReady || Boolean(unavailable)}
          preferredFocus={profile.key === (state.gpu_governor === "oberon" ? "oberon-1850" : "balanced")}
          onActivate={() => { void execute(`GPU · ${profile.name}`, () => applyGpuProfile(profile.key), "gpu"); }} />;
      })}
    </Focusable>
    {points.length || state.gpu_governor === "cyan" ? <Focusable flow-children="down" onCancel={highOpen ? (event) => {
      event.preventDefault();
      event.stopPropagation();
      setHighOpen(false);
    } : undefined}>
      <DisclosureRow label={text.more} value={points.length ? text.enabled : text.disabled} open={highOpen} disabled={busy || !gpuReady} onActivate={() => setHighOpen(!highOpen)} />
      {highOpen ? <Drawer>
        <HighPointsSwitch state={state} busy={busy} execute={execute} />
        {points.length ? <>
          <Divider />
          <Focusable flow-children="grid" className="bc250-freq-grid" navEntryPreferPosition={NavEntryPositionPreferences.PREFERRED_CHILD}>
            {points.map((point, index) => {
              const current = point.frequency === liveHighPoint?.frequency;
              const allowed = Boolean(state.gpu_allowed_range && point.frequency <= state.gpu_allowed_range[1]);
              return <PadButton key={point.frequency} className="bc250-freq-tile"
                current={current} disabled={busy || !gpuReady || !allowed} preferredFocus={current || (!liveHighPoint && index === 0)}
                onActivate={() => { if (!current) void execute(`GPU · ${governorName || text.advanced}`, () => applyGpuSafePoint(point.frequency), "gpu"); }}>
                <span>{ghz(point.frequency)} GHz</span>
                <small>{point.voltage} mV</small>
              </PadButton>;
            })}
          </Focusable>
        </> : null}
      </Drawer> : null}
    </Focusable> : null}
    <VoltageLab state={state} busy={busy} execute={execute} />
    <CyanCompatibility state={state} busy={busy} execute={execute} />
    <GovernorServiceRow state={state} busy={busy} execute={execute} />
    </>}
    </section> : null}

    {page === "cu" ? <section style={{ marginBottom: 12 }}><SectionTitle title={text.compute} trailing={<b style={{ color: accent.focus, fontSize: 13 }}>{draftCUs}/40 {text.target}</b>} />
      {/* linux-cachyos-bc250 owns CU routing (bc250_cc_write_mode=3): read-only. */}
      {state.cu_kernel_managed ? <div style={{ color: tokens.colors.amber, fontSize: 13, marginBottom: 6 }}>{text.cuKernelManaged}</div> : null}
      {state.cu_snapshot_warning ? <div style={{ color: tokens.colors.amber, fontSize: 13, marginBottom: 6 }}>{text.snapshotWarning}</div> : null}
      {cuConflict ? <div style={{ background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.amber}`, borderRadius: 6, color: tokens.colors.amber, fontSize: 13, marginBottom: 6, padding: 6 }}>{text.external}<div style={{ marginTop: 5 }}><ActionRow><Action label={text.restore} disabled={busy} onActivate={() => { dirty.current.cu = false; setCuConflict(false); setCuDraft(liveMasks); }} /><Action label={text.keep} disabled={busy} onActivate={() => setCuConflict(false)} /></ActionRow></div></div> : null}
      {topology ? <CuMatrix live={liveMasks} driver={driverMasks} draft={cuDraft} disabled={busy || (!state.cu_backend_ready || Boolean(state.cu_kernel_managed))} change={(masks) => { dirty.current.cu = true; setCuConflict(false); setCuDraft(masks); }} minimum={() => toaster.toast({ title: text.compute, body: text.safeCuMinimum })} /> : <div style={{ color: loaded ? tokens.colors.amber : tokens.colors.subtle, fontSize: 13, marginBottom: 6 }}>{loaded ? text.topologyUnavailable : text.loadingTopology}</div>}
      <div style={{ minHeight: 78, width: "100%" }}>
        <ActionRow marginBottom={6}><Action label={text.applyChanges} primary disabled={busy || !topology || (!state.cu_backend_ready || Boolean(state.cu_kernel_managed)) || sameMasks(cuDraft, liveMasks)} onActivate={() => void execute("BC250 CU", () => applyCuTable(cuDraft), "cu")} /><Action label={text.save} disabled={busy || !topology || (!state.cu_backend_ready || Boolean(state.cu_kernel_managed))} onActivate={() => void execute("BC250 CU", () => saveCuTable(cuDraft), "cu")} /></ActionRow>
        <ActionRow><Action label={text.install} disabled={busy || Boolean(state.cu_kernel_managed) || Boolean(state.cu_service_installed) || !validMasks(state.cu_saved_masks ?? undefined)} onActivate={() => void execute("BC250 CU", installCuService, "cu")} /><Action label={text.remove} danger disabled={busy || !state.cu_service_installed} onActivate={() => showModal(<ConfirmModal strTitle={text.remove} strDescription={text.liveRoutingUnchanged} strOKButtonText={text.remove} bDestructiveWarning onOK={() => void execute("BC250 CU", removeCuService, "cu")} />)} /></ActionRow>
      </div>
    </section> : null}

    {page === "cpu" ? <section style={{ marginBottom: 12 }}><SectionTitle title="CPU" />
      {cpuError ? <InlineError failure={cpuError} /> : null}
      {cpuOperation ? <div role="status" aria-live="polite" style={{ background: accent.focus_soft, border: `1px solid ${accent.focus}`, borderRadius: 7, marginBottom: 7, padding: "8px 9px" }}>
        <div style={{ alignItems: "center", display: "flex", gap: 7 }}><span style={{ background: accent.focus, borderRadius: "50%", boxShadow: `0 0 0 3px ${accent.focus_soft}`, height: 7, width: 7 }} /><b style={{ color: accent.focus, flex: 1, fontSize: 13 }}>{text.cpuApplying}</b><span style={{ color: tokens.colors.subtle, fontSize: 13 }}>{text.elapsed}: {cpuElapsed}s</span></div>
        <div style={{ color: tokens.colors.subtle, fontSize: 13, margin: "4px 0 7px 14px" }}>{text.cpuPleaseWait}</div>
        <div style={{ display: "grid", gap: 5, gridTemplateColumns: "1fr 1fr" }}><div style={{ padding: "5px 7px" }}><span style={{ color: tokens.colors.muted, display: "block", fontSize: 13 }}>{text.cpuLiveClock}</span><b style={{ fontSize: 12 }}>{state.cpu_frequency_mhz ?? "—"} MHz</b></div><div style={{ padding: "5px 7px" }}><span style={{ color: tokens.colors.muted, display: "block", fontSize: 13 }}>{text.cpuTarget}</span><b style={{ fontSize: 12 }}>{cpuOperation.target} MHz</b></div></div>
      </div> : null}
      {!loaded ? <div style={{ color: tokens.colors.subtle, fontSize: 13, margin: "0 2px 7px" }}>{text.loadingCpu}</div>
        : !cpuReady ? <div style={{ color: state.cpu_tuning_source === "detector-required" ? tokens.colors.subtle : tokens.colors.red, fontSize: 13, margin: "0 2px 7px" }}>{state.cpu_tuning_source === "stress-unavailable" ? text.stressMissing : (state.cpu_tuning_source === "detector-required" ? text.cpuNeedsDetection : (state.cpu_tuning_source === "helper-unavailable" ? text.cpuHelperUnavailable : text.cpuStatusUnavailable))}</div>
        : null}
      {loaded && !cpuReady && state.cpu_tuning_error && state.cpu_tuning_source !== "detector-required" ? <div style={{ color: tokens.colors.muted, fontSize: 13, margin: "-3px 2px 7px", overflowWrap: "anywhere" }}>{failureLine({ error: state.cpu_tuning_error, diagnosis: state.cpu_tuning_diagnosis })}</div> : null}
      {state.cpu_profiles?.length ? <Focusable flow-children="down" navEntryPreferPosition={NavEntryPositionPreferences.PREFERRED_CHILD} style={{ marginBottom: 7 }}>
        {state.cpu_profiles.map((preset) => {
          const presetTemperature = preset.temperature ?? 90;
          const current = !cpuManual && cpuFrequency === preset.frequency && cpuVid === preset.vid && cpuTemperature === presetTemperature;
          return <ProfileRow key={preset.key} title={cpuPresetName(preset)} detail={`${ghz(preset.frequency)} GHz · ${presetTemperature}°C`} current={current} disabled={busy || !cpuReady}
            onActivate={() => { setCpuFrequency(preset.frequency); setCpuVid(preset.vid); setCpuTemperature(presetTemperature); setCpuManual(false); dirty.current.cpu = true; }} />;
        })}
      </Focusable> : null}
      {detectedCpu?.ready ? <div style={{ alignItems: "center", background: tokens.colors.green_soft, border: `1px solid ${tokens.colors.border_soft}`, borderRadius: 6, display: "flex", fontSize: 13, gap: 6, justifyContent: "space-between", marginBottom: 6, padding: "6px 8px" }}><span style={{ color: tokens.colors.subtle }}>{text.cpuDetected}</span><b style={{ color: tokens.colors.green }}>{detectedCpuSummary}</b></div> : null}
      <div style={{ borderTop: `1px solid ${tokens.colors.border_soft}`, paddingTop: 7 }}>
        <CompactSlider label={text.cpuFrequency} value={cpuFrequency} suffix=" MHz" min={cpuMin} max={cpuMax} step={cpuStep} disabled={busy || !cpuReady} onChange={(value) => { setCpuFrequency(Math.max(cpuMin, Math.min(cpuMax, Math.round(value / cpuStep) * cpuStep))); dirty.current.cpu = true; }} />
        <CompactSlider label={text.cpuVoltage} value={cpuVid} suffix=" mV" min={vidMin} max={vidMax} step={vidStep} disabled={busy || !cpuReady || cpuManual} onChange={(value) => { setCpuVid(Math.max(vidMin, Math.min(vidMax, Math.round(value / vidStep) * vidStep))); dirty.current.cpu = true; }} />
        {!cpuManual && cpuVid >= vidMax - 25 ? <div style={{ color: tokens.colors.amber, fontSize: 13, lineHeight: 1.3, margin: "-2px 2px 7px" }}>{text.cpuVidCeiling}</div> : null}
        <div title={manualScaleDescription} style={{ fontSize: 13, marginBottom: 4, overflow: "hidden" }}><SwitchRow label={text.cpuManual} checked={cpuManual} disabled={busy || !manualReady} onChange={(checked) => { setCpuManual(checked); if (checked && detectedCpu) { setCpuScale(activeCpu?.frequency === detectedCpu.frequency ? (activeCpu.scale ?? detectedCpu.scale) : detectedCpu.scale); } dirty.current.cpu = true; }} /></div>
        {cpuManual && detectedCpu && !manualFrequencyReady ? <div style={{ color: tokens.colors.amber, fontSize: 13, lineHeight: 1.3, margin: "-2px 2px 7px" }}>{text.cpuManualHelp} · {detectedCpu.frequency} MHz</div> : null}
        <CompactSlider label={text.cpuScale} value={cpuScale} suffix="" min={scaleMin} max={scaleMax} step={1} disabled={busy || !cpuManual || !manualFrequencyReady} onChange={(value) => { setCpuScale(Math.max(scaleMin, Math.min(scaleMax, Math.round(value)))); dirty.current.cpu = true; }} />
        {cpuManual ? <div style={{ color: tokens.colors.disabled_text, display: "flex", fontSize: 13, justifyContent: "space-between", margin: "0 2px 7px" }}><span>{`${text.cpuScale}: ${scaleMin}…${scaleMax}`}</span><span>{`~${selectedEstimatedVid ?? "—"} mV`}</span></div> : null}
        <ActionRow><Action label={cpuManual ? text.cpuApplyManual : text.cpuApplyAuto} primary disabled={busy || !cpuReady || (cpuManual && (!manualFrequencyReady || (selectedEstimatedVid ?? 0) > vidMax))} onActivate={() => confirmCpu("detect")} /></ActionRow>
      </div>
      <div style={{ marginTop: 6, minHeight: 36 }}><ActionRow><Action label={text.install} disabled={busy || !activeMatchesTarget || Boolean(state.cpu_service_enabled)} onActivate={() => confirmCpu("install")} /><Action label={text.remove} danger disabled={busy || (!state.cpu_service_installed && !state.cpu_service_enabled)} onActivate={() => showModal(<ConfirmModal strTitle={text.remove} strDescription={text.serviceRemovedBootProfile} strOKButtonText={text.remove} bDestructiveWarning onOK={() => void execute("BC250 CPU", removeCpuService, "cpu")} />)} /></ActionRow></div>
    </section> : null}

    {page === "fan" ? <section className="bc250-fan-page">
      <SectionTitle title={text.fans} />
      <SectionTabs label={text.fans} value={fanView} onChange={setFanView} items={[
        { key: "overview", label: text.fanOverview, icon: <LuFan /> },
        { key: "manual", label: text.fanManualShort, icon: <LuSlidersHorizontal /> },
      ]} />
      <Reading label={text.mode} value={state.system_fan_external ? text.fanExternalFailed
        : state.system_fan_override ? (state.system_fan_override_source === "desktop" ? text.fanDesktopOverride : text.fanDeckyOverride)
        : state.system_fan_policy ? text.fanDesktopControl : text.fanModeFirmware} />
      {state.fan_desktop_mode ? <Reading label={text.fanDesktopPresets} value={state.fan_desktop_mode} /> : null}
      {state.system_fan_policy && state.system_fan_override && state.system_fan_override_source !== "desktop" ? <ActionRow>
        <Action label={text.fanResume} disabled={busy || Boolean(state.system_fan_external)} onActivate={() => void execute(text.fanResume, resumeFanService, "fan")} />
      </ActionRow> : null}
      {fanView === "overview" ? <>
        <FanPresetRow state={state} busy={busy} execute={execute} />
        <FanReadings state={state} showCurves />
      </> : <section className="bc250-compact-section">
        <SectionTitle title={text.fanManualControl} />
        <Choice label={text.fanPwmChannel} value={String(fanChannel)} disabled={busy || !detectedFans.length}
          options={detectedFans.map((channel) => {
            const option = state.fan_channel_options?.find((item) => item.channel === channel);
            return { key: String(channel), label: `${state.fan_channel_labels?.[String(channel)] || fanTitle(channel, option)}${option?.role === "pump" ? ` · ${text.fanPump}` : ""}` };
          })}
          onChange={(key) => {
            const channel = Number(key);
            const option = state.fan_channel_options?.find((item) => item.channel === channel);
            selectionRef.current.fan = channel;
            setFanChannel(channel);
            dirty.current.fan = false;
            setFanDuty(option?.percent ?? 50);
          }} />
        {liveFan ? <>
          <Reading label={text.speed} value={liveFan.percent != null ? `${liveFan.percent}%` : "—"} />
          <Reading label="RPM" value={liveFan.rpm != null ? String(liveFan.rpm) : "—"} />
        </> : null}
        {fanChannel === 2 && liveFan && !fanPump && !liveFan.rpm_observed ? <p className="bc250-note">{text.fanWiring}</p> : null}
        {fanPump ? <p className="bc250-note" style={{ color: tokens.colors.amber }}>{text.fanPumpFloor}</p> : null}
        <CompactSlider label={text.speed} value={Math.max(fanMin, Math.min(fanMax, fanDuty))} suffix="%" min={fanMin} max={fanMax} step={fanStep}
          disabled={busy || !fanDetected || fanWritesBlocked}
          onChange={(value) => { dirty.current.fan = true; setFanDuty(value); }} />
        <ActionRow>
          <Action label={text.apply} primary disabled={busy || !fanDetected || fanWritesBlocked}
            onActivate={() => void execute(`PWM ${fanChannel}`, () => applyFanChannel(fanChannel, Math.max(fanMin, fanDuty)), "fan")} />
          <Action label={text.fanModeFirmware} disabled={busy || !fanDetected || fanWritesBlocked}
            onActivate={() => void execute(`PWM ${fanChannel}`, () => applyFanChannel(fanChannel, "automatic"), "fan")} />
        </ActionRow>
        {state.system_fan_policy ? <p className="bc250-note">{text.fanServiceDrives}</p> : null}
      </section>}
    </section> : null}
  </SettingsContext.Provider>
  </KeepNativeFocus.Provider>
  </Focusable>;
}

// Decky's system-fan presets, named and tuned from the desktop's Fans page
// when the player exported them there. They never touch the pump channel.
function FanPresetRow({ state, busy, execute }: { state: Status; busy: boolean; execute: (title: string, operation: () => Promise<Result>, kind?: DraftKind) => Promise<void> }) {
  const presets = state.fan_profiles?.length ? state.fan_profiles : [
    { key: "quiet", name: "", percent: 40 }, { key: "balanced", name: "", percent: 60 }, { key: "boost", name: "", percent: 80 },
  ];
  const available = (state.system_fan_channels ?? []).length > 0;
  const options = [...presets.map((preset) => ({ key: preset.key, label: presetLabel(preset.key, presets), detail: `${preset.percent}%` })), { key: "automatic", label: text.automatic, detail: "BIOS" }];
  const active = state.system_fan_policy && !state.system_fan_override
    ? null : state.system_fan_preset ?? null;
  const [requested, setRequested] = useState<string | null>(null);
  const option = options.find(({ key }) => key === requested);
  const blocked = busy || !available || Boolean(state.system_fan_external) || state.system_fan_override_source === "desktop";
  return <section className="bc250-compact-section">
    <SectionTitle title={text.fanLivePresets} />
    <Choice label={presets.some((profile) => profile.shared) ? text.fanDesktopPresets : text.fanPresets}
      disabled={blocked} value={requested ?? active}
      options={options.map((entry) => ({ key: entry.key, label: `${entry.label} · ${entry.detail}` }))}
      onChange={setRequested} />
    {option ? <>
      <p className="bc250-note">{text.fanPresetsHint}</p>
      <ActionRow>
        <Action label={text.cancel} disabled={busy} onActivate={() => setRequested(null)} />
        <Action label={text.apply} primary disabled={blocked} onActivate={() => {
          setRequested(null);
          void execute(`${text.fans} · ${option.label}`, () => applySystemFanPreset(option.key), "fan");
        }} />
      </ActionRow>
    </> : null}
    {presets.some((profile) => profile.desktop_percent != null && profile.desktop_percent < profile.percent)
      ? <p className="bc250-note">{text.fanSharedFloor}</p> : null}
  </section>;
}

// The running game's own GPU profile and fan preset. Saved choices are names
// the panel already offers; Decky applies them when the game starts and puts
// the previous ones back when it ends, whether or not this panel is open.
function GameProfiles({ state, busy, registerBack }: { state: Status; busy: boolean; registerBack?: (fn: (() => boolean) | null) => void }) {
  const game = useRunningGame();
  const [store, setStore] = useState<GameStore>({});
  const [view, setView] = useState<"current" | "saved" | "community">(() => game ? "current" : "saved");
  const [editTarget, setEditTarget] = useState<{ appId: string; name: string } | null>(null);
  const [returnToGame, setReturnToGame] = useState<string | null>(null);
  const [removeTarget, setRemoveTarget] = useState<{ appId: string; name: string } | null>(null);
  const [browseLibrary, setBrowseLibrary] = useState(false);
  const [showDetails, setShowDetails] = useState(false);
  const [showMastagDetails, setShowMastagDetails] = useState(false);
  const [presets, setPresets] = useState<CommunityPresetResult | null>(null);
  const [presetsError, setPresetsError] = useState<string>("");
  const [presetsLoading, setPresetsLoading] = useState(false);
  const presetRequest = useRef(0);
  const [browsedGame, setBrowsedGame] = useState<{ appId: string; name: string } | null>(null);
  const [variantIndex, setVariantIndex] = useState<number>(0);
  const [mastagMode, setMastagMode] = useState<string>("automatic");
  const [working, setWorking] = useState(false);
  const workingRef = useRef(false);
  const [draftGpu, setDraftGpu] = useState<string | null>(null);
  const [draftFan, setDraftFan] = useState<string | null>(null);
  const targetGame = browseLibrary ? browsedGame : game;
  const currentCatalogApp = useRef<string | null>(null);
  currentCatalogApp.current = view === "community" ? targetGame?.appId ?? "" : null;
  const load = useCallback(async () => {
    try { const result = await getGameProfiles(); if (result.ok !== false) setStore(result); } catch { /* retried on the next change */ }
  }, []);
  const loadPresets = useCallback(async (refresh = false) => {
    if ((targetGame?.appId ?? "") !== currentCatalogApp.current) return;
    const request = ++presetRequest.current;
    const subject = targetGame;
    setPresetsLoading(true);
    setPresetsError("");
    try {
      const result = await getCommunityPresets(subject?.appId ?? "", subject?.name ?? "", refresh);
      if (request !== presetRequest.current) return;
      if (result.ok !== false) {
        const saved = subject?.appId ? await presetStatus(communityTransaction, subject.appId).catch(() => null) : null;
        if (request !== presetRequest.current) return;
        const current = { ...saved?.current, pending: Boolean(saved?.pending) };
        setPresets({ ...result, current });
        setMastagMode(current.mastag_mode || "automatic");
        const savedVar = current.variant_index;
        const maxVar = (result.community?.length ?? 1) - 1;
        setVariantIndex(typeof savedVar === "number" && savedVar >= 0 && savedVar <= maxVar ? savedVar : 0);
        if (refresh) {
          if (result.refresh_failed?.length) {
            toaster.toast({
              title: text.communityPresets,
              body: text.communityPresetsPartial.replace("{sources}", result.refresh_failed.join(", ")),
            });
          } else {
            toaster.toast({ title: text.communityPresets, body: text.communityPresetsUpdated });
          }
        }
      } else {
        const message = failureLine(result);
        setPresetsError(message);
        if (refresh) toaster.toast({ title: text.communityPresets, body: message });
      }
    } catch (error) {
      if (request === presetRequest.current) {
        const message = failureLine(failed(error));
        setPresetsError(message);
        if (refresh) toaster.toast({ title: text.communityPresets, body: message });
      }
    } finally {
      if (request === presetRequest.current) setPresetsLoading(false);
    }
  }, [targetGame]);
  useEffect(() => { void load(); gameStoreListeners.add(load); return () => { gameStoreListeners.delete(load); }; }, [load]);
  useEffect(() => {
    if (view !== "community") return;
    setPresets(null);
    setShowDetails(false);
    setShowMastagDetails(false);
    void loadPresets(false);
    return () => { ++presetRequest.current; };
  }, [view, loadPresets]);
  const games = store.games ?? [];
  const saved = game ? games.find((entry) => entry.app_id === game.appId) : undefined;
  const active = Boolean(game && store.session?.app_id === game.appId);
  const enabled = store.enabled !== false;
  const gpuProfiles = state.gpu_profiles ?? [];
  const fanPresets = state.fan_profiles ?? [];
  const run = async (operation: () => Promise<GameStore | GameEvent>) => {
    if (workingRef.current) return; workingRef.current = true; setWorking(true);
    try { const result = await operation(); if (result.ok === false) toaster.toast({ title: text.perGameProfiles, body: failureLine(result) }); }
    catch (error) { toaster.toast({ title: text.perGameProfiles, body: failureLine(failed(error)) }); }
    finally { workingRef.current = false; setWorking(false); await load(); }
  };
  const beginEdit = (target: NonNullable<RunningGame>, profile?: GameProfile) => {
    setDraftGpu(profile?.gpu ?? null);
    setDraftFan(profile?.fan ?? null);
    setRemoveTarget(null);
    setReturnToGame(null);
    setEditTarget(target);
  };
  const closeEditor = () => {
    setReturnToGame(editTarget?.appId ?? null);
    setEditTarget(null);
    setRemoveTarget(null);
  };
  const save = () => {
    if (!editTarget) return;
    const { appId, name } = editTarget;
    void run(async () => {
      const result = await saveGameProfile(appId, name, draftGpu, draftFan);
      if (result.ok === false) return result;
      closeEditor();
      if (result.enabled !== false && runningGame?.appId === appId) await onGameStart(appId, name, true);
      return result;
    });
  };
  const remove = (appId: string) => void run(async () => {
    const result = await removeGameProfile(appId);
    if (result.ok === false) return result;
    if (result.session?.app_id === appId) await restoreGameProfile(appId);
    setEditTarget(null);
    setRemoveTarget(null);
    return result;
  });
  const toggle = (next: boolean) => void run(async () => {
    const result = await setGameProfilesEnabled(next);
    if (result.ok === false) return result;
    if (!next && result.session) await restoreGameProfile(result.session.app_id);
    if (next && game && game.appId === runningGame?.appId) await onGameStart(game.appId, game.name);
    return result;
  });
  const profileSummary = (entry: { gpu: string | null; fan: string | null }) =>
    `GPU: ${gpuLabel(entry.gpu, gpuProfiles)} · ${text.fans}: ${presetLabel(entry.fan, fanPresets)}`;

  const modifyCommunityPreset = async (
    build: (before: SteamValues) => SteamValues, wanted: SteamValues,
    choice: PresetChoice, success: string, restore = false,
  ) => {
    if (!targetGame || workingRef.current) return;
    workingRef.current = true;
    setPresetsLoading(true);
    try {
      await changeSteamPreset(communityTransaction, targetGame.appId, build, wanted, choice, restore);
      toaster.toast({ title: text.communityPresets, body: success });
    } catch (error) {
      toaster.toast({ title: text.communityPresets, body: failureLine(failed(error)) });
    } finally {
      workingRef.current = false;
      await loadPresets(false);
    }
  };
  const applyMastagMode = (mode: string) => modifyCommunityPreset(
    (before) => ({ launch_options: composeDeckyLaunchOptions(before.launch_options!, { mastagMode: mode }) }),
    { launch_options: "" }, { mastag_mode: mode }, text.communityAppliedLaunch,
  );
  const applyGraphics = (field: "scaler" | "frame_generation", value: string) => modifyCommunityPreset(
    (before) => ({ launch_options: mastagGraphicsOption(before.launch_options!, field, value) }),
    { launch_options: "" }, { [field]: value }, text.communityAppliedLaunch,
  );
  const applyFullVariant = (entry: CommunityEntry, idx: number) => modifyCommunityPreset(
    (before) => ({
      ...(entry.launch_options ? { launch_options: (() => {
        let options = composeDeckyLaunchOptions(before.launch_options!, { communityLaunch: entry.launch_options });
        const scaler = presets?.current?.scaler;
        const generation = presets?.current?.frame_generation;
        if (scaler && scaler !== "automatic") options = mastagGraphicsOption(options, "scaler", scaler);
        if (generation && generation !== "automatic" && !(generation === "true" && scaler === "0")) {
          options = mastagGraphicsOption(options, "frame_generation", generation);
        }
        return options;
      })() } : {}),
      ...(entry.compat_tool ? { compat_tool: entry.compat_tool } : {}),
    }),
    {
      ...(entry.launch_options ? { launch_options: "" } : {}),
      ...(entry.compat_tool ? { compat_tool: "" } : {}),
    },
    { variant_index: idx, applied_variant: entry.label || "Recommended", radv: entry.radv ?? null },
    text.communityAppliedAll.replace("{game}", targetGame?.name || ""),
  );
  const resetCommunityOverrides = () => modifyCommunityPreset(
    () => ({}), {}, {}, text.communityRestored, true,
  );
  const communityEntries = presets?.community ?? [];
  const installedMatches = presets?.installed_matches ?? [];
  const activeVariant = communityEntries[variantIndex] ?? communityEntries[0] ?? null;
  const gpuOptions = [{ key: "none", label: text.unchanged }, ...gpuProfiles.map((profile) => ({ key: profile.key, label: gpuProfileName(profile) }))];
  const fanOptions = [{ key: "none", label: text.unchanged }, ...["quiet", "balanced", "boost", "automatic"].map((key) => ({ key, label: presetLabel(key, fanPresets) }))];
  const editProfile = editTarget ? games.find((entry) => entry.app_id === editTarget.appId) : undefined;
  const editor = editTarget ? <section className="bc250-profile-editor">
    <SectionTitle title={editTarget.name} />
    <Choice label="GPU" focusOnMount disabled={working} value={draftGpu ?? "none"} onChange={(key) => setDraftGpu(key === "none" ? null : key)} options={gpuOptions} />
    <Choice label={text.fans} disabled={working} value={draftFan ?? "none"} onChange={(key) => setDraftFan(key === "none" ? null : key)} options={fanOptions} />
    <ActionRow marginBottom={6}>
      <Action label={text.cancel} disabled={working} onActivate={closeEditor} />
      <Action label={text.gameProfileSave} primary disabled={working || (!draftGpu && !draftFan)
        || Boolean(editProfile && editProfile.gpu === draftGpu && editProfile.fan === draftFan)} onActivate={save} />
    </ActionRow>
    {editProfile && !removeTarget ? <ListButton label={text.removeGame} disabled={working}
      onActivate={() => setRemoveTarget(editTarget)} /> : null}
  </section> : null;
  const changeView = (next: typeof view) => {
    setEditTarget(null);
    setRemoveTarget(null);
    setReturnToGame(null);
    setView(next);
  };
  const openCatalog = useCallback((library: boolean, selected: RunningGame = null) => {
    setPresets(null);
    setBrowseLibrary(library);
    setBrowsedGame(selected);
  }, []);
  useEffect(() => {
    if (!registerBack) return;
    registerBack(() => {
      if (removeTarget) {
        setRemoveTarget(null);
        return true;
      }
      if (editTarget) {
        closeEditor();
        return true;
      }
      if (view === "community" && targetGame) {
        if (presetsLoading) return true;
        openCatalog(true);
        return true;
      }
      return false;
    });
    return () => registerBack(null);
  }, [registerBack, removeTarget, editTarget, closeEditor, view, targetGame, presetsLoading, openCatalog]);
  return <section>
    <SectionTitle title={text.perGameProfiles} />
    <SectionTabs label={text.perGameProfiles} value={view} onChange={changeView} items={[
      { key: "current", label: text.gameCurrent, icon: <LuGamepad2 /> },
      { key: "saved", label: text.gameSavedShort, icon: <LuLibrary /> },
      { key: "community", label: text.gameCommunity, icon: <LuSlidersHorizontal /> },
    ]} />
    {view === "current" ? <>
      <SwitchRow label={text.applyAutomatically} checked={enabled} disabled={working} onChange={toggle} />
      {editor || (game ? <section>
        <SectionTitle title={game.name} trailing={active ? <small>{text.gameProfileActive}</small> : undefined} />
        {saved ? <>
          <Reading label="GPU" value={gpuLabel(saved.gpu, gpuProfiles)} />
          <Reading label={text.fans} value={presetLabel(saved.fan, fanPresets)} />
        </> : <p className="bc250-note">{text.gameNoProfile}</p>}
        <div className="bc250-profile-actions">
          <ActionRow><Action label={saved ? text.editProfile : text.assignProfile} primary
            disabled={working || busy} focusOnMount={returnToGame === game.appId} onActivate={() => beginEdit(game, saved)} /></ActionRow>
        </div>
      </section> : <p className="bc250-note">{text.gameNotRunning}</p>)}
    </> : null}
    {view === "saved" ? (editor || <Focusable flow-children="down">
      {games.length ? [...games].sort((a, b) => a.name.localeCompare(b.name)).map((entry) => {
        const name = entry.name || appName(Number(entry.app_id));
        return <ListButton key={entry.app_id} label={name} detail={profileSummary(entry)} icon={<LuGamepad2 />}
          value={store.session?.app_id === entry.app_id ? text.gameProfileActive : undefined}
          disabled={working} focusOnMount={returnToGame === entry.app_id} onActivate={() => beginEdit({ appId: entry.app_id, name }, entry)} />;
      }) : <p className="bc250-note">{text.gamesEmpty}</p>}
    </Focusable>) : null}
    {removeTarget ? <InlineConfirm message={removeTarget.name} confirmLabel={text.removeGame} danger
      disabled={working} confirm={() => remove(removeTarget.appId)} cancel={() => setRemoveTarget(null)} /> : null}
    {view === "community" ? <section>
      {targetGame ? <>
        <SectionTitle title={targetGame.name} />
        <ListButton className="bc250-disclosure-button" label={text.communityBackToList} icon={<LuArrowLeft />} disabled={presetsLoading}
          onActivate={() => openCatalog(true)} />
        <ListButton label={games.some((entry) => entry.app_id === targetGame.appId) ? text.editProfile : text.assignProfile}
          icon={<LuSlidersHorizontal />} disabled={busy || working || presetsLoading}
          onActivate={() => {
            setView("saved");
            beginEdit(targetGame, games.find((entry) => entry.app_id === targetGame.appId));
          }} />
      </> : game ? <ListButton label={game.name} icon={<LuGamepad2 />} disabled={presetsLoading}
        onActivate={() => openCatalog(false)} /> : null}
      {!presets?.loaded ? (
        <p className="bc250-note" role={presetsError ? "alert" : "status"} style={presetsError ? { color: tokens.colors.red } : undefined}>
          {presetsLoading ? text.communityPresetsRefreshing : presetsError || text.communityPresetsNotLoaded}
        </p>
      ) : !targetGame ? (
        <div style={{ marginBottom: 6 }}>
          <div style={{ color: tokens.colors.muted, fontSize: 13, fontWeight: 700, marginBottom: 5 }}>
            {text.communitySelectInstalled} ({installedMatches.length})
          </div>
          {!installedMatches.length ? (
            <div style={{ color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.35 }}>{text.communityNoCompatibleInstalled}</div>
          ) : (
            <Focusable flow-children="down">
              {installedMatches.map((item) => {
                const tags = [
                  item.mastag ? "MastaG" : "",
                  item.community_count ? (item.applied_variant ? `✓ ${item.applied_variant}` : "BC-250 Fix") : "",
                ].filter(Boolean).join(" · ");
                return <ListButton key={item.app_id} label={item.name} detail={tags} disabled={presetsLoading}
                  icon={<LuGamepad2 />}
                  onActivate={() => openCatalog(true, { appId: item.app_id, name: item.name })} />;
              })}
            </Focusable>
          )}
        </div>
      ) : <>
        {targetGame && hasLaunchCoachOptions(presets) ? (
          <ActionRow marginBottom={6}>
            <Action label={text.launchCoach} disabled={working || presetsLoading} onActivate={() => {
              void activeAccount().then((account) => openLaunchCoach(targetGame, presets, account)).catch((failure) =>
                toaster.toast({ title: text.launchCoach, body: failureLine(failed(failure)) }));
            }} />
          </ActionRow>
        ) : null}
        {!presets.found ? (
          <div style={{ color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.4, marginBottom: 6 }}>{text.communityPresetsEmpty}</div>
        ) : <>
          {presets.graphics_supported || presets.mastag ? <div style={{ borderBottom: communityEntries.length ? `1px solid ${tokens.colors.border_soft}` : "none", marginBottom: 6, paddingBottom: 6 }}>
            <SectionTitle title={text.communityMastagTitle}
              trailing={presets.mastag_details?.compat ? <small>{presets.mastag_details.compat}</small> : undefined} />
            <p className="bc250-note">{text.communityMastagHint}</p>
            {presets.mastag ? <Choice label={text.mode}
              disabled={working || presetsLoading}
              value={mastagMode}
              onChange={(m) => void applyMastagMode(m)}
              options={[
                { key: "automatic", label: text.communityModeAuto },
                { key: "matching", label: text.communityModeMatching },
                { key: "everything", label: text.communityModeAll },
                { key: "off", label: text.communityModeOff },
              ]}
            /> : null}
            <Choice label={text.communityUpscaler} options={[
              { key: "automatic", label: text.communityModeAuto },
              { key: "0", label: text.communityModeOff },
              { key: "freefg-all", label: text.communityOverlayChoice },
              { key: "freefg-hlxfsr4", label: "HLX FSR 4" },
              { key: "freefg-hlxfsr4full", label: "HLX FSR 4 Full" },
              { key: "freefg", label: "FSR 4 RC12" },
              { key: "freefg-hlxdlss", label: "HLX DLSS Model E" },
              { key: "freefg-hlxdlssk", label: "HLX DLSS Preset K" },
            ]} value={presets.current?.scaler || "automatic"}
              disabled={working || presetsLoading} onChange={(value) => void applyGraphics("scaler", value)} />
            <Choice label={text.communityFrameGen} options={[
              { key: "automatic", label: text.communityModeAuto },
              { key: "true", label: text.communityFrameGenOn },
              { key: "false", label: text.communityModeOff },
            ]} value={presets.current?.frame_generation || "automatic"}
              disabled={working || presetsLoading} onChange={(value) => void applyGraphics("frame_generation", value)} />

            {presets.mastag_details && (presets.mastag_details.fg_advice?.length
              || presets.mastag_details.proxy?.length || presets.mastag_details.settings_detail?.length) ? <>
              <DisclosureRow label={text.details} open={showMastagDetails} onActivate={() => setShowMastagDetails(!showMastagDetails)} />
              {showMastagDetails ? <Drawer>
            {presets.mastag_details?.fg_advice?.map((fg, i) => (
              <div key={i} style={{ color: tokens.colors.text, fontSize: 13, marginBottom: 3 }}>
                {text.communityFrameGen}: <strong>{fg.input || "FG"}</strong> ({fg.advice}{fg.upscaler_input ? ` · ${fg.upscaler_input}` : ""})
              </div>
            ))}
            {presets.mastag_details?.proxy?.length ? (
              <div style={{ color: tokens.colors.subtle, fontSize: 13, marginBottom: 3 }}>DLL: {presets.mastag_details.proxy.join(", ")}</div>
            ) : null}
            {presets.mastag_details?.settings_detail?.length ? (
              <div style={{ color: tokens.colors.muted, fontFamily: "monospace", fontSize: 13, marginBottom: 5, padding: "3px 5px" }}>
                {presets.mastag_details.settings_detail.slice(0, 5).map((s) => `${s.key}=${s.value}`).join(" · ")}
              </div>
            ) : null}
              </Drawer> : null}
            </> : null}

          </div> : null}
          {communityEntries.length > 1 ? (
            <div style={{ marginBottom: 5 }}>
              <Choice
                disabled={working || presetsLoading}
                label={text.communityPresets} value={String(variantIndex)}
                onChange={(k) => setVariantIndex(Number(k))}
                options={communityEntries.map((e, idx) => ({ key: String(idx), label: e.label || `#${idx + 1}` }))}
              />
            </div>
          ) : null}
          {activeVariant ? (() => {
            const tool = activeVariant.proton || activeVariant.compat_tool || "";
            const reqParts: string[] = [];
            if (activeVariant.requires?.uma_min_mb) reqParts.push(`UMA ≥ ${activeVariant.requires.uma_min_mb} MB`);
            if (activeVariant.requires?.gttsize) reqParts.push(`GTT ${activeVariant.requires.gttsize}`);
            const radvOpts = activeVariant.radv?.options
              ? Object.entries(activeVariant.radv.options).map(([k, v]) => `${k}=${String(v)}`).join(", ")
              : "";
            return <div className="bc250-compact-section">
              <SectionTitle title={activeVariant.label || "BC-250 Fix"}
                trailing={activeVariant.stability ? <small>{activeVariant.stability}</small> : undefined} />
              {tool ? <div style={{ color: tokens.colors.text, fontSize: 13, marginBottom: 2 }}>Proton: <strong>{tool}</strong>{activeVariant.proton_branch ? ` [${activeVariant.proton_branch}]` : ""}</div> : null}
              {activeVariant.proton_note ? <div style={{ color: tokens.colors.orange, fontSize: 13, lineHeight: 1.3, marginBottom: 3 }}>{activeVariant.proton_note}</div> : null}
              {reqParts.length ? <div style={{ color: tokens.colors.orange, fontSize: 13, fontWeight: 650, marginBottom: 2 }}>{reqParts.join(" · ")}</div> : null}
              {activeVariant.requires?.note ? <div style={{ color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.3, marginBottom: 3 }}>{activeVariant.requires.note}</div> : null}

              {presets.current?.radv ? <div style={{ color: tokens.colors.green, fontSize: 13, fontWeight: 700, marginBottom: 3 }}>✓ {text.communityAppliedRadv}</div> : null}
              {activeVariant.notes ? <div style={{ color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.35, marginBottom: 4 }}>{activeVariant.notes}</div> : null}
              {activeVariant.launch_options || radvOpts ? <>
                <DisclosureRow label={text.details} open={showDetails} onActivate={() => setShowDetails(!showDetails)} />
                {showDetails ? <pre className="bc250-game-details">{[activeVariant.launch_options,
                  radvOpts ? `RADV (${activeVariant.radv?.match}): ${radvOpts}` : ""].filter(Boolean).join("\n")}</pre> : null}
              </> : null}
              <ActionRow marginBottom={2}>
                <Action label={text.communityApplyAll} primary disabled={working || presetsLoading} onActivate={() => void applyFullVariant(activeVariant, variantIndex)} />
                {activeVariant.compat_tool ? <Action label={text.communityApplyProton} disabled={working || presetsLoading} onActivate={() => {
                  const tool = activeVariant.compat_tool!;
                  void modifyCommunityPreset(() => ({ compat_tool: tool }), { compat_tool: "" }, {},
                    text.communityAppliedProton.replace("{tool}", tool));
                }} /> : null}
              </ActionRow>
            </div>;
          })() : null}
        </>}
        {(presets.current?.backup || presets.current?.radv || presets.current?.pending) ? (
          <ActionRow marginBottom={4}>
            <Action label={text.communityRestore} danger disabled={working || presetsLoading} onActivate={() => void resetCommunityOverrides()} />
          </ActionRow>
        ) : null}
      </>}
      <ActionRow marginBottom={0}>
        <Action label={presetsLoading ? text.communityPresetsRefreshing : text.communityPresetsRefresh} disabled={presetsLoading} onActivate={() => void loadPresets(true)} />
      </ActionRow>
    </section> : null}
  </section>;
}

function SleepTab() {
  const [sleep, setSleep] = useState<NativeSleepState | null>(null);
  const [working, setWorking] = useState(false);
  const workingRef = useRef(false);
  const mountedRef = useRef(true);
  const [openDrawer, setOpenDrawer] = useState<"power" | "status" | null>(null);

  useEffect(() => {
    mountedRef.current = true;
    return () => { mountedRef.current = false; };
  }, []);

  const request = useRef(0);
  const checking = useRef(false);
  const load = useCallback(async () => {
    const id = ++request.current;
    checking.current = true;
    try {
      const next = await withTimeout(getSleepStatus(), STATUS_TIMEOUT_MS);
      if (mountedRef.current && id === request.current) setSleep(next);
    } catch (error) {
      if (mountedRef.current && id === request.current) {
        setSleep({ available: false, installed: false, error: failureLine(failed(error)), problems: [] });
      }
    } finally {
      if (id === request.current) checking.current = false;
    }
  }, []);

  useEffect(() => {
    void load();
    const timer = globalThis.setInterval(() => {
      if (!workingRef.current && !checking.current) void load();
    }, 5000);
    return () => {
      globalThis.clearInterval(timer);
      request.current++;
    };
  }, [load]);

  useEffect(() => setOpenDrawer(null), [sleep?.provider]);

  const act = async (title: string, op: () => Promise<Result>) => {
    if (workingRef.current) return;
    request.current++;
    workingRef.current = true;
    setWorking(true);
    try {
      const res = await op();
      toaster.toast({ title, body: res.ok === false ? failureLine(res) : text.success });
    } catch (error) {
      toaster.toast({ title, body: failureLine(failed(error)) });
    } finally {
      workingRef.current = false;
      if (mountedRef.current) setWorking(false);
      await load();
    }
  };

  const confirmAction = (title: string, op: () => Promise<Result>) => {
    showModal(<ConfirmModal
      strTitle={title}
      strDescription="movacx/bc250-native-sleep"
      strOKButtonText={title}
      onOK={() => void act(title, op)}
    />);
  };

  if (!sleep) {
    return <section style={{ marginBottom: 12 }}>
      <SectionTitle title={text.sleepTab} />
      <div style={{ color: tokens.colors.subtle, fontSize: 13, padding: "6px 2px" }}>{text.sleepLoading}</div>
    </section>;
  }

  if (sleep.error) {
    return <section style={{ marginBottom: 12 }}>
      <SectionTitle title={text.sleepTab} />
      <p className="bc250-note" role="alert" style={{ color: tokens.colors.red }}>{sleep.error}</p>
      <ActionRow><Action label={text.sleepRefresh} disabled={working} onActivate={() => void load()} /></ActionRow>
    </section>;
  }

  if (!sleep.available || !sleep.installed) {
    return <section style={{ marginBottom: 12 }}>
      <SectionTitle title={text.sleepTab} />
      <div style={{ padding: "10px 10px" }}>
        <div style={{ color: tokens.colors.text, fontSize: 13, fontWeight: 650, marginBottom: 4 }}>{text.sleepNotInstalled}</div>
        <div style={{ color: tokens.colors.subtle, fontSize: 13, lineHeight: 1.4 }}>{text.sleepInstallHint}</div>
        <ActionRow><Action label={text.sleepRefresh} disabled={working} onActivate={() => void load()} /></ActionRow>
      </div>
    </section>;
  }

  if (sleep.provider === "superkeka") {
    const modes = [
      ...(sleep.s3_ready ? [{ key: "s3", label: text.sleepModeS3 }] : []),
      ...(sleep.hibernate_ready ? [{ key: "hibernate", label: text.sleepModeS4 }] : []),
    ];
    return <section style={{ marginBottom: 8 }}>
      <SectionTitle title="superkeka/bc250-sleep" />
      <StatusRow label="ACPI S3" value={sleep.s3_ready ? text.sleepReady : text.sleepOff} active={Boolean(sleep.s3_ready)} />
      <StatusRow label={text.sleepHibernateStatus} value={sleep.hibernate_ready ? text.sleepReady : text.sleepOff} active={Boolean(sleep.hibernate_ready)} />
      {modes.length > 0 && <Choice label={text.sleepMode} value={sleep.mode ?? "s3"} disabled={working}
        options={modes} onChange={(next) => void act(text.sleepTab, () => setSleepMode(next))} />}
      <Choice label={text.sleepPowerOff} value={sleep.shutdown_mode ?? "default"} disabled={working}
        options={[{ key: "default", label: text.sleepShutdownDefault }, { key: "wake", label: text.sleepShutdownWake }]}
        onChange={(next) => void act(text.sleepPowerOff, () => setSleepShutdownMode(next))} />
      <ActionRow><Action label={text.sleepRefresh} disabled={working} onActivate={() => void load()} /></ActionRow>
    </section>;
  }

  const mode = sleep.mode ?? "s3";
  const shutdownMode = sleep.shutdown_mode ?? "default";
  const diskMode = sleep.hibernate_disk_mode ?? "platform";
  const problems = sleep.problems ?? [];
  const powerSummary = `${shutdownMode === "wake" ? text.sleepShutdownWake : text.sleepShutdownDefault} · ${diskMode === "shutdown" ? text.sleepDiskShutdown : text.sleepDiskPlatform}`;
  const statusSummary = problems.length ? `${problems.length}` : sleep.s3_ready ? text.sleepReady : text.sleepOff;
  const statusTone = sleep.pause_active ? tokens.colors.amber : sleep.s3_ready ? tokens.colors.green : tokens.colors.red;
  const headerStatus = sleep.pause_active ? text.sleepModePause : sleep.bios ? `BIOS ${sleep.bios}` : statusSummary;

  return <section style={{ marginBottom: 8 }}>
    <SectionTitle
      title="movacx/bc250-native-sleep"
      trailing={<small style={{ color: statusTone }}>{headerStatus}</small>}
    />

    <Choice label={text.sleepMode} value={mode} disabled={working}
      options={[
        { key: "s3", label: `${text.sleepModeS3} · ACPI` },
        { key: "hibernate", label: `${text.sleepModeS4} · ${text.sleepDiskStorage}` },
        { key: "pause", label: `${text.sleepModePause} · ${sleep.unlocked_8_cores ? text.sleepEightCores : text.sleepInstant}` },
      ]}
      onChange={(next) => void act(text.sleepTab, () => setSleepMode(next))} />
    {mode === "s3" && sleep.unlocked_8_cores ? (
      <p className="bc250-note" style={{ color: tokens.colors.amber, marginTop: 6 }}>{text.sleepUnlockedWarn}</p>
    ) : null}

    <SectionTitle title={text.sleepActions} />
    <ActionRow marginBottom={6}>
      <Action
        label={sleep.pause_active ? text.sleepResumeNow : text.sleepNow}
        primary
        disabled={working}
        onActivate={() => confirmAction(sleep.pause_active ? text.sleepResumeNow : text.sleepNow, sleep.pause_active ? triggerWake : triggerSleep)}
      />
      <Action
        label={sleep.pause_active ? text.sleepNow : text.sleepPauseNow}
        disabled={working}
        onActivate={() => confirmAction(sleep.pause_active ? text.sleepNow : text.sleepPauseNow, sleep.pause_active ? triggerSleep : triggerPause)}
      />
      <Action
        label={text.sleepHibernateNow}
        fullWidth
        disabled={working || !sleep.hibernate_ready}
        onActivate={() => confirmAction(text.sleepHibernateNow, triggerHibernate)}
      />
    </ActionRow>

    <Focusable flow-children="down" onCancel={openDrawer === "power" ? (event) => { event.preventDefault(); event.stopPropagation(); setOpenDrawer(null); } : undefined}>
      <DisclosureRow
        label={text.sleepPowerOff}
        value={powerSummary}
        open={openDrawer === "power"}
        onActivate={() => setOpenDrawer(openDrawer === "power" ? null : "power")}
      />
      {openDrawer === "power" ? (
        <Drawer>
          <Choice
            label="S5"
            disabled={working}
            value={shutdownMode}
            onChange={(next) => { if (next !== shutdownMode) void act(text.sleepPowerOff, () => setSleepShutdownMode(next)); }}
            options={[
              { key: "default", label: text.sleepShutdownDefault },
              { key: "wake", label: text.sleepShutdownWake },
            ]}
          />
          <Choice
            label={text.sleepHibernateDisk}
            disabled={working}
            value={diskMode}
            onChange={(next) => { if (next !== diskMode) void act(text.sleepHibernateDisk, () => setSleepHibernateMode(next)); }}
            options={[
              { key: "platform", label: text.sleepDiskPlatform },
              { key: "shutdown", label: text.sleepDiskShutdown },
            ]}
          />
        </Drawer>
      ) : null}
    </Focusable>

    <Focusable flow-children="down" onCancel={openDrawer === "status" ? (event) => { event.preventDefault(); event.stopPropagation(); setOpenDrawer(null); } : undefined}>
      <DisclosureRow
        label={text.sleepStatus}
        value={statusSummary}
        warn={problems.length > 0 || !sleep.s3_ready}
        open={openDrawer === "status"}
        onActivate={() => setOpenDrawer(openDrawer === "status" ? null : "status")}
      />
      {openDrawer === "status" ? (
        <Drawer>
          <StatusRow label="ACPI S3" value={sleep.s3_ready ? text.sleepReady : text.sleepOff} active={Boolean(sleep.s3_ready)} />
          <StatusRow label={text.sleepHibernateStatus} value={sleep.hibernate_ready ? text.sleepReady : text.sleepOff} active={Boolean(sleep.hibernate_ready)} />
          <StatusRow label={text.sleepModule} value={sleep.bc250_pm_loaded ? text.sleepReady : text.sleepOff} active={Boolean(sleep.bc250_pm_loaded)} />
          <StatusRow label={text.sleepThreads} value={`${sleep.cpu_threads_online || "—"} / ${sleep.cpu_threads_present ?? "—"}`} active={null} />
          {problems.length ? (
            <div style={{ background: tokens.colors.amber_soft, border: `1px solid ${tokens.colors.amber}`, borderRadius: 4, color: tokens.colors.amber, fontSize: 13, lineHeight: 1.35, marginTop: 6, padding: "6px 8px" }}>
              {problems.map((p, idx) => <div key={idx}>• {p}</div>)}
            </div>
          ) : null}
        </Drawer>
      ) : null}
    </Focusable>
  </section>;
}

function ReportsTab() {
  const [items, setItems] = useState<DiagnosticEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [working, setWorking] = useState(false);
  const [openIndex, setOpenIndex] = useState<number | null>(null);
  const [error, setError] = useState("");
  const mountedRef = useRef(true);
  const workingRef = useRef(false);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const reply = await withTimeout(getDiagnostics(), STATUS_TIMEOUT_MS);
      if (!mountedRef.current) return;
      if (reply.ok === false) setError(failureLine(reply));
      else { setError(""); setItems(reply.items ?? []); }
    } catch (failure) {
      if (mountedRef.current) setError(failureLine(failed(failure)));
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    mountedRef.current = true;
    void load();
    return () => { mountedRef.current = false; };
  }, [load]);

  const send = async (index: number, at = -1) => {
    if (workingRef.current) return;
    workingRef.current = true;
    setWorking(true);
    try {
      const reply = await withTimeout(sendDiagnosticReport(index, at), 60_000);
      if (reply.ok === false) {
        // The helper's own sentence, not the generic "could not be verified".
        const reason = reply.error ? String(reply.error).replace(/^(?:ERR\s+)?QUICK_ACCESS_[A-Z0-9_]+:\s*/, "") : failureLine(reply);
        toaster.toast({ title: text.reportsTab, body: reason });
        if (mountedRef.current) setError(reason);
      } else {
        if (mountedRef.current) setError("");
        toaster.toast({
          title: text.reportsTab,
          body: text.reportsSent.replace("{id}", String(reply.id || "OK")),
        });
      }
    } catch (failure) {
      toaster.toast({ title: text.reportsTab, body: failureLine(failed(failure)) });
    } finally {
      workingRef.current = false;
      if (mountedRef.current) setWorking(false);
    }
  };

  const clear = () => {
    showModal(<ConfirmModal
      strTitle={text.reportsClear}
      strDescription={text.reportsTab}
      bDestructiveWarning
      strOKButtonText={text.reportsClear}
      onOK={() => {
        if (workingRef.current) return;
        workingRef.current = true;
        setWorking(true);
        void clearDiagnostics()
          .then((reply) => {
            if (reply.ok === false) toaster.toast({ title: text.reportsTab, body: failureLine(reply) });
            else if (mountedRef.current) { setItems([]); setOpenIndex(null); }
          })
          .catch((failure) => toaster.toast({ title: text.reportsTab, body: failureLine(failed(failure)) }))
          .finally(() => { workingRef.current = false; if (mountedRef.current) setWorking(false); });
      }}
    />);
  };

  return <section>
    <SectionTitle title={text.reportsTab} trailing={items.length ? <small>{items.length}</small> : undefined} />
    {error ? <p className="bc250-note" role="alert" style={{ color: tokens.colors.red }}>{error}</p> : null}
    <ActionRow marginBottom={6}>
      <Action label={text.reportsSendAll} primary disabled={working || !items.length} onActivate={() => void send(-1)} />
      <Action label={text.reportsClear} danger disabled={working || !items.length} onActivate={clear} />
    </ActionRow>
    {loading ? <p className="bc250-note" role="status">{text.sensorReading}</p>
      : !items.length ? <p className="bc250-note">{text.reportsEmpty}</p>
      : <Focusable flow-children="down">
        {items.map((item, index) => {
          const code = item.code || "BC250-GENERAL-001";
          const when = typeof item.at === "number" ? new Date(item.at * 1000).toLocaleString() : "";
          const shortDate = typeof item.at === "number" ? new Date(item.at * 1000).toLocaleDateString() : undefined;
          return <CollapsibleSection
            key={`${item.at ?? index}-${index}`}
            label={item.module ? `${item.module} · ${code}` : code}
            value={shortDate}
            open={openIndex === index}
            onToggle={() => setOpenIndex(openIndex === index ? null : index)}
          >
            {item.target ? <Reading label={text.reportTarget} value={item.target} /> : null}
            {when ? <Reading label={text.reportRecorded} value={when} /> : null}
            {item.error ? <p className="bc250-note" style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{item.error}</p> : null}
            <ActionRow>
              <Action label={text.reportsSend} primary disabled={working} onActivate={() => void send(index, item.at ?? -1)} />
            </ActionRow>
          </CollapsibleSection>;
        })}
      </Focusable>}
  </section>;
}

const LANGUAGE_CHOICES: { key: QuickAccessLanguageSetting; label: string }[] = [
  { key: "en", label: "English" },
  { key: "es", label: "Español (España)" },
  { key: "es-419", label: "Español (Latinoamérica)" },
  { key: "pt", label: "Português" },
  { key: "ru", label: "Русский" },
  { key: "pl", label: "Polski" },
  { key: "de", label: "Deutsch" },
  { key: "uk", label: "Українська" },
];

const accentLabel = (key: AccentKey): string => ({
  blue: text.accentBlue, orange: text.accentOrange, cyan: text.accentCyan,
  white: text.accentWhite, purple: text.accentPurple, green: text.accentGreen,
}[key]);

function SettingsTab({ settings, setSettings }: {
  settings: QuickAccessSettings; setSettings: (next: QuickAccessSettings) => void;
}) {
  const [langSetting, setLangSetting] = useState<QuickAccessLanguageSetting>(() => getQuickAccessLanguageSetting());
  const restoreAppearance = () => setSettings({
    ...settings, accent: DEFAULT_SETTINGS.accent, sensorLayout: DEFAULT_SETTINGS.sensorLayout,
  });
  return <section className="bc250-settings">
    <SectionTitle title={text.settingsTab} />
    <section className="bc250-settings-section">
      <h3>{text.panelAppearance}</h3>
      <Choice label={text.language} value={langSetting}
        options={[{ key: "auto", label: text.automatic }, ...LANGUAGE_CHOICES]}
        onChange={(next) => {
          const chosen = next as QuickAccessLanguageSetting;
          setLangSetting(chosen);
          setQuickAccessLanguageSetting(chosen);
        }} />
      <Choice label={text.accentColor} value={settings.accent}
        options={ACCENT_KEYS.map((key) => ({ key, label: accentLabel(key), swatch: ACCENT_SWATCHES[key].focus }))}
        onChange={(accent) => setSettings({ ...settings, accent: accent as AccentKey })} />
      <ListButton label={text.panelResetAppearance} onActivate={restoreAppearance}
        disabled={settings.accent === DEFAULT_SETTINGS.accent && settings.sensorLayout === DEFAULT_SETTINGS.sensorLayout} />
    </section>
    <section className="bc250-settings-section">
      <h3>{text.panelQuick}</h3>
      <Choice label={text.panelEntryView} value={settings.entryView}
        options={[
          { key: "home", label: text.panelHome },
          { key: "last", label: text.panelLastView },
          { key: "monitor", label: text.monitoring },
        ]}
        onChange={(entryView) => setSettings({ ...settings, entryView: entryView as EntryView })} />
      <SwitchRow label={text.launchCoach} description={text.launchCoachHint} checked={settings.launchCoach}
        onChange={(launchCoach) => setSettings({ ...settings, launchCoach })} />
    </section>
    <section className="bc250-settings-section">
      <h3>{text.monitoring}</h3>
      <SensorLayoutSelector value={settings.sensorLayout} onChange={(sensorLayout) => setSettings({ ...settings, sensorLayout })} />
      <Choice label={text.panelDefaultMonitor} value={settings.monitorSection}
        options={[
          { key: "cpu", label: "CPU" },
          { key: "gpu", label: "GPU" },
          { key: "all", label: text.allSensors },
        ]}
        onChange={(monitorSection) => setSettings({ ...settings, monitorSection: monitorSection as MonitorSection })} />
      <Choice label={text.refreshInterval} description={text.refreshIntervalHint}
        value={String(settings.refreshIntervalMs)}
        options={REFRESH_INTERVAL_OPTIONS.map((ms) => ({ key: String(ms), label: `${ms / 1000} s` }))}
        onChange={(ms) => setSettings({ ...settings, refreshIntervalMs: Number(ms) })} />
      <Choice label={text.panelMemoryTimeout} value={String(settings.gddr6Minutes)}
        options={GDDR6_TIMEOUT_OPTIONS.map((minutes) => ({ key: String(minutes), label: `${minutes} min` }))}
        onChange={(minutes) => setSettings({ ...settings, gddr6Minutes: Number(minutes) })} />
    </section>
  </section>;
}

const offeredLaunchCoaches = new Set<string>();
let launchCoachEvent = 0;

function LaunchCoach({ game, presets, account, close }: {
  game: NonNullable<RunningGame>; presets: CommunityPresetResult; account: string; close: () => void;
}) {
  const [scaler, setScaler] = useState("");
  const [generation, setGeneration] = useState("");
  const [proton, setProton] = useState("");
  const [saving, setSaving] = useState(false);
  const savingRef = useRef(false);
  const [error, setError] = useState("");
  const graphics = Boolean(presets.coach_graphics) && (!proton || (presets.coach_mastag ?? []).includes(proton));
  const protonTools = presets.coach_proton ?? [];
  const protonName = (name: string) => ({
    proton_experimental: "Proton Experimental", proton_hotfix: "Proton Hotfix",
    proton_9: "Proton 9", proton_10: "Proton 10", proton_11: "Proton 11",
  } as Record<string, string>)[name] ?? name;
  const keep = { key: "", label: text.unchanged };
  const save = async () => {
    if (savingRef.current || (!scaler && !generation && !proton)) return;
    savingRef.current = true;
    setSaving(true);
    setError("");
    try {
      const override = scaler || generation;
      if (override && !(presets.coach_mastag ?? []).includes(proton || await selectedSteamProton(game.appId, account))) {
        setError(text.launchCoachNeedsProton);
        return;
      }
      await changeSteamPreset(communityTransaction, game.appId, (before) => {
        const after: SteamValues = {};
        if (override) {
          let launch = before.launch_options ?? "";
          if (scaler) launch = mastagGraphicsOption(launch, "scaler", scaler);
          if (generation) launch = mastagGraphicsOption(launch, "frame_generation", generation);
          after.launch_options = launch;
        }
        if (proton) after.compat_tool = proton;
        return after;
      }, {
        ...(override ? { launch_options: "" } : {}),
        ...(proton ? { compat_tool: "" } : {}),
      }, {
        ...(scaler ? { scaler } : {}),
        ...(generation ? { frame_generation: generation } : {}),
      }, false, account);
      toaster.toast({ title: text.launchCoach, body: text.launchCoachNext });
      close();
      notifyGameStore();
    } catch (failure) {
      setError(failureLine(failed(failure)));
    } finally {
      savingRef.current = false;
      setSaving(false);
    }
  };
  return <ModalRoot bDisableBackgroundDismiss={saving} onCancel={() => { if (!savingRef.current) close(); }} bCancelDisabled={saving}>
    <Focusable className="bc250-dialog" flow-children="down" style={accentStyle(ACCENT_SWATCHES[loadSettings().accent])}>
      <PanelStyles />
      <header className="bc250-dialog-header">
        <span>{text.launchCoach}</span>
        {DialogHeader ? <DialogHeader>{game.name}</DialogHeader> : <h2>{game.name}</h2>}
      </header>
      <Focusable className="bc250-dialog-body" flow-children="down">
        <p className="bc250-note">{text.launchCoachNext}</p>
        {protonTools.length ? <>
          <Choice label="Proton" value={proton} disabled={saving} onChange={(value) => {
            setProton(value);
            if (value && !(presets.coach_mastag ?? []).includes(value)) {
              setScaler("");
              setGeneration("");
            }
          }}
            options={[keep, ...protonTools.map((name) => ({ key: name, label: protonName(name) }))]} />
        </> : null}
        {graphics && !proton ? <p className="bc250-note">{text.communityMastagHint}</p> : null}
        {graphics ? <>
          <Choice label={text.communityUpscaler} value={scaler} disabled={saving} onChange={(value) => {
            setScaler(value);
            if (value === "0" && generation === "true") setGeneration("");
          }} options={[keep, { key: "automatic", label: text.communityModeAuto },
            { key: "0", label: text.communityModeOff }, { key: "freefg", label: "FSR 4 RC12" },
            { key: "freefg-hlxfsr4", label: "HLX FSR 4" }, { key: "freefg-hlxdlss", label: "HLX DLSS Model E" }]} />
          <Choice label={text.communityFrameGen} value={generation} disabled={saving} onChange={setGeneration}
            options={[keep, { key: "automatic", label: text.communityModeAuto },
              ...(scaler === "0" ? [] : [{ key: "true", label: text.communityFrameGenOn }]),
              { key: "false", label: text.communityModeOff }]} />
        </> : null}
        {error ? <p className="bc250-note" role="alert">{error}</p> : null}
      </Focusable>
      <ActionRow>
        <Action label={text.cancel} disabled={saving} onActivate={close} />
        <Action label={text.save} primary disabled={saving || !(scaler || generation || proton)} onActivate={() => void save()} />
      </ActionRow>
    </Focusable>
  </ModalRoot>;
}

function hasLaunchCoachOptions(presets: CommunityPresetResult) {
  return presets.ok !== false && Boolean(presets.coach_graphics || presets.coach_proton?.length);
}

function openLaunchCoach(game: NonNullable<RunningGame>, presets: CommunityPresetResult, account: string) {
  const modal = showModal(<LaunchCoach game={game} presets={presets} account={account} close={() => modal.Close()} />);
}

async function offerLaunchCoach(appId: string, name: string) {
  const event = ++launchCoachEvent;
  if (!loadSettings().launchCoach) return;
  try {
    const account = await activeAccount();
    const key = `bc250-quick-access:launch-coach:${account}:${appId}`;
    if (offeredLaunchCoaches.has(key) || globalThis.localStorage?.getItem(key)) return;
    const presets = await getCommunityPresets(appId, name, false);
    if (!presets.installed_game || !(presets.mastag || presets.community?.length) ||
        !hasLaunchCoachOptions(presets) || await activeAccount() !== account ||
        launchCoachEvent !== event || runningGame?.appId !== appId || !loadSettings().launchCoach) return;
    openLaunchCoach({ appId, name }, presets, account);
    offeredLaunchCoaches.add(key);
    try { globalThis.localStorage?.setItem(key, "1"); } catch { /* once for this Steam session */ }
  } catch { /* Steam is launching the game. The settings remain available from Quick Access. */ }
}

type SteamGlobals = typeof globalThis & {
  SteamClient?: {
    GameSessions?: { RegisterForAppLifetimeNotifications?: (callback: (update: { unAppID: number; nInstanceID: number; bRunning: boolean }) => void) => { unregister?: () => void } };
    System?: { RegisterForOnResumeFromSuspend?: (callback: () => void) => { unregister?: () => void } };
  };
};

export default definePlugin(() => {
  // Registered with the plugin, not the panel: per-game profiles follow
  // games while the Quick Access menu is closed, which is nearly always.
  const lifetime = (globalThis as SteamGlobals).SteamClient?.GameSessions?.RegisterForAppLifetimeNotifications?.(onAppLifetime);
  // A game already running when Decky (re)loaded the plugin.
  const current = Router.MainRunningApp;
  if (current?.appid) {
    runningInstances.set(String(current.appid), new Set([0]));
    void onGameStart(String(current.appid), current.display_name || appName(Number(current.appid)));
  }
  return {
    name: "BC250 Quick Access",
    titleView: <div className={staticClasses.Title}>BC250 Quick Access</div>,
    content: <Content />,
    icon: <FaMicrochip />,
    onDismount() { lifetime?.unregister?.(); },
  };
});

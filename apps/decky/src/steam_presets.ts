export type SteamValues = Partial<Record<"launch_options" | "compat_tool", string>>;
export type PresetChoice = {
  mastag_mode?: string;
  scaler?: string;
  frame_generation?: string;
  applied_variant?: string;
  variant_index?: number;
  radv?: { match: string; options: Record<string, string | number | boolean> } | null;
};
export type PresetRecord = PresetChoice & { backup?: Record<string, unknown> };
type Pending = { id: string; before: SteamValues; after: SteamValues };
type Step = "status" | "begin" | "commit" | "abort";
type Payload = { id?: string; before?: SteamValues; after?: SteamValues; restore?: boolean; choice?: PresetChoice };
export type PresetRPC = (appId: string, account: string, action: Step, data: Payload) =>
  Promise<{ ok?: boolean; error?: string; pending?: Pending | null; current?: PresetRecord }>;

type AppDetails = { strLaunchOptions?: string; strCompatToolName?: string; nCompatToolPriority?: number };
type SteamAPI = {
  WebChat?: { GetCurrentUserAccountID?: () => Promise<number> };
  Apps?: {
    RegisterForAppDetails?: (id: number, callback: (info: AppDetails) => void) => { unregister: () => void };
    SetAppLaunchOptions?: (id: number, value: string) => void | Promise<void>;
    SpecifyCompatTool?: (id: number, value: string) => void | Promise<void>;
  };
};
const fields = ["launch_options", "compat_tool"] as const;
const missingAPI = "Steam could not report or verify the current game settings. Open Desktop Mode to manage this preset.";
const steamAPI = () => (globalThis as unknown as { SteamClient?: SteamAPI }).SteamClient;

export async function activeAccount(): Promise<string> {
  const id = await steamAPI()?.WebChat?.GetCurrentUserAccountID?.();
  if (!Number.isInteger(id) || id! <= 0 || id! > 0xFFFFFFFF) throw new Error(missingAPI);
  return String(id);
}

export function mastagGraphicsOption(options: string, field: "scaler" | "frame_generation", value: string) {
  const key = field === "scaler" ? "PROTON_USE_OPTISCALER" : "BC250_OPTISCALER_EXTRA";
  const allowed = field === "scaler"
    ? ["0", "freefg-all", "freefg-hlxfsr4", "freefg-hlxfsr4full", "freefg", "freefg-hlxdlss", "freefg-hlxdlssk"]
    : ["FrameGen.Enabled=true", "FrameGen.Enabled=false"];
  const token = field === "frame_generation" && value !== "automatic" ? "FrameGen.Enabled=" + value : value;
  if (token !== "automatic" && !allowed.includes(token)) throw new Error("Unsupported MastaG graphics setting.");
  if (field === "frame_generation" && value === "true" && /(?:^|\s)PROTON_USE_OPTISCALER=0(?=\s|$)/.test(options)) {
    throw new Error("FreeFG requires OptiScaler.");
  }
  const offset = options.indexOf("%command%");
  const head = offset < 0 ? options : options.slice(0, offset);
  const pattern = new RegExp("(?<!\\S)" + key + "=([^\\s]+)(?=\\s|$)", "g");
  const matches = [...head.matchAll(pattern)];
  if (matches.length > 1 || matches.some((match) => !allowed.includes(match[1])) ||
      (!matches.length && new RegExp("\\b" + key + "\\s*=").test(head))) {
    throw new Error("Edit the existing OptiScaler launch override in Steam first.");
  }
  if (token === "automatic" && !matches.length) return options;
  const stripped = head.replace(pattern, "").trim();
  const rest = offset < 0 ? ["%command%", stripped].filter(Boolean).join(" ")
    : [stripped, options.slice(offset)].filter(Boolean).join(" ");
  const prefix = /^BC250_GAME_PRESET=(?:matching|everything|0)\s+/.exec(rest)?.[0] ?? "";
  if (token === "automatic") return rest;
  return prefix + key + "=" + token + " " + rest.slice(prefix.length);
}

async function readSteam(appId: string, wanted: SteamValues): Promise<SteamValues> {
  if (!Object.keys(wanted).length) return {};
  const apps = steamAPI()?.Apps;
  if (!apps?.RegisterForAppDetails) throw new Error(missingAPI);
  const details = await new Promise<AppDetails>((resolve, reject) => {
    let handle: { unregister: () => void } | undefined;
    const timer = setTimeout(() => {
      handle?.unregister();
      reject(new Error(missingAPI));
    }, 2500);
    try {
      handle = apps.RegisterForAppDetails!(Number(appId), (value) => {
        clearTimeout(timer);
        queueMicrotask(() => handle?.unregister());
        resolve(value);
      });
    } catch (error) {
      clearTimeout(timer);
      reject(error);
    }
  });
  const values: SteamValues = {};
  if (wanted.launch_options !== undefined) {
    if (typeof details.strLaunchOptions !== "string") throw new Error(missingAPI);
    values.launch_options = details.strLaunchOptions;
  }
  if (wanted.compat_tool !== undefined) {
    if (typeof details.strCompatToolName !== "string" || !Number.isInteger(details.nCompatToolPriority)) {
      throw new Error(missingAPI);
    }
    values.compat_tool = details.nCompatToolPriority! >= 250 ? details.strCompatToolName : "";
  }
  return values;
}

async function writeSteam(appId: string, account: string, values: SteamValues, expected: SteamValues) {
  for (const key of fields) {
    const target = values[key];
    if (target === undefined) continue;
    if (await activeAccount() !== account) throw new Error("The active Steam account changed.");
    const actual = (await readSteam(appId, { [key]: target }))[key];
    if (actual === target) continue;
    if (actual !== expected[key]) throw new Error("The game settings changed in Steam.");
    const apps = steamAPI()?.Apps;
    const setter = key === "launch_options" ? apps?.SetAppLaunchOptions : apps?.SpecifyCompatTool;
    if (!setter) throw new Error(missingAPI);
    if (await activeAccount() !== account) throw new Error("The active Steam account changed.");
    await setter.call(apps, Number(appId), target);
    let verified = false;
    for (let attempt = 0; attempt < 8 && !verified; attempt++) {
      if (await activeAccount() !== account) throw new Error("The active Steam account changed.");
      verified = (await readSteam(appId, { [key]: target }))[key] === target;
      if (!verified) await new Promise((resolve) => setTimeout(resolve, 125));
    }
    if (!verified) throw new Error(missingAPI);
  }
}

async function step(rpc: PresetRPC, appId: string, account: string, action: Step, data: Payload = {}) {
  const result = await rpc(appId, account, action, data);
  if (result.ok !== true) throw new Error(result.error || "Could not save the game preset.");
  return result;
}

export async function presetStatus(rpc: PresetRPC, appId: string) {
  return step(rpc, appId, await activeAccount(), "status");
}

export async function selectedSteamProton(appId: string, account: string): Promise<string> {
  if (await activeAccount() !== account) throw new Error("The active Steam account changed.");
  return (await readSteam(appId, { compat_tool: "" })).compat_tool ?? "";
}

const writingPresets = new Set<string>();

export async function changeSteamPreset(
  rpc: PresetRPC, appId: string, build: (before: SteamValues) => SteamValues,
  wanted: SteamValues, choice: PresetChoice = {}, restore = false, expectedAccount?: string,
): Promise<void> {
  const account = await activeAccount();
  if (expectedAccount !== undefined && account !== expectedAccount) throw new Error("The active Steam account changed.");
  const key = `${account}:${appId}`;
  if (writingPresets.has(key)) throw new Error("Another change to this game's settings is still running.");
  writingPresets.add(key);
  try {
    await updateSteamPreset(rpc, appId, account, build, wanted, choice, restore);
  } finally {
    writingPresets.delete(key);
  }
}

async function updateSteamPreset(
  rpc: PresetRPC, appId: string, account: string, build: (before: SteamValues) => SteamValues,
  wanted: SteamValues, choice: PresetChoice, restore: boolean,
) {
  const status = await step(rpc, appId, account, "status");
  if (status.pending) {
    await writeSteam(appId, account, status.pending.before, status.pending.after);
    await step(rpc, appId, account, "abort", { id: status.pending.id });
    if (restore && !status.current?.backup && !status.current?.radv) return;
  }
  const fieldsToRead = restore
    ? Object.fromEntries(Object.keys(status.current?.backup ?? {}).map((key) => [key, ""]))
    : wanted;
  const before = await readSteam(appId, fieldsToRead);
  const after = restore ? {} : build(before);
  const started = await step(rpc, appId, account, "begin", { before, after, choice, restore });
  const operation = started.pending;
  if (!operation) throw new Error("Steam preset backup could not be verified.");
  try {
    await writeSteam(appId, account, operation.after, operation.before);
    if (await activeAccount() !== account) throw new Error("The active Steam account changed.");
    await step(rpc, appId, account, "commit", { id: operation.id });
  } catch (error) {
    // A lost RPC reply may mean that the commit succeeded. Recover only when
    // the backend still owns this exact transaction.
    const status = await step(rpc, appId, account, "status");
    if (status.pending?.id !== operation.id) throw error;
    await writeSteam(appId, account, operation.before, operation.after);
    await step(rpc, appId, account, "abort", { id: operation.id });
    throw error;
  }
}

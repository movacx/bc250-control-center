import { callable } from "@decky/api";
import { ConfirmModal, Focusable, showModal, TextField } from "@decky/ui";
import { useCallback, useEffect, useRef, useState } from "react";
import { text, type QuickAccessTextKey } from "./i18n";
import { Action, ActionRow, ListButton, Reading, SwitchRow } from "./panel";

type BootItem<T> = { active: T; configured: T; managed: T; external: boolean; supported?: boolean };
type BootState = {
  available: boolean;
  backend: string;
  distro: string;
  smt?: { control: string; supported: boolean };
  allowed: string[];
  arguments: Record<string, BootItem<boolean>>;
  parameters: Record<string, { supported: boolean }>;
  values: Record<string, BootItem<string | null>>;
};
type BootResult = { ok: boolean; boot?: BootState; error?: string };
type ParameterKind = "switch" | "value" | "smt-live";

const readBootParameters = callable<[], BootResult>("boot_parameters");
const writeBootParameter = callable<[ParameterKind, string, string], BootResult>("set_boot_parameter");

const switches: { argument: string; label: QuickAccessTextKey; mastag?: boolean; warning?: QuickAccessTextKey }[] = [
  { argument: "mitigations=off", label: "bootDisableMitigations", warning: "bootMitigationsWarning" },
  { argument: "nosmt", label: "bootDisableSmt" },
  { argument: "loglevel=0", label: "bootMuteMessages" },
  { argument: "amdgpu.sched_policy=2", label: "bootNonHws" },
  { argument: "nvme.poll_queues=1", label: "bootNvmePollQueues" },
  { argument: "sysctl.kernel.kexec_load_disabled=1", label: "bootKexec", warning: "bootKexecWarning" },
  { argument: "iommu.passthrough=0", label: "bootIommu", warning: "bootIommuWarning" },
  { argument: "intel_iommu=on", label: "bootIntelIommu", warning: "bootIntelIommuWarning" },
  { argument: "lockdown=integrity", label: "bootLockdown", warning: "bootLockdownWarning" },
  { argument: "lsm=landlock,lockdown,yama,integrity,apparmor,bpf", label: "bootLsm", warning: "bootLsmWarning" },
  { argument: "modules-load=bc250_memory", label: "bootGddr6", warning: "bootGddr6Warning" },
  { argument: "modprobe.blacklist=bc250_memory", label: "bootSmuGuard" },
  { argument: "amdgpu.bc250_cc_write_mode=3", label: "bootUnlockCu", mastag: true, warning: "bootCuWarning" },
  { argument: "amdgpu.bc250_dynamic_uma=1", label: "bootDynamicUma", mastag: true },
  { argument: "amdgpu.cyan_skillfish_dynamic_uma=0", label: "bootDynamicUmaOptout" },
  { argument: "amdgpu.bc250_hdmi21=0", label: "bootDisableHdmi21", mastag: true },
  { argument: "amdgpu.cs_relink_ms=0", label: "bootDisableRelink", mastag: true },
  { argument: "amdgpu.bc250_ch7218_quirk=1", label: "bootCh7218Fix", mastag: true },
  { argument: "amdgpu.bc250_ch7218_vrr=1", label: "bootCh7218Vrr", mastag: true },
  { argument: "amdgpu.bc250_pcon_force_dsc=1", label: "bootForceDsc", mastag: true },
  { argument: "amdgpu.cs_relink_at_boot=1", label: "bootRelink", mastag: true },
];

const valueOptions = [
  { argument: "amdgpu.bc250_cc_wgp_mask", label: "bootWgpMask", format: "bootWgpFormat",
    pattern: /^0x[01]?[0-9a-f](?:,0x[01]?[0-9a-f]){3}$/i },
  { argument: "amdgpu.bc250_hdr10plus_vsif", label: "bootHdr10", format: "bootHdrFormat",
    pattern: /^8b8490[0-9a-f]{48}$/i },
] as const;

const bootLoaderNames: Record<string, string> = {
  "rpm-ostree": "rpm-ostree",
  grub: "GRUB", "steamos-grub": "GRUB (SteamOS)", grubby: "GRUB / grubby",
  limine: "Limine", "limine-conf": "Limine", refind: "rEFInd",
};

function parameterStatus<T>(item: BootItem<T>, configured: string) {
  if (item.external && !item.managed) return text.bootExternal;
  return item.configured === item.active ? configured : text.bootPendingRestart;
}

export function BootParameters({ busy }: { busy: boolean }) {
  const [boot, setBoot] = useState<BootState | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [editor, setEditor] = useState<string | null>(null);
  const [returnFocus, setReturnFocus] = useState<string | null>(null);
  const [draft, setDraft] = useState("");
  const pending = useRef(false);
  const mounted = useRef(true);
  useEffect(() => {
    mounted.current = true;
    return () => { mounted.current = false; };
  }, []);

  const request = useCallback(async (operation: () => Promise<BootResult>) => {
    if (pending.current) return;
    pending.current = true;
    setLoading(true);
    setError("");
    try {
      const result = await operation();
      if (!mounted.current) return;
      if (result.ok && result.boot) setBoot(result.boot);
      else setError((result.error || text.error).replace(/^QUICK_ACCESS_BOOT:\s*/, ""));
    } catch (reason) {
      if (!mounted.current) return;
      setError(reason instanceof Error ? reason.message : text.error);
    } finally {
      pending.current = false;
      if (mounted.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!busy) void request(readBootParameters);
  }, [busy, request]);

  const blocked = busy || loading || (Boolean(error) && !boot);
  const confirm = (kind: ParameterKind, argument: string, value: string, label: string, warning?: string) => {
    const desc = kind === "smt-live" ? text.bootSmtLiveNote : [warning, text.bootAfterRestart].filter(Boolean).join(" ");
    const okLabel = kind === "smt-live" ? text.apply : (value === "" || value === "off" ? text.bootRestoreDefault : text.apply);
    showModal(<ConfirmModal
      strTitle={label}
      strDescription={desc}
      strOKButtonText={okLabel}
      bDestructiveWarning={Boolean(warning)}
      onOK={() => {
        setEditor(null);
        void request(() => writeBootParameter(kind, argument, value));
      }} />);
  };

  const switchRows = (mastag: boolean) => boot && boot.available ? switches.flatMap((spec) => {
    if (Boolean(spec.mastag) !== mastag) return [];
    if (spec.label === "bootLsm" && boot.distro !== "ubuntu" && !boot.arguments[spec.argument]?.managed) return [];
    if (spec.argument === "modules-load=bc250_memory" && boot.arguments["modprobe.blacklist=bc250_memory"]?.configured) return [];
    const item = boot.arguments[spec.argument];
    if (!item || !boot.allowed.includes(spec.argument)) return [];
    const supported = boot.parameters[spec.argument]?.supported ?? true;
    if (!supported && !item.managed && !item.configured && !item.active) return [];
    const enable = !item.managed;
    return [<SwitchRow key={spec.argument}
      label={text[spec.label]} checked={item.configured}
      description={!supported && item.managed ? text.bootIsUnsupported : item.external || item.configured !== item.active ? parameterStatus(item, item.configured ? text.enabled : text.disabled) : undefined}
      danger={item.configured !== item.active}
      disabled={blocked || (item.external && !item.managed) || (!supported && enable)}
      onChange={() => confirm("switch", spec.argument, enable ? "on" : "off", text[spec.label],
        enable && spec.warning ? text[spec.warning] : undefined)} />];
  }) : [];

  const mastagRows = switchRows(true);
  const advancedRows = boot?.available && boot.backend !== "steamos-grub" ? valueOptions.flatMap((spec) => {
    const item = boot.values[spec.argument];
    if (!item || (!item.supported && !item.managed && item.configured === item.active)) return [];
    const value = draft.trim();
    const valid = spec.pattern.test(value) && (spec.argument !== "amdgpu.bc250_cc_wgp_mask" || value.split(",").some((part) => parseInt(part, 16) !== 0));
    const open = editor === spec.argument;
    const canEdit = item.supported && !item.external;
    return [<Focusable key={spec.argument} flow-children="down" onCancel={open ? (event) => {
      event.preventDefault();
      event.stopPropagation();
      setEditor(null);
      setReturnFocus(spec.argument);
    } : undefined}>
      <ListButton label={text[spec.label]} expanded={open}
        focusOnMount={!open && returnFocus === spec.argument}
        detail={!item.supported && item.managed ? text.bootIsUnsupported : undefined}
        value={parameterStatus(item, item.configured ? text.enabled : text.disabled)}
        warning={item.configured !== item.active}
        disabled={blocked || (!canEdit && !item.managed)}
        onActivate={() => {
          setReturnFocus(null);
          setDraft(item.configured ?? "");
          setEditor(open ? null : spec.argument);
        }} />
      {open ? <div className="bc250-drawer">
        {canEdit ? <TextField label={text[spec.label]} description={text[spec.format]} value={draft}
          disabled={blocked} focusOnMount onChange={(event) => setDraft(event.target.value)} /> : null}
        {canEdit && draft && !valid ? <p className="bc250-note">{text.bootInvalidValue}</p> : null}
        <ActionRow>
          {canEdit ? <Action label={text.apply} disabled={blocked || !valid || value === item.configured}
            onActivate={() => confirm("value", spec.argument, value, text[spec.label])} /> : null}
          {item.managed ? <Action label={text.bootRestoreDefault} disabled={blocked}
            onActivate={() => confirm("value", spec.argument, "", text[spec.label])} /> : null}
        </ActionRow>
      </div> : null}
    </Focusable>];
  }) : [];

  return <section className="bc250-compact-section">
    <div className="bc250-heading"><h2>{text.bootParameters}</h2></div>
    {boot?.distro ? <Reading label={text.bootDistro} value={boot.distro} /> : null}
    {boot ? <Reading label={text.bootLoader} value={bootLoaderNames[boot.backend] ?? text.unavailable} /> : null}
    {loading ? <p className="bc250-note" role="status">{text.bootLoading}</p> : null}
    {error ? <p className="bc250-note bc250-game-details" role="alert">{error}</p> : null}
    {boot && !boot.available ? <p className="bc250-note">{text.bootUnsupported}</p> : null}
    {switchRows(false)}
    {boot?.available && boot.smt?.supported ? <SwitchRow
      key="smt-live"
      label={text.bootSmtLive}
      checked={boot.smt.control === "on"}
      description={text.bootSmtLiveNote}
      disabled={blocked}
      onChange={() => confirm("smt-live", "smt", boot.smt?.control === "on" ? "off" : "on", text.bootSmtLive)} /> : null}
    {mastagRows.length || advancedRows.length ? <section className="bc250-settings-section">
      <h3>{text.bootMastag}</h3>
      {mastagRows}
      {advancedRows}
    </section> : null}
    <Action label={text.bootRecheck} disabled={busy || loading} onActivate={() => void request(readBootParameters)} />
  </section>;
}

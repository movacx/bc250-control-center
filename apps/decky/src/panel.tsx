import { Button, Focusable, NavEntryPositionPreferences } from "@decky/ui";
import { type CSSProperties, type ReactNode, createContext, useContext, useEffect, useRef, useState } from "react";

const styles = `
.bc250-panel, .bc250-dialog {
  --bc250-accent: #84b6ff;
  --bc250-wash: rgba(132, 182, 255, .12);
  --bc250-divider: rgba(235, 244, 255, .16);
  --bc250-secondary: #b8c4d3;
  --bc250-foreground: #dce5ef;
  --bc250-focus: #94b4ca;
  --bc250-focus-fill: #263947;
  min-width: 0;
}
.bc250-panel {
  box-sizing: border-box;
  container-type: inline-size;
  padding: 4px 12px 16px;
  width: 100%;
}
.bc250-panel .bc250-menu { display: grid; gap: 4px; }
.bc250-panel .bc250-menu .bc250-list-button {
  padding-inline: 10px;
}
.bc250-panel .bc250-label { display: flex; align-items: center; gap: 10px; min-width: 0; }
.bc250-panel .bc250-label > span { min-width: 0; }
.bc250-icon { display: inline-flex; flex: none; color: inherit; opacity: .85; }
.bc250-icon svg { width: 17px; height: 17px; }
.bc250-panel .bc250-segments .bc250-label { justify-content: center; gap: 5px; }
.bc250-panel .bc250-segments .bc250-icon svg { width: 14px; height: 14px; }
@container (max-width: 340px) {
  .bc250-panel .bc250-segments .bc250-icon { display: none; }
}
.bc250-panel .bc250-profile-editor, .bc250-panel .bc250-compact-section {
  margin: 6px 0 12px;
}
.bc250-panel .bc250-game-details { overflow-wrap: anywhere; white-space: pre-wrap; margin: 7px 0; }
.bc250-panel .bc250-profile-actions { margin-top: 8px; }
.bc250-panel .bc250-settings-section + .bc250-settings-section {
  border-top: 1px solid var(--bc250-divider);
  margin-top: 10px;
  padding-top: 7px;
}
.bc250-panel .bc250-settings-section h3 {
  color: var(--bc250-secondary);
  font-size: 13px;
  font-weight: 600;
  padding: 4px 8px;
}
.bc250-panel .bc250-segments { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px; margin: 5px 0 12px; }
.bc250-panel .bc250-segments .bc250-button { padding: 5px; }
.bc250-panel .bc250-segments[data-count="2"] { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.bc250-panel .bc250-segments[data-count="3"] { grid-template-columns: repeat(3, minmax(0, 1fr)); }
@container (max-width: 300px) {
  .bc250-panel .bc250-segments[data-count="4"] { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.bc250-panel .bc250-callout {
  border-top: 1px solid var(--bc250-divider);
  margin: 8px 0;
  padding: 4px 0;
}
.bc250-panel .bc250-back { color: var(--bc250-secondary); margin-bottom: 4px; }

.bc250-panel h2, .bc250-panel h3, .bc250-dialog h2 {
  font-size: 16px;
  font-weight: 600;
  line-height: 1.25;
  margin: 0;
  min-width: 0;
  overflow-wrap: anywhere;
}
.bc250-panel .bc250-heading {
  align-items: baseline;
  border-bottom: 1px solid var(--bc250-divider);
  display: flex;
  gap: 10px;
  justify-content: space-between;
  margin: 8px 0 4px;
  padding: 4px 8px 7px;
}
.bc250-panel .bc250-button, .bc250-dialog .bc250-button {
  box-sizing: border-box;
  font-size: 14px;
  line-height: 1.3;
  min-height: 38px;
  min-width: 0;
  overflow-wrap: anywhere;
  white-space: normal;
}
.bc250-panel .bc250-button:focus-visible, .bc250-dialog .bc250-button:focus-visible {
  outline: 2px solid currentColor;
  outline-offset: -2px;
}
.bc250-panel .bc250-list-button, .bc250-dialog .bc250-list-button {
  align-items: center;
  color: inherit;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 8px;
  padding: 9px 8px;
  text-align: start;
  width: 100%;
}
.bc250-panel .bc250-list-button:not(.bc250-menu-button), .bc250-dialog .bc250-list-button {
  background: transparent;
  border: 0;
  border-radius: 0;
}
.bc250-panel .bc250-list-button:hover, .bc250-dialog .bc250-list-button:hover { background: rgba(235, 244, 255, .1); }
.bc250-panel .bc250-button[data-bc250-focused="true"], .bc250-dialog .bc250-button[data-bc250-focused="true"] {
  background: rgba(235, 244, 255, .14);
  outline: 2px solid #e8f3ff;
  outline-offset: -2px;
}
.bc250-panel .bc250-list-button > span, .bc250-dialog .bc250-list-button > span { min-width: 0; }
.bc250-panel .bc250-row-end, .bc250-dialog .bc250-row-end { display: flex; align-items: center; gap: 8px; text-align: end; }
.bc250-panel .bc250-row-end > small, .bc250-dialog .bc250-row-end > small { max-width: min(132px, 35vw); }
.bc250-panel .bc250-button[aria-current="true"], .bc250-dialog .bc250-button[aria-current="true"],
.bc250-panel .bc250-primary, .bc250-dialog .bc250-primary {
  background: var(--bc250-wash);
  border-bottom-color: var(--bc250-accent);
}
.bc250-panel .bc250-button[aria-current="true"] .bc250-row-end, .bc250-dialog .bc250-button[aria-current="true"] .bc250-row-end { color: var(--bc250-accent); }
.bc250-swatch { display: inline-block; width: .72em; height: .72em; border: 1px solid rgba(255, 255, 255, .26); border-radius: 50%; margin-inline-end: 7px; }

.bc250-panel .bc250-list-button small, .bc250-dialog .bc250-list-button small { font-size: 12px; opacity: .83; overflow-wrap: anywhere; }
.bc250-panel .bc250-list-button small.bc250-description, .bc250-dialog .bc250-list-button small.bc250-description { display: block; margin-top: 2px; }
.bc250-panel .bc250-list-button[aria-expanded="true"], .bc250-dialog .bc250-list-button[aria-expanded="true"] { font-weight: 600; }
.bc250-panel .bc250-expand, .bc250-dialog .bc250-expand { flex: none; opacity: .72; }
.bc250-panel .bc250-actions, .bc250-dialog .bc250-actions {
  display: flex;
  gap: 8px;
  width: 100%;
}
.bc250-panel .bc250-actions > *, .bc250-dialog .bc250-actions > * { flex: 1; }
.bc250-panel .bc250-reading {
  border-bottom: 1px solid var(--bc250-divider);
  display: flex;
  font-size: 13px;
  gap: 10px;
  justify-content: space-between;
  padding: 6px 2px;
}
.bc250-panel .bc250-reading > :first-child { color: var(--bc250-secondary); }
.bc250-panel .bc250-reading > :last-child { font-variant-numeric: tabular-nums; text-align: end; }
.bc250-panel .bc250-reading > * { min-width: 0; overflow-wrap: anywhere; }
.bc250-panel .bc250-layout-control {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(115px, 52%);
  align-items: center;
  gap: 6px;
  margin: 3px 0 8px;
  font-size: 13px;
}
.bc250-panel .bc250-layout-control .bc250-segments { margin: 0; }
.bc250-panel .bc250-layout-control > span { overflow-wrap: anywhere; }
.bc250-panel .bc250-sensor-readings[data-layout="grid"] {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 4px 8px;
  min-width: 0;
}
.bc250-panel .bc250-sensor-readings[data-layout="grid"] .bc250-reading {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  align-content: start;
  gap: 2px;
  padding: 5px 4px;
}
.bc250-panel .bc250-sensor-readings[data-layout="grid"] .bc250-reading > :last-child { text-align: start; }
.bc250-panel .bc250-usage { padding-bottom: 8px; }
.bc250-panel .bc250-usage .bc250-reading { border: 0; }
.bc250-panel .bc250-meter { height: 4px; margin: 0 2px; background: #32414d; }
.bc250-panel .bc250-meter span { height: 100%; display: block; }
.bc250-panel .bc250-note, .bc250-dialog .bc250-note {
  color: var(--bc250-secondary);
  font-size: 13px;
  line-height: 1.4;
  margin: 6px 2px;
  overflow-wrap: anywhere;
}
.bc250-panel .bc250-drawer, .bc250-dialog .bc250-drawer {
  margin: 6px 0 10px;
  padding: 2px 2px 2px 10px;
  border-left: 2px solid rgba(235, 244, 255, .12);
}
.bc250-dialog { display: flex; flex-direction: column; gap: 12px; max-width: 520px; }
.bc250-panel.bc250-cu { container-type: normal; padding: 4px 12px 16px; }
.bc250-cu .bc250-heading { border-inline-start: 0; margin: 10px 0 4px; padding: 0 2px 7px; }
.bc250-cu .bc250-actions { gap: 6px; }
.bc250-panel.bc250-cu .bc250-back { margin-bottom: 4px; }
/* Match all action buttons and the Back button with the rest of the plugin.
   The CU topology grid itself keeps its own dedicated styling untouched. */
:is(.bc250-panel, .bc250-dialog) .bc250-button {
  position: relative;
  inset: auto;
  display: grid;
  align-items: center;
  min-width: 0;
  width: 100%;
  max-width: 100%;
  min-height: 34px;
  height: auto;
  max-height: none;
  padding: 6px 9px;
  margin: 0;
  border: 1px solid transparent;
  border-radius: 3px;
  background: #2b333d;
  color: var(--bc250-foreground);
  font-size: 13px;
  line-height: 1.3;
  overflow-wrap: anywhere;
  white-space: normal;
  text-align: center;
  transform: none;
}
:is(.bc250-panel, .bc250-dialog) .bc250-button.bc250-list-button {
  grid-template-columns: minmax(0, 1fr) fit-content(43%);
  text-align: start;
}
:is(.bc250-panel, .bc250-dialog) .bc250-list-button:not(.bc250-menu-button) {
  background: transparent;
}
:is(.bc250-panel, .bc250-dialog) .bc250-button:hover { background: #343f4b; }
:is(.bc250-panel, .bc250-dialog) .bc250-button > * { min-width: 0; max-width: 100%; }
:is(.bc250-panel, .bc250-dialog) .bc250-row-end > small { max-width: 100%; min-width: 0; }
:is(.bc250-panel, .bc250-dialog) .bc250-actions {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 126px), 1fr));
  gap: 6px;
  margin-top: 8px;
  min-width: 0;
  align-items: stretch;
}
:is(.bc250-panel, .bc250-dialog) .bc250-actions > * { min-width: 0; height: 100%; }
:is(.bc250-panel, .bc250-dialog) .bc250-actions > .bc250-action-full { grid-column: 1 / -1; }
:is(.bc250-panel, .bc250-dialog) .bc250-list-button:is(.bc250-disclosure-button, [aria-expanded]) {
  background: #2b333d;
  border: 1px solid rgba(235, 244, 255, .1);
  border-radius: 3px;
  padding: 7px 10px;
  margin-top: 6px;
  margin-bottom: 2px;
}
:is(.bc250-panel, .bc250-dialog) .bc250-list-button:is(.bc250-disclosure-button, [aria-expanded]):hover {
  background: #343f4b;
}
.bc250-panel .bc250-freq-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 6px;
  margin-top: 6px;
}
.bc250-panel .bc250-freq-grid > :last-child:nth-child(odd) {
  grid-column: 1 / -1;
}
.bc250-panel .bc250-button.bc250-freq-tile {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1px;
  min-height: 44px;
  padding: 6px 8px;
  text-align: center;
  background: #232a33;
  border: 1px solid rgba(235, 244, 255, .08);
}
.bc250-panel .bc250-button.bc250-freq-tile:hover { background: #2e3844; }
.bc250-panel .bc250-button.bc250-freq-tile[aria-current="true"] {
  background: var(--bc250-wash);
  border-color: var(--bc250-accent);
  color: var(--bc250-accent);
}
.bc250-panel .bc250-button.bc250-freq-tile small { font-size: 11px; opacity: .78; }
.bc250-panel .bc250-button.bc250-menu-start { margin-top: 4px; }
:is(.bc250-panel, .bc250-dialog) .bc250-button[aria-checked="true"] .bc250-row-end {
  color: var(--bc250-accent);
}
:is(.bc250-panel, .bc250-dialog) .bc250-switch {
  position: relative;
  display: inline-flex;
  align-items: center;
  width: 34px;
  height: 18px;
  border-radius: 999px;
  background: #3a4450;
  border: 1px solid rgba(235, 244, 255, .14);
  flex: 0 0 auto;
  transition: background .14s ease, border-color .14s ease;
}
:is(.bc250-panel, .bc250-dialog) .bc250-switch[data-checked="true"] {
  background: var(--bc250-accent);
  border-color: var(--bc250-accent);
}
:is(.bc250-panel, .bc250-dialog) .bc250-switch[data-checked="true"][data-danger="true"] {
  background: #e6bd70;
  border-color: #e6bd70;
}
:is(.bc250-panel, .bc250-dialog) .bc250-switch-thumb {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #f3f7fb;
  transform: translateX(2px);
  transition: transform .14s ease;
}
:is(.bc250-panel, .bc250-dialog) .bc250-switch[data-checked="true"] .bc250-switch-thumb {
  transform: translateX(18px);
  background: #141920;
}
.bc250-panel .bc250-button.bc250-nudge { padding-inline: 0; text-align: center; }
.bc250-panel .bc250-slider { min-width: 0; max-width: 100%; margin: 4px 0; }
.bc250-panel, .bc250-dialog { color: var(--bc250-foreground); }
.bc250-panel .bc250-button[aria-current="true"], .bc250-dialog .bc250-button[aria-current="true"],
.bc250-panel .bc250-button.bc250-primary, .bc250-dialog .bc250-button.bc250-primary {
  background: var(--bc250-wash);
  color: var(--bc250-accent);
}
.bc250-panel .bc250-button:is(:focus-visible, [data-bc250-focused="true"]),
.bc250-dialog .bc250-button:is(:focus-visible, [data-bc250-focused="true"]) {
  background: var(--bc250-focus-fill);
  color: var(--bc250-foreground);
  outline: 1px solid var(--bc250-focus);
  outline-offset: -1px;
}
.bc250-panel .bc250-button:disabled, .bc250-dialog .bc250-button:disabled { opacity: .58; }
.bc250-panel .bc250-fan-channel { border-bottom: 1px solid var(--bc250-divider); padding: 3px 4px; }
.bc250-panel .bc250-fan-channel .bc250-reading { border-bottom: 0; padding-bottom: 2px; }
.bc250-panel .bc250-fan-channel .bc250-note { margin: 2px 2px 6px; }
.bc250-dialog .bc250-dialog-header {
  border-bottom: 1px solid var(--bc250-divider);
  padding: 2px 0 7px;
}
.bc250-dialog .bc250-dialog-header > span { color: var(--bc250-secondary); font-size: 13px; }
.bc250-dialog .bc250-dialog-header > :last-child { margin: 4px 0 0; overflow-wrap: anywhere; }
.bc250-dialog .bc250-dialog-body { max-height: min(50vh, 420px); overflow-y: auto; overscroll-behavior: contain; padding: 0 6px 3px 0; scrollbar-width: thin; }
`;

export function accentStyle(accent: { focus: string; focus_soft: string }): CSSProperties {
  return { "--bc250-accent": accent.focus, "--bc250-wash": accent.focus_soft } as CSSProperties;
}

export function PanelStyles() {
  return <style>{styles}</style>;
}

export const KeepNativeFocus = createContext(false);

export function PadButton({ children, disabled = false, onActivate, style, preferredFocus = false, label, row = false, expanded, current, focusOnMount, primary, className, checked }: {
  children: ReactNode; disabled?: boolean; onActivate: () => void; style?: CSSProperties; preferredFocus?: boolean;
  label?: string; row?: boolean; expanded?: boolean; current?: boolean; focusOnMount?: boolean; primary?: boolean; className?: string; checked?: boolean;
}) {
  // Some Steam input paths dispatch both OK and click for the same press.
  const keepSteamFocus = useContext(KeepNativeFocus);
  const lastActivation = useRef(-Infinity);
  const ref = useRef<HTMLDivElement>(null);
  const [gamepadFocused, setGamepadFocused] = useState(false);
  useEffect(() => {
    if (!focusOnMount) return;
    const frame = requestAnimationFrame(() => ref.current?.focus());
    return () => cancelAnimationFrame(frame);
  }, [focusOnMount]);
  const activate = () => {
    const now = performance.now();
    if (disabled || now - lastActivation.current < 180) return;
    lastActivation.current = now;
    onActivate();
  };
  return <Button
    className={["bc250-button", row && "bc250-list-button", primary && "bc250-primary", className].filter(Boolean).join(" ")}
    ref={ref} data-bc250-focused={gamepadFocused || undefined}
    onGamepadFocus={() => setGamepadFocused(true)} onGamepadBlur={() => setGamepadFocused(false)}
    aria-label={label} aria-expanded={expanded} aria-current={current || undefined}
    {...(checked === undefined ? {} : { role: "switch", "aria-checked": checked })}
    disabled={disabled} focusable={!disabled} preferredFocus={preferredFocus}
    noFocusRing={!keepSteamFocus} onClick={activate} onOKButton={activate} style={style}
  >{children}</Button>;
}

export function ListButton({ label, detail, value, current, warning, expanded, swatch, icon, control, ...button }: {
  label: string; detail?: string; value?: string; current?: boolean; warning?: boolean; expanded?: boolean; swatch?: string; className?: string; icon?: ReactNode; control?: ReactNode; checked?: boolean;
  disabled?: boolean; preferredFocus?: boolean; focusOnMount?: boolean; onActivate: () => void;
}) {
  return <PadButton row expanded={expanded} current={current} {...button}>
    {icon ? <span className="bc250-label">
      <span aria-hidden="true" className="bc250-icon">{icon}</span>
      <span>{label}{detail ? <small className="bc250-description">{detail}</small> : null}</span>
    </span> : <span>{swatch ? <i className="bc250-swatch" style={{ backgroundColor: swatch }} aria-hidden="true" /> : null}
      {label}{detail ? <small className="bc250-description">{detail}</small> : null}</span>}
    {value || control || expanded !== undefined ? <span className="bc250-row-end">
      {value ? <small style={warning ? { color: "#e6bd70" } : undefined}>{value}</small> : null}
      {control}
      {expanded !== undefined ? <span className="bc250-expand" aria-hidden="true">{expanded ? "▴" : "▾"}</span> : null}
    </span> : null}
  </PadButton>;
}

export function SectionTabs<T extends string>({ label, items, value, onChange }: {
  label: string; items: { key: T; label: string; icon?: ReactNode }[];
  value: T; onChange: (next: T) => void;
}) {
  return <Focusable className="bc250-segments" data-count={items.length} flow-children="grid"
    aria-label={label} navEntryPreferPosition={NavEntryPositionPreferences.PREFERRED_CHILD}>
    {items.map((item) => <PadButton key={item.key} current={item.key === value}
      preferredFocus={item.key === value} onActivate={() => onChange(item.key)}>
      <span className="bc250-label">
        {item.icon ? <span aria-hidden="true" className="bc250-icon">{item.icon}</span> : null}
        <span>{item.label}</span>
      </span>
    </PadButton>)}
  </Focusable>;
}

export function Reading({ label, value, tone }: { label: ReactNode; value: ReactNode; tone?: string }) {
  return <div className="bc250-reading"><span>{label}</span><span style={{ color: tone }}>{value}</span></div>;
}

export function Choice({ label, description, options, value, disabled, onChange, focusOnMount }: {
  label: string; description?: string; options: { key: string; label: string; swatch?: string }[];
  value: string | null; disabled?: boolean; onChange: (value: string) => void; focusOnMount?: boolean;
}) {
  // Keep choices inside QAM's focus tree. Popup menus can lose the A
  // callback or return focus to another plugin on some Steam clients.
  const [open, setOpen] = useState(false);
  const [returnFocus, setReturnFocus] = useState(false);
  const expanded = open && !disabled && options.length > 0;
  const selected = options.find((option) => option.key === value);
  const entryKey = selected?.key ?? options[0]?.key;
  const close = () => {
    setOpen(false);
    setReturnFocus(true);
  };
  return <Focusable flow-children="down" onCancel={expanded ? (event) => {
    event.preventDefault();
    event.stopPropagation();
    close();
  } : undefined}>
    <ListButton label={label} detail={description} value={selected?.label ?? "—"} swatch={selected?.swatch} expanded={expanded}
      disabled={disabled || !options.length} focusOnMount={(returnFocus || Boolean(focusOnMount)) && !expanded && !disabled}
      onActivate={() => {
        setReturnFocus(false);
        setOpen(!open);
      }} />
    {expanded ? <Focusable className="bc250-drawer" flow-children="down"
      navEntryPreferPosition={NavEntryPositionPreferences.PREFERRED_CHILD}>
      {options.map(({ key, label, swatch }) => <ListButton key={key} label={label} swatch={swatch} current={key === value}
        focusOnMount={key === entryKey} preferredFocus={key === entryKey}
        onActivate={() => {
          close();
          if (key !== value) onChange(key);
        }} />)}
    </Focusable> : null}
  </Focusable>;
}

export function SwitchRow({ label, description, checked, disabled, danger, onChange }: {
  label: string; description?: string; checked: boolean; disabled?: boolean; danger?: boolean; onChange: (next: boolean) => void;
}) {
  return <ListButton label={label} detail={description} checked={checked} warning={danger} disabled={disabled}
    control={<span className="bc250-switch" data-checked={checked || undefined} data-danger={danger || undefined} aria-hidden="true">
      <span className="bc250-switch-thumb" />
    </span>}
    onActivate={() => onChange(!checked)} />;
}

export function Action({ label, disabled, primary, danger, fullWidth, onActivate, focusOnMount }: {
  label: string; disabled: boolean; primary?: boolean; danger?: boolean; fullWidth?: boolean; onActivate: () => void; focusOnMount?: boolean;
}) {
  return <PadButton disabled={disabled} onActivate={onActivate} focusOnMount={focusOnMount} primary={primary && !danger} className={fullWidth ? "bc250-action-full" : undefined} style={{
    fontWeight: primary ? 600 : undefined,
    color: danger ? "#ffaaa6" : undefined,
  }}>{label}</PadButton>;
}

export function ActionRow({ children, marginBottom = 0 }: { children: ReactNode; marginBottom?: number }) {
  const keepSteamFocus = useContext(KeepNativeFocus);
  return <Focusable flow-children={keepSteamFocus ? "row" : "grid"} className="bc250-actions" style={{ marginBottom }}>{children}</Focusable>;
}

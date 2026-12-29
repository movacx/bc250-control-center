import de from "../locales/de.json";
import en from "../locales/en.json";
import es from "../locales/es.json";
import es419 from "../locales/es-419.json";
import pl from "../locales/pl.json";
import pt from "../locales/pt.json";
import ru from "../locales/ru.json";
import uk from "../locales/uk.json";

export type QuickAccessLocale = "en" | "es" | "es-419" | "pt" | "ru" | "pl" | "de" | "uk";
export type QuickAccessTextKey = keyof typeof en;

const catalogs: Record<QuickAccessLocale, Record<QuickAccessTextKey, string>> = {
  en, es, "es-419": es419, pt, ru, pl, de, uk,
};

export function normalizeQuickAccessLanguage(value: unknown): QuickAccessLocale {
  const raw = String(value ?? "").trim().toLowerCase().replaceAll("_", "-").split(".", 1)[0];
  const aliases: Record<string, QuickAccessLocale> = {
    english: "en", spanish: "es", latam: "es-419", "spanish-latam": "es-419",
    portuguese: "pt", brazilian: "pt", "brazilian-portuguese": "pt",
    russian: "ru", polish: "pl", german: "de", ukrainian: "uk",
  };
  const exact = aliases[raw] ?? raw;
  const supported = new Set<QuickAccessLocale>(["en", "es", "es-419", "pt", "ru", "pl", "de", "uk"]);
  if (supported.has(exact as QuickAccessLocale)) return exact as QuickAccessLocale;
  // Steam can report a country locale instead of its "latam" language name.
  const latinSpanish = new Set(["419", "ar", "bo", "cl", "co", "cr", "cu", "do", "ec", "gt", "hn",
    "mx", "ni", "pa", "pe", "pr", "py", "sv", "us", "uy", "ve"]);
  const parts = exact.split("-");
  if (parts[0] === "es" && parts.slice(1).some((part) => latinSpanish.has(part))) return "es-419";
  const base = String(exact).split("-", 1)[0];
  return base === "es" || base === "pt" || base === "ru" || base === "pl" || base === "de" || base === "uk" ? base : "en";
}

type SteamLanguageGlobals = typeof globalThis & {
  LocalizationManager?: { m_rgLocalesToUse?: unknown[] };
  SteamClient?: { Settings?: { GetCurrentLanguage?: () => unknown } };
};

function detectedLanguage(): unknown {
  const steam = globalThis as SteamLanguageGlobals;
  const localeList = steam.LocalizationManager?.m_rgLocalesToUse;
  if (Array.isArray(localeList)) {
    const first = localeList.find((value) => typeof value === "string" && value.trim());
    if (first) return first;
  }
  const steamLanguage = steam.SteamClient?.Settings?.GetCurrentLanguage?.();
  if (typeof steamLanguage === "string") return steamLanguage;
  return globalThis.navigator?.language ?? "en";
}

export type QuickAccessLanguageSetting = "auto" | QuickAccessLocale;
const LANGUAGE_STORAGE_KEY = "bc250-quick-access:language";

function storedLanguageSetting(): QuickAccessLanguageSetting {
  try {
    const raw = globalThis.localStorage?.getItem(LANGUAGE_STORAGE_KEY) ?? "auto";
    return raw === "auto" || Object.prototype.hasOwnProperty.call(catalogs, raw) ? raw as QuickAccessLanguageSetting : "auto";
  } catch { return "auto"; }
}

let quickAccessLanguageSetting = storedLanguageSetting();
export let quickAccessLanguage: QuickAccessLocale = quickAccessLanguageSetting === "auto"
  ? normalizeQuickAccessLanguage(detectedLanguage()) : quickAccessLanguageSetting;
// One object the whole panel reads at render time: switching languages
// rewrites it in place, so already-imported references follow.
export const text: Record<QuickAccessTextKey, string> = Object.assign({}, catalogs.en, catalogs[quickAccessLanguage]);
const languageListeners = new Set<(locale: QuickAccessLocale) => void>();

function applyQuickAccessLanguage(locale: QuickAccessLocale) {
  if (locale === quickAccessLanguage) return;
  quickAccessLanguage = locale;
  Object.assign(text, catalogs.en, catalogs[locale]);
  languageListeners.forEach((listener) => listener(locale));
}

export function subscribeQuickAccessLanguage(listener: (locale: QuickAccessLocale) => void): () => void {
  languageListeners.add(listener);
  return () => { languageListeners.delete(listener); };
}

export function getQuickAccessLanguageSetting(): QuickAccessLanguageSetting { return quickAccessLanguageSetting; }

export function setQuickAccessLanguageSetting(setting: QuickAccessLanguageSetting) {
  quickAccessLanguageSetting = setting;
  try { globalThis.localStorage?.setItem(LANGUAGE_STORAGE_KEY, setting); } catch { /* best-effort only */ }
  applyQuickAccessLanguage(setting === "auto" ? normalizeQuickAccessLanguage(detectedLanguage()) : setting);
}

// Game Mode answers GetCurrentLanguage with a Promise: follow it once it settles.
try {
  const pending = (globalThis as SteamLanguageGlobals).SteamClient?.Settings?.GetCurrentLanguage?.() as unknown;
  if (pending && typeof (pending as Promise<unknown>).then === "function") {
    (pending as Promise<unknown>).then((value) => {
      if (quickAccessLanguageSetting === "auto" && typeof value === "string" && value.trim()) {
        applyQuickAccessLanguage(normalizeQuickAccessLanguage(value));
      }
    }, () => undefined);
  }
} catch { /* Steam API unavailable */ }

export const qa = (key: QuickAccessTextKey): string => text[key] ?? catalogs.en[key];

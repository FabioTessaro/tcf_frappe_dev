// Boot data of the portal page (CT-BOOT-001), injected by www/portal.py as
// JSON in <script id="boot">. Under the Vite dev server it is not JSON: then
// the portal starts as a guest.
export interface SessionInfo {
  user: string;
  full_name: string;
  roles: string[];
  user_type: string;
}

/** A language enabled on the site. */
export interface Language {
  code: string;
  name: string;
}

/** A party an external user acts for, with its active Party Type codes (DOM-PTY-003). */
export interface PartyInfo {
  party: string;
  types: string[];
}

/** The portal-safe settings (DOM-SET-004): what anyone may see, guests included. */
export interface PortalSettings {
  /** The portal's name from Core Settings; null for the built-in one. */
  portal_name: string | null;
}

export interface BootData {
  csrf_token?: string;
  build_id?: string;
  lang?: string;
  available_languages?: Language[];
  session?: SessionInfo;
  settings?: PortalSettings;
  /** The active capabilities (logged-in users). */
  capabilities?: string[];
  /** The parties of an external user; absent for internal users. */
  parties?: PartyInfo[];
  /** Data apps add through the portal_boot hook, by app (CT-BOOT-001). */
  app_boot?: Record<string, Record<string, unknown>>;
}

export function readBoot(doc: Document = document): BootData {
  try {
    const data: unknown = JSON.parse(doc.getElementById("boot")?.textContent ?? "");
    return typeof data === "object" && data !== null ? (data as BootData) : {};
  } catch {
    return {};
  }
}

/** The boot data of this page, read once. */
export const boot: BootData = readBoot();

export function isLoggedIn(data: BootData = boot): boolean {
  return data.session !== undefined;
}

/** The Party Type codes of an external user's parties; undefined for an internal user. */
export function partyTypes(data: BootData = boot): string[] | undefined {
  if (!data.parties) return undefined;
  return [...new Set(data.parties.flatMap((party) => party.types))];
}

/** Whether a capability is active (DOM-CAP-002): UX only, the server decides. */
export function hasCapability(name: string, data: BootData = boot): boolean {
  return data.capabilities?.includes(name) ?? false;
}

/** The portal's name from Core Settings, or FALLBACK for the built-in one. */
export function portalName(fallback: string, data: BootData = boot): string {
  return data.settings?.portal_name || fallback;
}

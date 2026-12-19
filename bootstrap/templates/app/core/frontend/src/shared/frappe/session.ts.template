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

export interface BootData {
  csrf_token?: string;
  build_id?: string;
  lang?: string;
  available_languages?: Language[];
  session?: SessionInfo;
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

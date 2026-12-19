import { describe, expect, it } from "vitest";

import { hasCapability, isLoggedIn, partyTypes, portalName, readBoot } from "./session";

function page(content: string | null): Document {
  const doc = document.implementation.createHTMLDocument();
  if (content !== null) {
    const script = doc.createElement("script");
    script.id = "boot";
    script.type = "application/json";
    script.textContent = content;
    doc.body.append(script);
  }
  return doc;
}

describe("readBoot", () => {
  it("reads the boot data the page controller injects (FE-COMP-012)", () => {
    expect(readBoot(page('{"lang": "en", "session": {"user": "u"}}'))).toMatchObject({
      lang: "en",
    });
  });
  it("is empty without valid boot data", () => {
    expect(readBoot(page(null))).toEqual({});
    expect(readBoot(page("{{ boot_json | safe }}"))).toEqual({});
    expect(readBoot(page("42"))).toEqual({});
  });
});

describe("isLoggedIn", () => {
  it("needs a session", () => {
    expect(isLoggedIn({})).toBe(false);
    expect(
      isLoggedIn({ session: { user: "u", full_name: "U", roles: [], user_type: "System User" } }),
    ).toBe(true);
  });
});

describe("boot helpers (CT-BOOT-001)", () => {
  it("lists an external user's party types once; none for an internal user", () => {
    const parties = [
      { party: "PTY-00001", types: ["supplier", "customer"] },
      { party: "PTY-00002", types: ["supplier"] },
    ];
    expect(partyTypes({ parties })).toEqual(["supplier", "customer"]);
    expect(partyTypes({})).toBeUndefined();
  });
  it("tells whether a capability is active", () => {
    expect(hasCapability("party_screening", { capabilities: ["party_screening"] })).toBe(true);
    expect(hasCapability("party_screening", {})).toBe(false);
  });
  it("uses the portal name from Core Settings, else the built-in one", () => {
    expect(portalName("Portal", { settings: { portal_name: "Supplier Hub" } })).toBe(
      "Supplier Hub",
    );
    expect(portalName("Portal", { settings: { portal_name: null } })).toBe("Portal");
    expect(portalName("Portal", {})).toBe("Portal");
  });
});

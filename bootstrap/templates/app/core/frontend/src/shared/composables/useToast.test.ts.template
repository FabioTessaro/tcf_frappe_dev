import { afterEach, describe, expect, it } from "vitest";

import { clearToasts, toastLife, useToast, useToasts } from "./useToast";

afterEach(() => clearToasts());

describe("useToast (09.02)", () => {
  it("shows newest first and dismisses by id", () => {
    const toast = useToast();
    const first = toast.show({ summary: "Saved", severity: "success" });
    const second = toast.show({ summary: "Sync finished" });
    expect(useToasts().map((item) => item.id)).toEqual([second, first]);
    toast.dismiss(first);
    toast.dismiss(999);
    expect(useToasts().map((item) => item.summary)).toEqual(["Sync finished"]);
    toast.clear();
    expect(useToasts()).toHaveLength(0);
  });

  it("gives each severity its life: 5 s, 10 s with an action, 8 s warning, errors sticky", () => {
    const { show } = useToast();
    show({ summary: "Info" });
    show({ summary: "Undo", severity: "success", actions: [{ label: "Undo", run: () => {} }] });
    show({ summary: "Warn", severity: "warning" });
    show({ summary: "Error", severity: "danger" });
    show({ summary: "Sticky", sticky: true });
    show({ summary: "Short", life: 1000 });
    const lives = Object.fromEntries(useToasts().map((item) => [item.summary, item.life]));
    expect(lives).toEqual({
      Info: toastLife.short,
      Undo: toastLife.action,
      Warn: toastLife.warning,
      Error: 0,
      Sticky: 0,
      // At least 5 s.
      Short: toastLife.short,
    });
  });

  it("keeps at most two actions", () => {
    const run = () => {};
    useToast().show({
      summary: "Released",
      actions: [
        { label: "View", run },
        { label: "Undo", run },
        { label: "Share", run },
      ],
    });
    expect(useToasts()[0]?.actions.map((action) => action.label)).toEqual(["View", "Undo"]);
  });
});

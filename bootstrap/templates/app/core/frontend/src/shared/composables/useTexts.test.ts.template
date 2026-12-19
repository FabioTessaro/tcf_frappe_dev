/* eslint-disable vue/one-component-per-file -- the harness: a component with texts, its private part and a host */
import { enableAutoUnmount } from "@vue/test-utils";
import { afterEach, describe, expect, it } from "vitest";
import { defineComponent, h, type PropType } from "vue";

import { render } from "@tests/utils/render";
import { tk } from "@tests/utils/texts";

import { formatText, localizeArgs, useTexts } from "./useTexts";

enableAutoUnmount(afterEach);
afterEach(() => {
  document.body.innerHTML = "";
});

type Texts = Record<string, string | undefined>;

/** A shared component's private part: it only inherits. */
const Part = defineComponent({
  setup() {
    const { t } = useTexts();
    return () => h("span", { class: "part" }, t("common.close"));
  },
});

/** A shared component with its own `texts`, drawing a part and a slot. */
const Owner = defineComponent({
  props: { texts: { type: Object as PropType<Texts>, default: undefined } },
  setup(props, { slots }) {
    const { t } = useTexts(() => props.texts);
    return () =>
      h("div", [
        h("span", { class: "own" }, t("common.language.current", { name: "Italiano" })),
        h(Part),
        slots.default?.(),
      ]);
  },
});

describe("useTexts (FE-I18N-005)", () => {
  it("defaults come from the core common strings", () => {
    const wrapper = render(Owner);
    expect(wrapper.get(".own").text()).toBe(tk("common.language.current", { name: "Italiano" }));
    expect(wrapper.get(".part").text()).toBe(tk("common.close"));
  });

  it("the texts prop replaces them, placeholders kept; private parts follow", () => {
    const wrapper = render(Owner, {
      props: { texts: { "language.current": "Speaking {name}", close: "Done" } },
    });
    expect(wrapper.get(".own").text()).toBe("Speaking Italiano");
    expect(wrapper.get(".part").text()).toBe("Done");
  });

  it("shared components inside inherit; their own texts win", () => {
    const wrapper = render(
      defineComponent({
        setup: () => () =>
          h(Owner, { texts: { close: "Done" } }, () => [
            h(Owner, { class: "inner", texts: { "language.current": "In {name}" } }),
          ]),
      }),
    );
    const inner = wrapper.get(".inner");
    expect(inner.get(".own").text()).toBe("In Italiano");
    expect(inner.get(".part").text()).toBe("Done");
  });

  it("an override chooses plural forms as vue-i18n does", () => {
    expect(formatText("{count} image | {count} images", {}, 0)).toBe("0 images");
    expect(formatText("{count} image | {count} images", {}, 1)).toBe("1 image");
    expect(formatText("{n} image | {n} images", {}, 4)).toBe("4 images");
    expect(formatText("{name} left", { name: "Plenum" })).toBe("Plenum left");
    expect(formatText("{missing} stays")).toBe("{missing} stays");
  });

  it("writes numbers as the locale does, the count included", () => {
    expect(localizeArgs([{ total: 1240, name: "Plenum" }, 1240], "it")).toEqual({
      named: { count: "1.240", n: "1.240", total: "1.240", name: "Plenum" },
      count: 1240,
    });
    expect(formatText("{count} file | {count} files", {}, 1240, "en")).toBe("1,240 files");
  });

  it("an override chooses the language's own plural forms", () => {
    const polish = "{count} plik | {count} pliki | {count} plików | {count} pliku";
    expect(formatText(polish, {}, 1, "pl")).toBe("1 plik");
    expect(formatText(polish, {}, 3, "pl")).toBe("3 pliki");
    expect(formatText(polish, {}, 5, "pl")).toBe("5 plików");
  });
});

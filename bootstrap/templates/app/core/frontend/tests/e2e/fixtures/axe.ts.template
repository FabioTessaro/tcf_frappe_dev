// The axe scan of journeys (TST-STR-001, WCAG 2.1 AA, guide 400): every page
// a spec reaches is scanned where it stands.
import AxeBuilder from "@axe-core/playwright";
import { expect, type Page } from "@playwright/test";

export async function expectAccessible(page: Page): Promise<void> {
  const result = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
    .analyze();
  expect(
    result.violations.map(({ id, nodes }) => ({ id, nodes: nodes.map((n) => n.target) })),
  ).toEqual([]);
}

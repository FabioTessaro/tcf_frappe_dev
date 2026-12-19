// Stylelint of the portal: the shared configuration (stylelint.shared.js,
// copied by `just sync-config`, DEL-TOOL-003), plus Vue single-file
// components, Tailwind's at-rules, raw values allowed only in token and
// typography files (FE-STY-002), and no raw lengths for spacing, sizes, lines
// and offsets: they come from the tokens (FE-STY-001).
import shared from "./stylelint.shared.js";

export default {
  ...shared,
  rules: {
    ...shared.rules,
    "scss/at-rule-no-unknown": [
      true,
      { ignoreAtRules: ["tailwind", "apply", "layer", "config", "screen"] },
    ],
    "at-rule-no-unknown": null,
    // Vue's scoped-style selectors.
    "selector-pseudo-class-no-unknown": [
      true,
      { ignorePseudoClasses: ["deep", "slotted", "global"] },
    ],
    // Lengths only through tokens: var(--space-*), var(--size-*), var(--line-*)
    // …; a unitless 0 and calc() of tokens stay possible. Percentages and
    // viewport units for proportions; deg for angles.
    "declaration-property-unit-allowed-list": [
      {
        "/^(margin|padding|gap|row-gap|column-gap|inset)/": ["%"],
        "/^(top|right|bottom|left)$/": ["%"],
        "/^(width|height|min-width|min-height|max-width|max-height|flex-basis)$/": [
          "%",
          "vw",
          "vh",
          "dvh",
          "svh",
          "lvh",
          "fr",
        ],
        "/^(border|outline)/": [],
        "/^(translate|transform)$/": ["%", "deg"],
      },
      { severity: "error" },
    ],
  },
  overrides: [
    { files: ["**/*.vue"], customSyntax: "postcss-html" },
    {
      files: ["**/src/styles/themes/_tokens.scss", "**/src/styles/typography/**/*.scss"],
      rules: {
        "declaration-property-unit-allowed-list": null,
        "color-no-hex": null,
        "color-named": null,
        "function-disallowed-list": null,
        "declaration-property-value-disallowed-list": null,
      },
    },
  ],
};

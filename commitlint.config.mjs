// Managed by templates/tpl. The commit message rules of CONTRIBUTING.md,
// checked by the commit-msg hook in .lefthook.yml.
const attribution = /claude\.ai\/code|claude\.com\/claude-code|generated with \[?claude code/i;

export default {
  extends: ["@commitlint/config-conventional"],
  plugins: [{
    rules: {
      "no-claude-attribution": ({ raw }) => [
        !attribution.test(raw),
        "Claude attribution is not accepted",
      ],
    },
  }],
  rules: {
    "type-enum": [2, "always",
      ["feat", "fix", "perf", "refactor", "style", "docs", "test", "chore", "build", "ops"]],
    "scope-case": [2, "always", { cases: ["lower-case"], delimiters: ["/", "-", "_"] }],
    "header-max-length": [2, "always", 70],
    "breaking-change-exclamation-mark": [2, "always"],
    "trailer-exists": [2, "never", "Co-Authored-By:"],
    "no-claude-attribution": [2, "always"],
    "body-max-line-length": [0],
    "footer-max-line-length": [0],
  },
};

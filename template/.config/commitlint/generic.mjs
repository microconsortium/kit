// Managed by tpl-generic: change it there. Commit message rules of
// CONTRIBUTING.md, checked by the commit-msg hook. A rule is [level, when, value]:
// level 2 fails the commit, 0 turns the rule off.

// Claude session links and "Generated with Claude Code" lines.
const attribution = /claude\.ai\/code|claude\.com\/claude-code|generated with \[?claude code/iu;

export default {
  // Conventional Commits: `type(scope)!: description`.
  extends: ["@commitlint/config-conventional"],
  // A rule of its own: no Claude attribution.
  plugins: [
    {
      rules: {
        "no-claude-attribution": ({ raw }) => [!attribution.test(raw), "Claude attribution is not accepted"],
      },
    },
  ],
  rules: {
    // The allowed types.
    "type-enum": [2, "always", ["feat", "fix", "perf", "refactor", "style", "docs", "test", "chore", "build", "ops"]],
    // A lowercase scope; its parts split by /, - or _.
    "scope-case": [2, "always", { cases: ["lower-case"], delimiters: ["/", "-", "_"] }],
    // The first line: at most 70 characters.
    "header-max-length": [2, "always", 70],
    // `!` in the header and a BREAKING CHANGE: footer: both or neither.
    "breaking-change-exclamation-mark": [2, "always"],
    // Blank line before the body and the footer.
    "body-leading-blank": [2, "always"],
    "footer-leading-blank": [2, "always"],
    // No co-author trailers.
    "trailer-exists": [2, "never", "Co-Authored-By:"],
    "no-claude-attribution": [2, "always"],
    // Body and footer lines of any length, such as long links.
    "body-max-line-length": [0],
    "footer-max-line-length": [0],
  },
};

# Releases

How kit numbers its versions and publishes them.

## Versioning

[SemVer 2.0.0](https://semver.org/spec/v2.0.0.html), tags `vX.Y.Z`, set only by
the `release` job from the squash commit.

- **Public API**: what the projects rely on - question names, types, choices
  and defaults; the answers file; `_subdirectory`, `_templates_suffix`; the
  paths of project files and their classes;
  `_min_copier_version`.
- **Breaking**: a project needs manual work after `copier update`. Mark it with
  `!` in the title and a `BREAKING CHANGE:` footer in the description that says
  what the projects do: the `commit-msg` hook requires both or neither.

| Commit | 0.x (now) | ≥ 1.0.0 |
| --- | --- | --- |
| breaking | minor | major |
| `feat`: backward-compatible addition | patch | minor |
| `fix`, `perf` | patch | patch |
| `refactor` `docs` `test` `style` `build` `ops` `chore` | none | none |

- 0.x follows the Cargo and npm caret rule: the leftmost non-zero number marks
  breaking changes, so any update within one `0.Y` needs no manual work.
- Tags are immutable: never move, delete or re-push one; a bad release is fixed
  by the next version.
- Pre-releases are `-alpha.N`, `-beta.N`, `-rc.N` only: Copier sorts tags by
  PEP 440, ignores other suffixes and skips pre-releases without
  `--prereleases`. No build metadata. The stages are in
  [Pre-releases](#pre-releases).
- No tags by hand.
- 1.0.0: the stable API starts with `1.0.0-alpha.1` on top of the 0.x tags,
  which stay. `.cliff.toml` needs no change.

### Pre-releases

The stage says how much the API may still change:

| Stage | When | Changes | For |
| --- | --- | --- | --- |
| `alpha.N` | The API is not fixed and the features are incomplete | Anything, breaking too, without notice | Us and trial projects |
| `beta.N` | The features and the API are frozen | Fixes; breaking only when a bug cannot be fixed without it | Real projects that update by hand |
| `rc.N` | No known blockers, and a beta ran on real projects | Fixes of blockers only; no features, no breaking | Anyone who checks before the release |
| `X.Y.Z` | The last `rc` lived without new issues | None: the code is that of the `rc` | Everyone |

- `N` counts up within a stage and restarts at 1 in the next:
  `1.0.0-alpha.2`, `1.0.0-beta.1`, `1.0.0-rc.1`, `1.0.0`.
- A stage goes forward only. Reopening the API starts the alpha of the next
  version.
- Every move to a next stage is deliberate: the commit says it with
  `Release-As: 1.0.0-beta.1`. The stable release is an empty commit with
  `Release-As: 1.0.0` on top of the last `rc`.
- git-cliff counts stable tags only (`tag_pattern`). While the last tag is a
  pre-release, a merge request that releases (`feat`, `fix`, `perf` or
  breaking) carries `Release-As:` too. Without it the version would come from
  the last stable tag and fall below the pre-release, so `prepare` fails. A
  merge request that releases nothing needs none.
- Projects take a pre-release with `copier update --prereleases`; without the
  flag they stay on the last stable tag.

## Publishing

git-cliff picks the version of each release from the squash commit by the
rules in [Versioning](#versioning) and `.cliff.toml`, and writes its notes:

- the `prepare` job computes them in every pipeline: in a merge request
  for the commit it lands as, on `main` for the commit itself. On 0.0.z it
  turns the patch git-cliff gives a breaking change into 0.1.0, as the 0.x rule
  says;
- the `release` job on `main` publishes them with glab: the tag `v<version>`
  and a GitLab Release with the notes. There is no `CHANGELOG.md`.

`Release-As: X.Y.Z` in the message sets the version; a pre-release adds its stage, as in [Pre-releases](#pre-releases).
When `prepare` fails, the merge request cannot be merged. Merge requests also run the `lint` job of
`.config/gitlab/kit.yml`, as a bot commits without the git hooks. After a change to the template, `project` creates a
project and runs its hooks and tasks; after a change of the rules of Renovate, `renovate-config` checks them.

After every release, Renovate opens a separate merge request titled
`chore: update the root from kit vX.Y.Z`, with fresh locks. The same by hand:

```bash
mise x -- copier update --trust --defaults --conflict rej
```

By hand, resolve any rejected hunks and run `mise lock` and the lint.
`.cliff.toml` skips `chore`, and `prepare` shows that this merge request
releases no version.

The job authenticates with `CI_JOB_TOKEN` (`GLAB_ENABLE_CI_AUTOLOGIN`), so
there is no secret to store or rotate: project access tokens are not available
on the Free tier of GitLab.com. The job token acts with the permissions of the
user who started the pipeline, so the Maintainer who merged the merge request
creates the tag and the release. Settings → Repository → Protected tags lets
Maintainers create `v*`. glab creates the tag through the
Releases API, not by a push, so **Allow Git push requests to the repository**
in Settings → CI/CD → Job token permissions stays off.

If the `release` job fails, the version and the notes are in the log and the
artifacts of `prepare`: a Maintainer reruns the job or publishes the
same tag with `glab release create`. The same locally: the next version (the
last tag with "nothing to bump" when there is none), then the notes of the
unreleased commits:

```bash
mise x -- git-cliff --offline --bumped-version
mise x -- git-cliff --offline --unreleased
```

Without `CI_PROJECT_URL` the notes have no links. `.cliff.toml` skips merge
commits.

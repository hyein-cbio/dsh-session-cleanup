# Upstream compatibility

This plugin needs both [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) and [dsh-TUI](https://github.com/ccch1mneyyy/dsh-TUI) with its DSH backend. Official Harness alone is not enough. GitHub Releases are the only upstream release source.

The hosted run recorded below verifies macOS ARM64 Trash operations and Linux x86_64 permanent deletion for the pinned upstream pair. Earlier local and Linux-only results remain separate historical records.

## Published pair on the current plugin (2026-12-31)

GitHub Latest for dsh-TUI is `v0.22.2` (non-draft, non-prerelease, release `502376818`). On commit `8f7445c0172632c2f727988e6b74df259e6bc64c`, `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.4.0-rc.2`, which is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS` (alpha < beta < rc). npm semver `7.8.6` with `includePrerelease: true` says that version satisfies all 39 `@deepseek-ai/dsh-*` peer ranges at once (`failCount` 0). The greatest explicit-list version that also satisfies every harness peer range and has a published non-draft Harness release is `0.4.0-rc.2`. This run installed only that version. `0.4.0-rc.1` and `0.3.0-rc.5` also satisfy the peer intersection, but they are older supported lines and were not installed.

`dsh-v0.4.1-alpha.1` (release `502403016`, commit `c66d0951286d8351e85186dc50d660ae2703ba4c`, published `2026-12-29T13:06:03Z`) is the newest published Harness release. It is outside `UPSTREAM_VALIDATED_VERSIONS` and fails all 39 harness peer ranges. `dsh-v0.4.0-alpha.3`, `dsh-v0.4.0-alpha.2`, and `dsh-v0.4.0-alpha.1` stay outside that set and were not tested. They are not pending work. pnpm workspace overrides pin `0.4.0-rc.2` for local development and are not what consumer installs consult. `@deepseek-ai/cordis` and `@deepseek-ai/schemastery` are not the harness version line. Harness `engines.node` for this line is `^24.22.3 || >=26.13.1`.

The comparison baseline is merged PR #16: dsh-TUI `e16ced9341547e0b86fc311a2f73187ca36cafe6` with Harness `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`, plugin sources on main `668df13cb639b5223f8c264de262d60d1e8101f5`. This is the first verification of the pair `v0.22.2` names. It is not a pairing of two unrelated latest releases.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by published dsh-TUI `v0.22.2` | `0.4.0-rc.2`, tag `dsh-v0.4.0-rc.2` | `0.22.2`, tag `v0.22.2` | **VERIFIED** on Linux |

Node `v24.24.0`. Kernel `Linux 6.12.120+ x86_64`. Package version stays `0.3.1`. macOS Trash was not tested. This cell stays outside the CI matrix. Select it with `DSH_COMPAT_PAIR=released-027`.

### Release identity

- Harness: `deepseek-ai/deepseek-harness`, release `502285565`, tag `dsh-v0.4.0-rc.2`, commit `29eacede0b60be1d4943f53ab40854d55a207ffd` (lightweight tag), published `2026-12-29T11:27:05Z`, https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.4.0-rc.2. Source manifests `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` are `0.4.0-rc.2`. Checkout HEAD matched. `dsh --version` printed `0.4.0-rc.2` from `apps/cli/lib/bin.js`.
- dsh-TUI: `ccch1mneyyy/dsh-TUI`, release `502376818`, tag `v0.22.2`, annotated tag object `e681f8aea888b464c112a528b2dc4c58533c37c3`, commit `8f7445c0172632c2f727988e6b74df259e6bc64c`, published `2026-12-29T12:45:06Z`, https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.22.2. Manifest `@deepseek-harness-tui/dsh-tui` is `0.22.2`. Checkout HEAD matched. Submodule `vendor/dsh-std` is `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b`.

Release lists: dsh-TUI 49 published (47 stable, 2 prerelease), 0 drafts, page 2 empty. Harness 57 published, all prereleases, 0 drafts, page 2 empty. `/releases/latest` was used only for dsh-TUI.

Both were built from those commits. Harness used `pnpm install --frozen-lockfile` (pnpm `11.28.5`, Node `v24.24.0`), `node --import tsx/esm native/system/scripts/build.ts --host-addon-only`, `node --import tsx/esm scripts/compile-referenced-projects.ts host-libraries`, and the `@deepseek-ai/dsh-typert-registry` / `@deepseek-ai/dsh-api-gateway` bundles. A second frozen install with `CI=true` restored workspace `node_modules` links. The first native build failed because `/exec-daemon/node` has no `include/node` headers; the same Node `v24.24.0` official tarball supplied those headers and the host addon then built. The TUI lockfile install (pnpm `11.21.0`, hoisted) was then relinked: 278 `@deepseek-ai/*` packages whose versions match the harness workspace now resolve into that checkout, including `cordis` and `schemastery`. Left on their own lines: `@deepseek-ai/dsh-client-ui-slots@0.3.0-rc.5` (the workspace copy is `0.4.0-rc.2`), `@deepseek-ai/dsh-session-persistence-sqlite@0.1.1-rc.2` (the workspace copy is `0.4.0-rc.2`), `@deepseek-ai/dsh-invariants@0.1.1-rc.2`, and the LibreOffice kit packages. The TUI was compiled against those links. Profile dependencies are `file:` tarballs of that pack and this plugin (`0.3.1`). The profile's `node_modules` has no `@deepseek-ai` directory. The TUI tarball contains no `@deepseek-ai` entries.

A startup resolve trace recorded 251 distinct `@deepseek-ai/*`, `@deepseek-harness-tui/*`, and `dsh-session-cleanup` specifiers, of which 238 were `@deepseek-ai/*`. Every `@deepseek-ai/*` specifier resolved under `/tmp/compat-src/harness-rc2`, including `@deepseek-ai/dsh-session-store` (`packages/core/session-store/lib/index.js`), `@deepseek-ai/dsh-session-persistence` (`packages/session/session-persistence/lib/index.js`), `@deepseek-ai/dsh-session-persistence-jsonl`, `@deepseek-ai/dsh-workspace` (`packages/workspace/workspace/lib/index.js`), and `@deepseek-ai/dsh-user-questions`. The loaded plugin was `dsh-session-cleanup/lib/dsh-entry.js` and the loaded TUI was `@deepseek-harness-tui/dsh-tui/lib/bundle/index.js`, both from the profile `file:` install. No traced `@deepseek-ai/*` specifier resolved outside the Harness checkout. The live host cmdline was Node `v24.24.0` plus `apps/cli/lib/bin.js` from the harness checkout, and `/proc/<pid>/maps` showed that checkout's `native/system/packages/linux-x64/bin/glibc/system.node`.

### Upstream change map

Baseline SHAs are TUI `e16ced9341547e0b86fc311a2f73187ca36cafe6` and Harness `a27af8b2726eccfcbdbffc1c79b5100248bb81bc`. Target SHAs are TUI `8f7445c0172632c2f727988e6b74df259e6bc64c` and Harness `29eacede0b60be1d4943f53ab40854d55a207ffd`.

| Change | Plugin effect | Coverage |
| --- | --- | --- |
| Contract primary line moves to `0.4.0-rc.2`. Published peers now include `0.4.0-rc.2`. `HOST_REPLICA_VERSION` is `0.4.0-rc.2`. | A newer line could move session, workspace, or confirmation APIs. | Live boot, `/nix help`, switch, deletion, quit, and restart ran on the named line. Passed. |
| Harness `packages/util/file-operations/src/index.ts` creates new POSIX text files at `0644` subject to umask. `writeBytes` stays `0600`. JSONL persistence still opens new logs with `0o600` (`packages/session/session-persistence-jsonl/src/generation.ts`, `src/index.ts`). | Session-directory deletion could fail if a required file became unreadable, or a later write could change modes the cleanup path assumes. | `/nix` still removes the session directory with `rmSync` on Linux. Live create, switch, deletion, quit, and restart passed. |
| Harness web-client turn-tail, layout, and sidebar sources changed. Session store, JSONL persistence, workspace, `userQuestions`, app-boot, and plugin-manager sources are unchanged aside from package version bumps. | The TUI composition could still load a changed host module. | The live PTY path uses the TUI/DSH host, not the web client. Existing live assertions passed. |
| TUI `src/dsh-adapter/channel/core/session-switch.ts` is unchanged. `ChannelUi.newSession()` remains `async (target?: NewSessionTarget) => Promise<boolean>`. The plugin still calls `channel.newSession()` with no target. | `/nix` still switches through the real scene before deleting. | Existing live switch, usable-session, and quit assertions. Reused. Passed. |
| TUI subagent token UI and Chat Agent View redraw (`src/screens/Chat.tsx`, `src/components/subagentTokens.ts`). `/nix` does not read subagent token scopes. | A redraw after a scene change could hide the composer or confirmation. | Live `/nix help` after adoption, confirmation dialogs, and restart boot all reached the composer. Passed. |
| Plugin `src/` is unchanged since the baseline. Main `668df13` added macOS Trash audit coverage in the live driver; this Linux run left `DSH_COMPAT_MAC_AUDIT` unset. | Linux deletion stays `rmSync`. | Existing Linux live assertions. macOS Trash was not exercised. |

`test_released_027_pair_checks_published_sources` refuses the previous published TUI commit `e16ced93` and Harness commit `a27af8b2` when `DSH_COMPAT_PAIR=released-027` is selected. No production source change was required. Existing live assertions already cover the inspected integration points, so no new live assertion was added. Linux deletion was `rmSync`. macOS Trash was not exercised. The refuse-without-delete branch remains the unit test `DSH /nix does not delete when the TUI refuses to switch`; this run had the switch scene.

### Commands and counts

Plugin and test-harness revision `09bee4e6295ce2d46cf78cd34000b3089d4941e4`. `npm ci` exit 0. `npm run check` exit 0: 77 TypeScript tests, 90 Python tests, 0 failures. `npm pack --dry-run` exit 0, package `dsh-session-cleanup@0.3.1`. `node scripts/check-upstream-lifecycle.mjs` exit 0 (early and late, including foreign-owner refusal). `DSH_COMPAT_PAIR=released-027 python3 scripts/live-upstream-tui.py` exit 0: 32 passed, 0 failed, 0 skipped. Host cmdline was Node `v24.24.0` plus `apps/cli/lib/bin.js`. The flock addon mapped to `native/system/packages/linux-x64/bin/glibc/system.node` in the Harness checkout. Profile dependencies were `file:` tarballs of the source-built TUI and this plugin. Linux deletion was `rmSync`. macOS Trash was not exercised.

## Published pair on the current plugin (2026-12-28)

GitHub Latest for dsh-TUI is `v0.22.1` (non-draft, non-prerelease, release `499548974`). On commit `e16ced9341547e0b86fc311a2f73187ca36cafe6`, `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.4.0-rc.1`, which is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS` (alpha < beta < rc). npm semver `7.8.6` with `includePrerelease: true` says that version satisfies all 39 `@deepseek-ai/dsh-*` peer ranges at once (`failCount` 0). The greatest explicit-list version that also satisfies every harness peer range and has a published non-draft Harness release is `0.4.0-rc.1`. This run installed only that version. `0.3.0-rc.5` and `0.3.0-rc.4` also satisfy the peer intersection, but they are older supported lines and were not installed.

`dsh-v0.4.0-alpha.3` (release `498603313`, commit `aea4633933c8dbe57e6f1dec92d368e28f117ce4`, published `2026-12-26T16:13:57Z`), `dsh-v0.4.0-alpha.2` (release `498146246`, commit `22f5e5ba5fe4990824a6d5101e75d752763d9ac0`, published `2026-12-26T07:14:45Z`), and `dsh-v0.4.0-alpha.1` (release `494661076`, commit `e018ed8b99eca2bef24dcd5299146e4e9ab002c4`, published `2026-12-23T13:50:08Z`) are outside `UPSTREAM_VALIDATED_VERSIONS` and each fails all 39 harness peer ranges. They are not pending work. No published Harness release is newer than `dsh-v0.4.0-rc.1`. pnpm workspace overrides pin `0.4.0-rc.1` for local development and are not what consumer installs consult. `@deepseek-ai/cordis` and `@deepseek-ai/schemastery` are not the harness version line. Harness `engines.node` for this line is `^24.22.3 || >=26.13.1`.

The comparison baseline is merged PR #15: dsh-TUI `e6502f69d8f4fcccd2775c00c8f7ad07b76313e8` with Harness `42235f1263a2e7bd2e07617d27f498dcbb77a261`, plugin sources on main `c40a5dce22b37cbb38f6a4fc91184192175153de`. This is the first verification of the pair `v0.22.1` names. It is not a pairing of two unrelated latest releases.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by published dsh-TUI `v0.22.1` | `0.4.0-rc.1`, tag `dsh-v0.4.0-rc.1` | `0.22.1`, tag `v0.22.1` | **VERIFIED** on Linux |

Node `v24.24.0`. Kernel `Linux 6.12.120+ x86_64`. Package version stays `0.3.1`. macOS Trash was not tested. This cell stays outside the CI matrix. Select it with `DSH_COMPAT_PAIR=released-026`.

### Release identity

- Harness: `deepseek-ai/deepseek-harness`, release `498603772`, tag `dsh-v0.4.0-rc.1`, commit `a27af8b2726eccfcbdbffc1c79b5100248bb81bc` (lightweight tag), published `2026-12-26T16:14:27Z`, https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.4.0-rc.1. Source manifests `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` are `0.4.0-rc.1`. Checkout HEAD matched. `dsh --version` printed `0.4.0-rc.1` from `apps/cli/lib/bin.js`.
- dsh-TUI: `ccch1mneyyy/dsh-TUI`, release `499548974`, tag `v0.22.1`, annotated tag object `e390c0c8b78c7fba2665268b6696ebd0c522a201`, commit `e16ced9341547e0b86fc311a2f73187ca36cafe6`, published `2026-12-27T12:51:41Z`, https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.22.1. Manifest `@deepseek-harness-tui/dsh-tui` is `0.22.1`. Checkout HEAD matched. Submodule `vendor/dsh-std` is `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b`.

Release lists: dsh-TUI 48 published (46 stable, 2 prerelease), 0 drafts, page 2 empty. Harness 55 published, all prereleases, 0 drafts, page 2 empty. `/releases/latest` was used only for dsh-TUI.

Both were built from those commits. Harness used `pnpm install --frozen-lockfile` (pnpm `11.28.5`, Node `v24.24.0`), `node --import tsx/esm native/system/scripts/build.ts --host-addon-only`, `node --import tsx/esm scripts/compile-referenced-projects.ts host-libraries`, and the `@deepseek-ai/dsh-typert-registry` / `@deepseek-ai/dsh-api-gateway` bundles. A second frozen install with `CI=true` restored workspace `node_modules` links that the first install had not materialized. The TUI lockfile install (pnpm `11.21.0`, hoisted) was then relinked: 278 `@deepseek-ai/*` packages whose versions match the harness workspace now resolve into that checkout, including `cordis` and `schemastery`. Left on their own lines: `@deepseek-ai/dsh-client-ui-slots@0.3.0-rc.5` (the workspace copy is `0.4.0-rc.1`), `@deepseek-ai/dsh-session-persistence-sqlite@0.1.1-rc.2` (the workspace copy is `0.4.0-rc.1`), `@deepseek-ai/dsh-invariants@0.1.1-rc.2`, and the LibreOffice kit packages. The TUI was compiled against those links. Profile dependencies are `file:` tarballs of that pack and this plugin (`0.3.1`). The profile's `node_modules` has no `@deepseek-ai` directory. The TUI tarball contains no `@deepseek-ai` entries.

A startup resolve trace recorded 251 distinct `@deepseek-ai/*`, `@deepseek-harness-tui/*`, and `dsh-session-cleanup` specifiers. Every `@deepseek-ai/*` specifier resolved under `/tmp/compat-src/harness-rc1`, including `@deepseek-ai/dsh-session-store` (`packages/core/session-store/lib/index.js`), `@deepseek-ai/dsh-session-persistence` (`packages/session/session-persistence/lib/index.js`), `@deepseek-ai/dsh-session-persistence-jsonl`, `@deepseek-ai/dsh-workspace` (`packages/workspace/workspace/lib/index.js`), and `@deepseek-ai/dsh-user-questions`. The loaded plugin was `dsh-session-cleanup/lib/dsh-entry.js` and the loaded TUI was `@deepseek-harness-tui/dsh-tui/lib/bundle/index.js`, both from the profile `file:` install. No traced `@deepseek-ai/*` specifier resolved outside the Harness checkout. The live host cmdline was Node `v24.24.0` plus `apps/cli/lib/bin.js` from the harness checkout, and `/proc/<pid>/maps` showed that checkout's `native/system/packages/linux-x64/bin/glibc/system.node`.

### Upstream change map

Baseline SHAs are TUI `e6502f69d8f4fcccd2775c00c8f7ad07b76313e8` and Harness `42235f1263a2e7bd2e07617d27f498dcbb77a261`.

| Change | Plugin effect | Coverage |
| --- | --- | --- |
| Contract primary line moves to `0.4.0-rc.1`. Published peers now include `0.4.0-rc.1`. | A newer line could move session, workspace, or confirmation APIs. | Live boot, `/nix help`, switch, deletion, quit, and restart ran on the named line. Passed. |
| Workspace storage becomes version 3. Stored workspace records drop `path` and name `defaultEnvironmentId`. The main directory is the first resource of the `environments` table (`packages/workspace/workspace/src/spec.ts`). `sessionIds`, `archivedSessionIds`, and `pinnedSessionIds` remain. | `/nix` still filters stored `sessionIds` and the global pin/archive lists. The live driver and deletion observer previously matched workspaces by `path`, so they would miss the disposable workspace. | `workspace_directory()` and the observer resolve a v2 `path` or a v3 environment resource, then still require that directory to be the disposable cwd. Unit tests cover both shapes. The live profile stored a v3 record with no `path`. Existing switch, pin, archive, control, quit, and restart assertions passed. |
| `userQuestions.ask()` pauses the agent when `request.agent` is set (`packages/interaction/user-questions/src/index.ts`). Timeout stays opt-in. This plugin passes `agent` and does not pass `timeoutMs`. | Confirmation could hang or resume the agent before the user answers. | Live cancel and confirm dialogs opened and completed. Passed. |
| JSONL persistence adds `reserveDeletion` and residue directories (`packages/session/session-persistence-jsonl/src/deletion.ts`). `/nix` still removes the session directory with `rmSync` on Linux. | A write lease or shutdown rewrite could keep or recreate the deleted session. | Live order trace recorded `rmSync` only after the adopted id was in the workspace account. Projection cache, pins, archives, quit, and restart stayed clean. Passed. |
| `ChannelUi.newSession()` remains `async (target?: NewSessionTarget) => Promise<boolean>`. `src/dsh-adapter/channel/core/session-switch.ts` is unchanged. The plugin still calls `channel.newSession()` with no target. | `/nix` still switches through the real scene before deleting. | Existing live switch, usable-session, and quit assertions. Reused. Passed. |
| Session store `get`, `flush`, and the runtime `detachEntered` path remain. `Session.readRequestHeader` is new and unused by this plugin. Projection-cache record layout is unchanged aside from comments. `sessionPersistence.list()` and private JSONL `locate()` are the same absence of `listSnapshots()` / public `locate()` already present on the baseline. | `/nix` does not list through `listSnapshots`. The separate list command still calls that older spelling. | Required `/nix` assertions do not call the list command. No new list-command failure was introduced by this pair. The list command stays outside this cell's required coverage. |

`test_released_026_pair_checks_published_sources` refuses the previous published TUI commit `e6502f69` and Harness commit `42235f12` when `DSH_COMPAT_PAIR=released-026` is selected. No production source change was required. Linux deletion was `rmSync`. macOS Trash was not exercised. The refuse-without-delete branch remains the unit test `DSH /nix does not delete when the TUI refuses to switch`; this run had the switch scene.

### Commands and counts

`npm ci` exit 0. `npm run check` exit 0: 77 TypeScript tests, 75 Python tests, 0 failures. `npm pack --dry-run` exit 0, package `dsh-session-cleanup@0.3.1`. `node scripts/check-upstream-lifecycle.mjs` exit 0 (early and late, including foreign-owner refusal). `DSH_COMPAT_PAIR=released-026 python3 scripts/live-upstream-tui.py` exit 0: 32 passed, 0 failed, 0 skipped. Host cmdline was Node `v24.24.0` plus `apps/cli/lib/bin.js`. The flock addon mapped to `native/system/packages/linux-x64/bin/glibc/system.node` in the Harness checkout. Profile dependencies were `file:` tarballs of the source-built TUI and this plugin. Linux deletion was `rmSync`. macOS Trash was not exercised.

## Published pair recorded on 2026-12-25

GitHub Latest for dsh-TUI is `v0.21.4` (non-draft, non-prerelease, release `497118257`). On commit `e6502f69d8f4fcccd2775c00c8f7ad07b76313e8`, `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.3.0-rc.5`, which is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS` (alpha < beta < rc). npm semver `7.8.5` with `includePrerelease: true` says that version satisfies all 39 `@deepseek-ai/dsh-*` peer ranges at once (`failCount` 0). The greatest explicit-list version that also satisfies every harness peer range and has a published non-draft Harness release is `0.3.0-rc.5`. This run installed only that version. `0.3.0-rc.4`, `0.3.0-rc.3`, `0.3.0-rc.2`, `0.3.0-rc.1`, and `0.3.0-alpha.1` are older supported lines and were not installed.

`dsh-v0.4.0-alpha.1` (release `494661076`, commit `e018ed8b99eca2bef24dcd5299146e4e9ab002c4`, published `2026-12-23T13:50:08Z`) is outside `UPSTREAM_VALIDATED_VERSIONS`, fails all 39 harness peer ranges, and is not pending work. `dsh-v0.2.3-alpha.1` through `dsh-v0.2.3-alpha.4`, plus `dsh-v0.2.2-alpha.2` and `dsh-v0.2.2-alpha.3`, stay outside that set for the same reason. pnpm workspace overrides are a local-development pin and are not what consumer installs consult. `@deepseek-ai/cordis` and `@deepseek-ai/schemastery` are not the harness version line. Harness `engines.node` for this line is `^24.22.3 || >=26.13.1`.

The comparison baseline is merged PR #14: dsh-TUI `6c1aaa8a280df5fa3b11d00245ea40f2767076a5` with Harness `3c8592f5417a5cb74e52832ac656260f3a3b58ee`, plugin sources on main `3ae92e54e004ec52e377be83b1b5fc23a07943e8`. This is the first verification of the pair `v0.21.4` names. It is not a pairing of two unrelated latest releases.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by published dsh-TUI `v0.21.4` | `0.3.0-rc.5`, tag `dsh-v0.3.0-rc.5` | `0.21.4`, tag `v0.21.4` | **VERIFIED** on Linux |

Node `v24.24.0`. Kernel `Linux 6.12.120+ x86_64`. Package version stays `0.3.1`. macOS Trash was not tested. This cell stays outside the CI matrix. Select it with `DSH_COMPAT_PAIR=released-025`.

### Release identity

- Harness: `deepseek-ai/deepseek-harness`, release `494251925`, tag `dsh-v0.3.0-rc.5`, commit `42235f1263a2e7bd2e07617d27f498dcbb77a261` (lightweight tag), published `2026-12-23T08:32:45Z`, https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.3.0-rc.5. Source manifests `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` are `0.3.0-rc.5`. Checkout HEAD matched. `dsh --version` printed `0.3.0-rc.5` from `apps/cli/lib/bin.js`.
- dsh-TUI: `ccch1mneyyy/dsh-TUI`, release `497118257`, tag `v0.21.4`, annotated tag object `9ab1d2c75df4a2e81520047fa5f51d7392391811`, commit `e6502f69d8f4fcccd2775c00c8f7ad07b76313e8`, published `2026-12-25T08:42:18Z`, https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.21.4. Manifest `@deepseek-harness-tui/dsh-tui` is `0.21.4`. Checkout HEAD matched. Submodule `vendor/dsh-std` is `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b`.

Release lists: dsh-TUI 46 published (44 stable, 2 prerelease), 0 drafts, page 2 empty. Harness 52 published, all prereleases, 0 drafts, page 2 empty. `/releases/latest` was used only for dsh-TUI.

Both were built from those commits. Harness used `pnpm install --frozen-lockfile` (pnpm `11.28.5`, Node `v24.24.0`), `node --import tsx/esm native/system/scripts/build.ts --host-addon-only`, `node --import tsx/esm scripts/compile-referenced-projects.ts host-libraries`, and the `@deepseek-ai/dsh-typert-registry` / `@deepseek-ai/dsh-api-gateway` bundles. The TUI lockfile install (pnpm `11.21.0`, hoisted) was then relinked: 278 `@deepseek-ai/*` packages whose versions match the harness workspace now resolve into that checkout, including `cordis` and `schemastery`. Left on their own lines: `@deepseek-ai/dsh-invariants@0.1.1-rc.2`, `@deepseek-ai/dsh-session-persistence-sqlite@0.1.1-rc.2` (the workspace copy is `0.3.0-rc.5`), and the LibreOffice kit packages. The TUI was compiled against those links. Profile dependencies are `file:` tarballs of that pack and this plugin (`0.3.1`). The profile's `node_modules` has no `@deepseek-ai` directory. The TUI tarball contains no `@deepseek-ai` entries.

A startup resolve trace recorded 257 distinct `@deepseek-ai/*`, `@deepseek-harness-tui/*`, and `dsh-session-cleanup` specifiers, of which 244 were `@deepseek-ai/*`. Every `@deepseek-ai/*` specifier resolved under `/tmp/compat-src/harness-rc5`, including `@deepseek-ai/dsh-session-store` (`packages/core/session-store/lib/index.js`), `@deepseek-ai/dsh-session-persistence` (`packages/session/session-persistence/lib/index.js`), `@deepseek-ai/dsh-session-persistence-jsonl`, `@deepseek-ai/dsh-workspace` (`packages/workspace/workspace/lib/index.js`), and `@deepseek-ai/dsh-user-questions`. The loaded plugin was `dsh-session-cleanup/lib/dsh-entry.js` and the loaded TUI was `@deepseek-harness-tui/dsh-tui/lib/bundle/index.js`, both from the profile `file:` install. No traced `@deepseek-ai/*` specifier resolved outside the Harness checkout. The live host cmdline was Node `v24.24.0` plus `apps/cli/lib/bin.js` from the harness checkout, and `/proc/<pid>/maps` showed that checkout's `native/system/packages/linux-x64/bin/glibc/system.node`.

### Upstream change map

Baseline SHAs are TUI `6c1aaa8a280df5fa3b11d00245ea40f2767076a5` and Harness `3c8592f5417a5cb74e52832ac656260f3a3b58ee`.

| Change | Plugin effect | Coverage |
| --- | --- | --- |
| Contract primary line moves to `0.3.0-rc.5`. `HOST_REPLICA_VERSION` moves from `0.3.0-rc.2` to `0.3.0-rc.5`. Published peers now include `0.3.0-rc.3`, `0.3.0-rc.4`, and `0.3.0-rc.5`. | A newer line could move session or confirmation APIs. | Live boot, `/nix help`, switch, deletion, quit, and restart ran on the named line. Passed. |
| Session store, JSONL persistence, persistence, workspace, projection, projection-cache, app-boot, and plugin-manager sources are unchanged aside from package versions. | Deletion still flushes, removes the directory, then clears projection cache, pins, and archives. | Existing live assertions: adoption before `rmSync`, projection cache, pins, archives, control session, quit, and restart. Reused. Passed. |
| `ChannelUi.newSession()` stays `(): Promise<boolean>`. `src/dsh-adapter/channel/core/session-switch.ts`, `session-resume.ts`, `session-reset.ts`, `questions.ts`, and `cordis.patch.yml` are unchanged. | `/nix` still switches through the real scene before deleting. | Existing live switch, usable-session, and quit assertions. Reused. Passed. |
| Harness `userQuestions.ask()` adds an opt-in `timeoutMs`. Without a timeout the request still waits indefinitely. This plugin does not pass `timeoutMs`. | Confirmation could auto-cancel if a timeout were implied. | Live cancel kept the original session, and confirmed `/nix` waited for the dialog. Reused. Passed. |
| TUI `src/dsh-adapter/sessions/list.ts` omits unmaterialized pending JSONL snapshots from listings. | `/resume` listing could hide a session that `/nix` still needs to delete after it is materialized. | Live tests rename until the log exists, then resume and delete that directory. Reused. Passed. |
| `plugin.ts` adds a custom ACP backend manager. ACP backends are unused; the live profile stays on the DSH backend. | Plugin load could fail if the DSH host path changed. | Live packed-plugin load and `/nix help`. Reused. Passed. |
| `process-exit.ts` can suppress SIGINT during a terminal handoff. `/nix quit` still exits through the host shutdown path. | Quit could leave the process up or recreate the deleted session. | Live `/nix quit` exit 0, and restart does not resurrect the deleted session. Reused. Passed. |

`test_released_025_pair_checks_published_sources` refuses the previous published TUI commit `6c1aaa8a` and Harness commit `3c8592f5` when `DSH_COMPAT_PAIR=released-025` is selected. No production source change was required. Linux deletion was `rmSync`. macOS Trash was not exercised. The refuse-without-delete branch remains the unit test `DSH /nix does not delete when the TUI refuses to switch`; this run had the switch scene.

### Commands and counts

`npm ci` exit 0. `npm run check` exit 0: 77 TypeScript tests, 72 Python tests, 0 failures. `npm pack --dry-run` exit 0, package `dsh-session-cleanup@0.3.1`. `node scripts/check-upstream-lifecycle.mjs` exit 0 (early and late, including foreign-owner refusal). `DSH_COMPAT_PAIR=released-025 python3 scripts/live-upstream-tui.py` exit 0: 32 passed, 0 failed, 0 skipped. Host cmdline was Node `v24.24.0` plus `apps/cli/lib/bin.js`. The flock addon mapped to `native/system/packages/linux-x64/bin/glibc/system.node` in the Harness checkout. Profile dependencies were `file:` tarballs of the source-built TUI and this plugin. Linux deletion was `rmSync`. macOS Trash was not exercised.

## Published pair on the current plugin (2026-12-16)

GitHub Latest for dsh-TUI is `v0.21.3` (non-draft, non-prerelease, release `482820655`). On commit `6c1aaa8a280df5fa3b11d00245ea40f2767076a5`, `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.3.0-rc.2`, which is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS` (alpha < beta < rc). npm semver `7.8.6` with `includePrerelease: true` says that version satisfies all 39 `@deepseek-ai/dsh-*` peer ranges at once (`primaryFailCount` 0). The greatest explicit-list version that also satisfies every harness peer range and has a published non-draft Harness release is `0.3.0-rc.2`. This run installed only that version. `0.3.0-rc.1` and `0.3.0-alpha.1` are older supported lines and were not installed. `0.2.0-rc.1` remains explicit and fails seven harness peers, so it is not installable.

`dsh-v0.3.0-rc.3` (release `484466018`, commit `181d6850adc0aee018af2e4d66def7f42f23e3be`, published `2026-12-16T08:22:41Z`) is outside `UPSTREAM_VALIDATED_VERSIONS`, fails all 39 harness peer ranges, and is not pending work. `dsh-v0.2.3-alpha.1` through `dsh-v0.2.3-alpha.4`, plus `dsh-v0.2.2-alpha.2` and `dsh-v0.2.2-alpha.3`, stay outside that set for the same reason. pnpm workspace overrides pin `0.3.0-rc.2` for the dev tree and say that file is never consulted by consumer installs. `@deepseek-ai/cordis` and `@deepseek-ai/schemastery` are not the harness version line. Harness `engines.node` for this line is `^24.22.3 || >=26.13.1`.

The comparison baseline is merged PR #13: dsh-TUI `3c94e1d92ef5f10190d27b93fb4bd2dc6665e811` with Harness `bb6cdc38265d7e445b9ae6e18ff025cc918a9b87`, plugin sources on main `c0296afb867e33bd3eed470e75cb248b8af9092c`. This is the first verification of the pair `v0.21.3` names. It is not a pairing of two unrelated latest releases.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by published dsh-TUI `v0.21.3` | `0.3.0-rc.2`, tag `dsh-v0.3.0-rc.2` | `0.21.3`, tag `v0.21.3` | **VERIFIED** on Linux |

Node `v24.24.0`. Kernel `Linux 6.12.115+ x86_64`. Package version stays `0.3.1`. macOS Trash was not tested. This cell stays outside the CI matrix. Select it with `DSH_COMPAT_PAIR=released-024`.

### Release identity

- Harness: `deepseek-ai/deepseek-harness`, release `481315186`, tag `dsh-v0.3.0-rc.2`, commit `3c8592f5417a5cb74e52832ac656260f3a3b58ee` (lightweight tag), published `2026-12-14T08:36:36Z`, https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.3.0-rc.2. Source manifests `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` are `0.3.0-rc.2`. Checkout HEAD matched. `dsh --version` printed `0.3.0-rc.2` from `apps/cli/lib/bin.js`.
- dsh-TUI: `ccch1mneyyy/dsh-TUI`, release `482820655`, tag `v0.21.3`, annotated tag object `2055c97fedacfa7c09af2c26e29dcea9bf46a96a`, commit `6c1aaa8a280df5fa3b11d00245ea40f2767076a5`, published `2026-12-15T07:22:04Z`, https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.21.3. Manifest `@deepseek-harness-tui/dsh-tui` is `0.21.3`. Checkout HEAD matched. Submodule `vendor/dsh-std` is `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b`.

Release lists: dsh-TUI 45 published (43 stable, 2 prerelease), 0 drafts, page 2 empty. Harness 49 published, all prereleases, 0 drafts, page 2 empty. `/releases/latest` was used only for dsh-TUI.

Both were built from those commits. Harness used `pnpm install --frozen-lockfile` (pnpm `11.28.5`, Node `v24.24.0`), `node --import tsx/esm native/system/scripts/build.ts --host-addon-only`, `node --import tsx/esm scripts/compile-referenced-projects.ts host-libraries`, and the `@deepseek-ai/dsh-typert-registry` / `@deepseek-ai/dsh-api-gateway` bundles. The TUI lockfile install (pnpm `11.21.0`, hoisted) was then relinked: 277 `@deepseek-ai/*` packages whose versions match the harness workspace now resolve into that checkout, including `cordis` and `schemastery`. Left on their own lines: `@deepseek-ai/dsh-invariants@0.1.1-rc.2`, `@deepseek-ai/dsh-session-persistence-sqlite@0.1.1-rc.2` (the workspace copy is `0.3.0-rc.2`), and the LibreOffice kit packages. The TUI was compiled against those links. Profile dependencies are `file:` tarballs of that pack and this plugin (`0.3.1`). The profile's `node_modules` has no `@deepseek-ai` directory.

A startup resolve trace recorded 190 distinct `@deepseek-ai/*`, `@deepseek-harness-tui/*`, and `dsh-session-cleanup` specifiers. Every `@deepseek-ai/*` specifier resolved under `/tmp/compat-src/harness`, including `@deepseek-ai/dsh-session-store` (`packages/core/session-store/lib/index.js`), `@deepseek-ai/dsh-session-persistence` (`packages/session/session-persistence/lib/index.js`), and `@deepseek-ai/dsh-workspace` (`packages/workspace/workspace/lib/index.js`). The loaded plugin was `dsh-session-cleanup/lib/dsh-entry.js` and the loaded TUI was `@deepseek-harness-tui/dsh-tui` under the profile `file:` install. No traced `@deepseek-ai/*` specifier resolved outside the Harness checkout. The live host cmdline was Node `v24.24.0` plus `apps/cli/lib/bin.js` from the harness checkout, and `/proc/<pid>/maps` showed that checkout's `native/system/packages/linux-x64/bin/glibc/system.node`.

### Upstream change map

Baseline SHAs are TUI `3c94e1d92ef5f10190d27b93fb4bd2dc6665e811` and Harness `bb6cdc38265d7e445b9ae6e18ff025cc918a9b87`.

| Change | Plugin effect | Coverage |
| --- | --- | --- |
| `app-boot` `loadProfileDirectory` runs `migrateCuaBundle` so a retired `dsh-cua-bundle` becomes the built-in `ui-cua` setting. `packages/boot/app-boot/src/profile.ts` and new `migrate-cua.ts`. | Profile boot still mounts this plugin. Session services are unchanged. | Existing live boot, `/nix help`, and early/late Cordis lifecycle, including foreign-owner refusal. Reused. Passed. |
| Session store, session, JSONL persistence, workspace, user-questions, and plugin-manager sources are unchanged. Projection `index.ts` files change a comment only. | Deletion still flushes, removes the directory, then clears projection cache, pins, and archives. | Existing live assertions: adoption before `rmSync`, projection cache, pins, archives, control session, quit, and restart. Reused. Passed. |
| `ChannelUi.newSession()` stays `(): Promise<boolean>`. `src/dsh-adapter/channel/core/session-switch.ts` is unchanged. | `/nix` still switches through the real scene before deleting. | Existing live switch, usable-session, and quit assertions. Reused. Passed. |
| `fresh-agent.ts` also holds `team/mode`, `agent-preset/selected`, and `subagent/model-selection-policy` out of JSONL until further activity. Fork/rewind replay adds `team/mode` and does not replay the preset or retired subagent policy. | `/nix` does not fork. A new session still becomes durable when the user acts, and the old directory is what gets deleted. | Existing `/new`, rename-until-log, adoption-before-`rmSync`, quit, and restart assertions. Reused. Passed. |
| `/copy` description and `/model` badge text change. | Not on the `/nix` path. | No new assertion. |

`test_released_024_pair_checks_published_sources` refuses the previous published TUI commit `3c94e1d9` and Harness commit `bb6cdc38` when `DSH_COMPAT_PAIR=released-024` is selected. No production source change was required. Linux deletion was `rmSync`. macOS Trash was not exercised. The refuse-without-delete branch remains the unit test `DSH /nix does not delete when the TUI refuses to switch`; this run had the switch scene.

### Commands and counts

`npm ci` exit 0. `npm run check` exit 0: 77 TypeScript tests, 71 Python tests, 0 failures. `npm pack --dry-run` exit 0, package `dsh-session-cleanup@0.3.1`. `node scripts/check-upstream-lifecycle.mjs` exit 0 (early and late, including foreign-owner refusal). `DSH_COMPAT_PAIR=released-024 python3 scripts/live-upstream-tui.py` exit 0: 32 passed, 0 failed, 0 skipped. Host cmdline was Node `v24.24.0` plus `apps/cli/lib/bin.js`. The flock addon mapped to `native/system/packages/linux-x64/bin/glibc/system.node` in the Harness checkout. Profile dependencies were `file:` tarballs of the source-built TUI and this plugin. Linux deletion was `rmSync`. macOS Trash was not exercised.

## Published pair on the current plugin (2026-12-13)

GitHub Latest for dsh-TUI is `v0.21.2` (non-draft, non-prerelease, release `480469843`). On commit `3c94e1d92ef5f10190d27b93fb4bd2dc6665e811`, `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.3.0-rc.1`, which is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS` (alpha < beta < rc). npm semver `7.8.6` with `includePrerelease: true` says that version satisfies all 39 `@deepseek-ai/dsh-*` peer ranges at once (`primaryFailCount` 0). The greatest explicit-list version that also satisfies every harness peer range and has a published non-draft Harness release is `0.3.0-rc.1`. This run installed only that version. `0.3.0-alpha.1` is an older supported line and was not installed. `0.2.0-rc.1` remains explicit and fails seven harness peers, so it is not installable.

No DeepSeek Harness GitHub release is newer than `dsh-v0.3.0-rc.1`. `dsh-v0.2.3-alpha.1` (release `454164291`), `dsh-v0.2.3-alpha.2` (`454383540`), `dsh-v0.2.3-alpha.3` (`461548522`), and `dsh-v0.2.3-alpha.4` (`470379072`) are outside `UPSTREAM_VALIDATED_VERSIONS`, fail all 39 harness peer ranges, and are not pending work. `dsh-v0.2.2-alpha.2` and `dsh-v0.2.2-alpha.3` stay outside that set for the same reason. pnpm workspace overrides pin `0.3.0-rc.1` for the dev tree and say that file is never consulted by consumer installs. `@deepseek-ai/cordis` and `@deepseek-ai/schemastery` are not the harness version line. Harness `engines.node` for this line is `^24.22.3 || >=26.13.1`.

The comparison baseline is merged PR #12: dsh-TUI `55b33aea793f34e3cab48a5579f3e7595031e72e` with Harness `9c2670d3bce5275e0d1610272958121af87787bb`, plugin sources `386e2385a21ebcee041fb2b128c63618ce92f786`. This is the first verification of the pair `v0.21.2` names. It is not a pairing of two unrelated latest releases.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by published dsh-TUI `v0.21.2` | `0.3.0-rc.1`, tag `dsh-v0.3.0-rc.1` | `0.21.2`, tag `v0.21.2` | **VERIFIED** on Linux |

Node `v24.24.0`. Kernel `Linux 6.12.115+ x86_64`. Package version stays `0.3.1`. macOS Trash was not tested. This cell stays outside the CI matrix. Select it with `DSH_COMPAT_PAIR=released-023`.

### Release identity

- Harness: `deepseek-ai/deepseek-harness`, release `479439643`, tag `dsh-v0.3.0-rc.1`, commit `bb6cdc38265d7e445b9ae6e18ff025cc918a9b87` (lightweight tag), published `2026-12-12T12:06:13Z`, https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.3.0-rc.1. Source manifests `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` are `0.3.0-rc.1`. Checkout HEAD matched.
- dsh-TUI: `ccch1mneyyy/dsh-TUI`, release `480469843`, tag `v0.21.2`, annotated tag object `b7078db9c76118ca8754808ba2ff009b87a578e8`, commit `3c94e1d92ef5f10190d27b93fb4bd2dc6665e811`, published `2026-12-13T13:58:35Z`, https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.21.2. Manifest `@deepseek-harness-tui/dsh-tui` is `0.21.2`. Checkout HEAD matched. Submodule `vendor/dsh-std` is `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b`.

Release lists: dsh-TUI 44 published (42 stable, 2 prerelease), 0 drafts, page 2 empty. Harness 47 published, all prereleases, 0 drafts, page 2 empty. `/releases/latest` was used only for dsh-TUI.

### Upstream change map

Baseline SHAs are TUI `55b33aea793f34e3cab48a5579f3e7595031e72e` and Harness `9c2670d3bce5275e0d1610272958121af87787bb`.

| Change | Plugin effect | Coverage |
| --- | --- | --- |
| Harness moves `ctx.sessions` to `packages/core/session-store`. `get`, `flush`, and `detachEntered` remain. `session_projcache` / table `sessions` and workspace `archivedSessionIds` / `pinnedSessionIds` remain. | Deletion still flushes, removes the directory, then detaches that id. | Existing live assertions: adoption before `rmSync`, projection cache, pins, archives, control session, restart. Reused. Passed. |
| `ChannelUi.newSession()` is still `(): Promise<boolean>`. The no-arg path adopts a new session and disposes the previous one. | `/nix` still switches through the real scene before deleting. | Existing live switch, usable-session, and quit assertions. Reused. Passed. |
| Cordis throws `cannot get property "root" without inject` when `/nix quit` reads `ctx.root` to dispose the host fiber. On the previous line that read did not throw, so quit reached `process.exit`. | Quit deleted the session, then the command returned the error and the process stayed up. | New unit test `DSH /nix quit exits when the host root is not injectable`. Live `/nix quit` exit 0 and restart does not resurrect the deleted session. The live failure was observed before this guard; the same profile passed after it. |

### Commands and counts

`npm ci` exit 0. `npm run check` exit 0: 77 TypeScript tests, 70 Python tests, 0 failures. `npm pack --dry-run` exit 0, package `dsh-session-cleanup@0.3.1`. `node scripts/check-upstream-lifecycle.mjs` exit 0 (early and late, including foreign-owner refusal). `DSH_COMPAT_PAIR=released-023 python3 scripts/live-upstream-tui.py` exit 0: 32 passed, 0 failed, 0 skipped. Host cmdline was `/tmp/node24/bin/node` plus `apps/cli/lib/bin.js`. The flock addon mapped to `native/system/packages/linux-x64/bin/glibc/system.node` in the Harness checkout. Profile dependencies were `file:` tarballs of the source-built TUI and this plugin. Linux deletion was `rmSync`. macOS Trash was not exercised.

## Published pair on the current plugin (2026-11-19)

GitHub Latest for dsh-TUI is `v0.20.2` (non-draft, non-prerelease, release `450877496`). On commit `55b33aea793f34e3cab48a5579f3e7595031e72e`, `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.2.2-rc.5`, which is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS` (alpha < beta < rc). npm semver `7.7.4` with `includePrerelease: true` says that version satisfies all 37 `@deepseek-ai/dsh-*` peer ranges at once (`primaryFailCount` 0). The explicit-list versions that also satisfy every harness peer range and have a published non-draft Harness release are `0.2.2-rc.5`, `0.2.2-rc.4`, `0.2.2-rc.3`, `0.2.2-rc.2`, `0.2.2-rc.1`, `0.2.1-rc.5`, `0.2.1-rc.4`, `0.2.1-rc.3`, `0.2.1-rc.2`, and `0.2.0-rc.2`. This run installed only the greatest, `0.2.2-rc.5`. `0.2.0-rc.1` is in the explicit list and has a published release, but it fails five harness peers (`dsh-app-boot`, `dsh-cmdline`, `dsh-http-proxy`, `dsh-launch-environment`, `dsh-plugin-manager`), so it is not installable.

No DeepSeek Harness GitHub release is newer than `dsh-v0.2.2-rc.5`. `0.2.2-rc.4` (release `448996768`) is inside `UPSTREAM_VALIDATED_VERSIONS` and satisfies the peer intersection, but it is an older supported line and was not installed. `dsh-v0.2.2-alpha.2` (release `426210803`) and `dsh-v0.2.2-alpha.3` (release `432408236`) are outside `UPSTREAM_VALIDATED_VERSIONS`, fail all 37 harness peer ranges, and are not pending work. pnpm workspace overrides pin `0.2.2-rc.5` for the dev tree and say that file is never consulted by consumer installs. `@deepseek-ai/cordis`, `@deepseek-ai/schemastery`, and `@anthropic-ai/claude-agent-sdk` are not the harness version line.

The comparison baseline is the merged PR #11 record: dsh-TUI `9f3928c80da3c384eeae15a13159dcddb2475f54` with Harness `38a6a5c965aa99ab525161efb7cc5cf1fe62fced`, plugin sources `386e2385a21ebcee041fb2b128c63618ce92f786`. This is the first verification of the pair `v0.20.2` names. It is not a pairing of two unrelated latest releases.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by published dsh-TUI `v0.20.2` | `0.2.2-rc.5`, tag `dsh-v0.2.2-rc.5` | `0.20.2`, tag `v0.20.2` | **VERIFIED** on Linux |

Node `v24.22.1`. Kernel `Linux 6.12.113+ x86_64`. Plugin production sources are unchanged from `386e2385a21ebcee041fb2b128c63618ce92f786` (package `0.3.1`). The report adds the `released-022` source pin and its identity test. macOS Trash was not tested. This cell stays outside the CI matrix. Select it with `DSH_COMPAT_PAIR=released-022`.

### Release identity

- Harness: `deepseek-ai/deepseek-harness`, release `449981867`, tag `dsh-v0.2.2-rc.5`, commit `9c2670d3bce5275e0d1610272958121af87787bb` (lightweight tag), published `2026-11-18T12:51:39Z`, https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.2.2-rc.5. Source manifests `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` are `0.2.2-rc.5`. Checkout HEAD matched. `dsh --version` printed `0.2.2-rc.5` from `apps/cli/lib/bin.js`.
- dsh-TUI: `ccch1mneyyy/dsh-TUI`, release `450877496`, tag `v0.20.2`, annotated tag object `3a6c2fca4f9164de75683b24ac7758804e83509f`, commit `55b33aea793f34e3cab48a5579f3e7595031e72e`, published `2026-11-19T04:26:13Z`, https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.20.2. Manifest `@deepseek-harness-tui/dsh-tui` is `0.20.2`. Checkout HEAD matched. Submodule `vendor/dsh-std` is `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b`.

Both were built from those commits. Harness used `pnpm install --frozen-lockfile` (pnpm `11.28.5`, Node `v24.22.1`), `node --import tsx/esm native/system/scripts/build.ts --host-addon-only`, `node --import tsx/esm scripts/compile-referenced-projects.ts host-libraries`, and the `@deepseek-ai/dsh-typert-registry` / `@deepseek-ai/dsh-api-gateway` bundles. The TUI lockfile install (pnpm `11.21.0`, hoisted) was then relinked: 243 `@deepseek-ai/*` packages whose versions match the harness workspace now resolve into that checkout, including `cordis` and `schemastery`. Left on their own lines: `@deepseek-ai/dsh-invariants@0.1.1-rc.2`, `@deepseek-ai/dsh-session-persistence-sqlite@0.1.1-rc.2`, and the LibreOffice kit packages. The TUI was compiled against those links. Profile dependencies are `file:` tarballs of that pack and this plugin (`0.3.1`). The profile's `node_modules` has no `@deepseek-ai` directory.

A startup resolve trace recorded 186 distinct `@deepseek-ai/*` specifiers, all under `/tmp/compat-src/harness`, including `@deepseek-ai/dsh-session` (`packages/core/session/lib/index.js`), `@deepseek-ai/dsh-session-persistence` (`packages/session/session-persistence/lib/index.js`), `@deepseek-ai/dsh-session-persistence-jsonl`, and `@deepseek-ai/dsh-workspace`. The loaded plugin was `dsh-session-cleanup/lib/dsh-entry.js` and the loaded TUI was `@deepseek-harness-tui/dsh-tui/lib/types/index.js`, both from the profile `file:` install. No traced `@deepseek-ai/*` specifier resolved outside the Harness checkout. The live host cmdline was `node apps/cli/lib/bin.js` from the harness checkout, and `/proc/<pid>/maps` showed that checkout's `native/system/packages/linux-x64/bin/glibc/system.node`.

### Change-to-test map

Baseline SHAs are the PR #11 pair above. Target SHAs are the releases in this section. `packages/core/session/src`, `session-persistence`, `session-persistence-jsonl`, `session-projection`, `session-projection-cache`, `workspace`, `user-questions`, `plugin-manager`, and `app-boot` sources are unchanged aside from package versions. TUI `src/dsh-adapter/channel/core` (including `session-switch.ts`), `scenes.ts`, `session-projection-store.ts`, and `backend/session.ts` are unchanged.

| Upstream change | Risk to `/nix` | Coverage |
| --- | --- | --- |
| Contract primary line moves to `0.2.2-rc.5` and adds `0.2.2-rc.4` to the explicit list. Published peers include both. | A newer line could move session or persistence APIs | Those implementation trees are unchanged. Live adoption, `rmSync` deletion, projection-cache removal, pin and archive cleanup, quit, and restart passed. The closed-writer unit test still names `SessionHandleClosedError`. |
| `dsh-base` no longer pins `web.searchProvider`. `WebSearchRequest` gains optional `llmProvider`. `CONTENT_REFUSED` is a new LLM finish code. | Not on the `/nix` path. This plugin does not call web search or classify finish codes | No new assertion. Live `/nix` does not invoke search. |
| TUI `plugin.ts` adds `nerdFontIcons` and names a disabled Host row when agent create or resume fails. The success path of `newSession()` is unchanged. `channel.ts` only re-exports `ToolPresentedFile`. | A failed create could change the error type, or the composer could fail when the new preference is unset | Live `new`, `switch`, and `usable` create and use a session. `/nix help` renders. Passed. |
| `/restart` and `/update` may `process.execve` on POSIX. `/nix quit` still disposes the root fiber and does not call `restartTui`. | Quit could replace the process and recreate the deleted session | Live `quit` exits 0, and `restart` does not resurrect the deleted ids. Passed. |
| `present` delivery cards, cross-page selection, `@` completion refresh, and Linux `Terminal=true` handlers | Not on the `/nix` path | No new assertion. |

`test_released_022_pair_checks_published_sources` refuses the previous published TUI commit `9f3928c8` and Harness commit `38a6a5c9` when `DSH_COMPAT_PAIR=released-022` is selected. No production source change was required. Linux deletion was `rmSync`. macOS Trash was not exercised. The refuse-without-delete branch remains the unit test `DSH /nix does not delete when the TUI refuses to switch`; this run had the switch scene.

### Live `/nix` checks

Isolated `HOME` / `DSH_HOME` / XDG tree under `/tmp/compat-sandbox/home`. `DSH_TUI_NO_LAUNCHPAD=1`. No model calls. `DSH_COMPAT_PAIR=released-022` and `python3 scripts/live-upstream-tui.py`.

| Check | Result |
| --- | --- |
| Source HEADs and manifests match the releases above | pass |
| Profile dependencies are `file:` tarballs; installed plugin `0.3.1` and TUI `0.20.2` | pass |
| Packed plugin loads; `/nix help` shows usage | pass |
| Host cmdline is the Harness checkout; native addon is that checkout's `system.node` | pass |
| Cancelling confirmation keeps the original session log | pass |
| Confirmed `/nix` adopts a different session id while the old directory still exists, then removes it with `rmSync` | pass |
| Projection cache, workspace membership, pins, and archive references drop the deleted id and keep the control id | pass |
| The new session accepts `/nix help` | pass |
| `/nix quit` exits 0 and removes the adopted session directory | pass |
| Restart does not recreate either deleted session | pass |
| The unrelated control session directory and pin remain | pass |
| `node scripts/check-upstream-lifecycle.mjs` early and late startup, including foreign-owner refusal | pass |

32 passed, 0 failed, 0 skipped. `LIVE_OK`. The switch scene was present, so this run exercised the real switch.

### Package checks

On this tree, Node `v24.22.1`: `npm ci` exit 0, `npm run check` exit 0 (76 TypeScript tests, 69 Python tests, 0 failures), and `npm pack --dry-run` exit 0 for `dsh-session-cleanup@0.3.1` (44 files). Unit tests do not replace the live checks above.

## Published pair (2026-11-16)

GitHub Latest for dsh-TUI is `v0.20.1` (non-draft, non-prerelease, release `445341575`). On commit `9f3928c80da3c384eeae15a13159dcddb2475f54`, `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.2.2-rc.3`, which is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS` (alpha < beta < rc). npm semver `7.7.4` with `includePrerelease: true` says that version satisfies all 37 `@deepseek-ai/dsh-*` peer ranges at once (`primaryFailCount` 0). The explicit-list versions that also satisfy every harness peer range and have a published non-draft Harness release are `0.2.2-rc.3`, `0.2.2-rc.2`, `0.2.2-rc.1`, `0.2.1-rc.5`, `0.2.1-rc.4`, `0.2.1-rc.3`, `0.2.1-rc.2`, and `0.2.0-rc.2`. This run installed only the greatest, `0.2.2-rc.3`. `0.2.0-rc.1` is in the explicit list and has a published release, but it fails five harness peers (`dsh-app-boot`, `dsh-cmdline`, `dsh-http-proxy`, `dsh-launch-environment`, `dsh-plugin-manager`), so it is not installable.

No DeepSeek Harness GitHub release is newer than `dsh-v0.2.2-rc.3`. `dsh-v0.2.2-alpha.2` (release `426210803`) and `dsh-v0.2.2-alpha.3` (release `432408236`) are outside `UPSTREAM_VALIDATED_VERSIONS`, fail all 37 harness peer ranges, and are not pending work. pnpm workspace overrides pin `0.2.2-rc.3` for the dev tree and say that file is never consulted by consumer installs. `@deepseek-ai/cordis` and `@deepseek-ai/schemastery` are not the harness version line. Compared with `v0.20.0`, this commit adds `@deepseek-ai/dsh-session-persistence-jsonl` to the harness peer set (36 to 37).

The comparison baseline is the merged PR #10 record: dsh-TUI `8958f08e3ba09a3db37d35c490d9589c114e7136` with Harness `ddac96760b6edf8fa0fe17cbdcf0b512f4c12b2c`, plugin sources `386e2385a21ebcee041fb2b128c63618ce92f786`. This is the first verification of the pair `v0.20.1` names. It is not a pairing of two unrelated latest releases.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by published dsh-TUI `v0.20.1` | `0.2.2-rc.3`, tag `dsh-v0.2.2-rc.3` | `0.20.1`, tag `v0.20.1` | **VERIFIED** on Linux |

Node `v24.22.1`. Kernel `Linux 6.12.113+ x86_64`. Plugin production sources are unchanged from `386e2385a21ebcee041fb2b128c63618ce92f786` (package `0.3.1`). The report adds the `released-021` source pin and its identity test. macOS Trash was not tested. This cell stays outside the CI matrix. Select it with `DSH_COMPAT_PAIR=released-021`.

### Release identity

- Harness: `deepseek-ai/deepseek-harness`, release `443956880`, tag `dsh-v0.2.2-rc.3`, commit `38a6a5c965aa99ab525161efb7cc5cf1fe62fced` (lightweight tag), published `2026-11-13T07:56:55Z`, https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.2.2-rc.3. Source manifests `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` are `0.2.2-rc.3`. Checkout HEAD matched. `dsh --version` printed `0.2.2-rc.3` from `apps/cli/lib/bin.js`.
- dsh-TUI: `ccch1mneyyy/dsh-TUI`, release `445341575`, tag `v0.20.1`, annotated tag object `7adba394ad6d0e92b70e223f44407013a67a8821`, commit `9f3928c80da3c384eeae15a13159dcddb2475f54`, published `2026-11-14T14:12:23Z`, https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.20.1. Manifest `@deepseek-harness-tui/dsh-tui` is `0.20.1`. Checkout HEAD matched. Submodule `vendor/dsh-std` is `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b`.

Both were built from those commits. Harness used `pnpm install --frozen-lockfile` (pnpm `11.28.5`, Node `v24.22.1`), `node --import tsx/esm native/system/scripts/build.ts --host-addon-only`, `node --import tsx/esm scripts/compile-referenced-projects.ts host-libraries`, and the `@deepseek-ai/dsh-typert-registry` / `@deepseek-ai/dsh-api-gateway` bundles. The TUI lockfile install (pnpm `11.21.0`, hoisted) was then relinked: 243 `@deepseek-ai/*` packages whose versions match the harness workspace now resolve into that checkout, including `cordis` and `schemastery`. Left on their own lines: `@deepseek-ai/dsh-invariants@0.1.1-rc.2`, `@deepseek-ai/dsh-session-persistence-sqlite@0.1.1-rc.2`, and the LibreOffice kit packages. The TUI was compiled against those links. Profile dependencies are `file:` tarballs of that pack and this plugin (`0.3.1`). The profile's `node_modules` has no `@deepseek-ai` directory.

A resolve trace during the live boots recorded 243 distinct `@deepseek-ai/*` specifiers, all under `/tmp/compat-src/harness`, including `@deepseek-ai/dsh-session` (`packages/core/session/lib/index.js`), `@deepseek-ai/dsh-session-persistence` (`packages/session/session-persistence/lib/index.js`), and `@deepseek-ai/dsh-session-persistence-jsonl`. The loaded plugin was `dsh-session-cleanup/lib/dsh-entry.js` and the loaded TUI came from the profile `file:` install. No traced `@deepseek-ai/*` specifier resolved to a registry copy. The live host cmdline was `node apps/cli/lib/bin.js` from the harness checkout, and `/proc/<pid>/maps` showed that checkout's `native/system/packages/linux-x64/bin/glibc/system.node`.

### Change-to-test map

Baseline SHAs are the PR #10 pair above. Target SHAs are the releases in this section. Session, persistence, workspace, user-questions, and plugin-manager implementation files are unchanged aside from package versions. `ChannelUi.newSession()` and `src/dsh-adapter/channel/core/session-switch.ts` are unchanged.

| Upstream change | Risk to `/nix` | Coverage |
| --- | --- | --- |
| Contract primary line moves to `0.2.2-rc.3`. `@deepseek-ai/dsh-session-persistence-jsonl` becomes a published harness peer and a blessed optional package. Its implementation is unchanged. | Deletion could miss a renamed persistence package | Live deletion still removes the session directory after adoption. The resolve trace loads `dsh-session-persistence-jsonl` from the Harness checkout. The existing closed-writer unit test still names `SessionHandleClosedError`. Passed. |
| `getHostMentions` is optional. An absent runtime returns undefined, and this plugin does not call `ctx.tuiMentions.register`. `Chat.tsx` only threads the provider into `PromptInput`. | Command registration or the composer could fail closed when no provider is registered | Live `boot`, `help`, and `usable` reach the composer and render `/nix help` with no mention provider. Passed. |
| `createChildStderrReporter().dispose()` now ignores lines that arrive after teardown. | `/nix quit` could still exit non-zero or recreate the deleted session | Live `quit` exits 0, and `restart` does not resurrect the deleted ids. Passed. |
| `prepareHostModuleResolution` and the migrate subprocess are new. They are not on the `/nix` path. | None for session cleanup | No new assertion. Live `/nix` does not invoke migrate. |
| Harness `api-catalog.ts` adds the web-only `deepseekChatImport` service. Official bundles list `@deepseek-ai/dsh-deepseek-chat-import` as optional and experimental. TUI does not mount that bundle. | Plugin load could pull an unrelated bundle | Live host cmdline and packed-plugin load stay on the selected checkout. The profile dependencies remain the two `file:` tarballs. Passed. |
| `session-log-export` archive export skips an unreadable attachment reference. Workspace `pinnedSessionIds` and `archivedSessionIds` are unchanged. | Pin or archive cleanup could miss a new field | Live switch and quit still require the deleted id to leave both arrays while the control id stays. Passed. |
| `newSession()` and the scene register/open ports are unchanged. | Adoption could stop happening before deletion | Live `switch-order` records the adopted id while the old directory still exists, then `rmSync`. Passed. |

`test_released_021_pair_checks_published_sources` refuses the previous published TUI commit `8958f08e` and Harness commit `ddac9676` when `DSH_COMPAT_PAIR=released-021` is selected. No production source change was required. Linux deletion was `rmSync`. macOS Trash was not exercised. The refuse-without-delete branch remains the unit test `DSH /nix does not delete when the TUI refuses to switch`; this run had the switch scene.

### Live `/nix` checks

Isolated `HOME` / `DSH_HOME` / XDG tree under `/tmp/compat-sandbox/home`. `DSH_TUI_NO_LAUNCHPAD=1`. No model calls. `DSH_COMPAT_PAIR=released-021` and `python3 scripts/live-upstream-tui.py`.

| Check | Result |
| --- | --- |
| Source HEADs and manifests match the releases above | pass |
| Profile dependencies are `file:` tarballs; installed plugin `0.3.1` and TUI `0.20.1` | pass |
| Packed plugin loads; `/nix help` shows usage | pass |
| Host cmdline is the Harness checkout; native addon is that checkout's `system.node` | pass |
| Cancelling confirmation keeps the original session log | pass |
| Confirmed `/nix` adopts a different session id while the old directory still exists, then removes it with `rmSync` | pass |
| Projection cache, workspace membership, pins, and archive references drop the deleted id and keep the control id | pass |
| The new session accepts `/nix help` | pass |
| `/nix quit` exits 0 and removes the adopted session directory | pass |
| Restart does not recreate either deleted session | pass |
| The unrelated control session directory and pin remain | pass |
| `node scripts/check-upstream-lifecycle.mjs` early and late startup, including foreign-owner refusal | pass |

32 passed, 0 failed, 0 skipped. `LIVE_OK`. The switch scene was present, so this run exercised the real switch.

### Package checks

On this tree, Node `v24.22.1`: `npm ci` exit 0, `npm run check` exit 0 (76 TypeScript tests, 68 Python tests, 0 failures), and `npm pack --dry-run` exit 0 for `dsh-session-cleanup@0.3.1` (44 files). Unit tests do not replace the live checks above.

## Published pair (2026-11-13)

GitHub Latest for dsh-TUI is `v0.20.0` (non-draft, non-prerelease). On commit `8958f08e3ba09a3db37d35c490d9589c114e7136`, `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.2.2-rc.2`, which is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS` (alpha < beta < rc). npm semver `7.7.4` with `includePrerelease: true` says that version satisfies all 36 `@deepseek-ai/dsh` and `@deepseek-ai/dsh-*` peer ranges at once (`primaryFailCount` 0). The explicit-list versions that also satisfy every harness peer range and have a published non-draft Harness release are `0.2.2-rc.2`, `0.2.2-rc.1`, `0.2.1-rc.5`, `0.2.1-rc.4`, `0.2.1-rc.3`, `0.2.1-rc.2`, and `0.2.0-rc.2`. This run installed only the greatest, `0.2.2-rc.2`.

`dsh-v0.2.2-rc.3` (release `443956880`, commit `38a6a5c965aa99ab525161efb7cc5cf1fe62fced`, published `2026-11-13T07:56:55Z`) is outside `UPSTREAM_VALIDATED_VERSIONS`, fails all 36 harness peer ranges, and is not pending work. `dsh-v0.2.2-alpha.2` (release `426210803`) and `dsh-v0.2.2-alpha.3` (release `432408236`) stay outside that set for the same reason. pnpm workspace overrides pin `0.2.2-rc.2` for the dev tree and say that file is never consulted by consumer installs. `@deepseek-ai/cordis`, `@deepseek-ai/schemastery`, and `@anthropic-ai/claude-agent-sdk` are not the harness version line.

The comparison baseline is the merged PR #9 record: dsh-TUI `224f847d02c2157f43862d2792cf9d7459222f4c` with Harness `66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db`, plugin sources `386e2385a21ebcee041fb2b128c63618ce92f786`. This is a new published pair, not a re-run of that cell.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by published dsh-TUI `v0.20.0` | `0.2.2-rc.2`, tag `dsh-v0.2.2-rc.2` | `0.20.0`, tag `v0.20.0` | **VERIFIED** on Linux |

Node `v24.22.1`. Kernel `Linux 6.12.113+ x86_64`. Plugin production sources are unchanged from `386e2385a21ebcee041fb2b128c63618ce92f786` (package `0.3.1`). The report adds the `released-020` source pin and its identity test. macOS Trash was not tested. This cell stays outside the CI matrix. Select it with `DSH_COMPAT_PAIR=released-020`.

### Release identity

- Harness: `deepseek-ai/deepseek-harness`, release `441607356`, tag `dsh-v0.2.2-rc.2`, commit `ddac96760b6edf8fa0fe17cbdcf0b512f4c12b2c` (lightweight tag), published `2026-11-11T11:33:06Z`, https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.2.2-rc.2. Source manifests `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` are `0.2.2-rc.2`. Checkout HEAD matched.
- dsh-TUI: `ccch1mneyyy/dsh-TUI`, release `443219266`, tag `v0.20.0`, annotated tag object `fd1aa92c627dda69926922636f26e2a71a522162`, commit `8958f08e3ba09a3db37d35c490d9589c114e7136`, published `2026-11-12T16:31:57Z`, https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.20.0. Manifest `@deepseek-harness-tui/dsh-tui` is `0.20.0`. Checkout HEAD matched. Submodule `vendor/dsh-std` is `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b`.

Both were built from those commits. Harness used `pnpm install --frozen-lockfile` (pnpm `11.28.5`), `pnpm run build:native-system`, `node --import tsx/esm scripts/compile-referenced-projects.ts host-libraries`, and the `@deepseek-ai/dsh-typert-registry` / `@deepseek-ai/dsh-api-gateway` bundles. The TUI lockfile install (pnpm `11.21.0`, hoisted) was then relinked: 243 `@deepseek-ai/*` packages whose versions match the harness workspace now resolve into that checkout, including `cordis` and `schemastery`. Left on their own lines: `@deepseek-ai/dsh-invariants@0.1.1-rc.2`, `@deepseek-ai/dsh-session-persistence-sqlite@0.1.1-rc.2`, and the LibreOffice kit packages. The TUI was compiled against those links. Profile dependencies are `file:` tarballs of that pack and this plugin (`0.3.1`). The profile's `node_modules` has no `@deepseek-ai` directory.

A resolve trace during a boot of that profile recorded every `@deepseek-ai/*` specifier under `/tmp/compat-src/harness`, including `@deepseek-ai/dsh-session` (`packages/core/session/lib/index.js`) and `@deepseek-ai/dsh-session-persistence` (`packages/session/session-persistence/lib/index.js`). No traced `@deepseek-ai/*` specifier resolved to a registry copy. The live host cmdline was `node apps/cli/lib/bin.js` from the harness checkout, and `/proc/<pid>/maps` showed that checkout's `native/system/packages/linux-x64/bin/glibc/system.node`.

### Change-to-test map

Baseline SHAs are the PR #9 pair above. Target SHAs are the releases in this section.

| Upstream change | Risk to `/nix` | Coverage |
| --- | --- | --- |
| Harness `packages/interaction/user-questions/src/index.ts`: `assertLiveRoot` rejects `agent.session.header.origin === 'subagent'` instead of a missing `agents.roots()` membership. `src/dsh/ask.ts` still passes `invocation.agent`. | A foreground confirmation could be refused, or a subagent caller could be allowed | Live `confirm-dialog`, `cancel`, `switch-dialog`, and `quit-dialog` call the real `ask()` on the foreground session. Passed. |
| Harness `packages/workspace/workspace/src/index.ts`: archive and unarchive emit `workspace/session-archived` and `workspace/session-unarchiving`. `spec.ts` pin and archive fields are unchanged. The plugin still edits those arrays on the storage record directly. | Pin or archive cleanup could miss a new field | Live switch and quit assertions still require the deleted id to leave `pinnedSessionIds` and `archivedSessionIds` while the control id stays. Passed. |
| `session-persistence` and `session-persistence-jsonl` sources are unchanged aside from the package version and published sourcemap files. `flush()` and `SessionHandleClosedError` are the same. | The `0.3.1` closed-writer recovery could miss a renamed error | Existing unit test `a closing old writer must pass the backend durability barrier before removal`, plus the live requirement that the deletion summary `Previous session deleted` appears. Passed. |
| TUI `src/dsh-adapter/session-projection-store.ts`: `watch()` may return undefined, and reseed no longer re-enters `seed`. Harness `session-projection-cache` source is unchanged; the domain remains `session_projcache`. | The on-disk cache path or row identity could move | Live `switch-proj-before` requires the cache file before confirm, and `switch-proj` requires it gone afterward. Passed. |
| `ChannelUi.newSession(): Promise<boolean>` and `src/dsh-adapter/channel/core/session-switch.ts` are unchanged. Scene register/open ports are unchanged. | Adoption could stop happening before deletion | Live `switch-order` records the adopted id in workspace membership while the old directory still exists, then `rmSync`. Passed. |
| TUI `/team` description and named subagent listing (`listDirectChildren`) | Not on the `/nix` path | No new assertion. The live command surface still requires `/nix help`. Passed. |

`test_released_020_pair_checks_published_sources` refuses the previous published TUI commit `224f847d` and Harness commit `66491b05` when `DSH_COMPAT_PAIR=released-020` is selected. No production source change was required. Linux deletion was `rmSync`. macOS Trash was not exercised.

### Live `/nix` checks

Isolated `HOME` / `DSH_HOME` / XDG tree under `/tmp/compat-sandbox/home`. `DSH_TUI_NO_LAUNCHPAD=1`. No model calls. `DSH_COMPAT_PAIR=released-020` and `python3 scripts/live-upstream-tui.py`.

| Check | Result |
| --- | --- |
| Source HEADs and manifests match the releases above | pass |
| Profile dependencies are `file:` tarballs; installed plugin `0.3.1` and TUI `0.20.0` | pass |
| Packed plugin loads; `/nix help` shows usage | pass |
| Host cmdline is the Harness checkout; native addon is that checkout's `system.node` | pass |
| Cancelling confirmation keeps the original session log | pass |
| Confirmed `/nix` adopts a different session id while the old directory still exists, then removes it with `rmSync` | pass |
| Projection cache, workspace membership, pins, and archive references drop the deleted id and keep the control id | pass |
| The new session accepts `/nix help` | pass |
| `/nix quit` exits 0 and removes the adopted session directory | pass |
| Restart does not recreate either deleted session | pass |
| The unrelated control session directory and pin remain | pass |
| `node scripts/check-upstream-lifecycle.mjs` early and late startup, including foreign-owner refusal | pass |

32 passed, 0 failed, 0 skipped. `LIVE_OK`. The switch scene was present, so this run exercised the real switch. Refusal without deletion remains the unit test `DSH /nix does not delete when the TUI refuses to switch`.

### Package checks

On this tree, Node `v24.22.1`: `npm ci` exit 0 (4 packages), `npm run check` exit 0 (76 TypeScript tests, 67 Python tests, 0 failures), and `npm pack --dry-run` exit 0 for `dsh-session-cleanup@0.3.1` (44 files). Unit tests do not replace the live checks above.

## Published pair on the current plugin (2026-11-07)

GitHub Latest for dsh-TUI is still `v0.19.0`. On commit `224f847d02c2157f43862d2792cf9d7459222f4c`, `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.2.2-rc.1`, which is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS` (alpha < beta < rc). npm semver `7.7.4` with `includePrerelease: true` says that version satisfies all 36 `@deepseek-ai/dsh` and `@deepseek-ai/dsh-*` peer ranges at once (`primaryFailCount` 0). The explicit-list versions that also satisfy every harness peer range and have a published non-draft Harness release are `0.2.0-rc.2`, `0.2.1-rc.2`, `0.2.1-rc.3`, `0.2.1-rc.4`, `0.2.1-rc.5`, and `0.2.2-rc.1`. This run installed only the greatest, `0.2.2-rc.1`.

No DeepSeek Harness GitHub release is newer than `dsh-v0.2.2-rc.1`. `dsh-v0.2.2-alpha.2` (release `426210803`) and `dsh-v0.2.2-alpha.3` (release `432408236`) are outside `UPSTREAM_VALIDATED_VERSIONS`, fail all 36 harness peer ranges, and are not pending work. pnpm workspace overrides were not the support ceiling. `@deepseek-ai/cordis`, `@deepseek-ai/schemastery`, and `@anthropic-ai/claude-agent-sdk` are not the harness version line.

This is a re-verification of the pair already merged in PR #8, on the current plugin. PR #8 recorded plugin runtime `39e21b1` and package `0.2.2`. The plugin sources since that merge are the `0.3.0` safety changes and the `0.3.1` closed-writer recovery. Upstream SHAs did not change, so there is no upstream diff against that verified baseline.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by published dsh-TUI `v0.19.0` | `0.2.2-rc.1`, tag `dsh-v0.2.2-rc.1` | `0.19.0`, tag `v0.19.0` | **VERIFIED** on Linux |

Node `v24.22.1`. Kernel `Linux 6.12.113+ x86_64`. Plugin runtime `386e2385a21ebcee041fb2b128c63618ce92f786` (package `0.3.1`). The report commit changes documentation only. macOS Trash was not tested. This cell stays outside the CI matrix.

### Release identity

- Harness: `deepseek-ai/deepseek-harness`, release `433935433`, tag `dsh-v0.2.2-rc.1`, commit `66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db`, published `2026-11-04T13:07:14Z`, https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.2.2-rc.1. Source manifests `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` are `0.2.2-rc.1`. Checkout HEAD matched.
- dsh-TUI: `ccch1mneyyy/dsh-TUI`, release `436069606`, tag `v0.19.0`, annotated tag object `c7aec055dffee85de7688ab9f1ba77b53a0905d4`, commit `224f847d02c2157f43862d2792cf9d7459222f4c`, published `2026-11-06T03:32:50Z`, https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.19.0. Manifest `@deepseek-harness-tui/dsh-tui` is `0.19.0`. Checkout HEAD matched. Submodule `vendor/dsh-std` is `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b`.

Both were built from those commits. Harness used `pnpm install --frozen-lockfile`, `node --import tsx/esm native/system/scripts/build.ts --host-addon-only`, and `node --import tsx/esm scripts/compile-referenced-projects.ts host-libraries`. The TUI lockfile install was then relinked: 230 `@deepseek-ai/*` packages whose versions match the harness workspace now resolve into that checkout, including `cordis` and `schemastery`. Left on their own lines: `@deepseek-ai/dsh-invariants@0.1.1-rc.2`, `@deepseek-ai/dsh-session-persistence-sqlite@0.1.1-rc.2`, and the LibreOffice kit packages. The TUI was recompiled against those links. Profile dependencies are `file:` tarballs of that pack and this plugin (`0.3.1`).

An ESM resolve trace of a boot of that same profile recorded 182 `@deepseek-ai/*` specifiers under `/tmp/compat-src/harness`, including `@deepseek-ai/dsh-session`, `@deepseek-ai/dsh-session-persistence`, `@deepseek-ai/dsh-workspace`, and `@deepseek-ai/dsh-app-boot`. The loaded plugin was `dsh-session-cleanup/lib/dsh-entry.js` and the loaded TUI was `@deepseek-harness-tui/dsh-tui/lib/types/index.js`, both from the profile's `file:` installs. No traced specifier resolved to a pnpm store copy of the `0.2.2-rc.1` line. The live host cmdline was `node apps/cli/lib/bin.js` from the harness checkout, and `/proc/<pid>/maps` showed that checkout's `native/system/packages/linux-x64/bin/glibc/system.node`.

### Change-to-test map

Baseline is the merged PR #8 record: the same Harness commit and the same TUI commit. Upstream behavior did not move. The plugin and test harness did.

| Change since PR #8 | Risk to `/nix` | Coverage |
| --- | --- | --- |
| `0.3.0` fail-closed deletion, bounded Trash termination, full-switch deadline, mandatory confirmation (`src/dsh/delete-session.ts`, `src/trash.ts`, `src/dsh/tui-switch.ts`) | A failed flush, removal, or switch could delete or clear accounting anyway | Existing unit tests in `test/dsh-delete-safety.test.ts`, `test/dsh-switch-safety.test.ts`, `test/dsh-confirmation-safety.test.ts`, and `test/trash.test.ts`. The live PTY still requires adoption before `rmSync`, projection-cache removal, pin and archive cleanup, control preservation, quit, and restart. |
| `0.3.1` recovery of the target session's `SessionHandleClosedError` through `sessionPersistence.flush()` | The previous live failure mode: adoption succeeded and the deletion summary never appeared | Unit test `a closing old writer must pass the backend durability barrier before removal`. The live `switch` assertion requires `Previous session deleted`. The earlier failing run is already recorded against this Harness commit. This run did not revert the fix to reproduce that failure again. |
| Driver and prepare edits after `4c1ccd8` | Sandbox path and pack discovery only | The 66 Python tests in `npm run check`, including `test_released_019_pair_checks_published_sources`. No new assertion was added. |

`channel.newSession()`, confirmation text, the `session_projcache` table, and workspace `pinnedSessionIds` / `archivedSessionIds` are unchanged on these commits. The existing live assertions cover them. Linux deletion was `rmSync`. macOS Trash was not exercised.

### Live `/nix` checks

Isolated `HOME` / `DSH_HOME` / XDG tree under `/tmp/compat-sandbox/home`. `DSH_TUI_NO_LAUNCHPAD=1`. No model calls. `DSH_COMPAT_PAIR=released-019` and `python3 scripts/live-upstream-tui.py`.

| Check | Result |
| --- | --- |
| Source HEADs and manifests match the releases above | pass |
| Profile dependencies are `file:` tarballs; installed plugin `0.3.1` and TUI `0.19.0` | pass |
| Packed plugin loads; `/nix help` shows usage | pass |
| Host cmdline is the Harness checkout; native addon is that checkout's `system.node` | pass |
| Cancelling confirmation keeps the original session log | pass |
| Confirmed `/nix` adopts a different session id while the old directory still exists, then removes it with `rmSync` | pass |
| Projection cache, workspace membership, pins, and archive references drop the deleted id and keep the control id | pass |
| The new session accepts `/nix help` | pass |
| `/nix quit` exits 0 and removes the adopted session directory | pass |
| Restart does not recreate either deleted session | pass |
| The unrelated control session directory and pin remain | pass |
| `node scripts/check-upstream-lifecycle.mjs` early and late startup, including foreign-owner refusal | pass |

32 passed, 0 failed, 0 skipped. `LIVE_OK`. The switch scene was present, so this run exercised the real switch. Refusal without deletion remains the unit test `DSH /nix does not delete when the TUI refuses to switch`.

### Package checks

On this tree, Node `v24.22.1`: `npm ci` exit 0, `npm run check` exit 0 (76 TypeScript tests passed, 0 failed, 0 skipped; 66 Python tests OK), `npm pack --dry-run` exit 0 for `dsh-session-cleanup@0.3.1`. Unit tests do not replace the live checks above.

## Version 0.3.1 release verification (2026-11-06)

[CI run 42270528944](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/42270528944), runtime commit `4c1ccd873e3672490078b57f016f8e8fc06a2999`, package version `0.3.1`, completed successfully with **all eight jobs passing** on the first attempt. Release preparation updated documentation only; the later cloud CI migration is recorded separately below and does not retroactively extend this release's verification.

| CI check | Result |
| --- | --- |
| Ubuntu package checks, Node `22.23.4` and `24.22.1` | each: 73 TypeScript + 41 Python tests passed |
| Self-hosted macOS ARM64 package checks, same Node versions | each: 73 TypeScript + 41 Python tests passed |
| Ubuntu PTY, `validated` and `merged-022` | each: **32/32**, no failures/skips |
| Self-hosted macOS ARM64 PTY, `validated` and `merged-022` | each: **33/33**, no failures/skips |

The four uploaded `upstream-compat-<pair>-<os>-1` artifacts contain `live-full.json` and real deletion traces. These verify adoption before deletion, macOS Trash, projection/workspace/pin cleanup, preservation of the control session, `/nix quit`, and restart without recreating deleted ids. Both upstream pair identities remain pinned in `scripts/upstream_pairs.py`. That CI run did not rerun the published TUI `v0.19.0` cell; the 2026-11-07 section records that rerun on the current plugin. The initial closed-writer regression and the self-hosted setup failures below are historical failures, not the final release result.

## Current cloud CI: Modal Ubuntu and CircleCI macOS

The working configuration follows `hyein-cbio/pi-codemode-bench`. GitHub Actions remains enabled as a lightweight authenticated Modal dispatcher; it does not run Node tests or upstream builds. Ubuntu 24.04 checks run in credential-free Modal Sandboxes: one shared ephemeral app per invocation, four isolated cells and a default concurrency of two. A single GitHub job reports the aggregate outcome and retains each cell's reports. CircleCI uses managed Apple silicon macOS VMs (Xcode 26.4.1, m4pro.medium). No self-hosted runner is selected. See [docs/CI.md](docs/CI.md) for the full matrix, pinned SDK/runtime settings, provider setup, event/fork policies, evidence collection and limits.

Both providers retain two Node package checks and the `validated` / `merged-022` real upstream PTY checks. `ci/run_ci.py` shares the package/build/lifecycle/PTY gates; `prepared.json` replaces required GitHub environment-file coupling. CircleCI package cells use the reference project's Smarter Testing pattern with a JUnit reporter adapted to compiled TypeScript files.

New offline tests verify committed-source-only upload, credential isolation, cell validation, failure propagation, cleanup, bounded evidence paths, shared-app lifecycle and event policy. Direct Modal validation of temporary snapshot `8a6ffce5` passed all four Ubuntu cells in app `ap-30sJ42gzIcN8Jmrt5Q208k`, with four distinct Sandboxes at default parallelism 2. Each cell ran as UID 10001 and passed 76 TypeScript and 66 Python tests without skips; each live cell passed 32/32 PTY assertions. The locale is pinned to English; non-root execution keeps permission-denial tests active. [docs/CI.md](docs/CI.md#single-app-validation-2026-11-06) records the app, Sandbox identities and earlier failed environment probes. CircleCI config compilation and the exact package worker passed locally on both Node versions, not on hosted macOS. These pre-push results do not verify GitHub-triggered Modal authentication or hosted CircleCI macOS; assess those separately from the actual commit's provider runs after pushing. Existing 0.3.1 results above remain historical evidence from the prior infrastructure.

Historical setup failure: [run 42266412844](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/42266412844) passed Ubuntu but failed macOS before testing because setup-python attempted `/Users/runner/hostedtoolcache`. Subsequent self-hosted fixes and run 42270528944 passed before this cloud migration; neither that permission workaround nor the local runner is a prerequisite of the new configuration.

## Closed-writer regression reproduction (before 0.3.1 release)

Hosted run [42262514184](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/42262514184) failed both Ubuntu live cells at `switch: deletion summary missing`. The captured terminal showed a successful new-session adoption followed by a failure flushing the previous session. A local reproduction against the exact `validated` sources exposed `SessionHandleClosedError`: the previous write handle was closing while its live session was still registered.

The fix uses `sessionPersistence.flush()` only for that public error identity and the exact target id. Harness's backend barrier drains routed events and accounts for handles closing during the sweep. A normal I/O failure, another session's error, an aggregate failure, or an unavailable/failing backend barrier still refuses deletion; attachment, projection cache, membership and pins remain intact. The live driver also excludes unpublished `*.jsonl.zstd.<nonce>.tmp` files from log hashes after a separate reproduction caught one disappearing between listing and reading.

Local verification before the version-only bump from `0.3.0` to the unreleased `0.3.1` (no release or upload):

| Check | Result |
| --- | --- |
| `npm run check`, Node `22.23.4` | 73 TypeScript + 41 Python tests, no failures/skips |
| `npm run check`, Node `24.22.1` | 73 TypeScript + 41 Python tests, no failures/skips |
| Local macOS ARM64 PTY, `validated`: Harness `b830ec95`, TUI `1d0d946f`, Node `22.23.4` | **33/33**, no failures/skips |
| Local macOS ARM64 PTY, `merged-022`: Harness `66491b05`, TUI `e7336a62`, Node `24.22.1` | **33/33**, no failures/skips |
| Real Cordis/TUI lifecycle, `merged-022` | early/late startup, foreign refusal, reload and disposal passed |
| Final merged adapter regressions | plugin lifecycle 113 checks; durable-model-selection passed |

Both PTY runs used the working-tree driver without diagnostic monkeypatches, at its normal 120-column width, a freshly packed plugin, separate disposable HOME/DSH_HOME/XDG trees and no model calls. Cached source-built Harness checkouts were reused; the old TUI tarball was reused from its matching source build, and the final-merge TUI was freshly checked out, compiled and packed. Both source pins and installed package identities passed driver preflight. The deletion traces show real macOS Trash operations only after a new id was published, with control logs retained; quit and restart confirm deleted ids stay gone. Full local reports are `/tmp/dsh-ci-fix-20261106/fixed-old-evidence/live-full.json` and `/tmp/dsh-ci-fix-20261106/fixed-merged-evidence/live-full.json` with sibling `switch-deletions.jsonl` files. These temporary paths are local evidence, not hosted artifacts.

**These local reports do not establish a hosted Linux CI pass for `0.3.1`; check the push-triggered CI result separately.** Those local reports did not rerun the published TUI `v0.19.0` cell; the 2026-11-07 section is that later run. `merged-022` remains the separate merge commit whose manifest says `0.18.0`. Historical results below do not substitute for those checks.

## Version 0.3.0 safety changes (release-time record)

Version `0.3.0` adds fail-closed deletion, delayed detach/accounting commit, bounded Trash provider termination, switch deadline/cancellation/disposal handling, mandatory confirmation, stable legacy picker labels, and fork-child failure isolation. Historical PTY results below verify earlier runtime artifacts, not these safety changes. A new source-built live PTY pass is still required before extending upstream compatibility claims.

Local safety verification on this checkout:

- `npm run check` passed on Node `26.13.0` and `22.23.4`: **71 TypeScript tests and 40 Python tests**, zero failures or skips. New tests cover retained live attachments/accounting on removal failure, scan/access errors, stop/flush refusal, non-retryable providers, full switch deadlines, abort/unmount/disposal, late-result suppression, activation isolation, command serialization, mandatory confirmation, label boundaries, provider TERM/KILL escalation and fork-child exit isolation.
- A separate probe against the cached source-built DSH `66491b05` real `SessionStore` confirmed that failed removal retains the session and permits `flush`, unreadable storage fails closed, and successful removal commits detach.
- `check-upstream-lifecycle.mjs` passed early/late startup, ownership, foreign refusal, removal/reload and disposal against the cached TUI candidate `fb0b5325`. This is a lifecycle check on that candidate, **not** a new live TUI `v0.19.0` pass.
- `npm pack --dry-run` and `git diff --check` passed. The safety checks were performed before release preparation; `0.3.0` packages these changes without claiming a new full live PTY pass.

## Published dsh-TUI v0.19.0 (2026-11-06)

GitHub Latest for dsh-TUI is `v0.19.0` (non-draft, non-prerelease). On that commit, `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.2.2-rc.1`, which is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS` (alpha < beta < rc). npm semver `7.7.4` with `includePrerelease: true` says that version satisfies all 36 `@deepseek-ai/dsh` and `@deepseek-ai/dsh-*` peer ranges at once. The versions in the explicit list that also satisfy every harness peer range and have a published non-draft Harness release are `0.2.0-rc.2`, `0.2.1-rc.2`, `0.2.1-rc.3`, `0.2.1-rc.4`, `0.2.1-rc.5`, and `0.2.2-rc.1`. This run tested only the greatest, `0.2.2-rc.1`.

No DeepSeek Harness GitHub release is newer than `dsh-v0.2.2-rc.1`. `dsh-v0.2.2-alpha.2` and `dsh-v0.2.2-alpha.3` are outside `UPSTREAM_VALIDATED_VERSIONS`, fail all 36 harness peer ranges, and are not pending work. This is the first verification of this published pair. It is not the `merged-022` cell: that cell packs TUI `e7336a62`, whose manifest still says `0.18.0`.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by published dsh-TUI `v0.19.0` | `0.2.2-rc.1`, tag `dsh-v0.2.2-rc.1` | `0.19.0`, tag `v0.19.0` | **VERIFIED** on Linux |

Node `v24.22.1`. Kernel `Linux 6.12.113+ x86_64`. Plugin runtime is `main` at `39e21b1` (no `src/` change since `31966db`). Package version stayed `0.2.2`. macOS Trash was not tested. CI was not changed, so this cell stays opt-in via `DSH_COMPAT_PAIR=released-019`.

### Release identity

- Harness: `deepseek-ai/deepseek-harness`, release `433935433`, tag `dsh-v0.2.2-rc.1`, commit `66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db`, published `2026-11-04T13:07:14Z`, https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.2.2-rc.1. Source manifests `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` are `0.2.2-rc.1`.
- dsh-TUI: `ccch1mneyyy/dsh-TUI`, release `436069606`, tag `v0.19.0`, annotated tag object `c7aec055dffee85de7688ab9f1ba77b53a0905d4`, commit `224f847d02c2157f43862d2792cf9d7459222f4c`, published `2026-11-06T03:32:50Z`, https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.19.0. Manifest `@deepseek-harness-tui/dsh-tui` is `0.19.0`.
- Both disposable checkouts' HEADs matched those commits. Submodule `vendor/dsh-std` gitlink `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b` was checked out and bundled into the TUI tarball.
- Before compiling the TUI, its `@deepseek-ai/*` installs were replaced with symlinks into the Harness checkout (230 packages). Left on their own lines: `@deepseek-ai/dsh-invariants@0.1.1-rc.2`, `@deepseek-ai/dsh-session-persistence-sqlite@0.1.1-rc.2`, and the LibreOffice kit packages. They are not the Harness release under test. The isolated profile dependencies are `file:` tarballs of that TUI pack and this plugin.
- The live host was `node apps/cli/lib/bin.js` from the Harness checkout. `/proc/<pid>/maps` showed `native/system/packages/linux-x64/bin/glibc/system.node` from that tree. A resolve probe during boot recorded `@deepseek-ai/dsh-session`, `@deepseek-ai/dsh-session-persistence`, and the other logged `@deepseek-ai/*` requests under that checkout. None resolved to a registry copy. JavaScript sources do not appear as file mappings in `/proc/<pid>/maps`.

### Support rule

Read from commit `224f847d02c2157f43862d2792cf9d7459222f4c` only. `UPSTREAM_VALIDATED_VERSION` itself passed the peer intersection, so it was the version installed. `@deepseek-ai/cordis`, `@deepseek-ai/schemastery`, and `@anthropic-ai/claude-agent-sdk` are not the harness version line. pnpm workspace overrides were not the support ceiling.

### Change analysis

The closest Linux-verified record on main is `merged-022`: the same Harness commit `66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db` and TUI `e7336a62030064daa2e4593f0ec7311c9c362b71`. `git diff` of those TUI commits changes documentation, release notes, `package.json` version `0.18.0` to `0.19.0`, and the same version string in `tui-profile/feed/first-party.json`. `src/`, `scripts/`, the lockfile, and `cordis.patch.yml` are unchanged. There is no Harness delta from that record. The existing live assertions cover the unchanged integration. `test_released_019_pair_checks_published_sources` is the added check that a `0.18.0` manifest or the merge SHA is refused when this pair is selected.

The last dual-platform verified pair remains Harness `b830ec950faba0a46dda564be3e2d854afed94f1` with TUI `1d0d946f459da5149aba64cc6cc0ef7da304053c`. From that baseline, scene registration and `channel.newSession()` are unchanged; question and projection-cache type moves do not change the confirm payload or the `session_projcache` table; workspace pin and archive fields are unchanged; `/update` planning is outside `/nix quit`. Those paths were exercised again on the published pair below. No production source change was required.

### Live `/nix` checks

Isolated `HOME` / `DSH_HOME` / XDG tree under `/tmp/compat-sandbox/home`. `DSH_TUI_NO_LAUNCHPAD=1`. No model calls. `python3 scripts/live-upstream-tui.py` with `DSH_COMPAT_PAIR=released-019` drives a real PTY.

| Check | Result |
| --- | --- |
| Source HEADs and manifests match the releases above | pass |
| Profile dependencies are `file:` tarballs; installed plugin `0.2.2` and TUI `0.19.0` | pass |
| Packed plugin loads; `/nix help` shows usage | pass |
| Host cmdline is the Harness checkout; native addon is that checkout's `system.node` | pass |
| Cancelling confirmation keeps the original session log | pass |
| Confirmed `/nix` adopts a different session id while the old directory still exists, then removes it with `rmSync` | pass |
| Projection cache, workspace membership, pins, and archive references drop the deleted id and keep the control id | pass |
| The new session accepts `/nix help` | pass |
| `/nix quit` exits 0 and removes the adopted session directory | pass |
| Restart does not recreate either deleted session | pass |
| The unrelated control session directory and pin remain | pass |

A fresh profile passed 32 assertions, 0 failed, 0 skipped, including workspace initialization. The same driver was run again on that already-initialized sandbox after this tree's package checks: 31 passed, 0 failed, 0 skipped. The only assertion absent from the rerun is `initialize-workspace`, which the driver skips when storage already exists. The switch scene was present, so both runs exercised the real switch. Refusal without deletion remains the unit test `DSH /nix does not delete when the TUI refuses to switch`. Linux permanent removal was observed. macOS Trash was not tested.

`node scripts/check-upstream-lifecycle.mjs` against this TUI build passed early and late startup, including foreign-owner refusal, removal, reload, and disposal.

### Package checks

On this tree, Node `v24.22.1`: `npm ci` exit 0, `npm run check` exit 0 (48 TypeScript tests passed, 0 failed, 0 skipped; 39 Python tests OK), `npm pack --dry-run` exit 0 for `dsh-session-cleanup@0.2.2`. Unit tests do not replace the live checks above.

## Historical GitHub Actions CI (through version 0.3.1)

This section preserves the old workflow design and development history. The current Modal/CircleCI configuration is documented above and in [docs/CI.md](docs/CI.md). Historical statements below are not instructions for the new providers.

`.github/workflows/ci.yml` runs on pushes to `main`, pull requests, and manual dispatch. It does not use Pullfrog, model-provider credentials, or a paid review service. Its token has read-only repository access, and checkout credentials are not persisted.

Both jobs use an independent `ubuntu-24.04` / `macos-15` matrix with `fail-fast: false` and Python `3.12`. Package checks cover Node `22.23.4` and `24.22.1`. Live checks use the `validated` pair on Node `22.23.4` and the `merged-022` pair on Node `24.22.1`. `scripts/upstream_pairs.py` supplies their exact repository/commit/version pins to checkout and driver preflight. The new cell pins the final PR #1886 merge, separately from the later v0.19.0 release:

- **Package checks**: `npm ci`, `npm run check` (TypeScript tests and Python driver/bootstrap regressions), `npm pack --dry-run`, and a tracked-file/whitespace check.
- **Live upstream PTY**: after that live cell's own package checks pass, check out the exact Harness and TUI commits selected by the named pair (including the TUI submodule), build the native addon and host libraries, build/pack the TUI, build/pack this plugin, and install both tarballs through the real Harness plugin manager in a new disposable HOME. `scripts/prepare-upstream-ci.py` performs this preparation, refuses an existing HOME, and exports the paths for the driver. Upstream lockfiles and compatibility gates are not bypassed. TUI installation/packing uses the hoisted linker required for its bundled dependencies.

Tarball filenames are not version-pinned: the TUI is packed into a fresh package-specific directory and preparation requires exactly one generated `.tgz`; the plugin filename comes from `npm pack --json`. Lifecycle-script output does not affect TUI artifact discovery. Installed package identities and versions are checked against this checkout's `package.json` and the selected TUI source manifest. The upstream commit/version compatibility gates remain pinned intentionally.

Before the PTY run, `scripts/check-upstream-lifecycle.mjs` uses the source-built TUI's real Cordis and `TuiSceneRuntime` to check both startup orders, owner-bound opening, service removal/reload, and plugin disposal. Only its command registry is a fixture; it is not a renderer/session-deletion test. It must fail against the old delayed-child-registration implementation. The PTY suite still separately tests the real host, command registry, renderer, and deletion.

The driver initializes missing workspace storage by booting and cleanly exiting the real host. It dismisses the first-run guide and Sessions screen through Escape, without configuring credentials or making model calls. Linux process provenance uses `/proc`; macOS uses `ps` and `lsof`. Deletion evidence records actual permanent removal on Linux and real Trash provider/rename operations on macOS. The macOS check rejects permanent `rmSync` removal; headless hosts can use the plugin's filesystem Trash fallback under the disposable HOME.

Each live job is bounded to 45 minutes. Build/install logs and PTY evidence are uploaded even on failure as `upstream-compat-<pair>-<runner>-<attempt>` artifacts, retained for 14 days. A successful build or package-check job is **not** a live compatibility pass: require the live job to succeed, `LIVE_OK`, and `live-full.json` with no failed or skipped assertions. Failures such as a missing switch scene remain failures; the workflow does not disable the switch assertion to make CI green.

Manual run after the workflow reaches the default branch: GitHub **Actions → CI → Run workflow**, or `gh workflow run ci.yml --ref main`. Inspect both OS jobs and download their artifacts. The hosted verification below records the successful run, platform details, and reviewed artifacts; future runs need the same evidence before extending that record.

During workflow development, local macOS arm64 source builds and isolated tarball installation completed with Node `26.13.0`. The real PTY run passed boot, help, cancellation, native-addon provenance, resume, and the cache-existence precondition, but failed confirmed `/nix`: the TUI reported `dsh-tui has no nix switch scene registered.` This is a failing integration result, not a macOS compatibility pass. The hosted Node `22.23.4` results are recorded separately below.

## Final TUI merge review (2026-11-06)

The current CI new-line cell is `merged-022`: DSH `0.2.2-rc.1` at `66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db`, TUI at [`e7336a62030064daa2e4593f0ec7311c9c362b71`](https://github.com/ccch1mneyyy/dsh-TUI/commit/e7336a62030064daa2e4593f0ec7311c9c362b71), Node `24.22.1`. The `validated` cell keeps its original DSH `0.2.1-rc.5` / released TUI `v0.18.0` pins on Node `22.23.4`. The historical `candidate-022` cell remains available for reproducing the November 5 evidence, but no longer runs in CI.

### Execution-path comparison

The range [`fb0b5325...e7336a62`](https://github.com/ccch1mneyyy/dsh-TUI/compare/fb0b5325be7704fbdd09a7d7d8d642fca4d42f77...e7336a62030064daa2e4593f0ec7311c9c362b71) changes 22 files. PR head `3bb0c26cf252751c5659e598f672a76ef065545f` and squash merge `e7336a62` have identical Git trees. The candidate's 33 macOS assertions remain evidence for `fb0b5325` only.

| Changed code | Effect on `/nix` and verification |
| --- | --- |
| `src/dsh-adapter/host-access.ts` | Root projection registrations now retain their callable and lazy `then`/`catch`/`finally` interfaces, modern reader handles, and legacy async disposers. Release is idempotent; rejected readiness and completed async owner teardown release the exact registration and watcher. This can affect session setup/disposal indirectly. It does not grant root access to plugin scenes. |
| `src/dsh-adapter/backend/session.ts` | Live `request/context` events with a known provider/model that differs from the Agent's current selection no longer update the new route's capacity. Raw history remains intact. This is separate from session IDs, scene ownership, and filesystem removal. |
| `src/dsh-adapter/plugin.ts`, `src/update.ts` | Update restart proves launcher/engine identity and carries an engine-skip report to a surviving mount. The added mount effect has a disposer. `/nix` does not invoke `/update`; the PTY quit/restart checks cover ordinary exit and fresh launch, not a real global upgrade. |
| Unchanged scene and switch paths | `scenes.ts`, the channel session-switch implementation, and this plugin's `src/` are unchanged. `/nix` still confirms, opens its owner-bound scene, awaits `channel.newSession()`, and only then deletes the previous session. A refused switch returns before deletion. |

The lifecycle checker now explicitly rejects a foreign activation's scene open and checks that refusal leaves no active scene, both before and after TUI service reload. It retains both startup orders and command/scene disposal checks. Driver preflight tests reject exchanging candidate and final commits even though both TUI manifests say `0.18.0`. Each live cell repeats the full package checks before building upstreams, so Linux can proceed while macOS runners are queued. The separate four-cell package matrix remains intact. Package-test fixtures explicitly select their historical baseline and temporary log directory; they do not inherit the surrounding live cell's pair or write synthetic failures into its evidence directory. The merged CI cell also runs upstream `verify-plugin-lifecycle.ts` and `verify-durable-model-selection.ts` in temporary HOME directories, saving their output with the PTY evidence.

### Verification status and limits

The local Linux attempt installed frozen upstream dependencies and built both native addons using Node `22.23.4` / `24.22.1`. The original `tsx` CLI failed because this environment rejects its auxiliary IPC socket. Preparation now executes the same native and host build sources through `node --import tsx/esm`, retaining native compilation, checked host compilation, lockfiles, and all compatibility gates.

Local package checks passed 48 TypeScript and 38 Python tests before the final CI-only addition; the modified pin/bootstrap Python tests were rerun and all 38 passed. The execution server disconnected during upstream compilation and became unavailable. Neither local PTY suite completed, and the attempted upstream lifecycle scripts initially lacked unbuilt vendor outputs. These interrupted attempts are **not compatibility passes**. Hosted results must be assessed from the new PR's actual jobs, `LIVE_OK`, and complete reports. Earlier candidate results do not supply a verdict for the merge.

Every runtime profile uses a new disposable HOME with local source-built tarballs and scrubbed credentials. The PTY suite covers cancellation, adoption before removal, projection/pin/archive cleanup, preservation of an unrelated session, post-switch command use, `/nix quit`, and restart without resurrection. Foreign-owner refusal is a real Cordis/TUI lifecycle check; refusal-preserves-files also has unit coverage. The PTY suite does not deliberately remove the scene or run authenticated/model-backed activity. Linux deletion and macOS Trash are distinct assertions.

### Latest CI status after the pipeline failure fix

[Run 42243600083](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/42243600083) tests head `a225aba0f2b7cc6cdb2330ff4b0a4e3d90947245`. The final adapter step now declares `shell: bash`, so a failed Node process cannot be hidden by a successful `tee`. The observed job results are separate from the older successful Linux jobs below.

| Cell and platform | Job result | Observed evidence |
| --- | --- | --- |
| `validated`, Ubuntu x86_64, Node `22.23.4` | [**Failed**](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/42243600083/job/127979961119) | `live-full.json`: **18 passed / 1 failed**; stopped at `control-stable-before-resume`: `control log changed while stopped` |
| `merged-022`, Ubuntu x86_64, Node `24.22.1` | [**Success**](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/42243600083/job/127979961073) | `LIVE_OK`; **32 passed / 0 failed / 0 skipped**; upstream projection lifecycle **113 checks** and durable model selection **21 scenarios** passed with pipeline failure propagation enabled |
| Both cells, macOS | **Queued; no new verdict** | No completed macOS job for this run at the time of review |

Both Linux package jobs passed. Both live jobs also passed their early/late scene ownership, foreign-owner refusal, removal/reload, and disposal checks before the PTY suite. The old-line PTY failure occurs before resume and confirmed switch/deletion; its later switch, quit, and restart checks did not run. The failed report's `skipped: 0` is the driver's default counter, not evidence that those later checks executed. The cause of the changed control-log digest is unresolved; this docs update does not diagnose it as a harness race or a product regression and does not alter or retry the check.

This run is **not a full CI success**, and the PR must not merge on these results. Retain the historical macOS-15 ARM64 and Ubuntu verification of Harness `0.2.1-rc.5` plus released TUI `v0.18.0` in [run 41524817863](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/41524817863); the failed current attempt is recorded separately. The final TUI merge has a new Linux pass only. Require CI success, then update this record and README to the successful evidence before merging. No branch deletion, force-push, or new PR is part of this update.

### Hosted Linux verification

[Run 42238899327](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/42238899327) directly tested branch head `cdb2ce98bdf4c809cf5fc57257a766a4ff3e8002` against the unchanged plugin runtime from `main@31966db`. Both Linux live jobs succeeded, with `LIVE_OK`, all 32 assertions true, and zero failed/skipped assertions. The complete reports and deletion traces were parsed from their job logs and are preserved in [`test/evidence/2026-11-06-final-tui-merge.json`](test/evidence/2026-11-06-final-tui-merge.json).

| Cell and platform | Node | Real PTY passed / failed / skipped | Lifecycle |
| --- | --- | --- | --- |
| `validated`, Ubuntu 24.04 x86_64 | `22.23.4` | [**32 / 0 / 0**](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/42238899327/job/127963796656) | Early/late TUI, owner open, foreign-owner refusal, removal/reload, plugin disposal passed |
| `merged-022`, Ubuntu 24.04 x86_64 | `24.22.1` | [**32 / 0 / 0**](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/42238899327/job/127963796443) | Same plugin lifecycle checks; upstream projection lifecycle **113 checks** and durable model selection **21 scenarios** passed |
| Both cells, macOS | Planned Node 22/24 | **Queued; no new verdict** as of 15:05 UTC | Not executed |

Both Node lines also passed 48 TypeScript and 38 Python tests, packing, and clean-tree/whitespace checks. All actual removal targets were under the disposable HOME. The traces show the adopted ID in workspace membership **before** `rmSync` removed the doomed directory. Cancellation preserved the old session; projection/pin/archive references were cleaned; the unrelated control session and its log survived switch, quit, and restart unchanged. The new session accepted `/nix help`, `/nix quit` exited 0, and restart did not resurrect deleted IDs/directories.

No `/nix` regression was observed on Linux at these pins, so this PR changes verification and records only. It makes no new macOS Trash claim and does not claim the whole workflow is green. The November 5 macOS candidate results retain their original scope.

Earlier hosted attempts are not passes: run `42237828839` stopped in the package fixture checks because the surrounding live pair leaked into old-line fixtures; run `42238111746` built/installed the old pair but the new foreign-owner fixture predated TUI composition tracking. The fixtures now select their own pair/log directory and create the foreign activation after the real TUI establishes tracking. The passing run retains the same foreign-owner refusal assertion and all PTY checks.

### Merge and release identities

[TUI PR #1886](https://github.com/ccch1mneyyy/dsh-TUI/pull/1886) merged at 03:14 UTC. GitHub subsequently published [`v0.19.0`](https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.19.0) at **03:32:50 UTC**, pointing to `224f847d02c2157f43862d2792cf9d7459222f4c`. Its `src/`, `scripts/`, lockfile, and `cordis.patch.yml` match the merge; the release changes the package version, documentation, and feed metadata. This CI cell tests the exact merge tarball, whose manifest still says `0.18.0`. Source equality does not replace testing a separately packed or published release artifact.

Plugin runtime remains the unreleased fix merged in [PR #6](https://github.com/hyein-cbio/dsh-session-cleanup/pull/6). This review does not bump its `0.2.2` package version, tag a release, or publish to npm. Published plugin `0.2.2` must not be assumed to contain PR #6.

## Local dual-line verification (2026-11-05, unreleased fix)

This checkout fixes an ownership bug, not a missing DSH session-creation feature. When `tuiScenes` arrived after plugin startup, `ctx.inject()` registered `dsh-nix-switch` under a **child** Cordis activation, but the command called `open()` under the **parent** activation. The real TUI listed the scene yet returned `false` to the parent's open call. Its ownership fence is intentional. Making both `commands` and `tuiScenes` required dependencies lets Cordis schedule and reload the entire plugin with one owner. No version sniffing, root-context borrowing, private channel access, or upstream gate bypass is used in production.

The unreleased runtime files were built, packed, and installed by the real checkout CLI into disposable profiles. Every installed `lib/**/*.js` file was compared with this checkout's output and matched on both successful runs. Package version remains `0.2.2`; these changes are **not** claimed to exist in the already published 0.2.2 package. Runtime SHA-256 identities and normalized assertion reports/deletion traces are saved in [`test/evidence/2026-11-05-dual-dsh.json`](test/evidence/2026-11-05-dual-dsh.json).

| Cell | Exact Harness source | Exact TUI source | Node | Local real PTY |
| --- | --- | --- | --- | --- |
| `validated` | `0.2.1-rc.5`, `b830ec950faba0a46dda564be3e2d854afed94f1` | released `v0.18.0`, `1d0d946f459da5149aba64cc6cc0ef7da304053c` | `22.23.4` | **33 passed / 0 failed / 0 skipped**, `LIVE_OK` |
| `candidate-022` | `0.2.2-rc.1`, `66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db` | [TUI PR #1886](https://github.com/ccch1mneyyy/dsh-TUI/pull/1886), `fb0b5325be7704fbdd09a7d7d8d642fca4d42f77` | `24.22.1` | **33 passed / 0 failed / 0 skipped**, `LIVE_OK` |

Both source builds kept their upstream lockfiles and native addons. The candidate TUI tarball was built during the failing baseline and reused unchanged for the successful fresh profile; only this plugin was rebuilt/repacked. The old pair was built separately on Node 22. Neither source manifest/peer range nor the installer's compatibility gate was overridden. Both TUI sources report package version `0.18.0`; their commits, not that shared version string, distinguish the released and candidate implementations. DSH `0.2.2-rc.1`'s CLI requires Node **>=24.9.0**.

Platform: macOS **27.2 (26B123), ARM64**, Darwin 27.2.0, Python **3.15.2**. The initial pnpm launcher was 11.28.5; upstream `packageManager` selection actually used **11.21.0** for TUI installs. No model calls were made and no real user profile was modified. Both runs observed real `trash` provider operations during `/nix`, with the adopted ID already present **before** old-directory removal. They also passed cancellation, projection/pin/archive cleanup, unrelated control-session preservation, `/nix help` after switching, `/nix quit` exit 0, and restart without resurrection. They do not inspect Trash contents or test restoration.

### Negative controls and lifecycle coverage

- The unmodified runtime from `main@9837e1f` reproduced the new-pair failure locally: **23 passed / 1 failed**, `deletion summary missing`, with `dsh-tui has no nix switch scene registered.` on screen. The baseline stops there; its `skipped: 0` field does not mean later quit/restart checks executed.
- The new lifecycle checker fails against that old runtime and passes both early/late startup scenarios against the fixed runtime on **both** TUI source builds. It also requires command/scene teardown when the TUI disappears, a single fresh registration after reload, and cleanup on plugin disposal.
- An intermediate fixed-plugin run switched/deleted successfully but failed deletion-order evidence because `/tmp` and `/private/tmp` spellings did not match. The driver now canonicalizes HOME/CWD before spawning, with an alias regression test. The fresh-profile run above retains all ordering/Trash assertions and passes them; the intermediate evidence failure is not counted as a compatibility pass.
- A redundant new-TUI dependency reinstall was stopped during optional cross-platform package-download retries. The successful run reused the already source-built baseline TUI tarball; it did not substitute a registry TUI or relax lockfiles.
- `npm run check` passes on Node **22.23.4** and **24.22.1**: **48 TypeScript tests** and **38 Python tests** each. The new refusal test checks that an actual session directory/log survives missing/refused scenes. `npm pack --dry-run` and `git diff --check` pass.

### Reproduction and limits

Use `DSH_COMPAT_PAIR=validated` (default) or `DSH_COMPAT_PAIR=candidate-022` consistently for both preparation and the driver. `python3 scripts/upstream_pairs.py` prints the selected immutable pins; unknown names are refused. Check out that pair and the TUI submodule, select its Node line, and follow the preparation flow above with a **new, nonexistent** sandbox HOME. After preparation, use its exported `DSH_COMPAT_NODE`, `DSH_COMPAT_BIN`, and `DSH_COMPAT_CWD` paths:

```bash
node scripts/check-upstream-lifecycle.mjs
python3 scripts/live-upstream-tui.py
```

For a baseline negative control, the lifecycle checker also accepts `DSH_COMPAT_PLUGIN_ENTRY=/absolute/path/to/baseline/lib/dsh-entry.js`; normal CI leaves that unset and checks the just-built local entry.

These are **local macOS** results, not a new hosted Linux/macOS CI success. The CI matrix has been extended but was not pushed or dispatched during this work. They cover the two exact upstream commits and slash-command flows, not every DSH release before/after 0.2.2, released TUI support for the new DSH, real model activity, or other platforms. The original historical local failure below remains a failure of the old implementation/environment, not a pass retroactively.

## Hosted verification (2026-11-02)

[CI run 41524817863](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/41524817863) finished successfully at **2026-11-02 22:43:35 UTC** (final attempt 5). The two package jobs and two live PTY jobs are successful in the final run view. This is verification of the pinned pair below on the two recorded platforms.

| Component | Version | Exact source commit |
| --- | --- | --- |
| dsh-session-cleanup | `0.2.2` | [`111702f6b25c4f73bce7e087e1d58c316d81b77c`](https://github.com/hyein-cbio/dsh-session-cleanup/commit/111702f6b25c4f73bce7e087e1d58c316d81b77c) |
| DeepSeek Harness | `0.2.1-rc.5` (`dsh-v0.2.1-rc.5`) | [`b830ec950faba0a46dda564be3e2d854afed94f1`](https://github.com/deepseek-ai/deepseek-harness/commit/b830ec950faba0a46dda564be3e2d854afed94f1) |
| dsh-TUI | `0.18.0` (`v0.18.0`) | [`1d0d946f459da5149aba64cc6cc0ef7da304053c`](https://github.com/ccch1mneyyy/dsh-TUI/commit/1d0d946f459da5149aba64cc6cc0ef7da304053c) |

Both live reports record Node `v22.23.4` and the exact upstream HEADs above. The jobs used Python `3.12.10` on macOS and `3.12.15` on Ubuntu, with pnpm `11.28.5` on both. Harness was built from source, including its native addon; the real checkout CLI installed the source-built TUI and plugin tarballs into a disposable profile. No model calls were made.

### Platform results and attempts

| Platform | Package checks | Real upstream PTY | `live-full.json` passed / failed / skipped | Deletion observed during confirmed `/nix` |
| --- | --- | --- | --- | --- |
| `macos-15`: macOS 15.8.2 (24H232), ARM64; Darwin 24.6.0 | [success](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/41524817863/job/125594448515) | [success, `LIVE_OK`](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/41524817863/job/125594446888) | **33 / 0 / 0** | `trash` provider; `switch-trash` passed; no observed `rmSync` removal |
| `ubuntu-24.04`: Ubuntu 24.04.5 LTS, x86_64; Linux 7.0.0-1017-azure | [success](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/41524817863/job/125594500088) | [success, `LIVE_OK`](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/41524817863/job/125594449700) | **32 / 0 / 0** | `rmSync` permanent removal; no Trash assertion on Linux |

These successes accumulated across retries of the same plugin commit. Ubuntu package checks first passed in attempt 1; macOS package checks and Ubuntu live PTY passed in attempt 3; macOS live PTY passed in attempt 5. Successful jobs were carried forward into the final attempt's job view, rather than all four being executed afresh in attempt 5. The macOS `LIVE_OK` timestamp is 22:43:24 UTC; Ubuntu's is 21:45:34 UTC. Earlier macOS package attempts 1–2 and live attempts 3–4 were cancelled; they are not compatibility passes. The skipped live jobs in attempts 1–2 are also not passes. Zero skipped assertions refers to the two successful live reports, not to the entire run history.

Both package jobs passed `npm ci`, `npm run check`, `npm pack --dry-run`, and `git diff --exit-code && git diff --check`. Each reported **45 TypeScript tests passed, 0 failed, 0 skipped**, plus **35 Python driver/bootstrap regression tests, OK**. Those counts are separate from the live assertions. Expected negative-case `[FAIL]` messages in the regression-test output are not failures of the successful live suite.

### Assertion review

On 2026-11-03, both ZIP artifacts were downloaded, their SHA-256 digests matched the Actions metadata, and every entry in `live-full.json` was checked against its totals, notes, and `switch-deletions.jsonl`. All 32 shared assertions have `ok: true`; the only additional macOS assertion is `switch-trash`, also true.

| Assertions (same names in both reports unless noted) | What passed |
| --- | --- |
| `source-roots`, `harness-commit`, `tui-commit`, `source-versions`, `host-checkout` | Required source roots, exact upstream commits/versions, and the checkout CLI path |
| `profile-file-deps`, `installed-versions` | Profile dependencies are local tarballs; installed plugin `0.2.2` and TUI `0.18.0` match their source manifests |
| `initialize-workspace`, `boot`, `host-cmdline`, `flock-addon` | Real host startup and CLI provenance; loaded native addon comes from the Harness checkout (`darwin-arm64/bin/system.node` or `linux-x64/bin/glibc/system.node`) |
| `help`, `confirm-dialog`, `cancel` | `/nix help`, confirmation, and cancellation preserving existing session IDs, directories, and logs |
| `rename-control`, `new`, `rename-doomed`, `exit-setup`, `control-stable-before-resume`, `switch-targets`, `resume` | Distinct control/doomed sessions, clean setup exit, unchanged control log, existing deletion target, and resumed pinned/archived state |
| `switch-dialog`, `switch-proj-before`, `switch-order` | Confirmation and existing projection cache before deletion; the ultimately adopted session ID is already present at the real deletion boundary |
| `switch-trash` (macOS only) | Observed Trash operations and no permanent `rmSync` removal |
| `switch-proj`, `switch`, `usable` | Old directory, projection cache, workspace membership, pins, and archive references removed; control session preserved; adopted session accepts `/nix help` |
| `quit-dialog`, `quit`, `quit-cleanup` | Confirmed `/nix quit` exits 0 and removes the adopted session and deleted IDs/references while retaining the control session and its pin |
| `restart`, `restart-exit` | Restart does not recreate either deleted directory/ID, control log remains unchanged, and the restarted host exits 0 |

In both deletion traces, the doomed directory exists in `before-delete`, the new adopted ID is already in workspace `sessionIds`, and the directory is absent in `after-delete`. macOS records operation `trash` for both events; Ubuntu records `rmSync`. This directly supports the switch-before-removal ordering and distinguishes Trash from permanent removal.

### Evidence and limits

| Artifact | ID | Created (UTC, 2026-11-02) | Expires (UTC, 2026-11-16) | ZIP SHA-256 |
| --- | --- | --- | --- | --- |
| [`upstream-compat-macos-15-5`](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/41524817863/artifacts/13186605337) | `13186605337` | 22:43:27 | 22:43:24 | `86ab5506edc0cf2046df68291acc46c2737938bceb7132c253adf55849516343` |
| [`upstream-compat-ubuntu-24.04-3`](https://github.com/hyein-cbio/dsh-session-cleanup/actions/runs/41524817863/artifacts/13180923845) | `13180923845` | 21:45:35 | 21:45:34 | `be4bd68b9818ff3f10ef612ff30d76f48a2e8176accf53ded378b9f780722542` |

Each artifact contains `live-full.json`, `switch-deletions.jsonl`, `prepared.json`, and source build/pack/install logs. Artifact links are subject to retention; the counts, assertion inventory, provenance, and operation summary above record what was reviewed.

The live switch scene was present on both platforms. Neither run disabled it to exercise refusal without deletion; that branch remains covered by a stubbed unit test, as both reports' notes state. The macOS deletion trace observes the doomed session during confirmed `/nix`; it does not inspect Trash contents, test restoration, or establish which deletion provider `/nix quit` used. The `trash` provider succeeded during the observed switch, so the headless filesystem Trash fallback and other providers were not exercised there. Linux verifies permanent removal, not Linux Trash integration.

This record covers these source commits, Node version, hosted architectures, and slash-command flows only. It does not verify other upstream versions, Intel macOS, Linux ARM64, authenticated/model-backed conversations, or every failure/recovery path. Reviewing this evidence did not rerun the PTY suite.

The earlier local macOS Node `26.13.0` missing-switch-scene failure remains a failure in its own environment. The hosted Node `22.23.4` successes do not turn that local result into a pass or establish its cause. The older Linux runs and incompatible upstream pair below remain historical records with their original versions and counts.

## Historical Linux verification (dsh-TUI v0.18.0)

At the time of this original Linux verification, GitHub Latest for dsh-TUI was `v0.18.0`. That commit's `src/dsh-adapter/contract.ts` sets `UPSTREAM_VALIDATED_VERSION` to `0.2.1-rc.5`, and that string is also the greatest entry in `UPSTREAM_VALIDATED_VERSIONS`. npm semver `7.8.5` with `includePrerelease: true` says `0.2.1-rc.5` satisfies all 36 `@deepseek-ai/dsh` and `@deepseek-ai/dsh-*` peer ranges on that commit at once. This was the first verification of this pair. The earlier verified pair, dsh-TUI `v0.17.0` with Harness `0.2.1-rc.3`, is unchanged and is recorded below.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by dsh-TUI `v0.18.0` | `0.2.1-rc.5` tag `dsh-v0.2.1-rc.5` | `0.18.0` tag `v0.18.0` | **VERIFIED** on Linux |

Node `v22.23.4`. Kernel `Linux 6.12.94+ x86_64`. Plugin commit `459d04c992a33ac437897639fb336de789e0002f`. Package version stayed `0.2.1`.

Harness `dsh-v0.2.2-alpha.2` is outside `UPSTREAM_VALIDATED_VERSIONS` and fails every harness peer range on this TUI commit. It was not tested. At the time of this original run, no DeepSeek Harness GitHub release was newer than `dsh-v0.2.1-rc.5`. Older supported lines (`0.2.1-rc.4`, `0.2.1-rc.3`, and the rest of the explicit list) were not part of this run.

### Harness `dsh-v0.2.1-rc.5`

- Repository: `deepseek-ai/deepseek-harness`
- Release id: `428584211`
- Tag: `dsh-v0.2.1-rc.5` (lightweight tag)
- Commit: `b830ec950faba0a46dda564be3e2d854afed94f1`
- Published: `2026-10-30T02:12:26Z`
- URL: https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.2.1-rc.5
- Source manifests: `@deepseek-ai/dsh` and `@deepseek-ai/dsh-root` `0.2.1-rc.5`
- Checkout HEAD matched the commit. The live host was `node apps/cli/lib/bin.js` from that checkout. `/proc/<pid>/maps` showed `native/system/packages/linux-x64/bin/glibc/system.node` from the same tree, built with the checkout's `pnpm run build:native-system` (`tsx native/system/scripts/build.ts --host-addon-only`).

### dsh-TUI `v0.18.0`

- Repository: `ccch1mneyyy/dsh-TUI`
- Release id: `430342600`
- Tag: `v0.18.0` (annotated tag object `d6cc02f3d294e6aea60638c3e9aa4400e7de36ad`, tagger `2026-11-01T03:30:42Z`)
- Commit: `1d0d946f459da5149aba64cc6cc0ef7da304053c`
- Published: `2026-11-01T03:37:37Z`
- URL: https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.18.0
- Manifest: `@deepseek-harness-tui/dsh-tui` `0.18.0`
- Checkout HEAD matched the commit. The profile dependency is the tarball packed from that checkout (`file:`), not a registry release. Installed files match that tarball. Packed files other than the publish `package.json` match the checkout.

### Support rule

Read from commit `1d0d946f459da5149aba64cc6cc0ef7da304053c` only:

- Contract symbol: `UPSTREAM_VALIDATED_VERSION = '0.2.1-rc.5'`.
- Explicit list greatest, under the contract's semver order (alpha < beta < rc): `0.2.1-rc.5`.
- Peer intersection with a published non-draft Harness release: `0.2.0-rc.2`, `0.2.1-rc.2`, `0.2.1-rc.3`, `0.2.1-rc.4`, `0.2.1-rc.5`. `primaryFailCount` for `0.2.1-rc.5` is 0.
- Ignored on their own lines: `@deepseek-ai/cordis`, `@deepseek-ai/schemastery`, `@anthropic-ai/claude-agent-sdk`.
- pnpm workspace overrides were not the support ceiling.

### Live `/nix` checks

Isolated `HOME` / `DSH_HOME` / XDG tree under `/tmp/compat-sandbox`. `DSH_TUI_NO_LAUNCHPAD=1`. No model calls. The driver is `scripts/live-upstream-tui.py` (PTY, real TUI, no mocked scenes).

| Check | Result |
| --- | --- |
| Profile dependencies are `file:` tarballs of this plugin and the packed TUI | pass |
| Packed plugin loads; `/nix help` shows usage | pass |
| Host cmdline is the Harness checkout `apps/cli/lib/bin.js` | pass |
| Cancelling confirmation keeps the original session log | pass |
| Confirmed `/nix` adopts a different session id while the old directory still exists, then removes it | pass |
| Projection cache, `sessionIds`, `pinnedSessionIds`, and `archivedSessionIds` drop the deleted id and keep the control id | pass |
| The new session accepts `/nix help` | pass |
| `/nix quit` exits 0 and removes the adopted session directory | pass |
| Restart does not recreate either deleted session | pass |
| The unrelated control session directory and pin remain | pass |

24 passed, 0 failed, 0 skipped. `/nix quit` was the process exit code 0.

The switch scene was present, so this run exercised the real switch. It did not disable that scene. When the scene is missing, `/nix` is supposed to refuse without deleting; that branch is the unit test `DSH /nix does not delete when the TUI refuses to switch` and was not re-enacted live.

macOS Trash was not tested in this historical Linux run.

### Re-running the live harness

The script expects Linux or macOS, the already built Harness CLI, the isolated profile, and these variables: `DSH_COMPAT_NODE`, `DSH_COMPAT_BIN`, `DSH_COMPAT_HOME`, `DSH_COMPAT_CWD`, `DSH_COMPAT_HARNESS_ROOT`, `DSH_COMPAT_TUI_ROOT`. Both source roots are required. Before changing the profile, it checks their HEADs against the exact Harness and TUI commits above, checks source versions `0.2.1-rc.5` / `0.18.0`, and requires `DSH_COMPAT_BIN` to resolve to the Harness checkout's `apps/cli/lib/bin.js`. It deletes only session directories that already resolve under `DSH_COMPAT_HOME`.

```bash
python3 scripts/live-upstream-tui.py
```

The resumed host loads the test-only `scripts/observe-session-delete.cjs` preload. It records the current workspace IDs and target-directory existence immediately before and after real `rmSync`, Trash-provider process, or `renameSync` operations on the doomed session in `DSH_COMPAT_LOG/switch-deletions.jsonl`. It does not mock deletion, commands, or scenes. `switch-order` requires the ultimately adopted ID in the before-delete event and successful directory removal in the after-delete event, so even a switch completed between observer reads is testable. Missing or out-of-order events fail the check.

Immediately before accepting the switch confirmation, `switch-proj-before` requires the doomed session's projection cache file to exist. If the host did not create it, the run fails without confirming deletion; absence afterward alone is not evidence of cleanup.

The 24-assertion result above is the original recorded run, not a rerun of this hardened driver. Driver regressions run with `npm run test:live-driver` (Python 3 and Node required), also included in `npm run check`. They exercise immediate real Node deletion with ESM imports, reversed/missing deletion evidence, cache-present/cache-missing confirmation, and source identity/version checks before profile mutation. These tests do not establish upstream compatibility; the later hosted runs above provide separate results for the hardened driver on both recorded platforms.

Hardening checks on macOS with Node `v26.13.0` and Python `3.15.2`: `npm ci`, `npm run check` (75 plugin tests + 14 driver regression tests; no failures or skips), `npm pack --dry-run`, and `git diff --check` passed. The Linux live PTY run was not repeated in this environment.

### Package checks on this repo

On commit `459d04c992a33ac437897639fb336de789e0002f`, with Node `v22.23.4`:

| Command | Exit |
| --- | --- |
| `npm ci` | 0 |
| `npm run check` | 0 (75 passed, 0 failed, 0 skipped) |
| `npm pack --dry-run` | 0, package `dsh-session-cleanup@0.2.1` |

Unit tests do not replace the live checks above.

## Previous verified pair (dsh-TUI v0.17.0)

dsh-TUI `v0.17.0` names Harness `0.2.1-rc.3` as `UPSTREAM_VALIDATED_VERSION` in `src/dsh-adapter/contract.ts` on commit `103834cb1000a84569a71646fec7162f18a058c8`. That list ends at `0.2.1-rc.3`. Harness `0.2.1-rc.4`, `0.2.1-rc.5`, and `0.2.2-alpha.2` were outside that list when this pair was verified. The live checks below use only that named pair.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Line named by dsh-TUI `v0.17.0` | `0.2.1-rc.3` tag `dsh-v0.2.1-rc.3` | `0.17.0` tag `v0.17.0` | **VERIFIED** on Linux |

Node `v22.23.4`. Kernel `Linux 6.12.94+ x86_64`. Package version stayed `0.2.1`.

### Harness `dsh-v0.2.1-rc.3`

- Repository: `deepseek-ai/deepseek-harness`
- Release id: `422003676`
- Tag: `dsh-v0.2.1-rc.3`
- Commit: `1f81c047fc48fa190a683e469daa699857e9afe8`
- Published: `2026-10-23T15:26:39Z`
- URL: https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.2.1-rc.3
- CLI manifest: `@deepseek-ai/dsh` `0.2.1-rc.3`
- Checkout HEAD matched the commit. `apps/cli/lib/bin.js` is the process the live suite spawned.

### dsh-TUI `v0.17.0`

- Repository: `ccch1mneyyy/dsh-TUI`
- Release id: `422656740`
- Tag: `v0.17.0` (annotated tag object `b1719950a2929c7d3df20be7b4817a178c6c1fb7`)
- Commit: `103834cb1000a84569a71646fec7162f18a058c8`
- Published: `2026-10-24T10:14:57Z`
- URL: https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.17.0
- Manifest: `@deepseek-harness-tui/dsh-tui` `0.17.0`
- Checkout HEAD matched the commit.

### Live `/nix` checks

Isolated `HOME` / `DSH_HOME` / XDG tree. The host was `node apps/cli/lib/bin.js --profile dsh-tui` from the Harness checkout, driven through a PTY. Slash commands only. No model calls. The screen showed `dsh-tui v0.17.0` and `dsh-core v0.2.1-rc.3`.

| Check | Result |
| --- | --- |
| Packed plugin loads and `/nix help` works | pass |
| Cancelling confirmation keeps the original session and the control session | pass |
| Confirmed `/nix` switches to a different live session and removes the old directory during that switch | pass |
| Projection cache row for the old session is gone | pass |
| Workspace `sessionIds` drop the old id and keep the control id | pass |
| `pinnedSessionIds` and `archivedSessionIds` drop the deleted id | pass |
| The new session accepts `/nix help` | pass |
| `/nix quit` exits with code 0 and removes the adopted session directory | pass |
| Restart does not recreate either deleted session | pass |
| The unrelated control session directory remains | pass |

27 passed, 0 failed. `/nix quit` was observed as process exit code 0. The exit listener was armed when the PTY was spawned.

This run also fixed deletion so a removed session is taken out of `pinnedSessionIds`. The unit test keeps a second pinned id in place.

On this branch, with Node `v22.23.4`:

| Command | Exit |
| --- | --- |
| `npm run check` | 0 (75 passed, 0 failed, 0 skipped) |
| `npm pack --dry-run` | 0, package `dsh-session-cleanup@0.2.1` |

Unit tests do not replace the live checks above. The three classifier tests only read installer logs.

## Earlier matrix

Bootstrap attempt against the newest published Harness release at that time. That pair is not the line dsh-TUI `v0.17.0` validates. It is not a regression against the v0.17.0 pair above. The v0.17.0 verification was recorded after this attempt. dsh-TUI `v0.18.0` later named Harness `0.2.1-rc.5`; that newer pair is the current verified cell and is not this matrix.

| Cell | Harness | dsh-TUI | Result |
| --- | --- | --- | --- |
| Newest published pair | `0.2.2-alpha.2` tag `dsh-v0.2.2-alpha.2` | `0.17.0` tag `v0.17.0` | **INCOMPATIBLE** |

Plugin commit under test: `ffdf4b4cb99b755c3777f007f18abbdcdfc9a727`. Node `v24.22.2`. Kernel `Linux 6.12.94+ x86_64`.

A later rebuild on the same commits installed Harness with its lockfile intact, including the SheetJS tarball. The host still rejected the dsh-TUI checkout. That rebuild does not change the result below.

### Harness `dsh-v0.2.2-alpha.2`

- Repository: `deepseek-ai/deepseek-harness`
- Release id: `426210803`
- Tag: `dsh-v0.2.2-alpha.2` (lightweight tag, commit object)
- Commit: `f3803c96974ad4a94195fb97e5c637e9c2a3afe3`
- Published: `2026-10-28T02:50:54Z`
- URL: https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.2.2-alpha.2
- Manifest: `@deepseek-ai/dsh-root` `0.2.2-alpha.2`; CLI `@deepseek-ai/dsh` `0.2.2-alpha.2`
- Checkout HEAD matched the commit.

### dsh-TUI `v0.17.0`

- Repository: `ccch1mneyyy/dsh-TUI`
- Release id: `422656740`
- Tag: `v0.17.0` (annotated tag object `b1719950a2929c7d3df20be7b4817a178c6c1fb7`)
- Commit: `103834cb1000a84569a71646fec7162f18a058c8`
- Published: `2026-10-24T10:14:57Z`
- URL: https://github.com/ccch1mneyyy/dsh-TUI/releases/tag/v0.17.0
- Manifest: `@deepseek-harness-tui/dsh-tui` `0.17.0`
- Checkout HEAD matched the commit. Submodule `vendor/dsh-std` gitlink `614dfa1ac168db79fcf4577cf0ebb34e2e3b944b` was checked out and not built.

## What failed

The Harness installer reads the dsh-TUI checkout `package.json` and compares every `@deepseek-ai/dsh` and `@deepseek-ai/dsh-*` peer with the running app-boot version (`0.2.2-alpha.2`). dsh-TUI `0.17.0` peers stop at `0.2.1-rc.3`. The host rejected the install and printed `nothing was installed`. The profile manifest stayed an empty `dsh-tui` profile whose only bundle is `@deepseek-ai/dsh-base` from that Harness checkout. No registry copy of either upstream was installed.

Command, from an isolated `HOME` / `DSH_HOME` / XDG tree, with `dsh` pointing at `apps/cli/lib/bin.js` from the Harness checkout:

```bash
dsh plugin --profile dsh-tui add /path/to/dsh-TUI
```

Exit code: `1`.

```text
dsh: installation rejected: Plugin @deepseek-harness-tui/dsh-tui@0.17.0 is incompatible with dsh 0.2.2-alpha.2: requirements { ... peers through 0.2.1-rc.3 ... }.
dsh: nothing was installed.
dsh: to accept the risk, run: dsh plugin --profile dsh-tui allow-version @deepseek-harness-tui/dsh-tui@0.17.0 --dsh-version 0.2.2-alpha.2 --accept-risk
```

`allow-version` was not used. Bypassing the host gate would not show that this pair is supported.

## Integration assertions

None of these ran. A skipped assertion is not a pass.

- Packed plugin loads into the isolated dsh-TUI/DSH composition
- `/nix` is registered and `/nix help` works
- Cancelling confirmation preserves the original session
- Confirmed `/nix` adopts a different live session before removing the old directory
- The new session remains usable after the switch
- Old session directory, projection cache, and workspace references are removed
- `/nix quit` exits without recreating the deleted session
- Restarting the isolated host does not resurrect the deleted session
- An unrelated control session remains untouched
- Missing TUI switch capability refuses `/nix` without deleting the session

Passed / failed / skipped integration counts: no integration tests launched.

## Package checks on this repo

On commit `ffdf4b4cb99b755c3777f007f18abbdcdfc9a727`, with Node `v24.22.2`:

| Command | Exit |
| --- | --- |
| `npm ci` | 0 |
| `npm run check` | 0 (72 passed, 0 failed, 0 skipped) |
| `npm pack --dry-run` | 0 |

`test/upstream-compat.test.ts` classifies installer logs only. It does not talk to Harness or dsh-TUI. After that file was added, `npm run check` reported 75 passed, 0 failed, 0 skipped. Those three extra tests are not the integration assertions above.

The same three commands were run again on this report update, with Node `v24.22.2`: `npm ci` exit 0, `npm run check` exit 0 (75 passed, 0 failed, 0 skipped), `npm pack --dry-run` exit 0. Package version stayed `0.2.1`.

Unit tests do not prove upstream compatibility.

## Source builds

Harness, in the disposable checkout of `f3803c96974ad4a94195fb97e5c637e9c2a3afe3`. HEAD matched that commit. Node `v24.22.2`. pnpm `11.28.5`.

- `pnpm install --frozen-lockfile` (exit 0). The lockfile was not edited. `xlsx@0.20.3` was installed from `https://cdn.sheetjs.com/xlsx-0.20.3/xlsx-0.20.3.tgz` into `packages/client/ui-sidebar-documentpreview`. No Harness package was taken from npm as a substitute for this commit.
- `pnpm exec tsx scripts/compile-referenced-projects.ts host-libraries` (exit 0). This is the checked-in host-library step. `apps/cli/lib/bin.js` printed `0.2.2-alpha.2`.

Loaded from that checkout, not from a global install:

- `@deepseek-ai/dsh-app-boot` → `packages/boot/app-boot/lib/index.js` (`0.2.2-alpha.2`)
- `@deepseek-ai/dsh-plugin-manager` → `packages/boot/plugin-manager/lib/index.js`
- `@deepseek-ai/dsh-base` → `packages/bundle/base/lib/index.js`

dsh-TUI was not compiled. `dsh plugin add` of the checkout reads `package.json` and rejects it before installation. The checkout has no `engines.dsh`. Its 36 `@deepseek-ai/dsh-*` peers stop at `0.2.1-rc.3` and none name `0.2.2`. Compiling it would require either those peers or a registry copy of Harness `0.2.1-rc.3`. Neither was used. `allow-version` was not used. There is no TUI runtime module path to record.

The isolated profile `package.json` kept `"dependencies": {}` and the base bundle `@deepseek-ai/dsh-base`. Nothing from either upstream was installed from a registry.

## Suggested fix (unverified)

In dsh-TUI, extend the `@deepseek-ai/dsh-*` peer ranges (or set `engines.dsh`) so they include Harness `0.2.2-alpha.2`, then rebuild that checkout and re-run the isolated `dsh plugin add` plus the live `/nix` checks. This repo cannot make that upstream declaration, and this run did not try it. Do not treat `dsh plugin allow-version` as compatibility.

## Re-running the gate

With the selected `dsh` on `PATH` and `DSH_COMPAT_TUI` set to the dsh-TUI checkout:

```bash
node scripts/upstream-compat.mjs
```

Exit `2` means the host rejected the checkout. Exit `3` means the attempt was blocked or the install was accepted before the live TUI checks, which are not a verification.

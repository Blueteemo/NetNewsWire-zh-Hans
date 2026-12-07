# Validation and scope

- Runtime resource baseline: 18 files / 811 top-level entries, 485 entries in the main Localizable table. Independent plist parsing and key comparison against the supplied 7.3.1 official app language export: 20 files / 298 entries including repeated keys; zero missing keys.
- User's local test report (third round): independent bundle ID, no original App Group, no iCloud or push entitlements, automatic update checks disabled in the copy only. UI tests passed for main menus, contextual menus, smart feeds, settings and status bar. Original app reported intact. This is reported local test evidence, not a new test run in this repository.
- Known English: No selection, About credits, crash reporter, a few error messages. No missing localized keys observed in the tested UI. Actual coverage varies by UI path.
- Local build helper: `scripts/build_zh_app.sh` reproduces the tested flow (copy, inject, new identifier, disable auto-checks in the copy only, strip xattrs, bottom-up ad-hoc signing) and was run end-to-end on macOS 27.2.1; `codesign --verify --deep --strict` passes. `cs.disable-library-validation` is required for the ad-hoc binary against the bundled frameworks. No official developer identity is used and no system-wide security setting is changed.
- Post-install sequence exercised on the tested copy: launch via LaunchServices, add a subscription by URL (OPML grew 10 → 11), refresh via the File menu (status bar timestamp advanced), terminate and relaunch (subscription and signature intact).
- Automatic updates: `SUEnableAutomaticChecks` is set to false in the copy only. `SUFeedURL` is kept deliberately — deleting it crashes the Advanced settings pane (`NSToolbarButton sendAction:` SIGTRAP).
- Folder caveat: signing inside an iCloud-synced folder fails with *detritus not allowed*; build under `/tmp` or `~/Applications`, and run `xattr -cr` if a moved copy refuses to launch.
- Source generator: `patches/apply_zh_hans.py` dry-run and `--apply` were executed against a shallow `mac-7.3.1` clone (811 keys: 809 added, 2 skipped, `missing_unique` empty); the resulting `.xcstrings` files all parse as JSON and `git diff --check` is clean. No Xcode build was performed.
- Historical translation review: spot comparison with upstream PR #3994 confirmed consistency for common terms including 拷贝文章 URL, 拷贝订阅源 URL, 拷贝主页 URL, 通用, 隐藏边栏, 添加星标, 全部标为已读. The tested baseline was not modified. Full human review is outstanding.
- Upstream mac-7.4b2 has changed catalogs; this resource pack is not declared compatible with 7.4.

## zh.2 round (2026-12-08)

- Preview pack: 5 files / 29 entries, `plutil -lint` clean, all SHA-256 match the manifest.
- Merged into an isolated copy on top of the 811-entry baseline (22 files), ad-hoc signed, verified.
- Verified in the UI: add-feed sheet (8), new-folder sheet (5), rename sheet (3) — 16 entries.
- `AddFeedFromListSheet` (5) cannot be opened: `AddFeedFromListWindowController` has no Swift definition in mac-7.3.1 and the xib is absent from the project file. Multi-URL paste and site-root input both route through `AddFeedSheet`.
- Crash reporter (8): the Debug menu item opens a 500×500 window that renders blank. Reproduced identically on the official 7.3.1 build, and with the strings file removed — upstream/macOS issue, not caused by the resources.
- Account type picker: already localized by the zh.1 table; only brand names remain English.
- `translate_credits.py` failed on the real `Credits.rtf` on two pairs; fixed to match the actual bytes and re-verified (19 hyperlinks unchanged). Placing the translation only in `zh-Hans.lproj` is not enough — the top-level `Credits.rtf` wins, so the build helper replaces it.
- Installed copy upgraded in place: same bundle identifier, signature valid, launch, refresh (status timestamp advanced) and relaunch all pass; subscriptions restored via OPML after the sandbox container was recreated.

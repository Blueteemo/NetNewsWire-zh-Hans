# Changelog

## v7.3.1-zh.2

- 29 new entries: add-feed, new-folder, rename and add-feed-from-list sheets, plus the crash reporter window. Totals 24 files / 840 entries.
- `scripts/translate_credits.py`: translates `Credits.rtf`; the two Sparkle pairs were fixed against the real 7.3.1 file (`\cf2` colour run, plain "Sparkle Project"), 19 hyperlinks verified unchanged.
- About window now renders in Chinese; the build helper replaces the top-level `Credits.rtf`, which takes precedence over `zh-Hans.lproj`.
- Entry status recorded honestly: 16 verified in the UI, 5 with no call site (`AddFeedFromListSheet`), 8 not visually confirmable (crash reporter window is blank on macOS 27.2.1 for the official build as well).
- Account type picker re-checked: already covered by the zh.1 Localizable table; only brand names stay English.
- Screenshots for the new sheets and the About window.

## v7.3.1-zh.1

- 811 Simplified Chinese runtime dictionary entries for NetNewsWire 7.3.1, covering menus, contextual actions, sidebar, settings and status bar.
- Verified against the official English and Spanish 7.3.1 resources: zero missing keys.
- Real UI screenshots from a tested local build.
- `scripts/build_zh_app.sh`: tested local build/signing helper (isolated bundle identifier, ad-hoc signature, automatic update checks disabled in the copy only).
- `scripts/verify_resources.py` plus `localization/manifest.json` freeze the resource baseline by SHA-256 and entry count.
- `patches/apply_zh_hans.py` source catalog generator, dry-run and apply tested against a shallow `mac-7.3.1` clone (809 added, 2 skipped, no stray keys); Xcode build still pending.
- Resource-only release: no redistributable app bundle.

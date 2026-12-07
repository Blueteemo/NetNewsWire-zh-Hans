# NetNewsWire zh-Hans

[简体中文](README.zh-CN.md)

Community-maintained Simplified Chinese localization resources for NetNewsWire on macOS. This is not an official release or a fork of the application.

## Compatibility

**NetNewsWire 7.3.1 (mac-7.3.1)** only. The resource baseline contains 24 files and 840 top-level dictionary entries (including the device-name rule), plus a translated `Credits.rtf`.

Entry status: **16 verified in the running UI** (add-feed, new-folder and rename sheets, plus 13 keys covered by earlier rounds), **5 without any call site in 7.3.1** (`AddFeedFromListSheet` — the xib has no controller class), **8 not visually confirmable** (crash reporter; the window renders blank on macOS 27.2.1 with the official build too). The original English and Spanish release resource keys are covered. Tested on macOS 27.2.1 with a separate local application copy; main and contextual menus, sidebar, settings and status bar displayed Chinese. Some untranslated content remains: the `No selection` placeholder, the version/copyright lines in About, and a few low-level error strings. This is not a claim of 100% UI coverage.

## Contents

- `localization/Contents/`: runtime resources, byte-for-byte preserved from the tested package.
- `patches/`: source catalog generator and translation table for upstream adaptation. Dry-run and apply were tested against a shallow `mac-7.3.1` clone; an Xcode build is still pending.
- `scripts/verify_resources.py`: checks file hashes, counts and plist structure.
- `scripts/build_zh_app.sh`, `docs/LOCAL-BUILD.md`: tested local build and ad-hoc signing helper; it replaces the top-level `Credits.rtf` as well (the About window prefers it over the localized copy).
- `scripts/translate_credits.py`: rewrites `Credits.rtf` to Chinese, asserting every match is unique and the 19 hyperlinks are unchanged.
- `screenshots/`: captures from the tested build.
- `docs/`: validation scope, release notes and local testing limitations.

Run `python3 scripts/verify_resources.py` to verify the resource set.

To build a signed local copy, see [local build instructions](docs/LOCAL-BUILD.md) and `scripts/build_zh_app.sh` (tested on macOS 27.2.1). For source work see [source patch instructions](patches/README.md).

## Credits window

The About window loads `Credits.rtf` via `Bundle.main.url(forResource:)`, and the top-level copy wins over `zh-Hans.lproj`. `scripts/translate_credits.py original.rtf output.rtf` produces a translated file, verifying that all 19 hyperlinks survive; the build script then writes it over `Contents/Resources/Credits.rtf`.

## Screenshots

`screenshots/` holds real captures from the tested build: main window, main menu, contextual menu, appearance and timeline settings, plus the still-English About panel. Feed titles are public blogs; no account or path data is shown.

## Installation status and limitations

This release is a **resource pack**, not a ready-to-install app. Adding resources to the official application invalidates its original signature and notarization. An isolated ad-hoc signed local copy was successfully tested, but no public installer is included in this release candidate. Do not overwrite or re-sign the official application, share its original app group, or disable SIP/Gatekeeper. A separately signed copy may lose iCloud synchronization, push notifications and other team-bound services. OPML transfers subscriptions, not all article states. See [testing notes](docs/TESTING.md).

## Upstream and credits

Upstream: [NetNewsWire](https://github.com/Ranchero-Software/NetNewsWire), MIT, Brent Simmons and contributors. Earlier Chinese localization: [#3994](https://github.com/Ranchero-Software/NetNewsWire/pull/3994). Current Mac localization discussion: [#5463](https://github.com/Ranchero-Software/NetNewsWire/issues/5463). Translations were initially prepared with AI assistance; terminology and runtime behavior have been partially reviewed, not exhaustively proofread. Contributions and corrections are welcome. The goal is eventual upstream support, following its contribution process.

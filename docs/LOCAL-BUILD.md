# Local build (tested)

Builds an isolated, ad-hoc signed copy of NetNewsWire with the Chinese resources. The official application is never modified.

Tested on macOS 27.2.1 (arm64) with NetNewsWire 7.3.1 on 2026-12-08: build, signature verification, launch, subscription add, refresh and relaunch all succeeded.

## Requirements

- NetNewsWire 7.3.1 at `/Applications/NetNewsWire.app`
- Xcode Command Line Tools (`codesign`)
- A **local** volume for the output, e.g. `/tmp` or `~/Applications`. Avoid iCloud Drive paths (`~/Documents`, `~/Desktop`): File Provider re-adds `com.apple.FinderInfo`, which makes `codesign` fail with *detritus not allowed*.

## Build

```sh
scripts/build_zh_app.sh \
  /Applications/NetNewsWire.app \
  localization/Contents \
  /tmp/NetNewsWire-zh.app \
  com.example.netnewswire.zh
```

The script copies the app, injects `zh-Hans.lproj` (main and ActivityLog), sets the bundle identifier, declares `CFBundleLocalizations`, keeps `SUFeedURL` but disables `SUEnableAutomaticChecks`, clears xattrs, removes the old signatures, then signs every nested component bottom-up before the main binary with `scripts/entitlements.plist`.

## Verify

```sh
codesign --verify --deep --strict /tmp/NetNewsWire-zh.app
codesign -dv /tmp/NetNewsWire-zh.app            # Signature=adhoc, TeamIdentifier=not set
/usr/libexec/PlistBuddy -c "Print :CFBundleIdentifier" /tmp/NetNewsWire-zh.app/Contents/Info.plist
open /tmp/NetNewsWire-zh.app
```

Check the menu bar, sidebar, contextual menus, settings and status bar render in Chinese.

## Entitlements

Kept: `app-sandbox`, `network.client`, `files.user-selected.read-write`, `automation.apple-events`, `cs.disable-library-validation`.

Removed: `application-groups`, `icloud-*`, `aps-environment`, `application-identifier`, `team-identifier` — these are bound to the upstream team and are not honoured by an ad-hoc signature.

`cs.disable-library-validation` is required: the app is hardened-runtime, and dyld rejects the ad-hoc main binary against the bundled frameworks ("different Team IDs", abort at launch) unless it is present.

## Known caveats

- A distinct bundle identifier means a **separate sandbox container**: existing subscriptions and article state are not carried over. Export OPML first and import it, or reuse the official identifier and accept that both copies share one container and cannot run at the same time.
- No iCloud sync, no push notifications. Local accounts work normally.
- The signature is ad-hoc, so `spctl -a` rejects it by design. Gatekeeper prompts on first launch.
- Any future change to the copy invalidates the signature; re-run the script rather than patching in place.
- If the copy later refuses to launch after being moved into an iCloud-synced folder, run `xattr -cr "<app>"` once; re-signing is not needed.

# Source catalog preview / 源码语言目录预览

Use a separate checkout of `mac-7.3.1`:

```sh
git clone --branch mac-7.3.1 --single-branch https://github.com/Ranchero-Software/NetNewsWire.git
python3 patches/apply_zh_hans.py ./NetNewsWire --report ./report.json
```

Run from the localization repository root; adjust the checkout path if needed. Review the report and only then add `--apply` to the command. Check `git diff --check` and review the catalog changes. The generator preserves the existing translations and adds `zh-Hans` where possible. The previous source preview skips the stale device-name catalog; the runtime resource set supplies the device-name rule separately. Do not treat the preview generator as a reproducible build of the tested 811-entry client pack. Actual Xcode build and full semantic equivalence are pending. Do not submit an upstream PR before obtaining approval under the upstream CONTRIBUTING.md.

#!/bin/bash
# build_zh_app.sh <官方 App> <资源包 Contents 目录> <输出 .app> <新 bundle id>
# 实测流程：ditto 复制 → 注入 zh-Hans → 改 id → 关自动更新 → 清 xattr → 自内向外 ad-hoc 签
set -euo pipefail
SRC="${1:?官方 App}"; RES="${2:?资源 Contents 目录}"; OUT="${3:?输出 app}"; ID="${4:?bundle id}"
HERE="$(cd "$(dirname "$0")" && pwd)"

[ -d "$SRC" ] || { echo "缺少 $SRC"; exit 2; }
[ -d "$RES/Resources/zh-Hans.lproj" ] || { echo "资源包不含 zh-Hans.lproj"; exit 2; }
rm -rf "$OUT"; mkdir -p "$(dirname "$OUT")"
ditto "$SRC" "$OUT"

R="$OUT/Contents/Resources"
rm -rf "$R/zh-Hans.lproj"
cp -R "$RES/Resources/zh-Hans.lproj" "$R/zh-Hans.lproj"
if [ -d "$RES/Resources/ActivityLog_ActivityLog.bundle/Contents/Resources/zh-Hans.lproj" ]; then
  rm -rf "$R/ActivityLog_ActivityLog.bundle/Contents/Resources/zh-Hans.lproj"
  cp -R "$RES/Resources/ActivityLog_ActivityLog.bundle/Contents/Resources/zh-Hans.lproj" \
        "$R/ActivityLog_ActivityLog.bundle/Contents/Resources/zh-Hans.lproj"
fi

# 关于窗口用 Bundle.main.url(forResource:"Credits"...) 取 Credits.rtf，
# 顶层 Resources/Credits.rtf 优先于 zh-Hans.lproj，必须原位替换。
if [ -f "$RES/Resources/zh-Hans.lproj/Credits.rtf" ]; then
  cp "$RES/Resources/zh-Hans.lproj/Credits.rtf" "$R/Credits.rtf"
fi

P="$OUT/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier $ID" "$P"
/usr/libexec/PlistBuddy -c "Delete :CFBundleLocalizations" "$P" 2>/dev/null || true
/usr/libexec/PlistBuddy -c "Add :CFBundleLocalizations array" -c "Add :CFBundleLocalizations:0 string zh-Hans" \
  -c "Add :CFBundleLocalizations:1 string en" -c "Add :CFBundleLocalizations:2 string es" "$P"
# 保留 SUFeedURL（删掉会让高级设置页崩溃），只关自动检查
/usr/libexec/PlistBuddy -c "Set :SUEnableAutomaticChecks false" "$P" 2>/dev/null || \
  /usr/libexec/PlistBuddy -c "Add :SUEnableAutomaticChecks bool false" "$P"

xattr -cr "$OUT"
find "$OUT" -type d -name _CodeSignature -prune -exec rm -rf {} + 2>/dev/null
find "$OUT" -name CodeResources -delete 2>/dev/null

sign() { /usr/bin/codesign --force --sign - --options runtime --timestamp=none "$1"; }
find "$OUT/Contents" -depth -type d \( -name '*.appex' -o -name '*.xpc' -o -name '*.app' \) | while read -r x; do sign "$x"; done
find "$OUT/Contents/Frameworks" -depth -type f -perm -111 -not -path '*/Resources/*' | while read -r f; do
  case "$f" in *.dylib|*/Versions/*/[A-Za-z]*|*/Autoupdate) sign "$f";; esac
done
/usr/bin/codesign --force --sign - --options runtime --timestamp=none \
  --entitlements "$HERE/entitlements.plist" "$OUT"

xattr -cr "$OUT"
/usr/bin/codesign --verify --deep --strict "$OUT"
echo "OK: $OUT"

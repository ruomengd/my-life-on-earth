#!/bin/zsh
set -e
cd "${0:A:h}"
app="$PWD/work/Bundle.app"
res="$app/Contents/Resources"
mkdir -p "$app/Contents/MacOS" "$res"
cat > "$app/Contents/Info.plist" <<'PL'
<plist version="1.0"><dict><key>CFBundleIdentifier</key><string>local.mylifeonearth.photos</string><key>CFBundleName</key><string>My Life on Earth</string><key>CFBundleExecutable</key><string>Earth</string><key>CFBundlePackageType</key><string>APPL</string><key>CFBundleShortVersionString</key><string>1.7.0</string><key>CFBundleVersion</key><string>11</string><key>LSMinimumSystemVersion</key><string>15.0</string><key>NSLocalNetworkUsageDescription</key><string>仅在开启扫码时，将选定年份的回放发送到局域网中的手机。</string><key>NSPhotoLibraryUsageDescription</key><string>读取选定年份的照片、拍摄时间和位置，在本机生成回放。不修改照片。</string></dict></plist>
PL
mkdir -p "$res/en.lproj" "$res/zh-Hans.lproj"
cat > "$res/en.lproj/InfoPlist.strings" <<'EN'
"CFBundleDisplayName" = "My Life on Earth";
"NSPhotoLibraryUsageDescription" = "Create a private replay from photos and locations in the year you choose. Your library is never modified.";
"NSLocalNetworkUsageDescription" = "Let your phone open the selected replay when you enable local sharing.";
EN
cat > "$res/zh-Hans.lproj/InfoPlist.strings" <<'ZH'
"CFBundleDisplayName" = "我在地球上的日子";
"NSPhotoLibraryUsageDescription" = "读取所选年份的照片、时间和地点，在本机生成回放，不修改相册。";
"NSLocalNetworkUsageDescription" = "只在开启扫码时，让手机通过局域网打开所选回放。";
ZH
cp work/places.tsv "$res/"
python3 build.py
sources=(main.swift Import.swift Render.swift Privacy.swift Orientation.swift)
if [[ "${EARTH_UNIVERSAL:-0}" == 1 ]]; then
 for arch in arm64 x86_64; do
  swiftc -target "$arch-apple-macosx15.0" "$sources[@]" -o "work/Earth-$arch"
 done
 xcrun lipo -create work/Earth-arm64 work/Earth-x86_64 -output "$app/Contents/MacOS/Earth"
else
 swiftc -target "$(uname -m)-apple-macosx15.0" "$sources[@]" -o "$app/Contents/MacOS/Earth"
fi
dest="${EARTH_OUTPUT:-$HOME/Applications/My Life on Earth.app}"
mkdir -p "${dest:h}" Earth.swiftpm/Assets
ditto --norsrc --noextattr "$app" "$dest"
codesign -fs - "$dest"
cp Privacy.swift Orientation.swift Render.swift Earth.swiftpm/
sed 's/Bundle.main.resourceURL!/Bundle.module.resourceURL!/' Import.swift > Earth.swiftpm/Import.swift
cp "$res/places.tsv" "$res/template.html" Earth.swiftpm/Assets/
if [[ "${EARTH_BUILD_ONLY:-0}" != 1 ]]; then
 open "$dest"
fi

#!/bin/bash
# うち窓の DEB パッケージを作る
set -e
cd "$(dirname "$0")"

VERSION=$(python3 -c "import uchimado; print(uchimado.VERSION)")
PKG=uchimado
BUILD=build/${PKG}_${VERSION}_all
rm -rf "$BUILD"

mkdir -p "$BUILD/DEBIAN" \
         "$BUILD/usr/lib/$PKG" \
         "$BUILD/usr/bin" \
         "$BUILD/usr/share/applications" \
         "$BUILD/usr/share/icons/hicolor/scalable/apps" \
         "$BUILD/usr/share/doc/$PKG" \
         "$BUILD/usr/share/mado-jisho"

cp -r uchimado "$BUILD/usr/lib/$PKG/"
find "$BUILD" -name "__pycache__" -prune -exec rm -rf {} +

cat > "$BUILD/usr/bin/$PKG" <<'EOF'
#!/bin/sh
export PYTHONPATH=/usr/lib/uchimado
exec python3 -m uchimado "$@"
EOF
chmod 755 "$BUILD/usr/bin/$PKG"

cp data/uchimado.desktop "$BUILD/usr/share/applications/"
cp data/uchimado.svg "$BUILD/usr/share/icons/hicolor/scalable/apps/"
cp LICENSE "$BUILD/usr/share/doc/$PKG/copyright"
# 窓シリーズ共通の辞書フォルダへ。もじ窓のファイルとぶつからないよう uchimado- で始まる名前だけ
cp data/mado-jisho/uchimado-*.tsv "$BUILD/usr/share/mado-jisho/"

# アプリセンターで文字化けしないよう、説明は英語
cat > "$BUILD/DEBIAN/control" <<EOF
Package: $PKG
Version: $VERSION
Section: education
Priority: optional
Architecture: all
Depends: python3 (>= 3.10), python3-pyside6.qtcore, python3-pyside6.qtgui, python3-pyside6.qtwidgets
Suggests: mojimado
Maintainer: Kenji Iida <kenjiiida-commits@users.noreply.github.com>
Homepage: https://github.com/kenjiiida-commits/UchiMado
Description: Fun typing practice for Japanese romaji input
 UchiMado is a typing tutor for Ubuntu. Step-by-step lessons go from
 the home position to upper and lower rows, romaji kana, words and
 sentences. An on-screen keyboard lights up the next key and shows
 which finger to use. Supports both JIS and US keyboard layouts.
 Includes a legal terms mode for the Japanese judicial scrivener exam
 that shows the meaning of each word, plus a Linux terms mode.
 Records your speed (characters per minute) and your weak keys.
 Works together with MojiMado. Part of the Mado series.
EOF

cat > "$BUILD/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -t /usr/share/icons/hicolor || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications || true
fi
EOF
chmod 755 "$BUILD/DEBIAN/postinst"

dpkg-deb --root-owner-group --build "$BUILD" "build/${PKG}_${VERSION}_all.deb"
echo "できました: build/${PKG}_${VERSION}_all.deb"

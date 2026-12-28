#!/bin/bash
# Runs one PKGBUILD's functions on illumos: a small stand-in for makepkg.
#   run-recipe.sh PHASE RECIPE_DIR SRCDIR PKGDIR
# PHASE: info | sources | prepare | build | check | package
phase=$1 startdir=$2 srcdir=$3 pkgdir=$4
[ -f "$PORTER_ENV" ] && . "$PORTER_ENV"
cd "$startdir" || exit 2
. ./PKGBUILD || exit 2
sums() { digest -a sha256 "$1"; }

case $phase in
info)
    echo "pkgver=$pkgver"
    echo "depends=${depends[*]} ${makedepends[*]}"
    exit ;;
sources)
    mkdir -p "$srcdir" "$DISTDIR"
    i=0
    for s in "${source[@]}"; do
        want=${sha256sums[$i]}; i=$((i + 1))
        name=${s##*/}; url=$s
        case $s in *::*) name=${s%%::*}; url=${s#*::} ;; esac
        case $url in
        git+*)
            url=${url#git+}; ref=${url##*#}; url=${url%%#*}
            name=${s%%::*}; [ "$name" = "$s" ] && { name=${url##*/}; name=${name%.git}; }
            [ -d "$DISTDIR/$name.git" ] ||
                git clone -q --mirror "$url" "$DISTDIR/$name.git" || exit 3
            git clone -q "$DISTDIR/$name.git" "$srcdir/$name" || exit 3
            git -C "$srcdir/$name" checkout -q "${ref#*=}" || exit 3
            continue ;;
        *://*)
            f=$DISTDIR/$name
            [ -s "$f" ] || { curl -fsSL --retry 3 -o "$f.part" "$url" && mv "$f.part" "$f"; } || exit 3 ;;
        *) f=$startdir/$name ;;
        esac
        if [ "$want" != SKIP ] && [ "$(sums "$f")" != "$want" ]; then
            echo "porter: checksum mismatch: $name"; exit 3
        fi
        ln -sf "$f" "$srcdir/$name"
        case $name in
        *.tar.*|*.tgz) (cd "$srcdir" && tar -xf "$name") || exit 3 ;;
        esac
    done
    exit ;;
esac

type "$phase" 2>/dev/null | head -1 | grep -q function || exit 0
cd "$srcdir" || exit 2
set -e -x
"$phase"

#!/bin/bash
# Inside the VM: porter/run-ci.sh PACKAGE...   (voltos checked out in ./voltos)
cd "$(dirname "$0")"
mkdir -p /var/tmp/porter/bin results
bash setup-vm.sh || exit 1
# illumos headers, C runtime objects and the native linker
pkg install -q build-essential || pkg install -q system/header system/header/header-math developer/linker
export PATH=/var/tmp/porter/bin:/opt/local/gcc13/bin:/opt/local/gnu/bin:/opt/local/sbin:/opt/local/bin:/usr/bin:/usr/sbin:/sbin
pkgin -y install gcc13 gmake gsed gtar-base coreutils findutils gawk grep patch diffutils \
    pkg-config python313 autoconf automake libtool-base intltool git-base gettext-tools xz bzip2 \
    meson ninja-build gperf bison flex gtk-doc gnome-common p5-XML-Parser modular-xorg-server xauth xorgproto >/var/tmp/pkgin.log 2>&1 || tail -20 /var/tmp/pkgin.log
grep -v '^---' /var/db/pkgin/pkg_install-err.log | tail -8
cp toolbox/* /var/tmp/porter/bin/ 2>/dev/null
for t in make:gmake sed:gsed tar:gtar patch:gpatch awk:gawk grep:ggrep diff:gdiff find:gfind install:ginstall python3:python3.13; do
    p=$(command -v ${t#*:}) && ln -sf "$p" /var/tmp/porter/bin/${t%%:*} || echo "no ${t#*:}"
done
gcc --version | head -1; ld -V 2>&1 | head -1; command -v Xvfb
Xvfb :99 -screen 0 1280x800x24 >/dev/null 2>&1 &
pkgin avail > results/pkgin-avail.txt
python3 coverage.py ../voltos results/pkgin-avail.txt | fold -s -w 230
echo "NAMES-BEGIN"; sed 's/ .*//' results/pkgin-avail.txt | xz -9e | base64 -w 200; echo "NAMES-END"
python3 -u porter.py --recipes ../voltos/packages --out results --tests "$@"
[ -x after.sh ] && ./after.sh
cat results/report.md
# Results also go to the job log, for readers that cannot fetch artifacts.
(cd results && gtar czf - report.md results.json changes $(cd . ; ls logs/*.log | grep -v check) $(ls *.png 2>/dev/null)) > /var/tmp/r.tgz
echo "RESULTS-BEGIN"; base64 -w 200 /var/tmp/r.tgz; echo "RESULTS-END"
exit 0

#!/bin/bash
# Prepare an illumos machine for the porter: the pkgsrc binary kit from
# pkgsrc.smartos.org (checksum below, from its install page) and GNU tools.
set -e
KIT=bootstrap-trunk-x86_64-20261028.tar.gz
SHA1=2c6903b3fc7221f8a9f0a2fc0b6e217b747e685e
if [ ! -x /opt/local/bin/pkgin ]; then
    curl -fsSL --retry 3 -o /var/tmp/$KIT \
        https://pkgsrc.smartos.org/packages/SmartOS/bootstrap/$KIT
    [ "$(digest -a sha1 /var/tmp/$KIT)" = "$SHA1" ] || { echo "kit checksum mismatch" >&2; exit 1; }
    (cd / && tar -xzpf /var/tmp/$KIT)
fi
export PATH=/opt/local/sbin:/opt/local/bin:/usr/bin:/usr/sbin:/sbin
pkgin -y update >/dev/null

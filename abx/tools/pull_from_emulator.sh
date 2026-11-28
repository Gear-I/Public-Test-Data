#!/bin/sh
# Pull every ABX file from a rooted (google_apis, userdebug) emulator plus a
# reference made by Android's own abx2xml from the SAME bytes (the system
# rewrites some files at any time, so snapshot first, then convert).
# Run from abx/ in Git Bash. Output: work/device/<path> and <path>.abx2xml.xml
#   ADB=.../platform-tools/adb.exe SERIAL=127.0.0.1:5585 sh tools/pull_from_emulator.sh
set -e
export MSYS_NO_PATHCONV=1                      # keep /data/... paths as they are
ADB=${ADB:-adb}; D="-s ${SERIAL:-emulator-5554}"
"$ADB" $D root >/dev/null; sleep 3; "$ADB" $D wait-for-device
# 1. list ABX files (magic 41 42 58 00); leave out adb_temp_keys.xml: it holds
#    the host computer's adb key, whose comment names the host user.
"$ADB" $D shell 'find /data/system /data/system_de /data/system_ce /data/misc \
  /data/user_de/0/android /data/user_de/0/com.android.providers.settings -type f 2>/dev/null |
  while read f; do [ "$(head -c 4 "$f" | od -An -tx1 | tr -d " ")" = "41425800" ] && echo "$f"; done' |
  tr -d '\r' | grep -v adb_temp_keys | sort > work/pull_list.txt
"$ADB" $D push work/pull_list.txt /data/local/tmp/pull_list.txt >/dev/null
# 2. snapshot, convert the snapshot, tar
"$ADB" $D shell 'S=/data/local/tmp/snap; rm -rf $S; mkdir -p $S
  while read f; do mkdir -p "$S$(dirname "$f")"; cp -p "$f" "$S$f"; done < /data/local/tmp/pull_list.txt
  for f in $(cd $S && find . -type f); do abx2xml "$S/$f" "$S/$f.abx2xml.xml"; done
  cd $S && tar -cf /data/local/tmp/abx_pull.tar .'
# 3. pull and unpack
"$ADB" $D pull /data/local/tmp/abx_pull.tar work/snap.tar >/dev/null
rm -rf work/device && mkdir -p work/device && tar -xf work/snap.tar -C work/device
echo "$(wc -l < work/pull_list.txt) ABX files in work/device"

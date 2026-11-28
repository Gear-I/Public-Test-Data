#!/bin/sh
# Re-register every file of this corpus build (run from abx/). Inputs in work/ (git-ignored).
T=tools/add_to_manifest.py; fail=0
REF="abx2xml (Android 17 / API 37 google_apis emulator, build CE2A.260420.051.A3)"
skip_re='\.reservecopy$|device_policy_state\.3(6\.3|7\.)'
while read -r f; do echo "$f" | grep -qE "$skip_re" && continue
  slug=$(echo "${f#/data/}" | tr '/' '-' | tr 'A-Z' 'a-z' | sed 's/[^a-z0-9._-]/-/g; s/\.xml$//; s/\.xml\./-/')
  python -I $T "work/device$f" --reference "work/device$f.abx2xml.xml" --reference-tool "$REF" \
    --id "emu-api37-$slug" --artifact "$f" --android-version "17 (API 37)" \
    --source-name "synthetic (fresh throwaway Android emulator, no account, no user data)" --licence CC0-1.0 \
    --image-name "system-images;android-37.0;google_apis;x86_64 (CE2A.260420.051.A3)" --path-in-image "$f" \
    --redistributable --copy-to redist --tag synthetic --tag emulator || fail=1
done < work/pull_list.txt
G=$(cut -d' ' -f1 work/pins.txt); C=$(cut -d' ' -f2 work/pins.txt); Q=$(cut -d' ' -f3 work/pins.txt); PREF="abx2xml (Android 17 / API 37 emulator)"
for f in aosp_verify booleans nested_permissions repeated_strings simple_pkg special_chars; do
  python -I $T "images/android-abx/$f.abx" --reference "work/pubref/pub/android-abx/$f.abx.abx2xml.xml" --reference-tool "$PREF" --id "android-abx-$f" \
    --source-name "pngouin/android-abx test fixtures" --source-url "https://github.com/pngouin/android-abx/tree/$G/tests/fixtures" --licence MIT \
    --terms-url "https://github.com/pngouin/android-abx/blob/$G/LICENSE" --image-name "pngouin/android-abx@$G" --path-in-image "tests/fixtures/$f.abx" \
    --redistributable --copy-to redist --tag synthetic --notes "Hand-made test vector from the android-abx project (MIT, see LICENSE in this folder)." || fail=1
  cp images/android-abx/LICENSE "files/redist/android-abx-$f/LICENSE"; done
for f in test-basic test-typed-attribute test_interned_strings; do
  python -I $T "images/ccl-android-bits/$f.xml.abx" --reference "work/pubref/pub/ccl-android-bits/$f.xml.abx.abx2xml.xml" --reference-tool "$PREF" --id "ccl-abx-$(echo $f | tr _ -)" \
    --source-name "cclgroupltd/android-bits ccl_abx TEST FILES" --source-url "https://github.com/cclgroupltd/android-bits/tree/$C/ccl_abx" --licence MIT \
    --terms-url "https://github.com/cclgroupltd/android-bits/blob/$C/LICENSE" --image-name "cclgroupltd/android-bits@$C" --path-in-image "ccl_abx/TEST FILES/$f.xml.abx" \
    --redistributable --copy-to redist --tag synthetic --notes "Test file from CCL's ccl_abx (MIT, see LICENSE in this folder)." || fail=1
  cp images/ccl-android-bits/LICENSE "files/redist/ccl-abx-$(echo $f | tr _ -)/LICENSE"; done
python -I $T images/abx2xml-go/packages.xml --reference work/pubref/pub/abx2xml-go/packages.xml.abx2xml.xml --reference-tool "$PREF" --id abx2xml-go-packages \
  --artifact /data/system/packages.xml --android-version "13 (API 33), custom eng build" \
  --source-name "0xXA/abx2xml-go testdata" --source-url "https://github.com/0xXA/abx2xml-go/tree/$Q/testdata" --licence "Apache-2.0 (repository licence); file provenance not documented" \
  --terms-url "https://github.com/0xXA/abx2xml-go/blob/$Q/LICENSE" --image-name "0xXA/abx2xml-go@$Q" --path-in-image testdata/packages.xml \
  --no-redistributable --copy-to local --notes "packages.xml from a real device or build (fingerprint eng.aleast.20260403.113748): 173 system and Google packages, no user apps. Origin not documented, so local-only." || fail=1
exit $fail

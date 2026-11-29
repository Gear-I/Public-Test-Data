# ABX (Android Binary XML) test corpus

Real ABX files for testing ABX decoders such as the one in the Crush forensics
workbench. Since Android 12, the system writes most of its XML state
(`/data/system/packages.xml`, `settings_*.xml`, `appops`, `users/…`) in ABX, a
binary form of XML written by `BinaryXmlSerializer`. Typed attributes (int,
long, hex, float, double, base64, boolean, interned strings) only appear in
files the framework writes itself: converting hand-written XML with `xml2abx`
gives strings only. So this corpus is mostly built from a real (emulated)
Android system.

Same rules as [`../ese/`](../ese/README.md): only synthetic files or files
published for testing, every source's terms recorded, nothing taken from
anyone's real phone.

## Contents (built 2026-11-28)

45 files, 44 of them redistributable and committed (815 KB of ABX + references):

| Source | Files | Licence | In git |
|---|---:|---|---|
| Fresh throwaway Android **17 (API 37)** emulator, `google_apis` x86_64, build `CE2A.260420.051.A3`, no account, no user data | 35 | CC0-1.0 (generated here) | yes |
| [pngouin/android-abx](https://github.com/pngouin/android-abx/tree/104304fffeaf68bcb20705363fd3887457445f2c/tests/fixtures) test fixtures | 6 | MIT (LICENSE next to each file) | yes |
| [cclgroupltd/android-bits `ccl_abx`](https://github.com/cclgroupltd/android-bits/tree/50910571ca81ad3db87ce1dcda9033a79b37ab72/ccl_abx) test files | 3 | MIT (LICENSE next to each file) | yes |
| [0xXA/abx2xml-go](https://github.com/0xXA/abx2xml-go/tree/8c4c6591507a7c7e2945bb4d53253877bbad473f/testdata) `packages.xml`, Android **13 (API 33)** custom eng build | 1 | Apache-2.0 repo, origin of the file not documented | no (`files/local/`) |

Largest files:

| id | bytes | elements | attributes | attribute types |
|---|---:|---:|---:|---|
| `emu-api37-system-packages` | 438,617 | 4,586 | 14,165 | boolean_false, boolean_true, bytes_base64, bytes_hex, float, int, long, long_hex, string |
| `abx2xml-go-packages` (local) | 226,582 | 2,575 | 7,531 | boolean_true, bytes_base64, bytes_hex, float, int, long, long_hex, string |
| `emu-api37-misc-apexdata-com.android.permission-access.abx` | 142,021 | 1,733 | 6,920 | int, int_hex, string_interned |
| `emu-api37-system-users-0-package-restrictions` | 51,901 | 737 | 1,596 | boolean_false, boolean_true, int, int_hex, long, long_hex, string |
| `emu-api37-system-notification_policy` | 38,691 | 389 | 3,156 | boolean_false, boolean_true, int, long, string |
| `emu-api37-system_de-0-apprestriction-settings` | 24,336 | 239 | 1,673 | int, long, string |

Coverage across the corpus: every attribute type (`double` from the
power-stats `.pss` file and the test vectors), interned-string attribute
values (`access.abx`), every token kind including COMMENT, CDSECT, DOCDECL,
ENTITY_REF, PROCESSING_INSTRUCTION and IGNORABLE_WHITESPACE (`android-abx-aosp_verify`),
`.fallback` copies (older versions of `settings_*.xml`), and a non-`.xml`
name (`9223372036854775807.pss`).

**Real-world quirk worth testing:** 11 files have **more than one top-level
element**, which is not well-formed XML. `settings_*.xml` ends `</settings>`
and then writes `<namespaceHashes />`; `device_policy_state.xml` has 3 roots and
`system_de/0/apprestriction/settings.xml` has 239. A decoder that builds a
single XML tree must cope with this (tag `multiple-top-level-elements`).

Checks done on 2026-11-28:

* Android's own `abx2xml` decoded all 45 files; its text XML is stored next to
  each file as `<name>.abx2xml.xml` (the reference).
* The independent token scanner in `tools/add_to_manifest.py` agrees with the
  reference on element and attribute counts for all 44 files whose reference
  is plain XML (`aosp_verify`'s reference keeps a DOCTYPE and an entity
  reference as stored, which a plain XML parser can't read).
* Crush's ABX parser (`feat/ese-parser` branch, read-only run) opens all 45. It
  reports `abx.multiple_roots` with the same root counts for the 11 files
  above, and `abx.unsupported_token` for the ENTITY_REF, PROCESSING_INSTRUCTION
  and similar tokens in the two android-abx test vectors that contain them.

## Layout

```
abx/
├── manifest.json, manifest.schema.json
├── tools/
│   ├── add_to_manifest.py     hash, header, token scan, reference counts; add/update/verify
│   ├── pull_from_emulator.sh  list + snapshot + abx2xml + pull from a rooted emulator
│   ├── register_all.sh        how this build's 45 entries were registered
│   └── abx_dump.py            debug: print an ABX token stream
├── files/redist/<id>/         <file> + <file>.abx2xml.xml (+ LICENSE)   committed
├── files/local/<id>/          same, not redistributable                 git-ignored
├── images/                    raw downloads                             git-ignored
└── work/                      throwaway AVD, pulls, scratch             git-ignored
```

Per entry (see the schema): `id`, `artifact` (path on the device),
`android_version`, `redistributable`, `file` (path, SHA-256, size), `source`
(name, URL, licence, pinned commit or system image, path), `header`, `scan`
(token and attribute-type counts), `reference` (abx2xml XML path and hash;
elements, attributes, non-blank text nodes, comments, top-level elements;
`scan_agrees`), `tags` (`type:<attribute type>`, `multiple-top-level-elements`,
`has-comments`, `synthetic`, `emulator`).

A test (for example Crush's opt-in corpus tests, with `CRUSH_TEST_CORPUS` at
the repository root or `CRUSH_ABX_CORPUS` at this `abx/` folder) can read `manifest.json`, skip missing
local-only files, check the SHA-256, and compare its decode with the
reference XML, or at least with its element and attribute counts.

`python tools/add_to_manifest.py --verify` re-hashes every file and reference.

## Building more from an emulator

The Android SDK emulator writes genuine ABX with typed attributes, from a
device that never held anyone's data. Use a `google_apis` image (userdebug,
so `adb root` works), not `google_apis_playstore`.

1. Create a **new** AVD just for this. Don't use an AVD you have signed in
   with. Keeping it out of your own AVD list:
   `ANDROID_AVD_HOME=<abx>\work\avd` with an `abx_throwaway.ini` and
   `abx_throwaway.avd/config.ini` (`image.sysdir.1=system-images\android-37.0\google_apis\x86_64\`).
2. Boot headless on a free port, without an account:
   `emulator -avd abx_throwaway -port 5584 -no-window -no-audio -no-snapshot -wipe-data -no-boot-anim`.
   The first boot can take 10+ minutes. Wait for `sys.boot_completed=1`, and give
   it a few more minutes, as some files are written after boot.
3. `ADB=…/adb.exe SERIAL=emulator-5584 sh tools/pull_from_emulator.sh`. It
   lists ABX files by their magic, **leaves out `/data/misc/adb/adb_temp_keys.xml`**
   (it contains your computer's adb public key, whose comment names your user
   and host), copies them to a snapshot, runs `abx2xml` on the snapshot, and pulls
   both. Converting the live files instead gives references that don't
   match, because the system rewrites files such as `users/0.xml` at any time.
4. Check the pulled references for anything from the host:
   `grep -rIl -i -E "<your user>|<your host>|@" work/device`.
5. Register with `tools/add_to_manifest.py` (see `tools/register_all.sh`):
   `--licence CC0-1.0 --redistributable --copy-to redist --tag synthetic --tag emulator`.
   Skip `.reservecopy` files that are identical to the original.

To vary the input: install a few F-Droid apps or use settings before pulling
(more packages, permissions, notification channels), create a second user
(`pm create-user`), or use other API levels. Only API 37 was installed here;
each other image (API 31–36) is a ~1.5 GB SDK download from Google.

## Candidate sources to download yourself (large)

Not downloaded. Real devices populated with made-up data by DFIR researchers:
their `/data/system/**/*.xml`, `/data/system_de/**`, `/data/misc/apexdata/**`
are ABX from real hardware and real apps.

| Source | Size | Android | Terms |
|---|---:|---|---|
| Digital Corpora, Josh Hickman's [Android 13 image](https://digitalcorpora.org/android-13-image/) (`corpora/mobile/android_13/android_13_data.tar.gz`, Pixel 5a) | 19.8 GB | 13 | Digital Corpora site content is CC0; the image's own content isn't covered by that statement, so treat it as local-only |
| Digital Corpora, `corpora/mobile/android_14/Android_14_Public_Image.tar.gz` (with `Android14-ImageCreation.pdf`) | 18.4 GB | 14 | as above |
| Digital Corpora, Magnet CTF `corpora/scenarios/magnet/2022 CTF - Android-001.tar` | 9.5 GB | Android 12 era (not checked) | as above; images by Magnet Forensics |
| NIST CFReDS, newer Magnet CTF Android images ([listing](https://cfreds.nist.gov/all/MagnetForensics)) | 10+ GB | 13–15 | per dataset |

Only a few hundred KB of each image are ABX. To avoid storing the archive, it
can be streamed and filtered, for example
`curl -s <url> | tar -xzf - --wildcards '*/data/system/*.xml' '*/data/system_de/*' '*/data/misc/apexdata/*'`.
The whole archive is still downloaded, though. Register the results with
`--no-redistributable --copy-to local`, and make references with `abx2xml` on
an emulator (`adb push` the file, `adb shell abx2xml in out`).

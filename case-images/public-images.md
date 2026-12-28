# Public images

Checked on 2026-12-27. The images themselves were not opened for this list. Sizes are for the download; unpacked images need more.
GB means 1,000,000,000 bytes. Sizes marked ~ are converted from The Evidence Locker, the rest were read from the server.

## Start with these

| ID | Image | System | Download | Known answers | Terms found |
|---|---|---|---|---|---|
| DS-003 | [NIST Data Leakage Case](https://cfreds-archive.nist.gov/data_leakage_case/data-leakage-case.html) | Windows 7 SP1 | 8.1 GB (PC and one USB stick) | **Good.** Official answer sheet and a dated list of what was done, with program runs from Prefetch and UserAssist | None on the case page |
| DS-004 | [The Stolen Szechuan Sauce](https://dfirmadness.com/the-stolen-szechuan-sauce/) | Server 2012, Windows 10 | 11.7 GB (both disks) | **Good, with gaps.** Published answers and articles. Names one timestomped file. Stored times are one hour ahead of real UTC | Teachers, mentors and students, with credit |
| next free | [Digital Forensics Cookbook, Windows](https://github.com/PacktPublishing/Digital-Forensics-Cookbook/blob/main/DATASETS.md) | Windows 10, build 19045 | 3.7 GB | Not checked. SHA-256 is published | Described as sanitized; licence of the data not checked |
| DS-002 | [Hickman Android 14](https://digitalcorpora.org/corpora/cell-phones/) | Pixel 7a | 18.4 GB | **Partial.** Author's activity log | Free for training, education, testing or research |
| next free | [Hickman iOS 17](https://thebinaryhick.blog/public_images/) | iPhone 11, iOS 17.3 | 22.1 GB | **Partial.** Author's image notes (PDF), not read yet | Not checked for this image |
| next free | [SQLite Forensic Corpus](https://digitalcorpora.org/corpora/sql/sqlite-forensic-corpus/) | Database files | 5 MB | **Good.** Made with known contents | Described as public domain in Corrobora-Verify's notes |

Together about 64 GB to download. Allow about 200 GB with unpacked copies (an estimate).

## Add later

| Image | System | Download | Known answers | Why later |
|---|---|---|---|---|
| [2019 Owl](https://digitalcorpora.org/corpora/scenarios/2019-owl/) | Windows 10 build 14393, Android 6 | 69.6 GB | **Partial.** The makers' own work logs, by day | Large. The logs hold account passwords: never use them |
| [2018 Lone Wolf](https://digitalcorpora.org/corpora/scenarios/2018-lone-wolf-scenario/) | Windows 10 build 16299 | 15.8 GB | Reports from other tools are included. The teacher's guide is only for teachers and some government staff | Tool reports are not known answers. The author keeps the copyright |
| [2019 Narcos](https://digitalcorpora.org/corpora/scenarios/2019-narcos/) | Windows, build not checked | 27.3 GB (three disks) | Teacher's guide with the same restriction | Answers not open |
| Magnet Virtual Summit CTF 2022 | Windows 11 Home Insider | ~37.7 GB | Not checked | Test build of Windows 11 |
| Magnet Virtual Summit CTF 2023 | Windows 11 Home | ~52.6 GB | Not checked | Best size for a Windows 11 disk, if answers can be found |
| Magnet Virtual Summit CTF 2025 | Build 26100 (Windows 11 24H2) | ~39.7 GB | Not checked | AD1 file: may not include the `$MFT` |
| Arsenal Recon, The Tech Hive | Build 26200 (Windows 11 25H2) | ~88.7 GB | Not checked | Very large. Windows on ARM |

The last four are linked from [The Evidence Locker](https://theevidencelocker.github.io/), which lists 171 files with sizes and hashes. It names the last two "Windows 10", but builds from 22000 up are Windows 11.

More phones, already identified with hashes, are in the *LEAPP projects' image lists. No terms specific to the Cellebrite competition images were found when Corrobora-Verify looked, so ask Cellebrite first.

## What is missing

**I found no Windows 11 image with answers I could confirm.** Test machines with a scripted list of actions could fill that gap.

## Before downloading

1. Read the terms again on the publisher's page and keep a copy.
2. Compare the publisher's hash, then record the SHA-256. NIST gives SHA-1 and DFIR Madness gives MD5. Both find a damaged download, but are weak against deliberate changes.
3. Write the known answers **before** running any tool.
4. Scan for malware, but do not let the antivirus delete anything: the Szechuan disks contain a real attack tool. Never start programs from an image.

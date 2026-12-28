# Case image key

A list of full disk and phone images for testing forensic tools, with what is known to be true about each one.

**There are no images here.** They are large, and most may not be passed on. Each entry links to the publisher and gives the hashes.

This adds to tests on synthetic data and does not replace them.

> **This repository is public. Never add anything from your own or anyone else's device**, not even file names or totals.
> Only published images, and test machines set up for this purpose, belong here.

## Files

| File | What it is |
|---|---|
| `datasets/DS-003.json` | NIST Data Leakage Case: 292 answers, 3 of them disputed |
| `datasets/DS-004.json` | The Stolen Szechuan Sauce: 49 answers, 2 disputed and 2 withdrawn |
| `dataset.schema.json` | JSON Schema for these files. `key_format` 2 adds `stored_utc`, `approximate` and times without seconds |
| `public-images.md` | Images looked at so far, and what answers exist |

DS-001 and DS-002 are used in the Corrobora-Verify project, so the numbers here start at DS-003.

**Nothing here has been checked against an image yet.** The answers were copied from what the publishers wrote.

## Rules

1. **No hash, no use.** `sha256` is `null` until the file has been downloaded, compared with the publisher's hash, and hashed. Hash it again before each test.
2. **An answer never comes from the tool being tested.** Two tools agreeing is not proof.
3. **Write the answer before running the tool.**
4. **Correct mistakes openly.** Mark a wrong answer `withdrawn`, say why, and add a new one. Never change an answer to make a tool pass.
5. **What is not listed is unknown, not wrong.** Look into an extra finding, but do not count it as an error.
6. **Disputed answers are not tested.** List them as not tested.
7. **Never sign in** to an account, or download cloud data, with details found in an image. Leave passwords and password hashes out of the key.

## Known answers

Each answer in `expected` is one fact.

| Field | Meaning |
|---|---|
| `id` | Never reused |
| `question` | Question number in the publisher's answer sheet |
| `image` | Which of the `images` it is about |
| `artifact` | Where it should be visible |
| `statement` | The fact in plain words |
| `values` | The same fact as data, for a program to compare |
| `time` | The time as printed, the offset it was read with, and the UTC time worked out from those. `stored_utc` is there when the computer's clock was wrong: **compare a tool with `stored_utc`, not `utc`**. `approximate` marks a rough time |
| `status` | `established`, `disputed` or `withdrawn` |
| `note` | Doubts and warnings. Always given if the status is not `established` |

`expected_from` says where the answers come from. An answer from somewhere else has its own `from`.

| `basis` | How good it is |
|---|---|
| `action-log` | Written down while it was done. Shows what was done, not what the system stored |
| `publisher-answer` | Written by the people who made the image. Can contain mistakes |
| `evidence-read` | Read by hand from the raw data. Shows what is stored, not why |

`established` means the source says so and nothing found so far contradicts it. It does not mean it was checked in the image.

Read `time_notes`, `not_included` and `limits` before using a dataset.

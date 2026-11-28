# Validation record — 28 November 2026

## Source and local validation

- Contract: `contracts/changelog_truth.py`; GenVM lint, semantic storage validation and schema extraction passed.
- Native SDK tests: **31 passed**. Real SDK storage with mocked GitHub/LLM I/O and explicit independent validator-function execution; these are not distributed consensus tests.
- Test SDK artifact bundle pinned to `v0.2.16`; Python 3.12, genlayer-test 0.20.4, genvm-linter 0.11.0.
- Contract file SHA-256: `a02261708b963423ab4ebfccb6a58914059d5c23a5abf0e9a4315b435897d351`.
- [GitHub CI for final contract source](https://github.com/ANZA24k/ChangelogTruth/actions/runs/46124804757): passed (31 tests and GenVM checks).
- Source commit: `66e52aec337fe00cc068de99fd5b68479ef56575`. Direct `gen_getContractCode` RPC returned 15,615 bytes matching the repository contract byte-for-byte and matching the SHA-256 above. The explorer Code tab may show the initial deployment source; use the RPC result to verify current code after upgrades.

## Live Studio deployment

Network: GenLayer Studio / Studionet development environment. Normal (Full Consensus) mode; Simulation Mode unchecked. Built-in Studio account: `0xcD72fA5B6A496d84B4A10bCFF31D3B7c12346a9e`.

**Contract:** [0x57A928Dc01ad64dE295fD6E50314e6731eC59f7C](https://explorer-studio.genlayer.com/address/0x57A928Dc01ad64dE295fD6E50314e6731eC59f7C)

**Release ID:** `3310bf6cf4f283a0d445917e35c38770dd5c17a8d07b747e8f8c705f94fd8809`

The public fixture compares base `9e0c3fb512a6d207395b17b49d6b6c628aa3384b` with head `c29ce588543b3dfced9a82c180654b3afe08a01e`, adding subtraction to a deliberately small calculator API. This is a real GitHub comparison and a live consensus exercise, not a third-party software audit.

| Action | Observed transaction hash | Result |
| --- | --- | --- |
| Deploy | `0x35fdef8fe575cf10a2044a27ebf9cacd119de37d27e5171705bb6ed7d5e7f420` | Finalized; contract created |
| Lock policy | `0xfd65337efc091ddec643594af6930925d938445af2de1e5653b53f797609fac0` | Finalized; LOCKED receipt |
| Submit evidence | `0x6f4b374d8061eb367deb9c41660dc1b2ed64eca0475a40e6ddacd310ede17fb7` | Finalized; SUBMITTED receipt |
| Initial audit | `0xbda1717de089d5fae8cc3f41421184984fdaeb6c79e0e58e00785460bb5bb734` | Majority disagree / undetermined; no verdict committed |
| Response normalization audit | `0x93179d79cba20b39f7373d38d6ac0b7a4bdfe813d3d6dfb7527408823fe6aa9e` | Majority disagree / undetermined; no verdict committed |
| Explicit schema audit | `0xf18ba7ec55eff1395b73285ccc74c3a91c50308d96d1caef2cf9fa7af0794e0f` | Finalized; ACCURATE stored, round 1 |
| Challenge | `0xeafbf02525a40c6a5c199c78a94dd8e0ddc9a46d6f54ffe8b21448d2930fbd85` | Finalized; DISPUTED receipt |
| Challenged re-review | `0x63a368f091605904882fa3217479adc4e45bfaff97e6cec43718f8250b198568` | Finalized; ACCURATE stored, round 2 |

Studio code updates during validation: `0x980671f42dac34f10333a58d37a5d8855e8bb8bc0c3dda867fb7ae8f54d7c35a` and `0x6f17e4c13237ca4b2746ee22859a4cd612af738c9850988d6d29664e830e3c56`. The address and locked policy/evidence persisted. The final source supports provider JSON objects, raw JSON strings and fenced JSON; strict semantic/quote validation remains enforced. The prompt includes an explicit complete checklist layout. Diagnostic logs expose public audit responses and stable decision comparisons.

The authoritative comparison hash is `0275b0d045b4789b21ad4836eaa7e78c9bf4580436522ce7e674dd16e46a2981`. Locked policy hash: `34f3d196327f05bbe9c4933c1a68f81856773aaae6b1ec5bf30df86a700a168b`. Submitted evidence hash: `7b270ad649e7dda80688ade9781b53ee75c3363947b149da5e0d347a4cbe4ec7`.

## Reproduce and verify

`fixtures/live/policy.json` and `evidence.json` contain the exact locked input. `fixtures/live/receipts.json` contains public view results, exported after consensus and checked locally. Run:

```sh
python scripts/verify_receipts.py fixtures/live/receipts.json
```

The verifier checks receipt hashes, monotonic sequence, every previous release link and decision hashes. These exports do not independently prove chain inclusion: inspect the contract's finalized state and transaction history through the explorer/Studio as well.

A transaction may display FINALIZED and execution SUCCESS even when consensus history says Undetermined / Majority Disagree. Only the stored release state and appended receipt establish an accepted contract verdict. The unsuccessful attempts above are retained as validation evidence rather than presented as successful audits.

## Final observed state

`get_release` returned REVIEWED, ACCURATE, round 2. All five receipt hashes, release links and decision hashes verified. Final receipt head: `4ad0ed1e6b3b2c9f7031196c99258667991a03a57b3ad59d8b6b815674f1a785`. `fixtures/live/release.json` is the exported final record.

Public evidence:

- [Initial accepted assessment](https://explorer-studio.genlayer.com/tx/0xf18ba7ec55eff1395b73285ccc74c3a91c50308d96d1caef2cf9fa7af0794e0f)
- [Challenge](https://explorer-studio.genlayer.com/tx/0xeafbf02525a40c6a5c199c78a94dd8e0ddc9a46d6f54ffe8b21448d2930fbd85)
- [Accepted re-review](https://explorer-studio.genlayer.com/tx/0x63a368f091605904882fa3217479adc4e45bfaff97e6cec43718f8250b198568)

Studio/explorer may label method calls as '(constructor)' in its transaction list; the transaction inputs and application receipts identify the actual methods. This is an explorer presentation limitation.

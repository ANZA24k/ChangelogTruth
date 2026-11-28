# ChangelogTruth

**Software release notes, checked against the code they describe.**

[Deployed contract](https://explorer-studio.genlayer.com/address/0x57A928Dc01ad64dE295fD6E50314e6731eC59f7C) · [Live verification](docs/VALIDATION.md) · [Submission notes](docs/SUBMISSION.md)

31 tests pass. Live full-consensus assessment and challenged re-review both stored ACCURATE; five hash-linked receipts verified. See the validation record for scope, unsuccessful earlier attempts and exact deployed source hash.

ChangelogTruth is a standalone GenLayer Intelligent Contract for release transparency. A publisher locks exact release notes, claim excerpts, release requirements, full base/head commit IDs, and a SHA-256 commitment to a normalized GitHub comparison. Anyone can trigger assessment; independent GenLayer validators fetch the same authoritative comparison and independently inspect the code. Deterministic logic derives an outcome and appends a hash-linked receipt.

This solves a trust problem between publishers, maintainers and downstream users: release notes can advertise unsupported functionality or omit compatibility-breaking changes. A single off-chain chatbot response gives no immutable input commitment or independent consensus over its findings.

## Outcomes

| Outcome | Rule |
| --- | --- |
| ACCURATE | All locked claims supported, all requirements met, no material omissions or undisclosed breaking changes, within the submitted range. |
| PARTIAL | No contradicted claims, but unmet requirements or material nonbreaking omissions. |
| MISLEADING | A contradicted claim or a material breaking change omitted/misrepresented in the notes. |
| INCONCLUSIVE | Unverified sources, incomplete context, unknown checklist items or invalid model output. |

Contradictions and proven omitted breaking changes take precedence over unknown items; a proven finding remains meaningful even when another claim is unresolved. Failed network consensus reverts or remains undetermined; it is **not** an on-chain INCONCLUSIVE receipt.

## Use

1. Install Python 3.12 and development dependencies in a virtual environment.
2. Run `python -m pytest -q` and `genvm-lint check contracts/changelog_truth.py`.
3. Prepare small public repository evidence with `scripts/prepare.py` (see [Evidence](docs/EVIDENCE.md)).
4. Load `contracts/changelog_truth.py` into [GenLayer Studio](https://studio.genlayer.com), deploy with its inbuilt account, and use `lock_release(policy_json)`.
5. Obtain the release ID from the transaction result, then call `submit_evidence(release_id, evidence_json)` as its owner.
6. Call `assess(release_id)`. Read `get_release`, `receipt_count`, and `get_receipt`.
7. An interested reviewer may call `challenge(release_id, reason)`, followed by `assess`. At most three total assessment rounds. Prior findings remain available in receipts.

Strings passed to methods contain JSON text, not objects. There is no constructor argument, token, escrow, administrative override or external signer service. This repository deliberately ships a reusable contract, not a separate web application.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -q
genvm-lint check contracts/changelog_truth.py
```

## Consensus and integrity

`gl.vm.run_nondet_unsafe` executes a leader and custom validator. Each validator independently retrieves the commit-pinned GitHub comparison and any pinned repository artifacts, validates their hashes, reruns semantic auditing, validates every quotation, and compares the full claim/requirement status vector plus breaking-change and omission path sets. Free-text reasoning need not be byte-identical. Validators reject source disagreement and forged stable decisions. Valid quotations establish provenance, not semantic truth; semantic grounding is independently judged by validators.

Policies and evidence cannot be edited. Each receipt binds the policy hash, prior release receipt hash, actor, event, global sequence and decision/evidence hashes. There is no receipt deletion method. `get_release` reports the latest state; consumers should consult the full release-linked history and network finality before relying on it.

## Scope and limits

Only public GitHub repositories and small linear ancestor-to-descendant ranges are supported. Fewer than 100 commits and 100 files, <=28 KB normalized comparison, <=48 KB submitted JSON, <=6 repository artifacts of <=6 KB each. Missing/binary patches, pure renames without a patch, divergent ranges and patch count mismatches fail closed. Full commit IDs and exact file hashes are mandatory. Arbitrary URLs and private credentials are never accepted.

GitHub supplies patch context, not the whole repository or a test execution environment. ACCURATE is a scoped release-transparency assessment, not a certification of correctness, security, performance, full source coverage, or successful tests. A committed test report is evidence of a published report only. Issue records must be archived as files at the pinned head; live mutable issue endpoints are intentionally excluded. Hashes cannot establish the honesty of a publisher's report. See [Security](SECURITY.md).

## Documentation

- [Contract design and state machine](docs/ARCHITECTURE.md)
- [Evidence format and preparation](docs/EVIDENCE.md)
- [Deployment and verification](docs/DEPLOYMENT.md)
- [Submission notes](docs/SUBMISSION.md)
- [Validation record](docs/VALIDATION.md)

Official references: [Equivalence Principle](https://docs.genlayer.com/developers/intelligent-contracts/equivalence-principle), [Storage](https://docs.genlayer.com/developers/intelligent-contracts/features/storage), [Web access](https://docs.genlayer.com/developers/intelligent-contracts/features/web-access), [GenVM linter](https://docs.genlayer.com/api-references/genvm-linter). The runner dependency is pinned in the contract header for Studio compatibility. Native tests pin the compatible v0.2.16 SDK bundle. Studio permits deployer code upgrades; consult the deployed source hash and history in the validation record.

# Evidence

Prepare a public, linear commit range using full lowercase 40-character Git SHAs:

```sh
python scripts/prepare.py --repository OWNER/REPO --base BASE_SHA --head HEAD_SHA \
  --notes release-notes.txt --claims claims.json --requirements requirements.json --out prepared
```

`claims.json` and `requirements.json` contain nonempty arrays of distinct strings (max 12 each). Each claim must be an exact excerpt of `release-notes.txt`. Assessors additionally review the full notes and entire comparison for omissions, so a publisher cannot hide misleading notes simply by excluding their claims from the checklist.

The tool generates `policy.json` and `evidence.json`. Policy fields: repository, base, head, notes, claims, requirements, comparison_hash. The comparison commitment hashes canonical normalized GitHub comparison data: repository, base, head, files sorted by path. Each file contains path, previous_path, status, sha, patch, additions and deletions. Stable source metadata is excluded from the hash only when irrelevant to the committed code evidence (for example, author avatar URLs).

Evidence fields: comparison and artifacts. Optional artifacts have kind (`issue`, `test`, `context`), path, commit (must equal head), body, sha256. Body is exact UTF-8 text; sha256 hashes its bytes, including any final newline. Artifacts must exist at that path in the pinned repository head; the contract re-fetches and hashes the raw bytes. Mutable issue records should first be archived in the repository. Test reports are publisher claims, not independent CI attestations.

Preparation downloads public GitHub API data but does not write to the blockchain. The contract repeats the checks independently on each validator. A missing or changed response produces INCONCLUSIVE rather than trusting the prepared local snapshot.

All object commitments use `json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)` followed by SHA-256 of UTF-8. Floats are not used by the evidence schema; nonfinite values and duplicate keys are rejected. Receipt hash verification removes `hash` before hashing the receipt object.

The `fixtures/product` history is a deliberately small calculator release used for live end-to-end verification. It is not a third-party product audit. Synthetic adversarial fixtures are generated in `tests/test_contract.py` and are clearly separated from network receipts.

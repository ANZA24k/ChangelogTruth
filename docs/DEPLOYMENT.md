# Deployment

Use Python 3.12 for validation. The contract header pins a Studio-compatible GenVM runner. `genvm-lint check contracts/changelog_truth.py` validates schema and storage types but does not execute distributed consensus.

In https://studio.genlayer.com/contracts create/import `changelog_truth.py`, paste the exact contract file, and run it with the built-in Studio account. No MetaMask installation, private key export or external funded wallet is required. There are no constructor arguments. Keep the deployment transaction hash and contract address and confirm execution success before calling methods.

Call `lock_release` with the JSON string from a prepared policy. Its result is a 64-character release ID. It can also be recomputed off-chain from canonical `{owner,policy,version}` using the exact sender string returned by Studio. Use `submit_evidence` from that same account; call `assess`, wait for finality and inspect the newest ASSESSED receipt's decision/reason. INCONCLUSIVE is an honest outcome when data or model output cannot be verified. Challenge with a concrete source-grounded reason if a further review is appropriate.

Inspect `get_release(release_id)`, `receipt_count()` and `get_receipt(index)`. A transaction's accepted/finalized status alone does not prove semantic success: inspect its execution result and stored decision. Network finality, availability and validator/provider configuration are environment dependent.

Deployment details and observed transactions are recorded in VALIDATION.md once verified. Do not reuse an address from another project or invent an explorer URL. This is a standalone Intelligent Contracts submission; hosting a website is not required for its contract workflow.

The test harness explicitly pins the compatible `v0.2.16` SDK artifact bundle; it does not follow latest pre-release download URLs. Native direct-mode tests use actual SDK storage and mocked external I/O. The pinned SDK exposes `run_nondet_unsafe` separately, so tests route that function through the official direct-mode captured leader/validator harness. They do not simulate network consensus or finality.

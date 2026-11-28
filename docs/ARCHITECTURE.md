# Architecture

The only persistent fields are `TreeMap[str,str] releases` and `DynArray[str] receipts`. Records store canonical JSON for stable serialization, easy off-chain auditing and minimal storage-type surface.

```mermaid
stateDiagram-v2
    [*] --> LOCKED: lock_release
    LOCKED --> SUBMITTED: owner submits evidence
    SUBMITTED --> REVIEWED: assess
    REVIEWED --> DISPUTED: challenge, round < 3
    DISPUTED --> REVIEWED: assess
```

A release ID hashes version, owner and the complete policy. Duplicate locking is rejected for that owner and policy. Different owners may review the same public release without pretending to own the source repository: sender identity proves who requested the assessment only.

Each assessment performs one authoritative comparison request and up to six artifact requests per node, followed by one LLM audit. No contract-level automatic retries occur. Three successful assessment rounds maximum bound a release's review lifecycle. Network rotations/finality are protocol responsibilities. Failed consensus does not commit a receipt or consume a round.

The leader returns canonical JSON. The validator independently repeats retrieval and evaluation, validates both assessments, derives both outcomes, and requires identical stable decision signatures. A valid source citation is necessary but not sufficient. Free-text summaries/reasons can differ. Finding path sets and full checklist status vectors must agree, so disagreement cannot hide behind the same overall verdict.

Every mutation appends a receipt. Each release maintains its own hash chain; the global receipt sequence makes receipts addressable. No wall clock is trusted. Challenges retain the prior outcome and append an allegation; only a subsequent consensus assessment may alter the outcome. The UI/client should show DISPUTED as unresolved even while the prior outcome remains recorded.

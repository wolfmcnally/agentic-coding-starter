# Test-governance reports

Keep the recipient's frozen baseline immutable. Its append-only audit ledger records dispositions, admissions, modifications, repairs, retirements and reassessments. Pending baseline proofs remain active. Replay must reproduce the live inventory. Follow each replacement and essential support to a current keeper. Modification events reference one-based fresh observations. The applicable review lane judges their relevance.

The witness ledger records the proof ids, defect, command, expected diagnostic, planted paths, digests of the planted bytes and failing output, observation date and, where applicable, the precise claim and revision. Only `./bin/test-governance witness finish` appends an observation, including when `admit` drives it. The planted files are restored. A reusable text replacement in `tests/proof-plants.json` can travel with the test. Each recipient observes its own result.

Keep full witness output under ignored `.kickoff/witness/captures/`, native verification receipts under `.kickoff/verification/retained-artifacts/` and local timings under `.kickoff/test-timing/`. The history report includes dated counts and the actual state of any authorized mutation survey. Preserve partial and unmeasured results explicitly.

Regenerate these records from the destination. Never copy local selections, pins, exceptions, receipts, timings, risk applicability, survivors or decisions into another project.

Run the inventory and history checks together.

```bash
./bin/test-governance validate
```

Read the local estate report.

```bash
./bin/test-governance report
```

Check current totals, pending reviews, unwitnessed baseline proofs, measured profiles and affected retirement chains.

```bash
./bin/test-governance reassess
```

At an authorized [family comparison](../../policies/test-suite-governance.md#compare-a-family-offline), use the member's `verification` object as probe evidence. A local validation cannot certify other members or prove that a particular obligation ran. Read the candidate-bound receipt for that.

Routine vital and changed lanes never replace the full handoff gate. The frozen reset summary remains a historical snapshot; use `reassess` for current totals and for the count of proofs that still have no receipt.

A witness plants its defect in the live tree. While one is pending, `validate` refuses, so neither the commit hook nor the full gate can pass a planted defect; `./bin/test-governance witness abort` restores an interrupted run. To witness a proof of the governance manager itself, run the command from an untouched copy of the manager and its imported modules, including test_runner and verification with `--root` pointing here, so the planted defect cannot change how the observation is made. When challenging test_runner itself, run pytest through the repository interpreter under the untouched observer rather than through the runner being challenged; otherwise a planted exit-status defect can mask the expected failure.

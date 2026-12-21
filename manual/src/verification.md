# Experimental Verification

Formal verification is experimental and off by default. Starter and newly stamped projects run their ordinary checks without installing or running a verifier. Use this workflow only after an explicit project decision to opt in. The example below is a disposable exercise, not an adoption step.

An encoder and decoder can agree with each other and still send the wrong bytes. Before removing a test, find out exactly what the stronger check can detect. This walkthrough uses a two-digit base-four codec. It checks all sixteen four-bit inputs against the actual source. No external verifier is required.

## Run the example

After [setting up Starter](getting_started.md), run the example from the checkout root.

```bash
./bin/python tests/fixtures/verification/example.py
```

The command prints the complete, validated example with local tool hashes, the claim and its test families, and the input and output of an offline family comparison. It creates a disposable project under ignored local storage and removes it on exit.

Read the claim alongside the result.

| Claim field | Meaning in this run |
|---|---|
| `id` | `word.inverse` identifies the promise across revisions. |
| `selector` | `native verify codec` runs the check through `./bin/test`. |
| `obligation` | `decode_encode` identifies the checker's actual operation. |
| `subject` | The checker calls both functions in the implementation. |
| `method` and `bounds` | Exhaustive enumeration of integers 0 through 15. |
| `assumptions` | The pinned Python interpreter supplies the declared semantics. |
| `exclusions` | Exact spelling, malformed text and the installed artifact still need separate evidence. |

The fixture builds a synthetic history. Admission runs the focused command, drops a digit while decoding, observes the inverse fail at 1, restores the source and runs the command again. The real checker in `tests/fixtures/verification/check_codec.py` imports the codec and tries every integer from 0 through 15. Look for `VERIFICATION exhausted word.inverse` and the separate pytest summary on the full run. Exhaustion here covers exactly those inputs. It establishes no theorem about other widths, arbitrary strings or an installed package.

The comparison first reports `aligned`. With the same target and no observation it reports `unknown`. In a real audit, start with the family's independently reviewed requirements. Generating expected values from the very report you intend to audit would hide drift.

## Decide which checks to keep

| Old scenario | Decision for this example |
|---|---|
| A few encode/decode samples through the same functions | Eligible for consolidation when the exhaustive check preserves every input, lane and useful failure detail. |
| Encoding 1 must produce `01` | Keep. Change both digit tables from `0123` to `0321` and every round trip still passes, but 1 becomes `03`. |
| Reject a truncated code | Keep. The checker sends only encoder output to the decoder. |
| Call the installed package | Keep when the source check leaves packaging or runtime correspondence open. |

Run the executable counterexample and replay exercises from Starter.

```bash
./bin/test tests/test_verification.py -q
```

A sample for 1 first moves into a table. The table then gives way to the exhaustive check. Change the domain to 2 through 15 and the checker can still report success. Governance names both retirements and the changed specification. Restore coverage and append the assessments for the table and the original sample. The old evidence stays in place.

## Opt in for a project

1. Agree on a precise contract and its cheapest credible evidence. Inspect shared definitions and the versioned candidates in `policies/build-gates.md`. Qualify the actual tools on relevant platforms before asking the governing owner to adopt a combination. A project can continue using ordinary tests alone.
2. Pin the owner's immutable decision, local lock and active inputs. Declare the claim, checker obligation, subject, bounds, assumptions, exclusions and trusted operations. Use the adapter and evidence contract in `policies/test-suite-governance.md`. A proof of translated code relies on the translation. A model needs independent evidence that it describes the implementation.
3. Exercise a real defect and an inconclusive run. Use `admit` for one claim, or witness each changed claim before authoring a shared selector. Inspect the result receipt under `.kickoff/verification/retained-artifacts/`. Its filename is the digest printed by the supervisor. The probe report describes the tools, while the receipt shows what actually ran.
4. Compare each candidate retirement against the retained checks. Record primary and supporting proof ids. Run `./bin/test-governance reassess` after changes to see which scenarios still depend on each keeper. Resolve gaps through an append-only decision or a newly admitted check.
5. At an authorized upgrade, compare current member reports with the proposed target offline. Check for missing obligations and changed assumptions even if every build passed. Keep a rollback target and qualify the combination before promotion.

| Comparison state | What to do |
|---|---|
| `aligned` | Check the actual run receipts for the guarantee you need. |
| `approved-exception` | Confirm compensating checks and the review date. |
| `pending-migration` | Qualify the target. An older pinned checkout can still pass locally. |
| `unauthorized-drift` | Resolve the named mismatch, conflicting authority or due exception before promotion. |
| `unknown` | Obtain fresh evidence from the owner. |

The example exercises local mechanics. Each project owns its own adapter, adoption decision and evidence. See the [command reference](tools.md) for the ordinary gates.

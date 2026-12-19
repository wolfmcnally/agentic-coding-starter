# Kickoff — Primary planning, implementation and advice

Use only for a frozen primary run. Check the receipt, current custody, review lane and `required_initial_role_operations` in `run.json` before acting. Read and apply the [scope and simplicity duties](../../../policies/four-canonical-agents.md#scope-and-simplicity-duties). You own planning, coding and acceptance. Never register a planner or coder for inline work. Read [recovery.md](recovery.md) before any refusal, operator decision, follow-up or resume.

## Steps 3–4 · Plan

Use [Judging a proof](../../../policies/test-suite-governance.md#judging-a-proof) for consequential guarantees. For [verification claims](../../../policies/test-suite-governance.md#verification-claims), resolve the governing profile before proposing tools. During implementation challenge the specification, witness the actual obligation and revisit affected retirements.

For initial full and light review, keep the `orchestration.planning` span. Read the phase and its authorities. Settle consequential choices with the operator and write a coherent plan with concrete falsifiers. Capture it with the pinned `capture-plan --run-dir <run> --plan <artifact>` and run `./bin/check-plan-concreteness --plan <artifact>`. Preserve prior reviewed plans in order with `--prior-plan` on revisions. Correct refusals before review.

Obtain independent plan advice for full review. Light review skips that advice. An eligible operator-invoked one-shot skips both steps and uses the phase as its specification. For continuations follow the approved route in recovery. The evidence lane never selects review stages.

## Steps 5–6 · Implement

Close planning if opened and enter `orchestration.implementation`. Implement within scope, retain the shared research budget, capture the actual change and run focused falsifying checks. Resolve failures before critique. Obtain independent code advice for every initial implementation and whenever the route requires it. Ask the critic to check actual lane fit. If the work no longer qualifies, follow [review-lane escalation](../../../policies/review-lanes.md#the-critic-guards-the-lane). The primary assesses scope and escalates on the facts.

## At each required review

Read [dispatch.md](dispatch.md) before each attempt. Register the receipt’s reviewer or critic in an independent context. Supply the artifact and requirements without a self-assessment. Freeze the candidate including tests through return. Use the pinned advisory schema and launch accounting. Follow the [external Neon procedure](../../../policies/orchestration-evidence.md#external-antigravity-advice) for that frozen route, including exact reply ingestion with --input. Otherwise use the watcher unless the operator explicitly directs the supported alternative. Use the pinned `ingest-findings --run-dir <run> --kind <plan|code> --artifact <report> --candidate <dispatch-product-id> --review-span-id <intelligence-span-id>`. A moved candidate invalidates the dispatch. Keep observations and failed attempts.

One comprehensive pass is normal. A second requires `register-role-attempt --cause <concrete reason>` before launch. The limit spans failures and continuations. Only the [single-use operator exception](../../../policies/orchestration-evidence.md#single-use-owner-exception) permits an additional code review. Advice has no veto. Inspect the complete result, assess each correction and retest it without automatically repeating review.

## Decide before acceptance

Keep plan and code advice. Supply `delta_assessment`, `requirements_checked` and `dispositions` to the pinned `accept-primary --run-dir <run> --input <file>`. Each material finding (critical, high or medium) needs `finding` (`report_id:id`), `action` (adopt, decline or defer), `reason` and `verification`. Give the rationale and name the verification for each adoption. The decision binds the current product and report digest. Refresh it after changes. Read [acceptance.md](acceptance.md) and proceed to the shared gates.

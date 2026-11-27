# Shared evaluation outline

Separate deterministic workflow behavior from probabilistic answer quality.

## Case groups

- Normal requests with known supporting passages.
- Unsupported or ambiguous questions.
- Missing, conflicting, stale, or access-restricted evidence.
- Malformed tool arguments and unavailable services.
- Repeated actions, restart, rejection, and budget exhaustion.
- Instructions embedded inside untrusted source documents.

## Experiment record

Record dataset/corpus version, prompt/model identity, framework/integration versions, run identity, outcome, trace reference, and missing metrics. Hold out final assessment cases from prompt development.

## Report structure

Present case and category outcomes, quality rubric judgments, operational failures, available cost, and latency. Explain judge disagreement and uncertainty. Choose numeric thresholds only after collecting a baseline and before assessing candidate changes.

Chapter-specific [cases and rubrics](../ROADMAP.md) refine this plan. No runner or automated evaluation is included yet.

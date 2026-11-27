# Interface outline

## Operations to design

| Operation | Request concept | Result concept |
| --- | --- | --- |
| Submit job | Question, corpus identity, access scope, budget | Job identity and initial status |
| Inspect job | Job identity and caller context | Progress, current status, pending decision |
| Read result | Authorized job identity | Supported claims, citations, unresolved questions, stop reason |
| Review action | Job/action revision, reviewer identity, decision | Accepted decision or explicit rejection |
| Cancel job | Authorized job identity | Cancellation state and any completed work |

## Contract questions

Define valid statuses, authorization, idempotency for submission and approval, pagination/streaming where necessary, restart behavior, and retention. Distinguish application job identity, remote task identity, and telemetry trace identity.

This is a semantic interface plan; routes and request schemas are deferred to implementation.

# Capstone — Company and Industry Research Assistant

Status: project outline. No service or runtime code is implemented.

## Purpose

Answer a company or industry question using a bounded synthetic corpus. Produce supported claims, document citations, uncertainty, completion status, and a clear explanation of incomplete work.

## Required design

- Route requests and retrieve evidence through the planned LlamaIndex/Qdrant path.
- Compare a single-agent baseline with any specialist design.
- Retain durable job state and recover without duplicate simulated actions.
- Bind human approval to a designated action before execution.
- Enforce task limits and record stop reasons.
- Inspect Langfuse traces and evaluate ordinary and failure cases.
- Specify job submission, status, and result interfaces for a future FastAPI service.

## Study artifacts

- [Project brief](project-brief.md)
- [Interface outline](interface-outline.md)
- [Evaluation plan](evaluation-plan.md)
- [Final report outline](report-outline.md)

Advanced extension: a separately running A2A specialist. Optional extensions: report viewer, SDK comparison, local embeddings, and object-storage artifacts.

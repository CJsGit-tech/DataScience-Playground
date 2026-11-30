# Chapter 00 · Langfuse Monitoring and SDK Smoke Tests

We’re building a company and industry research assistant. This chapter builds its monitoring foundation in Langfuse. We use one fictional company profile and the same one-sentence summary request across LangGraph, OpenAI Agents SDK, and Claude Agent SDK.

## What you’ll learn

- Map the Langfuse services and configure application connections.
- Plan one monitored run per runtime using the same summary task.
- Compare trace coverage and define how to find a controlled failure.

## Start here

1. [Watch the Chapter 00 introduction](video/glass-cut/chapter-00-introduction.mp4) (1:48).
2. [Read the syllabus](docs/syllabus.md) and follow the eight steps.
3. [Build the project with the hands-on guide](docs/hands-on-guide.html), using `src/template` or `src/practice`.
4. [Review the lab cases](docs/lab.md) and record live trace evidence.

## Chapter folders

- [docs/](docs/syllabus.md) — syllabus, lessons, lab, exercises, and references.
- [video/](video/) — final introduction.
- [src/](src/README.md) — Docker Compose and application code as the chapter is implemented.

**Current stage:** reference implementation and hands-on guide available. `src/fullcode` contains the project; `template` and `practice` contain matching empty files. Live provider execution and stored trace evidence remain pending. The implementation checkpoint is to find a Langfuse trace from each runtime, identify a controlled failure, and record coverage.

[Course roadmap](../ROADMAP.md) · [Next chapter](../Chapters-01-Prompt-Chaining/README.md)

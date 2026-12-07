# Chapter 00 · Monitoring Your Agent

Use Chapter 00 to learn how to verify that an agent run reached Langfuse and find a failure in its trace. The course builds on this foundation toward a company and industry research assistant. [AgenticDesignPatterns About page](https://chatgpt.com/space/page_6b13ba00ed4c81919296ce373acefe90)

## In scope

- Build the new hands-on course in `agentic-design-patterns-coding`. Use `agentic-design-patterns` as the source of examples. Draw on its [syllabus](syllabus.md), [Python reference](../src/fullcode/README.md), [hands-on guide](hands-on-guide.html), and [lab](lab.md) when designing the new lessons.
- Use one fictional company and the same one-sentence summary task across LangGraph, OpenAI Agents SDK, and Claude Agent SDK. Compare what each runtime records in Langfuse.
- Follow the About page workflow: define behavior, sketch the architecture, choose how to use the SDKs, plan the features and tests, review CI and test results, and document what we learned.
- Carry the About page’s testing approach into the chapter plan. Use fixed inputs and stubs for offline checks on each pull request. Use a separate job for credentialed smoke tests and relevant model evaluations, with test results and Langfuse trace references for review.

## First session

1. Set up Docker Compose in the new Chapter 00 workspace using the reference as a guide. Start Langfuse and check that its services are ready.
2. Create the local admin account, organization, and Chapter 00 project. Generate project API keys and configure them in the local `.env` file.
3. Configure the OpenAI model used by the new LangGraph smoke test and run the Aster Devices summary from the coding workspace.
4. Open the trace in the Chapter 00 project. Verify receipt by trace ID and look for the root run and the observation that wraps the SDK call. [Python reference setup and verification](../src/fullcode/README.md)

The first session is complete when the answer gives a one-sentence summary grounded in the fixture and both observations are stored in Langfuse.

## Later sessions

1. Show the same exercise with the OpenAI Agents SDK. Compare its stored observations with the LangGraph run.
2. Show the exercise with the Claude Agent SDK. Record the model and runtime for each run, then compare captured, missing, and unsupported fields.
3. Use the lab to check a normal run, pending trace receipt, and a controlled application failure. Review the offline tests and live evidence with Codex, then write down what each check tells us. [Chapter 00 lab](lab.md)

## Proposed handoff to Chapter 01

Carry forward the trace receipt checklist and the summary grounding criteria. Use them to check each stage of the first prompt chain. [Chapter 01 outline](../../Chapters-01-Prompt-Chaining/README.md)

## Coding course structure

Use [Agentic Design Patterns Coding](../../../agentic-design-patterns-coding/README.md) as the home for the new chapter guides, runnable code, and tests. Link to the source material from each guide. Start with Chapter 00, add Chapter 01 when we start prompt chaining, then build toward the capstone using the [course roadmap](../../ROADMAP.md).

```text
agentic-design-patterns-coding/
├── README.md                              Course entry point and chapter index
└── chapters/
    └── 00-monitoring-your-agent/
        ├── README.md                      Session steps, architecture, and reference links
        ├── trace-checklist.md             What to inspect and record for each runtime
        ├── compose.yaml                   Local Langfuse services
        ├── .env.example                   Configuration placeholders
        ├── pyproject.toml                 Chapter dependencies and entry point
        ├── fixtures/                      Synthetic company profile
        ├── src/                           Smoke tests and trace receipt code
        └── tests/                         Offline checks with stub responses
```

Each chapter README should cover what we will build, how the parts fit, which SDK we will use, what to implement and test, and what the results taught us. Start with LangGraph for the company research workflow. Use OpenAI Agents SDK and Claude Agent SDK when a comparison serves the lesson. Introduce FastAPI and FastMCP when a chapter needs them.

## Build order

1. Set up the course index and Chapter 00 guide in the coding workspace. Link each lesson to the source examples it draws on.
2. Build the Langfuse setup, fixture, LangGraph smoke test, and offline tests inside the new chapter. Check Compose configuration and the offline suite from that directory, then verify the live trace in the local project.
3. Add the OpenAI Agents SDK example, then the Claude Agent SDK example. Use the same fixture and project so we can compare their traces.
4. Run offline tests in pull request CI. Use a separate credentialed job for live smoke tests and attach the results and trace references. Keep local credentials and raw run evidence out of Git.

# Agentic Design Patterns Coding

Work through agentic design patterns with Codex and build toward a company and industry research assistant.

## Course Structure

Start with [Chapter 00 · Monitoring Your Agent](chapters/00-monitoring-your-agent/README.md). Set up Langfuse, verify a LangGraph trace, then compare it with traces from the OpenAI Agents SDK and Claude Agent SDK.

This directory contains the lessons, runnable code, and tests we build with Codex. The [source course roadmap](../agentic-design-patterns/ROADMAP.md) provides examples for the chapters ahead.

```
agentic-design-patterns-coding/
├── Foundation
│   └── 00 Langfuse Monitoring and SDK Smoke Tests
│       Trace a first run in LangGraph and both agent SDKs.
├── Fundamental Patterns
│   ├── 01 Prompt Chaining
│   │   Split a research request into steps that pass structured results.
│   ├── 02 Routing
│   │   Send each request to the right research workflow.
│   ├── 03 Parallelization
│   │   Gather evidence in parallel and merge the results.
│   ├── 04 Reflection
│   │   Review a draft against the evidence and revise it.
│   ├── 05 Tool Use
│   │   Validate and run research tool calls.
│   ├── 06 Planning
│   │   Turn a question into a plan and replan when a step fails.
│   └── 07 Multi-Agent
│       Coordinate specialist agents and hand off work.
├── Memory, Adaptation, and Context
│   ├── 08 Memory Management
│   │   Save conversation history and resume from checkpoints.
│   ├── 09 Learning and Adaptation
│   │   Use feedback to test and version prompt changes.
│   ├── 10 Model Context Protocol (MCP)
│   │   Expose and discover research tools through MCP.
│   └── 11 Goal Setting and Monitoring
│       Track success criteria and detect stalled work.
├── Reliability and Knowledge
│   ├── 12 Exception Handling and Recovery
│   │   Retry failed steps without repeating completed actions.
│   ├── 13 Human in the Loop
│   │   Pause a designated action for human approval.
│   └── 14 Knowledge Retrieval (RAG)
│       Retrieve evidence and cite it in the answer.
├── Advanced Patterns
│   ├── 15 Inter-Agent Communication (A2A)
│   │   Delegate a research task to a remote specialist.
│   ├── 16 Resource-Aware Optimization
│   │   Choose models and set cost and latency limits.
│   ├── 17 Reasoning Techniques
│   │   Compare possible answers and check them against evidence.
│   ├── 18 Guardrails and Safety
│   │   Enforce tool permissions and defend against prompt injection.
│   ├── 19 Evaluation and Monitoring
│   │   Test quality regressions and inspect run traces.
│   ├── 20 Prioritization
│   │   Order research tasks by importance and urgency.
│   └── 21 Exploration and Discovery
│       Broaden the evidence search and decide when to stop.
└── Capstone: Company and Industry Research Assistant
    Combine the pieces to answer research questions with citations
    and report uncertainty when evidence is incomplete.
```

## Writing Code for Students and Coding Agents

- **Organize code by feature.** Keep the workflow and its adapters together. Use names that tell readers what a file does, such as `summary/telemetry.py`.
- **Make dependencies easy to find.** Prefer absolute imports across folders. Use a short relative import such as `from .domain import Summary` when both modules sit in the same folder.
- **Make behavior easy to follow.** Use clear names for inputs, results, and errors. Add comments where the code depends on a decision that would be hard to infer, such as subtracting cached tokens before logging usage.
- **Give readers a starting point.** In each chapter guide, link to the file that starts the feature and include the command that runs it. Keep the documented commands and paths in sync with the code.

## Tools and Packages

- **LangGraph** — Build and orchestrate agent workflows.
- **Langfuse** — Trace and evaluate agent runs.
- **OpenAI Agents SDK** — Build agent examples with OpenAI.
- **Claude Agent SDK** — Build agent examples with Claude.
- **FastAPI** — Host the custom tools we build as HTTP endpoints.
- **FastMCP** — Expose tools through the Model Context Protocol (MCP).

## CI/CD and Test Scripts

Each chapter will pair its agent feature with runnable tests. Chapter 00 already has offline tests and SDK smoke-test commands. The remaining chapters will add executable tests as we implement them.

### Workflow for Each Chapter

```mermaid
flowchart TD
    A["1. Define what we will build"]
    B["2. Sketch the high-level architecture"]
    C["3. Choose the SDK"]
    D["4. Plan and write the features and tests"]
    E["Run CI checks and review test results"]
    F["5. Document what we learned"]
    A --> B --> C --> D --> E --> F
    classDef planning fill:#E8F1FC,stroke:#234A73,color:#142E47
    classDef build fill:#EAF5EA,stroke:#30613B,color:#193D22
    classDef checks fill:#E4F5F6,stroke:#28636D,color:#123C43
    classDef notes fill:#F0EAF7,stroke:#644A82,color:#382652
    class A,B,C planning
    class D build
    class E checks
    class F notes
```

**Color key** — Blue for planning, green for implementation, teal for CI checks, and violet for documentation.

- **Define the behavior first.** Turn the chapter’s learning outcomes into checks for a normal run, an edge case, and an expected failure. For routing, check where a known request goes and how the agent handles an ambiguous one.
- **Write repeatable tests.** Store tests with the chapter. Use fixed inputs and stub model and tool responses so tests can assert workflow decisions, tool arguments, and state changes without API keys.
- **Check integrations and answer quality.** Use smoke tests for relevant services, including FastAPI and FastMCP. Use fixed research cases and a rubric to assess whether model answers cite their evidence and handle uncertainty.
- **Automate the checks.** Run offline tests on every pull request. Run credentialed smoke tests and model evaluations in a separate job and save test results and Langfuse trace references for review.

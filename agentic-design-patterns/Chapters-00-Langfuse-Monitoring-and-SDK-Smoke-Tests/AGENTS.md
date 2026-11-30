# Chapter 00 coding style

Write code for a learner who is seeing these ideas for the first time.

- Prefer clear names and small, direct steps over compact expressions.
- Add short comments where they explain why a step exists or clarify a less familiar idea. Avoid comments that only repeat the code.
- Keep functions focused, and use type hints on shared interfaces and important return values.
- Keep domain code independent of provider SDKs and infrastructure details.
- Handle expected failures explicitly, and give errors a plain, useful message.
- Keep secrets out of source files, logs, and example output. Use `.env.example` for placeholders and `.env` for local values.
- When file permissions or other security details require lower-level APIs, write each operation on separate lines and explain the key options in plain language.
- Keep the `fullcode`, `template`, and `practice` workspaces aligned in folder and file structure. Update `fullcode` when a shared implementation or teaching convention changes.

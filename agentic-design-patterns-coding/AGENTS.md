# Coding Principles

Write code that people and coding agents can read, run, and maintain. These principles apply throughout this directory.

- **Organize by feature.** Keep related behavior, data, and integrations together. Name files and modules for the work they do.
- **Name shared code for its responsibility.** When multiple implementations use a module or type, give it a name and location that describe their common purpose. Keep provider names on functions whose rules depend on that provider. Extract shared code when existing callers need it.
- **Check related code proactively.** When fixing a naming or design issue, inspect similar code and its callers for the same issue. Apply consistent fixes within the requested scope, update imports, tests, and documentation, and verify the result. Ask the user when the intended responsibility or scope is unclear and different choices would change behavior or architecture.
- **Make dependencies easy to find.** Use short relative imports for modules in the same folder and absolute imports across folders.
- **Keep the execution path visible.** Use clear names for inputs, results, and errors. Add comments that explain decisions a reader would have trouble inferring from the code.
- **Document entry points.** Show where a workflow starts and how to run it. Update the documentation when a path or command changes.
- **Keep tests and their documentation together.** Put automated tests and runnable smoke tests in `tests/`. Use `tests/README.md` to explain what each check verifies, how to run it, and what to expect. Include any services or credentials it requires.
- **Make behavior easy to verify.** Run the relevant checks after a change. For integration checks, make the expected outcome easy to find in the output.

## Naming and Shared Code Review

1. Read the callers before choosing a name. Describe the capability they use. A shared contract should expose the fields its callers need. For example, `TokenTotals` describes input and output counts, while `openai_token_counts()` identifies provider-specific conversion rules.
2. Review the whole naming surface together: directory, filename, types, protocols, functions, parameters, and call sites. A shared filename paired with a type named for its original caller needs another review.
3. Place related definitions together where their current consumers can find them. Use a focused name such as `token_usage.py`. A shared module can hold several related functions and types.
4. Use descriptive words and consistent Python spelling: `snake_case` for files, functions, and variables, `CapWords` for classes and protocols, and `UPPER_CASE` for constants. Avoid unfamiliar abbreviations and redundant type suffixes such as `_dict`.
5. Review each name at its call sites. Use enough context for a reader to understand it there. Mark module-local helpers with a leading underscore. Import shared definitions from their owning module, and check callers before changing a documented interface.
6. Update paths, imports, tests, and documentation in the same change. Search for stale names, run the affected commands, and check that the shared behavior still serves every existing caller. Preserve established behavior unless the requested change includes it.

These rules apply PEP 8's emphasis on readable interfaces and compatibility, and Google's guidance on descriptive names and related definitions. The shared-module placement and proactive review rules also reflect this project's preferences. [PEP 8 naming conventions](https://peps.python.org/pep-0008/#naming-conventions) · [PEP 8 interfaces](https://peps.python.org/pep-0008/#public-and-internal-interfaces) · [Google Python naming guidance](https://google.github.io/styleguide/pyguide.html#316-naming)

## Comments and Documentation

Use names to communicate purpose. Use comments for decisions, constraints, and reasons that code cannot express clearly. Document inputs, outputs, side effects, and expected errors when callers need that information. Keep the README as an entry point to detailed guides, and update or remove obsolete instructions with the code change. [Google documentation practices](https://google.github.io/styleguide/docguide/best_practices.html)

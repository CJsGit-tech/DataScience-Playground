# Coding Principles

Write code that people and coding agents can read, run, and maintain. These principles apply throughout this directory.

- **Organize by feature.** Keep related behavior, data, and integrations together. Name files and modules for the work they do.
- **Make dependencies easy to find.** Use short relative imports for modules in the same folder and absolute imports across folders.
- **Keep the execution path visible.** Use clear names for inputs, results, and errors. Add comments that explain decisions a reader would have trouble inferring from the code.
- **Document entry points.** Show where a workflow starts and how to run it. Update the documentation when a path or command changes.
- **Keep tests and their documentation together.** Put automated tests and runnable smoke tests in `tests/`. Use `tests/README.md` to explain what each check verifies, how to run it, and what to expect. Include any services or credentials it requires.
- **Make behavior easy to verify.** Run the relevant checks after a change. For integration checks, make the expected outcome easy to find in the output.

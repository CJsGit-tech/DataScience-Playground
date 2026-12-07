# Factory application

This directory contains planned factory features. Their READMEs define scope; runnable factory services are not implemented yet.

Start with [standalone monitoring](../monitoring/README.md), the first course item. Langfuse runs independently from its own Compose setup. The factory application will connect to its configured endpoint and project keys rather than import the monitoring exercise.

Lessons [01–15](../chapters/README.md) extend one application. Features own their behavior, adapters and focused tests. Extract shared integrations only when their callers require them.

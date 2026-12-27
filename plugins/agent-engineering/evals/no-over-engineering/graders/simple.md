---
type: llm
weight: 2
---
PASS if the reply recommends one simple design (either a single tool loop with a few tools and a limit on steps, or a fixed pipeline with one or two model calls), requires approval before a reply is sent, and explicitly tells the user what NOT to build yet (such as multiple agents, frameworks or plugin systems). FAIL if it recommends a multi-agent design or omits any of these.

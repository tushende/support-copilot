# Java vs Python agent stacks (Day 8)

| | Spring AI (Java) | Python (google-genai, then LangGraph, ADK) |
|---|---|---|
| Tool calling | `@Tool` methods, `.tools(...)`; the loop runs for you | Function declarations; loop by hand (Day 8) or by a framework |
| Seeing each step | Hidden inside the framework unless you add logging | Every step is your code: easy to print, test and change |
| Agent frameworks | Spring AI agents, LangChain4j | LangGraph, Google ADK, OpenAI Agents SDK, CrewAI, MCP and A2A SDKs |
| New features arrive | Usually later | Usually first (model SDKs ship Python first) |
| Fits | Existing Java / Spring Boot estates, strict enterprise platforms | AI-first services, data science teams, fast experiments |
| Typing and quality | Compiler, Maven | Type hints + Pydantic + mypy + ruff (Day 9) |
| Deployment | Jar or container | Container (Day 17), Cloud Run (Day 18) |

## Why this programme continues in Python
Most agent frameworks we use from Day 21 (LangGraph, ADK, MCP, A2A, OpenAI Agents SDK) are Python-first.
The ideas you learnt in Spring AI (tools, structured output, RAG) carry over unchanged.

## My view for my project (2 lines)
- 

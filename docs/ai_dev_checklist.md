# AI-assisted development checklist (Day 6)

The AI proposes. A human checks. Tests decide.

## Before you ask
- [ ] No company, client or customer data, and no secrets (API keys, passwords) in the prompt
- [ ] The prompt names the role, the exact task, the files (in tags) and the output format (ROCF)
- [ ] It says: "describe only what the code really does; do not invent"

## Architecture and diagrams
- [ ] Every box and arrow in the diagram exists in the code
- [ ] Nothing important in the code is missing from the diagram
- [ ] The Mermaid block renders (VS Code preview or mermaid.live)

## Generated code and tests
- [ ] I read every line before running it
- [ ] Tests do not call the internet, paid APIs or delete files
- [ ] Each test checks real behaviour, not something the AI imagined
- [ ] When a test fails I decide: is the test wrong or the code wrong?
- [ ] I ran the full test suite, not just the new file

## Code review suggestions
- [ ] I accepted or rejected each point and wrote why
- [ ] I changed code only through a test I can run

## Record
- [ ] The result is in outputs/ai_dev_log.md with what I checked

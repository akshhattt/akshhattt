# Akshat Mundra

**Independent AI product builder | Fintech | AI automation | Product engineering**

I build software around operational problems that are difficult to solve with disconnected spreadsheets, manual review and opaque automation. My work spans problem discovery, workflow design, product development, integrations, evaluation and deployment.

I'm especially interested in systems where AI is useful, but correctness, traceability and human control matter.

## Current focus

- AI-assisted financial research and investor workflows
- Financial data ingestion, reconciliation and exception investigation
- AI agents and workflow automation for operational teams
- Small, reusable developer tools that solve specific problems

## Selected projects

### [Solomo.ai](https://solomo.ai) · Indian equity research

A public research platform for Indian equities, bringing company financials, exchange disclosures, shareholding history, corporate actions, investor activity and market context into one workflow. It includes screening, portfolio research and an AI research assistant grounded in platform data.

**Product principle:** show what the source supports. Missing or unavailable data should remain visibly unknown rather than being replaced with an invented number.

[Project notes](projects/solomo.md)

### Settlement Exception Copilot · Financial operations prototype

An independent prototype for reconciling payment, settlement, bank and ledger exports. It uses deterministic matching and validation to identify discrepancies, then uses AI to help explain the available evidence. Human reviewers retain control over case decisions.

**Product principle:** code determines financial calculations and classifications; the model explains evidence. The prototype does not connect to payment rails or move money.

[Project notes](projects/settlement-copilot.md)

### [Syse.ai](https://syse.ai) · AI workflow automation

An AI and automation practice focused on turning repeatable business processes into practical workflows using integrations, Python, automation platforms and LLM APIs. Client-specific implementation details are intentionally not published.

[Project notes](projects/syse.md)

### [MarioFlux](https://marioflux.com) · AI, automation and interactive experiences

An independent studio exploring applied AI automation alongside interactive 3D and game-development experiences.

[Project notes](projects/marioflux.md)

## Open-source work

### Financial Statement Normalizer

A small Python utility for normalizing mapped financial CSV exports into a consistent transaction structure. It uses decimal arithmetic for amounts, preserves missing values, flags malformed data and refuses to guess ambiguous dates.

The utility is intentionally narrow: it normalizes rows; it does not reconcile accounts, infer missing values or initiate financial actions.

[Source, tests and usage](open-source/financial-statement-normalizer/)

## Engineering principles

- **Deterministic core:** calculations, matching and validation should be reproducible.
- **Grounded AI:** model outputs should be constrained by the evidence available to them.
- **Human control:** consequential operational decisions should remain reviewable.
- **Traceability:** preserve source context and make exceptions explainable.
- **Safe failure:** missing or uncertain information should be surfaced, not silently converted into certainty.

## Tools I work with

TypeScript, JavaScript, Python, SQL, React, Next.js, API integrations, workflow automation platforms and LLM APIs.

## Connect

- Email: [akshatmundra40@gmail.com](mailto:akshatmundra40@gmail.com)
- LinkedIn: [Akshat Mundra](https://www.linkedin.com/in/akshat-mundra-637604228/)
- GitHub: [@akshhattt](https://github.com/akshhattt)

---

*These notes describe product-level work and publicly shareable implementation principles. Private source code, customer data, credentials and confidential client workflows are not included.*

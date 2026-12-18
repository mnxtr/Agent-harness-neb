# NEB — Agent Harness

A model-agnostic agent execution runtime designed for governed, observable and recoverable AI workflows.

> **Development status:** Early-stage architecture and documentation. This repository is being initialized. The architecture below is a proposed target, not a claim of implemented functionality.

## Overview

NEB separates probabilistic model reasoning from deterministic execution. Models propose actions; the runtime validates, authorizes, executes and verifies them within explicit resource and permission boundaries.

The project aims to provide a reusable foundation for software engineering agents, research assistants, tool-enabled automation and structured multi-step workflows.

## Architecture

```mermaid
flowchart TD
    A[CLI / API / SDK] --> B[Intent and task compiler]
    B --> C[Runtime kernel]
    C --> D[Cognition and inference]
    C --> E[Context and knowledge]
    C --> F[Capability gateway]
    C --> G[Verification]
    F --> H[Authorized tools and workers]
    C --> I[Event journal and checkpoints]
    G --> J[Verified output]
```

| Component | Planned responsibility |
| --- | --- |
| Runtime kernel | Lifecycle, scheduling, cancellation, checkpoints and resource accounting |
| NEB-IR | Versioned task representation and execution constraints |
| Cognition engine | Planning, inference and model routing |
| Context engine | Context compilation, retrieval and provenance |
| Execution fabric | Capability contracts, authorization, approvals and isolated tools |
| Knowledge fabric | Scoped memory and temporal knowledge |
| Verification engine | Deterministic assertions, evidence and acceptance gates |
| Adaptation engine | Evaluated configuration improvements with review and rollback |

## Design principles

- Models propose; deterministic policy enforcement authorizes.
- Deny by default and grant narrowly scoped capabilities.
- Treat retrieved content and tool responses as untrusted data.
- Bound execution time, model calls, tool calls and delegated work.
- Record execution events and reconcile ambiguous external side effects before retrying.
- Distinguish design proposals from tested implementation.
- Start with a modular monolith; distribute workloads only when necessary.

## Repository layout

```text
.
├── README.md
├── DOCUMENTATION.md
├── ARCHITECTURE.md
├── AGENTS.md
├── CONTRIBUTING.md
├── SECURITY.md
├── pyproject.toml
├── src/neb/
│   ├── kernel/
│   ├── contracts/
│   ├── engines/
│   ├── governance/
│   └── adapters/
├── docs/
│   ├── architecture/
│   ├── specs/
│   ├── adr/
│   └── rfcs/
├── tests/
└── .github/workflows/
```

The foundation directories are scaffolds, not implemented engines. See [documentation index](docs/index.md), [architecture](ARCHITECTURE.md), and [roadmap](ROADMAP.md).

## Getting started

Clone the repository:

```bash
git clone https://github.com/mnxtr/Agent-harness-neb.git
cd Agent-harness-neb
```

Python 3.11+ is required for the initial package scaffold. Install and run the smoke test:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

The package does not yet execute agents. CI is configured to run the smoke test; no production-readiness claim is made.

## Development roadmap

- [ ] Establish documentation standards and architecture decisions.
- [ ] Define NEB-IR, capability contracts and runtime state transitions.
- [ ] Implement a minimal deterministic kernel and event journal.
- [ ] Add authorization, resource limits and recovery semantics.
- [ ] Integrate model providers and context compilation.
- [ ] Add scoped knowledge retrieval and workflow orchestration.
- [ ] Establish verification, regression tests and security tests.
- [ ] Configure CI, release documentation and operational runbooks.

## Documentation and contribution

Changes should include relevant specifications, tests and documentation. Significant architecture decisions should be recorded through RFCs and ADRs. Do not describe proposed functionality as implemented or tested without supporting evidence.

Use focused branches and reviewable pull requests. Never commit credentials, private data or sensitive execution traces.

## Security

NEB is not yet production-ready. Do not rely on the proposed security architecture to protect real workloads until authorization, isolation, recovery and regression tests have been implemented and reviewed.

## License

No license has been selected or verified for this repository. Public visibility does not itself grant permission to reuse or redistribute the code.

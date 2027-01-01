# NEB architecture

Status: proposed overall design; synthetic kernel, journal, read-only scoped desktop observer, and in-process contracts are experimental prototypes.

## Boundaries
Interfaces submit versioned task contracts to a deterministic kernel. Cognition proposes plans and actions. Governance validates identity, scope, budget and approvals before adapters execute. Context and knowledge supply scoped evidence; verification checks results before completion. The journal records transitions and checkpoints. Adaptation proposes changes through evaluation and review, never autonomous permission expansion.

## Dependency rule
Kernel depends on contracts and abstract ports, not concrete model, storage or tool adapters. Engines and adapters implement ports. Start as a modular monolith.

## Recovery
Use revision checks and atomic event/state writes. Persist operation intent before dispatch. Reconcile unknown outcomes before retrying; replay state, not external effects. Terminal states are immutable. These are requirements, not existing guarantees.

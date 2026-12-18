# NEB documentation standard

Status: proposed baseline. Version 0.1.0.

Git is the canonical source for technical contracts, schemas and reviewed decisions. Work tracking and knowledge tools may link to canonical files without duplicating authority. Never publish private workspace references or sensitive traces.

## Organization
See [index](docs/index.md). Use ARCH, SPEC, ADR, RFC, SEC, API, EVAL, RUN and GUIDE identifiers. IDs are persistent. Each governed document records version, status, owner (or unassigned), scope, source revision, review and evidence. Distinguish proposed, accepted, implemented and verified behavior.

## Lifecycle
Draft → review → accepted → implemented → verified → maintained or superseded. Significant changes require an RFC and an ADR. Supersede accepted decisions instead of silently rewriting them.

## Specifications
Document goals, non-goals, interfaces, schemas, invariants, failure and recovery behavior, security, compatibility, acceptance criteria and open decisions. Label illustrative examples.

## API contracts
Version OpenAPI or equivalent contracts. Document methods, paths, authentication, authorization, parameters, request/response schemas, status and error codes, idempotency and deprecation. Compare documentation to actual contracts; review compatibility separately and run integration tests. No coverage score without source evidence.

## Definition of done
- Update documentation alongside behavior changes.
- Link relevant specifications, decisions, implementation and tests.
- Check links, schemas and examples where applicable.
- Record review and release notes for user-visible changes.
- Exclude secrets, private data and unverified results.

Future CI gates: markdown lint, links, schema validation, examples, API coverage and secret scanning. Current foundation CI is only a package smoke test.

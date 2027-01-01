# ADR-001 — CI checkout strategy

Status: proposed
Owner: unassigned
Date: 2027-01-01

## Context
Foundation CI run 50246448573 failed in checkout while fetching an unavailable synthetic PR merge SHA. Installation and tests were skipped.

## Decision
Use the explicit PR head SHA on pull_request and event SHA otherwise. Disable credential persistence and retain contents: read. Do not use pull_request_target. Add manual dispatch for diagnosis.

## Consequences
PR checks test the submitted head, not the synthetic merge tree. Require integration validation against the current base before merging. The change does not prove the underlying remote issue is resolved.

## Verification
Inspect the next workflow run, verify checkout and tests execute, then test the integrated result. No green CI claim until evidence exists.

# ADR-002 — Branch checkout with exact event SHA validation
Status: proposed, implemented workflow revision | Owner: unassigned | Date: 2027-01-02

## Evidence
Phase 02 push workflow run 53176733364 failed during checkout. The checkout attempted to fetch the supplied object identifier as a branch/tag ref and failed; Python setup and tests were skipped. This does not establish a runtime failure.

## Decision
Checkout the event's explicit branch ref (or push ref) and corresponding repository. Keep credential persistence disabled, contents: read, and pull_request rather than pull_request_target. Verify the checked-out Git HEAD equals the expected event SHA before installing or testing. Fail closed on branch movement, missing commits, or an unresolvable reference. Add Linux/Windows matrix coverage; Windows jobs install the optional UIA dependency but use only fake-provider tests and the synthetic CLI.

## Caveats
This supersedes the attempted head-SHA-only strategy in ADR-001 if approved. It is not a guarantee that checkout will work in the remote runner, or that integration with the base passes. Review the next workflow's checkout, exact SHA assertion, install and test steps. A fork's code remains untrusted; no secrets or write-token privileges are added.

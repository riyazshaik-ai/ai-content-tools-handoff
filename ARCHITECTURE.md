# Architecture and setup notes

The observations below describe the original snapshot. In this copy, screened generic instructions and normal code structure are retained where possible; flagged content and external integration references are not shipped. Affected branches may stop with an explicit error or be unavailable through missing integration placeholders.

## Observed execution shape

`Caller payload → workflow handler → context/constraints → model call(s) → schema/cleanup → returned data`

The handoff contains task-specific Python modules for drafting or editing social, search-ad, email and website content, business enrichment and review responses. The original README, not included here, catalogs modules and lists example routes. No matching web application or route registration was found in this snapshot; the route-to-handler binding and which variants are live are not verified. Framework imports alone are not server wiring.

## Three representative paths

| Module | Verified in source | Boundary |
|---|---|---|
| M21, social ads | Business context enters a draft model call, then a schema-directed formatting call. The formatter has a fixed maximum attempt count and adjusts settings on subsequent attempts. The returned JSON normalizes image descriptions to text strings. | No publishing or automatic provider failover shown on this path. |
| M18, search ads | Supplied keywords are supplemented from reference data and, when still short, model suggestions. The workflow then generates typed headlines and descriptions, reshapes the result, and can return the base mapping if optional post-processing fails. | This is not proof of keyword performance, review approval or ad serving. |
| M17, email | Draft then revision against the same Pydantic schema. A bounded retry loop repeats the pair with increasing pauses, then returns no result after exhaustion. The file defines several provider adapters, but the inspected factory selects one. | Multiple adapter classes do not prove configured or automatic cross-provider failover. |

M19 and M20 also show concurrent job submission and result aggregation. A failed job can be omitted; an item-count or completeness contract should not be assumed. Output shape, retry and error behavior vary by workflow.

## Setup: known vs. unavailable

| Area | What was observed | What an approved integration needs |
|---|---|---|
| Runtime | All 19 included Python modules parse successfully as syntax. Imports include model SDKs, Pydantic, LangChain, HTTP/HTML libraries, pandas and Flask. Some modules refer to shared helpers outside the bundle. | Confirm supported Python/package versions, approved dependency lockfile, missing shared packages and app entrypoint. Syntax parsing is not import or execution validation. |
| Configuration | The source structure includes environment configuration, model-selection helpers and network-backed inputs. The embedded keys in the included files were replaced with an environment lookup that rejects missing or blank values. Some diagnostic logging remains and needs review before any runtime use. | Use approved credentials and service configuration outside source control, and redact logs before any run. No credential values are provided. |
| Integration and tests | The original README lists route examples; the reviewed files did not supply the server binding, test suite, deployment manifests or license. | Validate request and response contracts with approved synthetic fixtures and mocked dependencies, then verify actual integration in the approved environment. No install or start commands inferred. |

## Proposals, not existing guarantees

Confirm input/output contracts, distinguish transient retries from schema errors, add tests for malformed model responses and partial batch failures, and record redacted per-stage timing and attempt counts. Use only synthetic fixtures in any independently shareable example.

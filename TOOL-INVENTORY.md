# Tool inventory

The original handoff had 21 Python modules. This table describes what static review found in the original, not what can run in this partial copy. Included files omit original comments, unresolved integration import paths and flagged content.

| ID | Tool family | What the source shows  This copy |
|---|---|---|---|
| M01 | Social and brand editing | Handlers for editing post content and brand/profile fields; typed fields in selected branches.  Included, sanitized: `models/BrandguideRevision.py` |
| M02 | Text transformation | Prompt-based transformation with a length heuristic and bounded regeneration.  Included, sanitized: `models/csGrammerModel.py` |
| M03 | Review responses | Builds review-response text using a model workflow.  Included, sanitized: `models/csModel.py` |
| M04 | Review-response variant | Related reply workflow with extra helper calls; the active variant is unknown.  Included, sanitized: `models/CustomizeModel.py` |
| M05 | Email generation and editing | Email schema, generation and a separate rewrite path.  Included, sanitized: `models/emailMarketingModel.py` |
| M06 | Social content generation | Larger workflow with post/category/image-description schemas and multiple model call stages.  Included, sanitized: `models/first_output_ongoing.py` |
| M07 | Search-ad copy | Typed generation, then maps headline and description slots for the caller.  Included, sanitized: `models/googleAdsRevisionModel.py` |
| M08 | Platform-specific social copy | Generation, cleanup and fallback branches for short-form social posts.  Held: embedded contact data and unverified samples |
| M09 | Website/business enrichment | Extracts selected site signals and combines them with model-generated business descriptions and summaries.  Included, sanitized: `models/LeapfrogModel.py` |
| M10 | Content rewriting | Draft and rewrite passes with a length-based regeneration guard.  Included, sanitized: `models/content_rewrite.py` |
| M11 | Social ad editing | Edits ad copy and includes a helper for extracting model output.  Included, sanitized: `models/socialpostrevision.py` |
| M12 | Social post editing | Edits an existing post based on caller context.  Included, sanitized: `models/socialRevison.py` |
| M13 | Branded social copy | Multi-stage generation/composition of on-brand posts and output fields.  Included, sanitized: `models/social_strategy_controller.py` |
| M14 | Website copy and editing | Section/page copy, metadata, keyword handling, chunking and edit branches.  Held: extensive mixed prompt and example content |
| M15 | Social campaign content | Structured categories and posts, with context extraction and result shaping.  Included, sanitized: `strategy_kit/CampT_For_Strategykit.py` |
| M16 | Social post generation variant | Several model passes, bounded structured-output retry and final serialization.  Included, sanitized: `strategy_kit/skOnDemand.py` |
| M17 | Structured email generation | Draft and revision against one schema; provider adapters exist, but the inspected selector enables one.  Included, sanitized: `strategy_kit/sk_EmailMarketing.py` |
| M18 | Search ads and keyword suggestions | Fills keyword gaps, generates structured copy and falls back to the base mapping if optional cleanup fails.  Included, sanitized: `strategy_kit/sk_googleads.py` |
| M19 | Concurrent social content variant | Submits task functions concurrently and collects successful results; individual failed jobs can be skipped.  Included, sanitized: `strategy_kit/sk_OnDemandDiagnosis.py` |
| M20 | Concurrent social content workflow | Runs several generation branches concurrently and flattens returned post lists.  Included, sanitized: `strategy_kit/sk_OnGoingDiagnosis.py` |
| M21 | Social ad generation | Draft then schema-directed formatting, bounded formatting retries and image-description normalization.  Included, sanitized: `strategy_kit/sk_SocialAds.py` |

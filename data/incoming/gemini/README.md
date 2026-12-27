# Gemini-generated pilot data inbox

This directory stages synthetic candidate data returned by Gemini.

- Prompt: [Gemini dataset-generation prompt](../../../docs/prompts/gemini_dataset_generation.md)
- Repository destination: `pilot_batch_001.jsonl`
- Required Gemini artifact name: `ticket_sort_gemini_pilot_001.jsonl`
- Expected size: exactly 500 JSONL records.
- Every candidate must use `validation_status: "pending_review"`.
- Download the artifact from Gemini, then upload its contents as `pilot_batch_001.jsonl` in this directory using GitHub's file editor/upload flow.
- Preserve the original output before review. Do not manually repair, normalize, translate, or relabel it.
- Never put real customer messages or personal data in this directory.

Gemini output is untrusted candidate data. It must pass repository validation, deduplication, distribution checks, semantic review, and human approval before use in training. Schema validity does not prove semantic label correctness.

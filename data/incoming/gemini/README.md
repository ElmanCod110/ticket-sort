# Gemini-generated pilot data inbox

This directory is a **staging area** for synthetic candidate data returned by Gemini.

- Prompt: [Gemini dataset-generation prompt](../../../docs/prompts/gemini_dataset_generation.md)
- First batch destination: `pilot_batch_001.jsonl`
- Expected format: exactly 50 JSONL records per batch.
- Every candidate must use `validation_status: "pending_review"`.
- Do not edit, normalize, translate, or manually repair Gemini output before first submission. Preserve the raw response so we can inspect it.
- Do not add real customer messages or personal data here.

These records are untrusted candidates. They must pass the repository validator, deduplication, distribution checks, semantic review, and human approval before they can be used for training. A successful JSON/schema validation does not establish that the labels are correct.

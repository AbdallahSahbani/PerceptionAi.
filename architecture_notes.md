# Architecture Notes (Production Intent)

## Bounded ingestion
- Do NOT crawl “the whole internet”.
- Every entity defines: platforms, keywords, seed accounts, countries/languages, and strict rate limits.
- Store only posts that pass influence thresholds.

## Multi-modal content extraction
- Video-first platforms require OCR + ASR + link expansion.
- Persist both raw and enriched text for audit.

## Verification
- Prefer NLI / cross-encoder classification against curated facts.
- Store: (premise fact id, hypothesis canonical claim id, label, probability, reasoning).

## Gap Score
- Belief mass integrates influence exposure over time (Riemann sum).
- Growth rate approximates derivative across time buckets.
- Reach factor scales by diversity of platforms + languages (+ countries if you add geo).

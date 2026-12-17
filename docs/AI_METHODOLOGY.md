# AI methodology

## Provider and generation
Groq model configured in the verified live run: `openai/gpt-oss-20b`. The shared question generator normalizes skills, requests batches of up to five questions and allows two validation attempts per batch. Pydantic checks fields, difficulty, options and answer indexes; normalized prompts detect exact-text duplicates. Skill and count must match the request. A successful batch is stored with private answer data. Structural checks do not prove factual correctness or semantic uniqueness.

## Assessment scoring
Score = 100 × correct submitted answers / submitted answers. Correct indexes and explanations are held server-side until evaluation. Weak skills are derived from incorrect answers. Scores describe performance on submitted questions only.

## Interview evaluation
Keyword baseline counts matched reference concepts using word boundaries. Semantic evaluation asks Groq for correctness, completeness, relevance and clarity (each 0–100). Python computes overall score = 0.40 correctness + 0.30 completeness + 0.20 relevance + 0.10 clarity. Invalid or unavailable semantic output falls back to keyword coverage. The weights are engineering choices, not empirically validated measures of hiring suitability.

## Reliability and disclosure
Provider errors, malformed JSON and truncated responses are handled by validation and fallback paths. Static banks have limited coverage. Prompts treat user input as data; this does not eliminate prompt-injection risk. No custom model training, experimental EUC validation, or published research result is claimed in this release. Do not infer fairness, factual accuracy or generalization from regression tests alone.

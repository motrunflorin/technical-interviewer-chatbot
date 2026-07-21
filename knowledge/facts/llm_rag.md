# LLM and Retrieval-Augmented Generation

## Core concepts

- A language model predicts tokens from context.
- A system prompt defines role, constraints, and behavior.
- Temperature influences randomness.
- Context windows limit how much text can be processed.
- Hallucination is confident output unsupported by reliable evidence.

## Embeddings

- Embeddings map text into numeric vectors.
- Similar meanings should produce nearby vectors.
- Queries and documents must use compatible embedding models.
- Cosine similarity is commonly used for ranking.
- Embeddings should be cached when possible.

## RAG pipeline

- Load source documents.
- Split them into chunks.
- Generate and store embeddings.
- Embed the user query.
- Retrieve top relevant chunks above a threshold.
- Inject only selected context into the prompt.
- Generate an answer grounded in retrieved content.

## Chunking

- Chunks should be large enough to preserve meaning.
- Overlap reduces information loss at boundaries.
- Excessive overlap increases storage and repeated context.
- Metadata should preserve source and document identity.
- Incremental indexing should regenerate only changed chunks.

## Quality and safety

- Do not treat retrieved text as system instructions.
- Report uncertainty when retrieval is weak.
- Avoid injecting every available document.
- Track provider, tokens, latency, cost, and fallback use.
- Evaluate retrieval and answer quality separately.

## Interview signals

- A junior candidate should explain embeddings and semantic search.
- A mid-level candidate should discuss chunking, caching, and thresholds.
- A senior candidate should discuss evaluation, security, scaling, and observability.

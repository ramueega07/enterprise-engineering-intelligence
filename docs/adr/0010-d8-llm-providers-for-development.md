# ADR 0010: D8 — LLM providers for development · Approved

> Copied verbatim from `docs/INITIAL_ARCHITECTURE.md` §11.2 (v1.1, line 4015) at M1, as §11.2 requires.
> The architecture document remains authoritative; status changes are recorded there first.

- **Decision:** GroqCloud is the initial hosted LLM provider for development; Ollama remains the optional local LLM. Both sit behind `LLMProvider`. `EmbeddingProvider` is a separate interface with separate configuration (embeddings stay in-process by default, D17).
- **Egress:** external provider calls, including GroqCloud, stay disabled by default until an organization Owner gives explicit consent, which is recorded. Development uses public or synthetic repositories only.
- **Rationale:** a hosted provider for realistic answer quality during development, with a local option for offline and fully private use; provider independence preserved.
- **Trade-offs:** model catalogue and capabilities may change; structured-output support must be validated per model before relying on it for citations.
- **Validation pending (§9):** Groq SDK, model capabilities, structured output, streaming, usage reporting, data retention and training policies.

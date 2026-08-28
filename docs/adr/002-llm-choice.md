# Architecture Decision Record (ADR)

**File:** docs/adr/002-llm-choice.md

## LLM and Inference Provider Selection

- **Context:** The system requires a reasoning engine capable of performing "strict grounding" (answering only based on provided financial context) and returning structured JSON data for API reliability.
- **Options Considered:** 
    1. **OpenAI API (GPT-4o/mini):** High reasoning capabilities but introduces recurring API costs and data privacy concerns (sending sensitive 10-K data to external servers).
    2. **Local Inference via Ollama (Llama 3.2 / Qwen 2.5):** Zero cost, 100% data privacy, and low latency for local development on Apple Silicon (M1).
- **Decision:** We selected **Ollama with `Llama 3.2 3B`** as the primary inference engine.
- **Consequences:**
    - **Pros:** Full control over the model, no API keys or billing required, native JSON mode support, and sufficient reasoning power for extraction tasks.
    - **Cons:** Requires local hardware resources (RAM/GPU). However, the 3B parameter model is optimized for mobile/edge chips like the M1, maintaining p95 latency under the required thresholds.
# L3 validation (Python, no LLM)
- L2 params: 14 items, synced bits 9/256 OK
- L1 Sonnet note: thinking tokens consume most of output budget; max_tokens must be >=8000 for mid tier design tasks, or costs blow up on retries. Failed attempts v1/v2 cost $0.0563 with empty text - recorded in ledger.

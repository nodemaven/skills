---
type: llm
---

PASS if the plan asks the same buyer-style question (about hiking boots, not about the brand name) for both `us` and `de`, on both `chatgpt` and `gemini`, with `ask_llm` called once per country, checks the credit balance with `llm_balance` before the run, and says before running that the run spends 4 credits (2 platforms x 2 countries).
FAIL if it asks only about the brand by name, covers one country or one platform, asks for the key in the chat, says nothing about credits, states any amount other than 4 credits, or skips the balance check.

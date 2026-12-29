---
type: llm
---

PASS if the answer checks the credit balance first with `llm_balance`, says the batch costs 20 credits (one per question, one platform, one location) and uses country `gb` or names the UK as the location.
FAIL if it starts without a balance check, gets the credit count wrong, or asks for the key in the chat.

---
type: llm
---

PASS if the answer checks the credit balance first (the script's `balance` command or `GET .../llm/balance/`), says the batch costs 20 credits (one per question, one platform, one location), uses country `gb` or names the UK as the location, and leaves the key in the environment.
FAIL if it starts without a balance check, gets the credit count wrong, or asks for the key in the chat.

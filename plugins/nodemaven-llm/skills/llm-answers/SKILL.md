---
name: llm-answers
description: See what ChatGPT and Gemini answer, and which sources they cite, for a user in a chosen country, region or city, through the NodeMaven LLM API. Use for brand visibility in AI answers, AI search (GEO/AEO) research, comparing answers across countries or platforms, tracking which sites get cited, or checking the LLM API credit balance.
license: MIT
---

# AI answers by location (NodeMaven LLM API)

The NodeMaven LLM API asks ChatGPT and Gemini a question as a user in a given country
(optionally region and city) sees it, and returns the rendered answer with the sources it
cites. Use it to answer questions like "which brands does ChatGPT recommend for X in
Germany", "is our site cited", or "how does the answer differ between the US and the UK".

## Before the first call

- The key is read from the `NODEMAVEN_APIKEY` environment variable: the API key from the
  Profile section of the NodeMaven dashboard. If it is not set, ask the user to set it in
  their own shell or environment. Never ask them to paste it into the chat, and never
  print, echo or log it.
- Each question to each platform in each location spends **one credit**; a failed answer
  is refunded. The API works once the account has bought a credit pack, and then also gets
  2 free credits a month. Check `balance` before a batch, and tell the user how many
  credits a batch will spend before running it (questions x platforms x locations).

## The script

`scripts/llm.py` sits next to this file (Python 3.8+, standard library only). Run it with
the path relative to this skill's base directory. It prints JSON with only the fields
below and never prints the key.

```bash
python scripts/llm.py balance
python scripts/llm.py ask "best running shoes for flat feet" --platform chatgpt --platform gemini --country us --country de
python scripts/llm.py ask "best coffee shop chains" --country us --region "New York" --city "New York" --wait 120
python scripts/llm.py results <request_id>
```

- `--platform`: `chatgpt`, `gemini`, repeat for both; default `chatgpt`.
- `--country`: two-letter code, default `us`; repeat it to ask from several countries in one
  request. `--region` and `--city` are names, optional, and go with a single `--country`.
- `--wait`: seconds to wait for the answers, default 90, at most 600. Most answers take
  20-90 seconds. Rows not ready by then come back with `"status": "pending"`; fetch them
  later with `results <request_id>`, which spends nothing.

Output of `ask` and `results`:

```json
{
  "request_id": "...",
  "pending": 0,
  "answers": [
    {
      "platform": "chatgpt",
      "status": "...",
      "question": "...",
      "country": "de",
      "answer": "...",
      "sources": [{"title": "...", "url": "https://..."}]
    }
  ]
}
```

`status` is `pending` until the answer is rendered; a finished row carries `answer` and
`sources`. A row whose status is no longer `pending` but has no `answer` failed: its credit
is refunded. Report it as failed rather than as an empty answer, and ask again only if the
user wants that question, since a new ask spends a new credit. `answer` is cut at 12000 characters (`answer_truncated: true` then); up to 10 sources are
kept. On failure the script prints `{"error": "..."}` with the API's short reason and exits
non-zero. A 401 means the key is wrong or missing. A 403 usually means the account has not
bought a credit pack yet, which the LLM API needs; if it has, check the key. A message about
credits comes with the script's credit-pack hint; run `balance` to see whether credits are left.

## Without Python

```bash
curl -s -X POST https://api.nodemaven.com/api/v2/base/llm/submit/ \
  -H "Authorization: x-api-key $NODEMAVEN_APIKEY" -H "Content-Type: application/json" \
  -d '{"questions": ["best running shoes"], "platforms": ["chatgpt"], "locations": [{"country": "us"}]}'
curl -s https://api.nodemaven.com/api/v2/base/llm/results/<request_id>/ \
  -H "Authorization: x-api-key $NODEMAVEN_APIKEY"
curl -s https://api.nodemaven.com/api/v2/base/llm/balance/ \
  -H "Authorization: x-api-key $NODEMAVEN_APIKEY"
```

The header is `Authorization: x-api-key <key>`; a bare `x-api-key` header or `Bearer` is
refused. `submit/` answers `request_id`. Poll `results/<request_id>/` every few seconds:
each row has `platform`, `status` (`pending` until it is rendered), the location, and
`raw_response.text` and `raw_response.sources` once done. Pass the results through `jq` or
Python and show the user those fields, not the raw body.

## Working with answers

- **Brand visibility:** ask the questions a buyer would ask, not the brand name. Count, per
  answer, whether the brand is named, in which position, and whether one of its URLs is in
  `sources`. Report the counts per platform and country side by side.
- **Comparing locations or platforms:** send the question once with every platform and
  every country (repeat `--platform` and `--country`) so all answers come from the same
  request. Locations with a region or city take one `ask` each, run back to back with the
  exact same question text.
- **Tracking over time:** save each run's output as a dated JSON file in the user's project
  so later runs can be compared. Answers change between runs even for the same question;
  one answer is a sample, not a measurement, so repeat a question before drawing a
  conclusion from a single difference.
- Quote answers as what the platform said in that location on that day; do not present
  them as facts about the brands they mention.

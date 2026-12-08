# NodeMaven LLM Answers

A Claude Code plugin with one skill, `llm-answers`: Claude asks ChatGPT and Gemini a
question as a user in a chosen country, region or city sees it, through the
[NodeMaven](https://nodemaven.com) LLM API, and gets back the answers with the sources they
cite. Use it to see whether a brand shows up in AI answers, which sites get cited, and how
the answers differ between countries and platforms.

## Install

```
/plugin marketplace add nodemaven/skills
/plugin install nodemaven-llm@nodemaven
```

## Setup

The skill reads the API key from the `NODEMAVEN_APIKEY` environment variable: the key from
the Profile section of the NodeMaven dashboard. Set it in the environment Claude Code starts
in. The skill never prints it and tells Claude not to ask for it in the chat.

Each question to each platform in each location spends one LLM API credit; a failed answer
is refunded. The API works once the account has bought a credit pack, and then also gets
2 free credits a month. Claude checks the balance and says how many credits a batch will
spend before running it.

## What it runs

The skill ships `skills/llm-answers/scripts/llm.py` (Python 3.8+, standard library only).
It sends requests to `https://api.nodemaven.com/api/v2/base/llm/` only, with the key in the
`Authorization` header, and does not follow redirects. For testing, `NODEMAVEN_LLM_BASE_URL`
replaces that address, and then the key and questions go there instead; it must be https, or
http on localhost. It prints JSON: for a question, the
`request_id`, the number of answers still pending, and per answer the platform, status,
question, location, answer text and cited sources; for `balance`, the credits left. The key
is never printed. Nothing else is installed or downloaded, and the
plugin has no MCP server, hooks or background processes.

## Data

Questions, locations and answers pass through NodeMaven's API. NodeMaven's
[privacy policy](https://nodemaven.com/privacy-policy/) covers what it keeps.

## License

MIT

# NodeMaven LLM Answers

Claude asks ChatGPT and Gemini a question as a user in a chosen country, region or city sees
it, through the [NodeMaven](https://nodemaven.com) LLM API, and gets back the answers with
the sources they cite. Use it to see whether a brand shows up in AI answers, which sites get
cited, and how the answers differ between countries and platforms.

## Install

```
/plugin marketplace add nodemaven/skills
/plugin install nodemaven-llm@nodemaven
```

When the plugin is enabled, Claude Code asks for your NodeMaven API key: the key from the
Profile section of the NodeMaven dashboard. It is stored as a sensitive value.

## Credits

Each question to each platform in each location spends one LLM API credit; a failed answer
is refunded. The API works once the account has bought a credit pack, and then also gets
2 free credits a month. Claude checks the balance and says how many credits a batch will
spend before running it. These credits are separate from proxy traffic: the plugin does not
show how many GB are left.

## What it contains

- **An MCP server**, `nodemaven-llm`, hosted by NodeMaven at `https://mcp.nodemaven.com/mcp`,
  with three tools: `ask_llm`, `llm_results` and `llm_balance`. Its source is
  [nodemaven-mcp](https://github.com/nodemaven/nodemaven-mcp), remote mode.
- **A skill**, `llm-answers`, that tells Claude how to use them: cost first, the same question
  for every location, and how to count brand mentions and cited sources.

Nothing is installed or run on your machine: no scripts, hooks or background processes.

## Data

Your API key, questions and locations go to `mcp.nodemaven.com`, which passes them to the
NodeMaven LLM API at `api.nodemaven.com`. The server uses the key for that request only and
does not store or log it. The questions are put to ChatGPT and Gemini, so do not include
anything confidential. NodeMaven's [privacy policy](https://nodemaven.com/privacy-policy/)
covers what NodeMaven keeps.

## Support

Open an issue at [nodemaven/skills](https://github.com/nodemaven/skills/issues).

## License

MIT

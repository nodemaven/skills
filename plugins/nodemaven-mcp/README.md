# NodeMaven MCP plugin

Starts the [NodeMaven MCP server](https://github.com/nodemaven/nodemaven-mcp)
(`uvx nodemaven-mcp==0.2.11`) in Claude Code or Cursor, for account data: geo-targeted proxy
URLs with sticky sessions, proxy checks and site tests, the operating system a site sees
behind an exit IP, locations, traffic and statistics, and the account's ISP proxies with
checks of each IP.
It also asks ChatGPT and Gemini a question as seen from a chosen country, through the
NodeMaven LLM API, and drives a remote Chrome through the NodeMaven Scraping Browser.
The skills are a separate plugin, `nodemaven`, in the same marketplace.

## Install

```
/plugin marketplace add nodemaven/skills
/plugin install nodemaven-mcp@nodemaven
```

It needs [uv](https://docs.astral.sh/uv/) on the machine.

## Credentials and network access

- **API key.** When the plugin is enabled, Claude Code asks for an optional NodeMaven API key
  from the dashboard. It is stored as a sensitive value and passed only to the MCP server, as
  `NODEMAVEN_APIKEY`. In Cursor the server reads `NODEMAVEN_APIKEY` from the environment.
- **Scraping Browser token.** Also optional, from the dashboard's Scraping Browser page, passed
  as `NODEMAVEN_BROWSER_TOKEN` (in Cursor, from the environment). Without it the `browser_*`
  tools refuse to run and everything else works.
- **What the server contacts.** The account tools call the NodeMaven dashboard API at
  `dashboard.nodemaven.com` with that key. `check_proxy` opens one connection through the
  NodeMaven gateway `gate.nodemaven.com` to `api.ipify.org`, to report the exit IP.
  `check_proxy_os` and `find_proxy_by_os` connect through the proxy to `tls.peet.ws`, a
  third-party service, which sees the exit IP and the connection. The
  account email is removed from every tool result, and so are proxy passwords unless
  `NODEMAVEN_MCP_REVEAL_PASSWORD=1` is set in the environment: then `proxy_url`,
  `isp_proxy_urls` and `create_sub_user` include them. The plugin does not set it. The ISP tools read the
  account's ISP orders from `api.nodemaven.com` with the same key; `check_isp_proxy` and
  `test_isp_proxy_on_site` connect through the account's own ISP IPs. The LLM tools call
  `api.nodemaven.com` with the API key; the browser tools call `api.browser.nodemaven.com`
  with the browser token. The server keeps its own key and token out of tool results; page
  text from `browser_read` is returned as the page shows it, so a secret on the page reaches
  the chat too.
- **What costs money.** `ask_llm` spends LLM API credits, a browser session uses proxy
  traffic and `browser_task` is billed per agent step. Neither changes the account, so they are not behind the write switch.
- **Writes stay off.** The tools that change sub-users and whitelisted IPs refuse to run
  unless `NODEMAVEN_MCP_ALLOW_WRITE=1` is set, and the plugin does not set it.

## License

MIT

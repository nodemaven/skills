#!/usr/bin/env python3
"""Ask ChatGPT and Gemini through the NodeMaven LLM API and print the answers as JSON.

    python llm.py ask "question" [--platform chatgpt] [--platform gemini]
                  [--country us] [--country de] [--region NAME] [--city NAME] [--wait 90]
    python llm.py results REQUEST_ID
    python llm.py balance

The API key is read from NODEMAVEN_APIKEY and is never printed. Output carries only the
answer fields, never a whole API response. Redirects are not followed, so the key is
only ever sent to the API host. Python 3.8+, standard library only.

NODEMAVEN_LLM_BASE_URL overrides the API address for testing; it must be https, or http on
localhost.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import quote, urlsplit

BASE_URL = "https://api.nodemaven.com/api/v2/base/llm/"
TIMEOUT = 60
POLL_SECONDS = 5
MAX_WAIT = 600
ANSWER_CHARS = 12000
MAX_SOURCES = 10
ROW_FIELDS = ("platform", "status", "question", "country", "region", "city")


class ApiError(Exception):
    pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A 3xx becomes an HTTPError instead of a second request carrying the key."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def _base_url() -> str:
    base = os.environ.get("NODEMAVEN_LLM_BASE_URL", BASE_URL)
    try:
        parts = urlsplit(base)
        local = parts.hostname in ("127.0.0.1", "localhost", "::1")
    except ValueError:
        raise ApiError("NODEMAVEN_LLM_BASE_URL is not a valid URL") from None
    if parts.scheme != "https" and not (parts.scheme == "http" and local):
        raise ApiError("NODEMAVEN_LLM_BASE_URL must be an https address")
    return base


def _reason(status: int, body: bytes, path: str = "") -> str:
    """The API's own short reason; never the whole body."""
    message = ""
    try:
        data = json.loads(body)
    except ValueError:
        data = None
    if isinstance(data, dict):
        nested = data.get("error")
        if isinstance(nested, dict) and isinstance(nested.get("message"), str):
            message = nested["message"]
        for key in ("detail", "error", "message", "reason", "description"):
            if not message and isinstance(data.get(key), str):
                message = data[key]
        if not message:
            fields = []
            for key, value in data.items():
                if isinstance(value, list) and value and isinstance(value[0], str):
                    fields.append(f"{key}: {value[0]}")
                elif isinstance(value, str):
                    fields.append(f"{key}: {value}")
            message = "; ".join(fields)
    message = message[:300]
    low = message.lower()
    if "credit" in low or "purchase" in low:
        return (
            f"{message}. The LLM API needs credits: buy a credit pack in the NodeMaven "
            "dashboard (it also unlocks 2 free credits a month)."
        )
    if status == 401:
        return (
            f"{message or 'unauthorized'}. Check NODEMAVEN_APIKEY: it is the API key from "
            "the Profile section of the NodeMaven dashboard."
        )
    if status == 403:
        return (
            f"{message or 'forbidden'}. The LLM API opens once the account has bought a "
            "credit pack in the NodeMaven dashboard; if it has, check NODEMAVEN_APIKEY."
        )
    if status == 404 and path.startswith("results/"):
        return "No such request_id on this account."
    if 300 <= status < 400:
        return f"LLM API answered a redirect ({status}); not followed."
    return f"LLM API error {status}: {message or 'no message'}"


def _call(
    path: str, key: str, body: dict | None = None, timeout: float = TIMEOUT
) -> object:
    data = json.dumps(body).encode() if body is not None else None
    headers = {
        "Authorization": f"x-api-key {key}",
        "Accept": "application/json",
        "User-Agent": "nodemaven-llm-skill/0.1",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(
        _base_url() + path,
        data=data,
        headers=headers,
        method="POST" if data is not None else "GET",
    )
    try:
        with _OPENER.open(request, timeout=timeout) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read()
        except (http.client.HTTPException, OSError):
            body = b""
        raise ApiError(_reason(exc.code, body, path)) from None
    except (urllib.error.URLError, http.client.HTTPException, OSError) as exc:
        raise ApiError(f"cannot reach the LLM API: {type(exc).__name__}") from None
    try:
        return json.loads(raw) if raw else {}
    except ValueError:
        raise ApiError("the LLM API answered with something that is not JSON") from None


def _answers(rows: object) -> list:
    out = []
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, dict):
            continue
        item = {k: row[k] for k in ROW_FIELDS if row.get(k) not in (None, "")}
        raw = row.get("raw_response")
        if isinstance(raw, dict) and isinstance(raw.get("text"), str):
            text = raw["text"]
            item["answer"] = text[:ANSWER_CHARS]
            if len(text) > ANSWER_CHARS:
                item["answer_truncated"] = True
            sources = []
            for source in (raw.get("sources") or [])[:MAX_SOURCES]:
                if isinstance(source, dict):
                    kept = {k: source[k] for k in ("title", "url") if source.get(k)}
                    if kept:
                        sources.append(kept)
            item["sources"] = sources
        out.append(item)
    return out


def results(request_id: str, key: str, timeout: float = TIMEOUT) -> dict:
    data = _call(f"results/{quote(request_id, safe='')}/", key, timeout=timeout)
    answers = _answers(data.get("results") if isinstance(data, dict) else None)
    pending = sum(1 for a in answers if a.get("status") == "pending")
    return {"request_id": request_id, "pending": pending, "answers": answers}


def ask(args: argparse.Namespace, key: str) -> dict:
    question = args.question.strip()
    if not question:
        raise ApiError("the question is empty")
    platforms = list(dict.fromkeys(args.platform or ["chatgpt"]))
    countries = list(dict.fromkeys(c.strip().lower() for c in args.country or ["us"]))
    if (args.region or args.city) and len(countries) > 1:
        raise ApiError("--region and --city go with a single --country")
    locations = [{"country": c} for c in countries]
    if args.region:
        locations[0]["region"] = args.region
    if args.city:
        locations[0]["city"] = args.city
    data = _call(
        "submit/",
        key,
        {"questions": [question], "platforms": platforms, "locations": locations},
    )
    request_id = data.get("request_id") if isinstance(data, dict) else None
    if not request_id:
        raise ApiError("the LLM API accepted the question but returned no request_id")
    deadline = time.monotonic() + max(0, min(args.wait, MAX_WAIT))
    while True:
        try:
            left = deadline - time.monotonic()
            out = results(str(request_id), key, max(5.0, min(TIMEOUT, left)))
        except ApiError as exc:
            raise ApiError(
                f"{exc} The question was accepted as request_id {request_id}; "
                "fetch it later with: llm.py results " + str(request_id)
            ) from None
        left = deadline - time.monotonic()
        if not out["pending"] or left <= 0:
            return out
        time.sleep(min(POLL_SECONDS, left))
        if deadline - time.monotonic() <= 0:
            return out


def main(argv: list | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    asking = commands.add_parser("ask", help="ask a question and wait for the answers")
    asking.add_argument("question")
    asking.add_argument(
        "--platform",
        action="append",
        choices=("chatgpt", "gemini"),
        help="repeat for both; default chatgpt",
    )
    asking.add_argument(
        "--country",
        action="append",
        help="two-letter country code; repeat to ask from several countries; default us",
    )
    asking.add_argument("--region")
    asking.add_argument("--city")
    asking.add_argument(
        "--wait", type=int, default=90, help="seconds to wait for the answers (max 600)"
    )
    fetching = commands.add_parser("results", help="answers for an earlier question")
    fetching.add_argument("request_id")
    commands.add_parser("balance", help="credits left")
    args = parser.parse_args(argv)

    key = os.environ.get("NODEMAVEN_APIKEY", "").strip()
    if not key:
        print(
            json.dumps(
                {
                    "error": "NODEMAVEN_APIKEY is not set. It is the API key from the "
                    "Profile section of the NodeMaven dashboard."
                }
            )
        )
        return 2
    try:
        if args.command == "ask":
            out = ask(args, key)
        elif args.command == "results":
            out = results(args.request_id, key)
        else:
            data = _call("balance/", key)
            out = {"balance": data.get("balance") if isinstance(data, dict) else None}
    except ApiError as exc:
        print(
            json.dumps(
                {"error": str(exc).replace(key, "<NODEMAVEN_APIKEY>")},
                ensure_ascii=False,
            )
        )
        return 1
    print(
        json.dumps(out, ensure_ascii=False, indent=2).replace(key, "<NODEMAVEN_APIKEY>")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

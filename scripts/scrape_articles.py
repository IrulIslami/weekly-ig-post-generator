import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

from googlenewsdecoder import gnewsdecoder
import requests
import trafilatura

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
}

SKIP_DOMAINS: set[str] = {
    "swa.co.id",
    "www.swa.co.id",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Decode Google News URLs and scrape full article text with fallback."
    )
    parser.add_argument(
        "--input",
        type=str,
        default=None,
        help="Path ke file JSON input. Jika kosong, membaca dari stdin.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Path file JSON output (opsional). Hasil tetap dicetak ke stdout.",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=4000,
        help="Batas maksimum karakter article_body (0 atau negatif untuk tanpa batas).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=20,
        help="Timeout HTTP request dalam detik.",
    )
    return parser.parse_args()


def load_items(input_arg: str | None) -> list[dict]:
    if input_arg:
        raw_text = Path(input_arg).read_text(encoding="utf-8")
    elif not sys.stdin.isatty():
        raw_text = sys.stdin.read()
    else:
        raise ValueError("Input kosong. Gunakan --input <file.json> atau alirkan JSON ke stdin.")

    parsed = json.loads(raw_text)
    if isinstance(parsed, list):
        items = parsed
    elif isinstance(parsed, dict):
        if isinstance(parsed.get("items"), list):
            items = parsed["items"]
        elif isinstance(parsed.get("articles"), list):
            items = parsed["articles"]
        else:
            items = [parsed]
    else:
        raise ValueError("Format input JSON harus berupa list object atau object berita.")

    return [item for item in items if isinstance(item, dict)]


def decode_gnews_url(url: str) -> tuple[str | None, str]:
    cleaned = url.strip()

    if not cleaned:
        return None, "empty_url"

    # URL publisher langsung tidak perlu didecode
    if "news.google.com" not in cleaned:
        return cleaned, "direct_url"

    try:
        result = gnewsdecoder(cleaned, interval=1)

    except Exception as e:
        print(f"Decoder error: {type(e).__name__}: {e}")
        return None, "decoder_exception"

    if not isinstance(result, dict):
        return None, "invalid_decoder_response"

    success = result.get("status", result.get("success", False))

    if not success:
        return None, "decode_failed"

    decoded_url = result.get("decoded_url")

    if not decoded_url:
        return None, "decoded_url_missing"

    return decoded_url, "success"


def is_skipped_domain(url: str | None) -> bool:
    if not url:
        return False
    raw_domain = urlparse(url).netloc.lower()
    normalized_domain = raw_domain.removeprefix("www.")
    return raw_domain in SKIP_DOMAINS or normalized_domain in SKIP_DOMAINS


def fetch_and_extract(url: str, timeout: int, max_chars: int) -> tuple[str, bool, str]:
    try:
        response = requests.get(
            url,
            headers=DEFAULT_HEADERS,
            timeout=timeout,
            allow_redirects=True,
        )
        response.raise_for_status()

        extracted = trafilatura.extract(
            response.text,
            include_comments=False,
            include_tables=True,
            favor_precision=True,
        )
        if not extracted or not extracted.strip():
            return "", False, "empty_content"

        body = extracted.strip()
        if max_chars and max_chars > 0:
            body = body[:max_chars]

        return body, True, "ok"
    except requests.Timeout:
        return "", False, "timeout"
    except requests.HTTPError as exc:
        code = exc.response.status_code if exc.response is not None else "unknown"
        return "", False, f"http_{code}"
    except Exception as exc:
        return "", False, f"scrape_error:{type(exc).__name__}"


def build_fallback_body(title: str, snippet: str, status: str) -> str:
    return (
        f"[NO FULL ARTICLE EXTRACTED - status={status}] "
        f"Only use verified facts from title/snippet. "
        f"Title: {title} | Snippet: {snippet}"
    )


def process_item(item: dict, timeout: int, max_chars: int) -> dict:
    title = (item.get("title") or "").strip()
    original_link = (item.get("link") or item.get("original_link") or "").strip()
    snippet = (item.get("contentSnippet") or item.get("snippet") or "").strip()

    decoded_url, decode_status = decode_gnews_url(original_link)
    resolved_url = decoded_url or original_link

    if decoded_url and is_skipped_domain(decoded_url):
        body, has_full_body, scrape_status = "", False, "skipped_disallowed_domain"
    elif decoded_url:
        body, has_full_body, scrape_status = fetch_and_extract(
            decoded_url,
            timeout=timeout,
            max_chars=max_chars,
        )
    else:
        body, has_full_body, scrape_status = "", False, decode_status

    if not has_full_body:
        body = build_fallback_body(title=title, snippet=snippet, status=scrape_status)

    return {
        "title": title,
        "original_link": original_link,
        "resolved_url": resolved_url,
        "scrape_status": scrape_status,
        "has_full_body": has_full_body,
        "article_body": body,
    }


def write_output(results: list[dict], output_arg: str | None) -> None:
    serialized = json.dumps(results, indent=2, ensure_ascii=False)
    if output_arg:
        out_path = Path(output_arg)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(serialized + "\n", encoding="utf-8")
    sys.stdout.write(serialized + "\n")


def main() -> None:
    args = parse_args()
    try:
        items = load_items(args.input)
        results = [
            process_item(item, timeout=args.timeout, max_chars=args.max_chars)
            for item in items
        ]
        write_output(results, args.output)
    except Exception as exc:
        err = {"error": str(exc)}
        sys.stderr.write(json.dumps(err, ensure_ascii=False) + "\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
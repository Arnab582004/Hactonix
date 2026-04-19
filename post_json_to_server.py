import argparse
import json
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


def _normalize_candidate_urls(server_url: str):
    candidates = [server_url]

    parsed = urlparse(server_url)
    path = parsed.path.rstrip("/")
    if path.endswith("/api/v1/report"):
        candidates.append(server_url[: -len("/api/v1/report")] + "/api/v1/exchange")
    elif path.endswith("/api/v1/exchange"):
        candidates.append(server_url[: -len("/api/v1/exchange")] + "/api/v1/report")

    # Keep unique order.
    unique_candidates = []
    for url in candidates:
        if url not in unique_candidates:
            unique_candidates.append(url)
    return unique_candidates


def post_json(json_path: Path, server_url: str, timeout: int):
    if not json_path.exists():
        raise FileNotFoundError(f"JSON file not found: {json_path}")

    with json_path.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    body = json.dumps(payload).encode("utf-8")
    last_error = None
    for candidate_url in _normalize_candidate_urls(server_url):
        request = Request(
            candidate_url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=timeout) as response:
                response_text = response.read().decode("utf-8")
            return json.loads(response_text), candidate_url
        except HTTPError as e:
            last_error = e
            # Try alternate endpoint if current endpoint is missing.
            if e.code == 404:
                continue
            raise

    if last_error is not None:
        raise last_error
    raise RuntimeError("Could not post JSON to any candidate server endpoint.")


def main():
    parser = argparse.ArgumentParser(
        description="Read a JSON file and post it to the medical AI server."
    )
    parser.add_argument(
        "json_name",
        help="JSON filename or path to send (example: spectru-reading.json)",
    )
    parser.add_argument(
        "--dir",
        default=".",
        help="Directory to look for json_name when a relative filename is used.",
    )
    parser.add_argument(
        "--url",
        default="http://127.0.0.1:8000/api/v1/exchange",
        help="POST endpoint for the server.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="HTTP timeout in seconds.",
    )
    args = parser.parse_args()

    json_arg = Path(args.json_name)
    if json_arg.is_absolute():
        json_path = json_arg
    else:
        json_path = Path(args.dir) / json_arg

    try:
        result, used_url = post_json(json_path=json_path, server_url=args.url, timeout=args.timeout)
    except FileNotFoundError as e:
        print(str(e))
        sys.exit(1)
    except json.JSONDecodeError:
        print("Input file is not valid JSON.")
        sys.exit(1)
    except HTTPError as e:
        error_text = e.read().decode("utf-8", errors="replace")
        print(f"Server returned HTTP {e.code}: {error_text}")
        sys.exit(1)
    except URLError as e:
        print(f"Could not connect to server: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)

    print("POST succeeded.")
    print(f"Endpoint used: {used_url}")
    print(f"Request ID: {result.get('request_id', 'N/A')}")
    print(f"Status: {result.get('status', 'N/A')}")

    website_message = result.get("website_message")
    if website_message:
        print("\nWebsite Message:")
        print(website_message)

    clinical_text = result.get("full_clinical_text")
    if clinical_text:
        print("\nClinical Text:")
        print(clinical_text)

    print("\nFull Server Response JSON:")
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()

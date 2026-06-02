import os
import sys
import json
import hmac
import hashlib
from datetime import datetime, timezone
import urllib.request
import urllib.error

def main():
    # Fetch environment variables injected by GitHub Actions
    run_id = os.environ.get("GITHUB_RUN_ID")
    repository = os.environ.get("GITHUB_REPOSITORY")
    server_url = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    
    # Safely fetch the secret with a default value for testing purposes
    signing_secret = os.environ.get("B12_SIGNING_SECRET", "hello-there-from-b12").encode('utf-8')

    if not run_id or not repository:
        print("Error: Missing required GitHub environment variables.", file=sys.stderr)
        sys.exit(1)

    # Construct the dynamic action run link
    action_run_link = f"{server_url}/{repository}/actions/runs/{run_id}"

    # Generate current ISO 8601 timestamp with milliseconds precision
    # e.g., 2026-01-06T16:59:37.571Z
    now = datetime.now(timezone.utc)
    timestamp = now.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

    # Construct the payload dictionary
    payload_dict = {
        "timestamp": timestamp,
        "name": "Satvik Singh",
        "email": "jaisatvik@gmail.com",
        "resume_link": "https://drive.google.com/file/d/1_85NjWBOauDr7w6gjktR1lkYiRc0_SRb/view?usp=sharing",
        "repository_link": "https://github.com/S-atvikSingh",
        "action_run_link": action_run_link
    }

    # Canonicalize JSON: sort keys, strip whitespace, and encode as UTF-8
    payload_bytes = json.dumps(
        payload_dict, 
        sort_keys=True, 
        separators=(',', ':'), 
        ensure_ascii=False
    ).encode('utf-8')

    # Compute the HMAC-SHA256 signature
    signature = hmac.new(signing_secret, payload_bytes, hashlib.sha256).hexdigest()
    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": f"sha256={signature}"
    }

    # POST the payload using urllib 
    url = "https://b12.io/apply/submission"
    req = urllib.request.Request(url, data=payload_bytes, headers=headers, method="POST")

    print("Sending payload...")
    try:
        with urllib.request.urlopen(req) as response:
            response_body = response.read().decode('utf-8')
            
            # Parse response to extract the receipt
            try:
                res_json = json.loads(response_body)
                receipt = res_json.get("receipt")
                if receipt:
                    print(f"Submission Successful!")
                    print(f"Receipt: {receipt}")
                else:
                    print(f"Success, but no receipt found. Full response: {response_body}")
            except json.JSONDecodeError:
                print(f"Success, raw response: {response_body}")

    except urllib.error.HTTPError as e:
        print(f"HTTP Error {e.code}: {e.read().decode('utf-8')}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"URL Error: {e.reason}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
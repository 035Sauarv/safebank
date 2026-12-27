import json
import urllib.error
import urllib.request
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

BASE_URL = "http://127.0.0.1:8200"


def reserve(_):
    body = {"payment_id": str(uuid.uuid4()), "account_id": 1, "amount": 1000}
    request = urllib.request.Request(
        f"{BASE_URL}/reserve",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


with ThreadPoolExecutor(max_workers=100) as pool:
    results = Counter(pool.map(reserve, range(100)))

print("Results:", dict(results))

with urllib.request.urlopen(f"{BASE_URL}/accounts/1") as response:
    print("Account:", json.load(response))

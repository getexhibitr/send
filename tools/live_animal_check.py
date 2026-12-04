"""ES-02: what does EasyPost's live_animal option do to USPS rates?

Run with an EasyPost TEST key only (it refuses anything else). Test shipments
cost nothing. Nothing is bought.

    python tools/live_animal_check.py

It asks for the key without showing it, then quotes the same box three times
(no live animal, DAY_OLD_POULTRY, ADULT_BIRDS) and prints the USPS rates side
by side, so we can see whether the option filters services and whether the
$15.00 Priority / $7.50 Express live-animal fees are in the price.
"""

import base64
import getpass
import json
import sys
import urllib.error
import urllib.request

API = "https://api.easypost.com/v2/shipments"

# Made-up sample addresses (real, deliverable public buildings are not needed in test mode).
FROM = {"name": "Sample Hatchery", "street1": "100 Main St", "city": "Des Moines",
        "state": "IA", "zip": "50309", "country": "US", "phone": "5555550100"}
TO = {"name": "Sample Buyer", "street1": "200 Oak Ave", "city": "Austin",
      "state": "TX", "zip": "78701", "country": "US", "phone": "5555550101"}
PARCEL = {"length": 12, "width": 9, "height": 6, "weight": 48}  # oz, a chick box

CASES = [("No live animal", None), ("Day-old poultry", "DAY_OLD_POULTRY"), ("Adult birds", "ADULT_BIRDS")]


def quote(key: str, live_animal: str | None) -> dict:
    shipment = {"from_address": FROM, "to_address": TO, "parcel": PARCEL, "options": {}}
    if live_animal:
        shipment["options"]["live_animal"] = live_animal
    req = urllib.request.Request(
        API,
        data=json.dumps({"shipment": shipment}).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Basic " + base64.b64encode(f"{key}:".encode()).decode(),
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        return {"error": json.loads(exc.read() or b"{}").get("error", {"message": str(exc)})}


def main() -> int:
    key = getpass.getpass("EasyPost TEST key (input hidden): ").strip()
    if not key.startswith("EZTK"):
        print("That isn't a Test key (Test keys start with EZTK). Stopping; nothing was sent.")
        return 1

    results = {}
    for label, value in CASES:
        data = quote(key, value)
        if "error" in data:
            print(f"\n{label}: EasyPost error: {data['error'].get('message')}")
            for e in data["error"].get("errors", []) or []:
                print(f"   - {e}")
            continue
        usps = {r["service"]: float(r["rate"]) for r in data.get("rates", []) if r.get("carrier") == "USPS"}
        results[label] = usps
        msgs = [m.get("message") for m in data.get("messages", [])]
        print(f"\n{label}: {len(usps)} USPS services")
        for service, rate in sorted(usps.items(), key=lambda x: x[1]):
            print(f"   {service:<28} ${rate:>8.2f}")
        for m in msgs:
            print(f"   message: {m}")

    base = results.get("No live animal", {})
    for label in ("Day-old poultry", "Adult birds"):
        if label not in results:
            continue
        print(f"\n{label} vs. no live animal:")
        for service in sorted(set(base) | set(results[label])):
            a, b = base.get(service), results[label].get(service)
            if a is None or b is None:
                print(f"   {service:<28} {'only with live animal' if a is None else 'removed by live animal'}")
            else:
                print(f"   {service:<28} {b - a:+.2f}")
    print("\nCopy everything above into the thread; no key is printed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

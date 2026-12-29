"""Look up appliance manuals by model or product number using one public HTTPS GET."""

import argparse
import http.client
import json
import re
import time
from urllib.parse import quote


def lookup(field, code):
    path = "/library/{}/{}.json".format(field, quote(code, safe=""))
    connection = http.client.HTTPSConnection("api.operandi.cc", timeout=15)
    try:
        connection.request("GET", path, headers={
            "User-Agent": "Operandi-Manual-Lookup/1.0 (+https://operandi.cc/docs/)",
            "Accept": "application/json",
        })
        response = connection.getresponse()
        if response.status == 404:
            return []
        if response.status != 200:
            raise OSError("HTTP {}".format(response.status))
        return json.load(response)["records"]
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code", help="full model code or, with --pnc, nine-digit product number")
    parser.add_argument("--pnc", action="store_true", help="look up a product number")
    args = parser.parse_args()
    code = args.code.strip().upper()
    if args.pnc:
        code = code.replace(" ", "")
        if not re.fullmatch(r"[0-9]{9}", code):
            parser.error("Use all nine product number digits, including leading zeros.")
    if not code:
        parser.error("Enter a model code.")

    try:
        records = lookup("pnc" if args.pnc else "model", code)
    except (OSError, http.client.HTTPException, ValueError, KeyError) as error:
        raise SystemExit("Lookup failed. Coverage unknown. {}".format(error)) from error
    if not records:
        raise SystemExit("No catalogue entry for {}.".format(code))

    for record in records:
        print(record["brand"], record["model"], "· PNC", record.get("product_number") or "unknown")
        print("Manufacturer:", record["manufacturer_url"])
        packages = record.get("packages") or []
        if not packages:
            print("No Operandi download listed.")
        for package in packages:
            expires = package.get("expires_unix")
            if expires is not None and time.time() >= expires:
                print("Expired download omitted.")
                continue
            print("Language:", package.get("language") or "unknown",
                  "· Listed revision:", package.get("listed_revision") or "unknown")
            print("File:", package["url"])
            print("Bytes:", package["bytes"], "· SHA-256:", package["sha256"])


if __name__ == "__main__":
    main()

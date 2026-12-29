"""Opt-in live acceptance. Pass the installed operandi-mcp executable as argument 1."""
import hashlib
import http.client
import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import tempfile


def ask(process, key, method, params):
    raw = json.dumps(dict(id=key, jsonrpc="2.0", method=method, params=params))
    process.stdin.write((raw + "\n").encode())
    process.stdin.flush()
    with selectors.DefaultSelector() as ready:
        ready.register(process.stdout, selectors.EVENT_READ)
        if not ready.select(30):
            raise TimeoutError("No tool response")
    response = json.loads(process.stdout.readline())
    assert response["id"] == key and "result" in response, response
    return response["result"]


def validate(process):
    info = ask(process, 1, "initialize", {"protocolVersion": "2025-11-25",
                                         "capabilities": {}, "clientInfo": {"name": "QA", "version": "1"}})
    assert info["serverInfo"] == {"name": "operandi", "version": "2.0.0"}
    process.stdin.write(b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
    names = [tool["name"] for tool in ask(process, 2, "tools/list", {})["tools"]]
    assert names == ["lookup_manual", "find_manual_pages", "read_manual_page"]
    print("Handshake and tool listing passed", names)
    request_ids = iter(range(3, 100))

    def call(name, **args):
        reply = ask(process, next(request_ids), "tools/call", {"name": name, "arguments": args})
        assert not reply["isError"], reply["content"]
        assert json.loads(reply["content"][0]["text"]) == reply["structuredContent"]
        return reply["structuredContent"]

    result = call("lookup_manual", model="GU8200A2SNW")
    by_pnc = call("lookup_manual", product_number="911 484 022")
    assert result["records"] == by_pnc["records"]
    file, = result["records"][0]["packages"]
    assert file["product_number"] == "911484022" and file["model"] == "GU8200A2SNW"
    connection = http.client.HTTPSConnection("operandi.cc", timeout=12)
    try:
        connection.request("GET", "/library/files/" + file["sha256"] + ".opkg", headers={
            "User-Agent": "Operandi-QA/1.0", "X-Operandi-Monitor": "1"})
        response = connection.getresponse()
        data = response.read(file["bytes"] + 1)
        assert response.status == 200 and len(data) == file["bytes"]
        assert hashlib.sha256(data).hexdigest() == file["sha256"]
    finally:
        connection.close()
    print("Same model and product number. Verified transfer", len(data), file["sha256"])
    page = call("read_manual_page", model="GU8200A2SNW", sha256=file["sha256"], page=6)
    assert page["page"]["lines"]["6.2"] == "12 Cutlery drawer"
    assert call("lookup_manual", model="WGB246AXUC")["status"] == "manufacturer_only"
    assert call("lookup_manual", model="ZCV69350XA")["status"] == "ambiguous"
    assert call("lookup_manual", model="WGB246AXUC012")["status"] == "not_found"
    assert call("lookup_manual", model="GU8200A2SNW", product_number="911484023")["status"] == "not_found"
    print("Cross-page label, manufacturer-only, ambiguous, missing and conflicting cases passed")
    model = "EW6T5137AG"
    record, = call("lookup_manual", model=model)["records"]
    washer, = record["packages"]
    matches = call("find_manual_pages", model=model, sha256=washer["sha256"], query="Outdoor")
    assert any(hit["page"] == 15 for hit in matches["matches"])
    pg = call("read_manual_page", model=model, sha256=washer["sha256"], page=15)["page"]
    assert pg["lines"]["15.20"] == "2 kg" and pg["lines"]["15.22"] == "1 kg"
    assert "water repellent" in pg["footnote_lines"]["16.40"]
    assert "Washing programme" in pg["footnote_lines"]["16.39"]
    print("Outdoor table verified on page 15 with footnotes 4 and 5 on page 16")


def main():
    if not __debug__:
        raise RuntimeError("Run acceptance without -O.")
    executable = str(Path(sys.argv[1]).resolve(strict=True))
    with tempfile.TemporaryDirectory() as work:
        env = {"HOME": work, "PATH": os.defpath, "OPERANDI_MONITOR": "1", "PYTHONDONTWRITEBYTECODE": "1"}
        with subprocess.Popen([executable], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              env=env, cwd=work) as process:
            try:
                validate(process)
            finally:
                process.stdin.close()
                if process.wait(timeout=5) != 0:
                    raise RuntimeError("Reader terminated unexpectedly")
        assert not list(Path(work).iterdir()), "Reader wrote to an empty home"


if __name__ == "__main__":
    main()

"""Offline checks for catalogue binding, expiry, failure paths and page integrity."""
import hashlib
import io
import json
import unittest
import zipfile
from unittest.mock import patch

import operandi_mcp_server as server


def rpc(method, **params):
    return server.handle({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})


def tool(name, **args):
    return rpc("tools/call", name=name, arguments=args)["result"]


class Client(unittest.TestCase):
    def setUp(self):
        request = patch.object(server, "get")
        self.get = request.start()
        self.addCleanup(request.stop)
        self.row = dict(model="A1", product_number="912345678", brand="Example",
                        manufacturer_url="https://example.com/manual")
        self.manual = dict(identity=dict(brand="Example", model="A1", variant="912345678"),
                           source=dict(sha256="b" * 64, pages=1), limitations=[], assets={},
                           pages=[dict(number=1, lines=[dict(id="1.1", text="Outdoor")],
                                       tables=[], symbols=[], marks=[], slices=[], reading={},
                                       figures=[])], footnotes=[])
        self.pack()

    def pack(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as archive:
            archive.writestr("manual.json", json.dumps(self.manual))
        self.raw = buf.getvalue()
        self.digest = hashlib.sha256(self.raw).hexdigest()
        self.file = dict(self.row, pages=1, bytes=len(self.raw), sha256=self.digest,
                         source_sha256="b" * 64, url="https://operandi.cc/library/files/" + self.digest + ".opkg")
        self.row["packages"] = [self.file]

    def response(self):
        return json.dumps(dict(format="operandi.directory.1", match_by="model", identifier="A1",
                               records=[self.row], listings=1)).encode()

    def read(self):
        return tool("read_manual_page", model="A1", sha256=self.digest, page=1)

    def test_protocol(self):
        self.assertEqual(rpc("initialize", protocolVersion="2025-06-18")["result"]["protocolVersion"],
                         "2025-06-18")
        self.assertIn(server.MODERN, rpc("server/discover")["result"]["supportedVersions"])
        key = "io.modelcontextprotocol/protocolVersion"
        self.assertEqual(rpc("tools/list", _meta={key: "unsupported"})["error"]["code"], -32022)
        listed = rpc("tools/list", _meta={key: server.MODERN})["result"]
        self.assertEqual(listed["cacheScope"], "public")
        self.assertTrue(all(t["annotations"]["readOnlyHint"] for t in listed["tools"]))
        self.assertIsNone(server.handle(dict(jsonrpc="2.0", method="notifications/initialized")))
        self.assertEqual(rpc("tools/call", name="get_operation_package")["error"]["code"], -32602)
        self.get.assert_not_called()

    def test_input_rejection_precedes_network(self):
        for args in ({}, {"model": "ABC/12"}, {"product_number": 912345678}, {"model": 10},
                     {"model": "A1", "url": "https://example.org"}, {"model": "A1", "brand": ""}):
            self.assertTrue(tool("lookup_manual", **args)["isError"])
        for page in [True, 0, "x"]:
            self.assertTrue(tool("read_manual_page", model="A1", page=page, sha256=self.digest)["isError"])
        self.get.assert_not_called()

    def test_exact_lookup_brand_pnc_and_edition(self):
        self.get.return_value = self.response()
        for filters in [{"brand": "ABC"}, {"product_number": "912345679"}]:
            self.assertEqual(tool("lookup_manual", model="A1", **filters)["structuredContent"]["records"], [])
        second_digest = "d" * 64
        self.row["packages"].append(dict(self.file, sha256=second_digest,
                                          url=self.file["url"].replace(self.digest, second_digest)))
        self.get.return_value = self.response()
        ambiguous = tool("lookup_manual", model="a1")["structuredContent"]
        self.assertEqual(ambiguous["status"], "ambiguous")
        self.assertEqual(len(ambiguous["records"][0]["packages"]), 2)
        self.file["expires_unix"] = 1
        self.get.return_value = self.response()
        self.assertTrue(self.read()["isError"])
        self.assertEqual(tool("lookup_manual", model="a1")["structuredContent"]["status"], "available")

    def test_withdrawal_after_success_and_withdrawal_at_file(self):
        self.get.side_effect = [self.response(), self.raw, None, self.response(), None]
        self.assertEqual(self.read()["structuredContent"]["page"]["lines"]["1.1"], "Outdoor")
        self.assertTrue(self.read()["isError"])
        self.assertTrue(self.read()["isError"])
        self.assertEqual(self.get.call_count, 5)

    def test_expired_records_never_fetch_a_package(self):
        self.file["expires_unix"] = 1
        self.get.return_value = self.response()
        self.assertEqual(tool("lookup_manual", model="a1")["structuredContent"]["status"], "expired")
        self.assertTrue(self.read()["isError"])
        self.assertEqual(self.get.call_count, 2)

    def test_malformed_and_duplicate_records(self):
        for invalid in [b"{}", b"{", b'{"a":1,"a":2}', b'{"val":NaN}', b"wrong"]:
            self.get.return_value = invalid
            self.assertTrue(tool("lookup_manual", model="a1")["isError"])
        for wrong in [dict(model="A11"), dict(product_number="912345671"), dict(url="https://example.com")]:
            self.row["packages"] = [dict(self.file, **wrong)]
            self.get.return_value = self.response()
            self.assertTrue(self.read()["isError"])

    def test_tampering_and_source_mismatch(self):
        self.get.side_effect = [self.response(), b"x" + self.raw[1:]]
        self.assertTrue(self.read()["isError"])
        for bad in [dict(brand="Other"), dict(model="A2"), dict(variant="912345679")]:
            self.manual["identity"] = dict(brand="Example", model="A1", variant="912345678")
            self.manual["identity"].update(bad)
            self.pack()
            self.get.side_effect = [self.response(), self.raw]
            self.assertTrue(self.read()["isError"])
        self.manual["identity"] = dict(brand="Example", model="A1", variant="912345678")
        self.manual["source"]["sha256"] = "a" * 64
        self.pack()
        self.get.side_effect = [self.response(), self.raw]
        self.assertTrue(self.read()["isError"])

    def test_unreachable_vs_not_found(self):
        self.get.side_effect = [TimeoutError("secret"), None]
        error = tool("lookup_manual", model="A1")
        self.assertTrue(error["isError"])
        self.assertNotIn("secret", str(error))
        self.assertEqual(tool("lookup_manual", model="A1")["structuredContent"]["status"], "not_found")

    def test_http_statuses_and_no_credentials(self):
        with patch.object(server.http.client, "HTTPSConnection") as constructor:
            response = constructor.return_value.getresponse.return_value
            with patch.dict(server.os.environ, {"OPERANDI_API_KEY": "never-send", "OPERANDI_MONITOR": "1"}):
                for response.status in (301, 302, 307, 401, 403, 410, 500):
                    with self.assertRaises(server.ManualError):
                        actual_get("operandi.cc", "/path", 20)
                headers = constructor.return_value.request.call_args.kwargs["headers"]
                self.assertNotIn("Authorization", headers)
                self.assertEqual(headers["X-Operandi-Monitor"], "1")


actual_get = server.get

if __name__ == "__main__":
    unittest.main()

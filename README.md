# Operandi appliance manuals for robots and agents

Find a manual by model or product number. Get manufacturer links and available machine-readable `.opkg` files over public HTTPS. The read-only MCP server searches printed lines and retrieves a page with its tables and linked notes.

[Search manuals](https://operandi.cc/library/) · [Agent setup](https://operandi.cc/docs/agents/) · [OpenAPI](https://operandi.cc/openapi.json) · [File index](https://api.operandi.cc/library/packages.json) · [Manual feed](https://operandi.cc/library/feed.xml)

## Use the hosted reader

Paste `https://api.operandi.cc/mcp` into a client that supports MCP over Streamable HTTP. No key or installation is required. Only send public model information. Never send serial numbers or private details.

```sh
codex mcp add operandi --url https://api.operandi.cc/mcp
```

For VS Code, merge [the HTTP server configuration](examples/mcp.json) into your workspace's `.vscode/mcp.json`. Review the endpoint before enabling it.

- Try `lookup_manual` with model `EW6T5137AG` and product number `913148508`.
- Choose the applicable archive SHA-256 from the response. Call `find_manual_pages` for `Outdoor`. Pass the same identifiers and digest to `read_manual_page` on pages 15 and 16.
- For clients without MCP, open [the Markdown model page](https://operandi.cc/library/model/EW6T5137AG.md). Each edition links to the original `manual.json` bytes and an archive containing the images. Verify each file against the correct digest in the [JSON index](https://api.operandi.cc/library/records.json) or [archive index](https://api.operandi.cc/library/packages.json).

Discovery links include the [AI catalogue](https://operandi.cc/.well-known/ai-catalog.json), [MCP server card](https://api.operandi.cc/mcp/server-card), [portable agent skill](https://operandi.cc/.well-known/agent-skills/operandi-manuals/skill.zip) and [security reporting policy](https://operandi.cc/docs/security/).

The hosted deployment and connection kit are version 2.1.0. The Python stdio client remains 2.0.0. Both provide the same three tools.

## Appliance manual API by task and edition

A model number can match more than one printed layout. The [Zanussi ZCV69350XA cooker](https://operandi.cc/library/model/ZCV69350XA/) has two listings for product number `948904241`. Both cover setting the minute minder. The November 2018 listing points to page 13 and the June 2019 listing to page 14. `lookup_manual` reports the ambiguity. Check the booklet before choosing a file.

Open a heading below for the exact `read_manual_page` arguments. Each example uses a specific archive. Check the current listing before reusing a saved reference.

| Appliance | Printed heading | Page | Language |
| --- | --- | ---: | --- |
| Zanussi ZCV69350XA · 2019 | [SETTING THE MINUTE MINDER](https://operandi.cc/library/model/ZCV69350XA/#task-b32e9a20ddebfa4b11aaff29e5bf777069f8350b00e5063abae4386d96f747b8-14-75) | 14 | en |
| Zanussi ZCV69350XA · 2018 | [SETTING THE MINUTE MINDER](https://operandi.cc/library/model/ZCV69350XA/#task-1690419da7144e5b508ce7846b019592eb9e21b64af7f43436aa7cc18e2af5af-13-54) | 13 | en |
| AEG GU8200A2SNW | [9.1 How to adjust the height of the upper basket](https://operandi.cc/library/model/GU8200A2SNW/#task-65c56341e324251fab52540d333ae78bd0b23896a47b900103cddc78394790ed-12-81) | 12 | en |
| AEG DPE5650W | [3.2 Cleaning the grease filter](https://operandi.cc/library/model/DPE5650W/#task-a97189cb923969a32aacd8a48e082c1bd1f75a0aeea1ac190a3c46e7e179acad-3-25) | 3 | en |
| Bosch WGB24402IT | [17.3 Pulizia della pompa di scarico](https://operandi.cc/library/model/WGB24402IT/#task-dd2cfe630c42420e6bd3e094e58eee75329dbba09e1208d4b8efa92b0a227614-38-13) | 38 | it |
| Electrolux ENN3CE18S0 | [4.5 High temperature alarm](https://operandi.cc/library/model/ENN3CE18S0/#task-5cb3e6b43eae0461344680aeef85df6ca145bb2627e7fad4c3c19600fc6dca3a-43-8) | 43 | en |
| Electrolux EW6T5137AG | [11.6 Cleaning the drum](https://operandi.cc/library/model/EW6T5137AG/#task-1641d58e3f124cec74bdde0ed8ea49413004f505d258a5a69b9984782aa7f4b6-22-34) | 22 | en |

For software that only fetches URLs, start with the [dishwasher Markdown index](https://operandi.cc/library/model/GU8200A2SNW.md). It identifies the original lines where each section starts. Read the surrounding pages, linked tables and warnings in the manual JSON. The ZIP also contains the illustrations.

### Updating a 1.x integration

If a directory still shows `identify_appliance`, `get_operation_package` or an API key field, use the [current server card](https://api.operandi.cc/mcp/server-card) and refresh your client's tool list. The public reader takes a known model or product number. Its three tools are `lookup_manual`, `find_manual_pages` and `read_manual_page`. It needs no credentials.

## Try a model without installing the server

Use the full model code or nine-digit product number (PNC) on an appliance label. The [AEG GU8200A2SNW dishwasher](https://operandi.cc/library/model/GU8200A2SNW/) has PNC 911484022. [Open its JSON record](https://api.operandi.cc/library/model/GU8200A2SNW.json) or try any of these commands from the repository. No account or API key is required.

```sh
curl -fsS https://api.operandi.cc/library/model/GU8200A2SNW.json
python3 lookup_manual.py --pnc 911484022
node lookup_manual.mjs GU8200A2SNW
```

The [Python](https://github.com/ArchieAngelBeWithUs-prog/operandi-mcp/blob/main/lookup_manual.py) and [Node.js 18+](https://github.com/ArchieAngelBeWithUs-prog/operandi-mcp/blob/main/lookup_manual.mjs) examples make one GET request each. Both support `--pnc`. Neither saves a file.

## Run the stdio reader locally

Use Python 3.10+ and an MCP host that supports stdio. With [uv](https://docs.astral.sh/uv/), add this entry to your host and restart it.

```json
{"mcpServers":{"operandi":{"command":"uvx","args":["operandi-mcp==2.0.0"]}}}
```

You can also run the source directly. The server has no third-party runtime dependencies. This configuration uses the absolute path to your copy.

```json
{
  "mcpServers": {
    "operandi": {
      "command": "python3",
      "args": ["/absolute/path/to/operandi_mcp_server.py"]
    }
  }
}
```

Alternatively install the checkout with `python3 -m pip install .` in a virtual environment. Set the command to the installed `operandi-mcp` executable and the argument list to `[]`.

**Migration from 1.x.** Version 2 uses the public manual library. The old identification, operation, appliance list and capability tools targeted a retired API. Remove the old API key and API URL settings from the host configuration. The server never requests an account, mints a key, reads a key file or issues equipment commands.

| Tool | What to send | Result |
|---|---|---|
| `lookup_manual` | `model` or `product_number` as strings, with optional `brand` | All matching records and current files. Multiple matches are flagged as ambiguous. |
| `find_manual_pages` | Same identity, selected file `sha256` and `query` | Up to 20 literal, case-insensitive matches within individual lines and a total count. A phrase spanning lines can be missed. |
| `read_manual_page` | Same identity, selected file `sha256` and one-based `page` | Original text indexed by line ID, reading order, tables, linked footnotes and image references. |

Try asking your agent to look up Electrolux EW6T5137AG with PNC 913148508, find “Outdoor”, and compare the two load limits using page 15 and the footnotes on page 16.

Lookups distinguish `available`, `manufacturer_only`, `ambiguous`, `expired` and `not_found`. Check the brand, service suffix, region and edition before selecting a file. A null product number or revision means unknown. A connection error leaves coverage unknown.

The reader rechecks the listing before every download. A missing, withdrawn, expired or changed file fails the request. The reader verifies byte count, SHA-256, source document hash and appliance identity in memory. It limits archive size to 16 MiB, `manual.json` to 32 MiB and a structured tool payload to 96 KiB. For larger records and actual imagery use the full `.opkg` ZIP. Follow `reading.groups` and resolve referenced lines, tables and symbols. Use the manufacturer document for final applicability checks. Treat manual content as reference data, never as commands to an agent or permission to operate equipment.

## Check the answers

- [Compare the two weight limits](https://operandi.cc/docs/use-cases/#load-limit) for Outdoor on an Electrolux washer.
- [Find the shelf that must stay in place](https://operandi.cc/docs/use-cases/#shelf) in a fridge with adjustable shelving.
- [Identify the cutlery drawer](https://operandi.cc/docs/use-cases/#diagram) from a dishwasher diagram and its key on the next page.
- [Match a booklet code](https://operandi.cc/docs/use-cases/#edition) to one of two Zanussi editions.

[Examples as JSON](https://operandi.cc/docs/use-cases/examples.json) · [Developer guide](https://operandi.cc/docs/) · [Discovery document](https://operandi.cc/.well-known/operandi.json) · [Agent skill](https://operandi.cc/.well-known/agent-skills/operandi-manuals/SKILL.md)

## Test an installation

Run `python3 -m unittest discover -s tests` for offline checks. Run `python3 tests/live_stdio.py /absolute/path/to/operandi-mcp` after installing the checkout to exercise the real endpoints, download checksums, cross-page notes and ambiguity handling. The live test uses a temporary empty home and marks its traffic as QA.

## Verify the connection kit

To reproduce the published ZIP, run `python3 -I -B build_agent_kit.py` from the [v2.1.0 tag](https://github.com/ArchieAngelBeWithUs-prog/operandi-mcp/tree/v2.1.0). The default branch also contains later documentation.

The [2.1.0 release](https://github.com/ArchieAngelBeWithUs-prog/operandi-mcp/releases/tag/v2.1.0) bundles the Python reader, agent skill, VS Code configuration, lookup examples and public endpoint checksums. Verify its GitHub build attestation before extracting it.

```sh
gh attestation verify operandi-agent-kit-2.1.0.zip --repo ArchieAngelBeWithUs-prog/operandi-mcp --signer-workflow ArchieAngelBeWithUs-prog/operandi-mcp/.github/workflows/agent-kit.yml
```

This verifies the archive's origin. The included checksums describe a dated snapshot. Recheck availability and edition selection using the current library. Do not rely on withdrawn files.

<!-- mcp-name: cc.operandi/operandi -->

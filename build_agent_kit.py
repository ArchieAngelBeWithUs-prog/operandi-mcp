"""Reproduce the portable, data-only distribution of the agent integration files."""
from pathlib import Path
import hashlib
import json
from zipfile import ZipFile, ZipInfo

FILES = ("README.md", "SECURITY.md", "server.json", "site-checksums.json", "operandi_mcp_server.py",
         "lookup_manual.py", "lookup_manual.mjs", "skills/operandi-manuals/SKILL.md",
         "examples/mcp.json", "examples/ai-catalog.json", "examples/server-card.json")


def build():
    base = Path(__file__).resolve().parent
    data = {}
    for name in sorted(FILES):
        item = base / name
        if not item.is_file() or item.resolve() != item:
            raise ValueError(name)
        data[name] = item.read_bytes()
    card = json.loads(data['examples/server-card.json'])
    server = json.loads(data['server.json'])
    remote, = card['remotes']
    if (server['name'] != card['name'] or server['version'] != card['version']
            or server['version'] != '2.1.0' or remote['url'] != 'https://api.operandi.cc/mcp'
            or server['remotes'] != [{'type': 'streamable-http', 'url': remote['url']}]
            or json.loads(data['examples/mcp.json'])['servers']['operandi']['url'] != remote['url']):
        raise ValueError("Inconsistent remote connection")
    index = json.loads(data['site-checksums.json'])['sha256']
    for name, url in [('examples/server-card.json','https://api.operandi.cc/mcp/server-card'),
                      ('examples/mcp.json','https://operandi.cc/docs/agents/mcp.json'),
                      ('examples/ai-catalog.json','https://operandi.cc/.well-known/ai-catalog.json'),
                      ('skills/operandi-manuals/SKILL.md','https://operandi.cc/.well-known/agent-skills/operandi-manuals/SKILL.md')]:
        if hashlib.sha256(data[name]).hexdigest() != index[url]:
            raise ValueError(name)
    out = Path('operandi-agent-kit-2.1.0.zip')
    with ZipFile(out, 'x') as z:
        for name, body in data.items():
            entry = ZipInfo('operandi-agent-kit/' + name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, body)
    print(hashlib.sha256(out.read_bytes()).hexdigest(), out.name)


if __name__ == '__main__':
    build()

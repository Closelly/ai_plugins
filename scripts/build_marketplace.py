#!/usr/bin/env python3
"""Build and inspect a portable OpenAI Marketplace package, separate from legacy releases."""
import argparse
import json
import re
import struct
import sys
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_SKILLS = {"closelly-interactive", "create-activities", "create-courses", "instructional-design", "mcp-business"}
EXPECTED_SCOPES = {
    "mcp.clients.students.read", "mcp.clients.progress.read",
    "mcp.clients.reports.read", "mcp.clients.export",
}
ENDPOINT = "https://auth.closelly.com/mcp/business"
CATEGORIES = {"Business & Operations", "Communication", "Creativity", "Data & Analytics",
              "Developer Tools", "Education & Research", "Entertainment", "Finance",
              "Healthcare", "Other", "Productivity", "Scientific Research", "Security", "Travel"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def https(value):
    if not isinstance(value, str):
        return False
    url = urlparse(value)
    return url.scheme == "https" and bool(url.hostname) and not url.username and not url.password and not url.fragment


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def validate(contents):
    manifest = json.loads(contents["plugin.json"])
    require(manifest["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", "Invalid plugin schema")
    require(manifest["name"] == "closelly-ai-plugins", "Unexpected plugin identity")
    require(re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", manifest["version"]), "Expected release SemVer")
    ext = manifest["extensions"]["com.openai"]
    require(set(ext) <= {"interface", "review", "publication"}, "Unexpected OpenAI extension in public package")
    require(not any(k in manifest for k in ("apps", "skills", "mcpServers", "interface")), "Legacy component declaration in portable manifest")
    for name in contents:
        parts = PurePosixPath(name).parts
        require(not any(part.startswith(".") for part in parts), f"Hidden file in public bundle: {name}")
        require(not any(part in ("node_modules", "__pycache__", "dist") for part in parts), f"Unrelated file: {name}")
        require(name in ("plugin.json", "mcp.json", "LICENSE") or name.startswith(("skills/", "assets/")), f"Unexpected file: {name}")
    listing = ext["interface"]
    for field, limit in {"displayName": 30, "shortDescription": 30, "longDescription": 4000, "developerName": 80}.items():
        require(nonblank(listing[field]) and len(listing[field]) <= limit, f"Invalid {field}")
    require(listing["category"] in CATEGORIES, "Invalid category")
    prompt = listing["defaultPrompt"]
    prompts = [prompt] if isinstance(prompt, str) else prompt
    require(1 <= len(prompts) <= 3 and all(nonblank(x) and len(x) <= 128 and "\n" not in x for x in prompts), "Invalid default prompts")
    require(len({" ".join(x.split()) for x in prompts}) == len(prompts), "Duplicate default prompts")
    for key, minimum in (("logo", 256), ("composerIcon", 48), ("logoDark", 256), ("composerIconDark", 48)):
        if key.endswith("Dark") and key not in listing:
            continue
        path = listing[key].removeprefix("./")
        data = contents[path]
        require(data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) <= 5 * 1024 * 1024, f"Invalid PNG: {path}")
        width, height = struct.unpack(">II", data[16:24])
        require(width == height and minimum <= width <= 4096, f"Invalid icon dimensions: {path}")
    mcp = json.loads(contents["mcp.json"])
    require(mcp["$schema"] == "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json", "Invalid MCP schema")
    require(set(mcp["mcpServers"]) == {"closelly-business"}, "Expected exactly one Closelly Business MCP")
    server = mcp["mcpServers"]["closelly-business"]
    require(set(server) == {"type", "url", "extensions"} and server["type"] == "streamable-http" and server["url"] == ENDPOINT, "Invalid portable MCP server")
    auth = server["extensions"]["com.openai"]["auth"]
    require(auth["type"] == "oauth" and auth["client"] == {"mode": "dcr"}, "Expected OAuth DCR without credentials")
    require(set(auth) <= {"type", "client", "resource", "authorizationServerBase", "authorizationUrl", "tokenUrl", "registrationUrl", "baseScopes", "defaultScopes", "oidcEnabled", "oidcConfigurationUrl", "oidcUserinfoEndpoint", "oidcScopesSupported"}, "Unexpected OAuth field")
    for field in ("authorizationUrl", "tokenUrl", "registrationUrl"):
        require(https(auth[field]), f"Invalid OAuth {field}")
    require(set(auth["baseScopes"]) == EXPECTED_SCOPES, "Base scopes changed; review least-privilege policy")
    require(set(auth.get("defaultScopes", [])) <= EXPECTED_SCOPES, "Default scopes exceed base scopes")
    skills = {PurePosixPath(path).parent.name for path in contents if re.fullmatch(r"skills/[^/]+/SKILL\.md", path)}
    require(skills == EXPECTED_SKILLS, f"Invalid skill inventory: {skills}")
    for skill in sorted(skills):
        prefix = f"skills/{skill}/"
        data = contents[prefix + "SKILL.md"]
        require(len(data) <= 1024 * 1024, f"Oversized skill {skill}")
        match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", data.decode(), re.S)
        require(match, f"Missing frontmatter: {skill}")
        front = yaml.safe_load(match.group(1))
        require(isinstance(front, dict) and front.get("name") == skill and nonblank(front.get("description")), f"Invalid frontmatter: {skill}")
        if "plugin_version" in front.get("metadata", {}):
            require(front["metadata"]["plugin_version"] == manifest["version"], f"Stale skill version: {skill}")
        agent_path = prefix + "agents/openai.yaml"
        if agent_path in contents:
            agent = yaml.safe_load(contents[agent_path].decode())
            require(isinstance(agent, dict) and set(agent) <= {"interface", "policy", "dependencies"}, f"Invalid agent config: {skill}")
            ui = agent.get("interface", {})
            require(nonblank(ui.get("display_name")) and nonblank(ui.get("short_description")), f"Invalid agent interface: {skill}")
            policy = agent.get("policy", {})
            require(set(policy) <= {"products", "allow_implicit_invocation"}, f"Unsupported agent policy: {skill}")
            require(type(policy.get("allow_implicit_invocation", True)) is bool, f"Invalid invocation policy: {skill}")
            for key in ("icon_small", "icon_large"):
                if key in ui:
                    require(ui[key].startswith("./") and prefix + ui[key][2:] in contents, f"Missing skill icon: {skill}")
            dependencies = agent.get("dependencies", {})
            require(set(dependencies) <= {"tools"}, f"Invalid dependencies: {skill}")
            for tool in dependencies.get("tools", []):
                require(tool["type"] == "mcp" and tool["value"] == "closelly-business" and tool["url"] == ENDPOINT, f"Unexpected MCP dependency: {skill}")
    review = ext["review"]
    require(len(review["test_cases"]["positive"]) == 5 and len(review["test_cases"]["negative"]) == 3, "Expected five positive and three negative cases")
    for polarity, cases in review["test_cases"].items():
        for case in cases:
            fields = ("description", "prompt", "tools_triggered", "expected_behavior") if polarity == "positive" else ("description", "prompt")
            require(all(nonblank(case.get(field)) for field in fields), f"Incomplete {polarity} case")
    require(nonblank(ext["publication"].get("release_notes")), "Missing release notes")
    gaps = []
    for field in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
        if not https(listing.get(field)):
            gaps.append(f"interface.{field}")
    if not https(review.get("demo_recording_url")):
        gaps.append("review.demo_recording_url")
    if type(review.get("commerce")) is not bool or (review.get("commerce") and not nonblank(review.get("commerce_description"))):
        gaps.append("review.commerce (and description if applicable)")
    countries = ext["publication"].get("countries")
    if not isinstance(countries, list) or not all(isinstance(x, str) and re.fullmatch(r"[A-Z]{2}", x) for x in countries):
        gaps.append("publication.countries (explicit choice)")
    return gaps


def collect(root):
    manifest = json.loads((root / "plugin.json").read_text())
    # Public upload is an independent copy: keep the repository's other host
    # metadata, compatibility files and app bindings untouched.
    ext = manifest["extensions"]["com.openai"]
    manifest["extensions"] = {"com.openai": {k: v for k, v in ext.items() if k in ("interface", "review", "publication")}}
    data = {"plugin.json": json_bytes(manifest), "mcp.json": (root / "mcp.json").read_bytes(),
            "LICENSE": (root / "LICENSE").read_bytes()}
    for directory in ("skills", "assets"):
        for path in sorted((root / directory).rglob("*")):
            require(not path.is_symlink(), f"Symlink in component tree: {path}")
            if path.is_file():
                data[path.relative_to(root).as_posix()] = path.read_bytes()
    require(json.loads(data["mcp.json"]) == json.loads((root / "config/mcp.business.json").read_text()), "Portable MCP mirror drift")
    for path in (".codex-plugin/plugin.json", ".claude-plugin/plugin.json"):
        require(json.loads((root / path).read_text())["version"] == manifest["version"], f"Version mismatch: {path}")
    market = json.loads((root / ".claude-plugin/marketplace.json").read_text())
    require(market["metadata"]["version"] == manifest["version"] and all(p["version"] == manifest["version"] for p in market["plugins"]), "Claude marketplace version mismatch")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", action="store_true", help="Build an explicitly incomplete candidate for testing only")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    try:
        contents = collect(ROOT)
        gaps = validate(contents)
        if gaps:
            print("Missing submission metadata: " + ", ".join(gaps), file=sys.stderr)
            if not args.candidate:
                return 1
        manifest = json.loads(contents["plugin.json"])
        args.out_dir.mkdir(parents=True, exist_ok=True)
        suffix = "chatgpt-candidate" if args.candidate else "chatgpt-marketplace"
        target = args.out_dir / f'{manifest["name"]}-{manifest["version"]}-{suffix}.zip'
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
            for name, data in sorted(contents.items()):
                zf.writestr(name, data)
        with zipfile.ZipFile(target) as zf:
            require(zf.testzip() is None, "ZIP integrity failure")
            require(len(zf.namelist()) == len(set(zf.namelist())) and set(zf.namelist()) == set(contents), "ZIP inventory mismatch")
            require(validate({name: zf.read(name) for name in zf.namelist()}) == gaps, "ZIP validation mismatch")
        print(f"Static package verified: {target} ({len(contents)} files, 5 skills, 1 remote MCP)")
        print("Live OAuth, tool scan, legal URL content, identity, reviewer access and recording must be verified separately.")
        return 0
    except (ValueError, KeyError, OSError, TypeError, yaml.YAMLError) as exc:
        print(f"Marketplace validation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

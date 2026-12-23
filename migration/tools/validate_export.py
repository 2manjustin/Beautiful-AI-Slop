#!/usr/bin/env python3
"""Check a migration package against EXTRACTION_SCHEMA.md. Reads only; changes nothing.

Usage, from the repository root:
    python3 migration/tools/validate_export.py migration/inbox/export-01
    python3 migration/tools/validate_export.py migration/inbox/export-01 --git

--git also checks that the branch is the assigned one, that the package is committed,
and that nothing outside the package changed since the initialization commit.
Exit code 0 means no errors. Warnings do not fail the check.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ENTRY_FILES = {"KNOWLEDGE.md": "K", "DECISIONS.md": "D", "WORKFLOWS.md": "W", "PROMPTS.md": "P",
               "ASSETS.md": "A", "CURRENT_STATE.md": "S", "CONFLICTS.md": "C"}
REQUIRED = ["source", "topic", "stage", "scope", "authority", "behavior", "confidence", "evidence"]
OPTIONAL = ["related_files", "dependencies", "limitations", "related_decisions", "supersedes",
            "superseded_by", "reason"]
STAGES = {"research", "concept", "script", "character_design", "environment_design", "storyboard",
          "generation", "animation", "voice", "music_sound", "editing", "captions", "quality_review",
          "publishing", "infrastructure", "cross_stage"}
SCOPES = {"global", "shared_infrastructure", "reusable_creative"}
AUTHORITY = {"user_approved", "implemented_verified", "implemented_unverified", "proposed",
             "experimental", "rejected", "superseded", "unresolved"}
ENVIRONMENTS = {"claude_code_local", "claude_code_cloud", "claude_desktop", "claude_project",
                "claude_chat", "local_computer"}
ASSET_TYPES = {"character_sheet", "character_image", "video", "motion_reference", "audio",
               "editing_template", "research_database", "skill", "script", "configuration", "other"}
ACTIVE_NAMES = {"claude.md", "claude.local.md", "agents.md", ".claude", ".git", ".gitignore",
                ".gitattributes", ".gitmodules"}
MAX_FILE = 10 * 1024 * 1024
MAX_PACKAGE = 100 * 1024 * 1024
SECRETS = re.compile(
    rb"-----BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
    rb"|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xox[abprs]-[A-Za-z0-9-]{10,}"
    rb"|hf_[A-Za-z0-9]{30,}|eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\."
    rb"|(?i:(?:api[_-]?key|secret|token|password)[\"']?\s*[:=]\s*[\"'][A-Za-z0-9_\-/+]{16,}[\"'])")

errors, warnings = [], []


def assignment(folder):
    """Return (export ID, branch) for a package folder name, or None."""
    if folder == "local-environment":
        return "LOC", "migration/local-environment"
    match = re.fullmatch(r"export-(\d\d)", folder)
    return ("EXP-" + match[1], "migration/" + folder) if match else None


def check_authority(values, where):
    if not values:
        errors.append(f"{where}: authority is empty")
    for value in values:
        if value not in AUTHORITY:
            errors.append(f"{where}: unknown authority '{value}'")
    if {"implemented_verified", "implemented_unverified"} <= set(values):
        errors.append(f"{where}: cannot be both implemented_verified and implemented_unverified")


def check_entry(entry_id, fields, body, where):
    for name in REQUIRED:
        if not fields.get(name):
            errors.append(f"{where}: missing field '{name}'")
    for name in fields:
        if name not in REQUIRED + OPTIONAL:
            warnings.append(f"{where}: unknown field '{name}'")
    stage = fields.get("stage", "")
    if stage and stage not in STAGES and not re.fullmatch(r"other:\s*\S.*", stage):
        errors.append(f"{where}: unknown stage '{stage}'")
    scope = fields.get("scope", "")
    if scope and scope not in SCOPES and not re.fullmatch(r"project_specific:\s*\S.*", scope):
        errors.append(f"{where}: unknown scope '{scope}' (project_specific needs a project name)")
    for name, allowed in (("behavior", {"observed", "desired", "not_applicable"}),
                          ("confidence", {"high", "medium", "low"})):
        if fields.get(name) and fields[name] not in allowed:
            errors.append(f"{where}: unknown {name} '{fields[name]}'")
    if fields.get("authority"):
        values = [v.strip() for v in fields["authority"].split(",")]
        check_authority(values, where)
        if fields.get("evidence", "").lower().rstrip(".") == "none":
            for value in ("user_approved", "implemented_verified"):
                if value in values:
                    errors.append(f"{where}: {value} needs evidence")
        if "rejected" in values and not fields.get("reason"):
            errors.append(f"{where}: rejected needs a 'reason'")
        if "superseded" in values and not fields.get("superseded_by"):
            errors.append(f"{where}: superseded needs 'superseded_by'")
    if not body.strip():
        errors.append(f"{where}: no content below the fields")


def parse_entries(text):
    """Yield (heading, fields, body) for each ### heading outside code fences."""
    current, fence = None, None
    for line in text.splitlines():
        marker = re.match(r"\s{0,3}(`{3,}|~{3,})(.*)", line)
        was_fenced = fence is not None
        if marker:
            if fence is None:
                fence = marker[1]
            elif marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
        if not was_fenced and not marker and line.startswith("### "):
            if current:
                yield current["heading"], current["fields"], "\n".join(current["body"])
            current = {"heading": line[4:].strip(), "fields": {}, "body": [], "in_fields": True}
        elif current:
            field = re.match(r"- ([a-z_]+):\s*(.*)", line)
            if current["in_fields"] and field:
                current["fields"][field[1]] = field[2].strip()
            elif line.strip() or current["fields"]:
                current["in_fields"] = False
                current["body"].append(line)
    if current:
        yield current["heading"], current["fields"], "\n".join(current["body"])


def check_entries(root, export_id):
    seen = set()
    for name, letter in ENTRY_FILES.items():
        path = root / name
        if not path.is_file():
            continue
        count = 0
        for heading, fields, body in parse_entries(path.read_text(encoding="utf-8-sig")):
            match = re.match(rf"({re.escape(export_id)}-{letter}-\d{{3}}): \S", heading)
            if not match:
                errors.append(f"{name}: '### {heading}' should start with '{export_id}-{letter}-NNN: '")
                continue
            count += 1
            if match[1] in seen:
                errors.append(f"{name}: duplicate ID {match[1]}")
            seen.add(match[1])
            check_entry(match[1], fields, body, f"{name} {match[1]}")
        if not count:
            errors.append(f"{name}: contains no valid entries; leave the file out if there is nothing to record")
    return len(seen)


def check_manifest(root, export_id, branch):
    path = root / "manifest.json"
    if not path.is_file():
        errors.append("manifest.json is missing")
        return 0
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError as error:
        errors.append(f"manifest.json is not valid JSON: {error}")
        return 0
    if not isinstance(data, dict):
        errors.append("manifest.json must be an object")
        return 0
    for key, expected in (("schema_version", 1), ("export_id", export_id), ("branch", branch),
                          ("export_directory", "migration/inbox/" + root.name)):
        if data.get(key) != expected:
            errors.append(f"manifest: {key} is {data.get(key)!r}, expected {expected!r}")
    for key in ("source", "coverage", "github_access"):
        if not isinstance(data.get(key), dict):
            errors.append(f"manifest: {key} must be an object")
            data[key] = {}
    for key in ("assets", "blockers"):
        if not isinstance(data.get(key), list):
            errors.append(f"manifest: {key} must be a list")
            data[key] = []
    if not data["source"].get("title"):
        errors.append("manifest: source.title is empty")
    if data["source"].get("environment") not in ENVIRONMENTS:
        errors.append(f"manifest: source.environment must be one of {sorted(ENVIRONMENTS)}")
    if not data["coverage"].get("reviewed"):
        errors.append("manifest: coverage.reviewed is empty")
    if not isinstance(data["coverage"].get("gaps"), list):
        errors.append("manifest: coverage.gaps must be a list")
    if data.get("status") not in ("extracting", "exported", "blocked"):
        errors.append("manifest: status must be extracting, exported or blocked")
    if data.get("status") == "extracting":
        warnings.append("manifest: status is still 'extracting'")
    if data.get("status") == "blocked" and not data["blockers"]:
        errors.append("manifest: status is blocked but blockers is empty")
    if data.get("delivery") not in ("git", "manual"):
        errors.append("manifest: delivery must be git or manual")
    for key in ("read", "push"):
        if data["github_access"].get(key) not in ("verified", "failed", "not_tested"):
            errors.append(f"manifest: github_access.{key} must be verified, failed or not_tested")

    ids, committed = set(), set()
    for index, asset in enumerate(data["assets"]):
        if not isinstance(asset, dict):
            errors.append(f"manifest: asset {index} must be an object")
            continue
        asset_id = str(asset.get("id"))
        where = f"asset {asset_id}"
        if not re.fullmatch(rf"{re.escape(export_id)}-F-\d{{3}}", asset_id):
            errors.append(f"{where}: ID should look like {export_id}-F-001")
        if asset_id in ids:
            errors.append(f"{where}: duplicate ID")
        ids.add(asset_id)
        if asset.get("type") not in ASSET_TYPES:
            errors.append(f"{where}: unknown type {asset.get('type')!r}")
        for key in ("description", "source_location"):
            if not asset.get(key):
                errors.append(f"{where}: missing {key}")
        authority = asset.get("authority")
        check_authority(authority if isinstance(authority, list) else [], where)
        if asset.get("at_risk"):
            warnings.append(f"{where}: AT RISK, tell the user now: {asset.get('source_location')}")
        storage = asset.get("storage")
        if storage == "committed":
            target = root / str(asset.get("path") or "")
            if root.resolve() not in target.resolve().parents or not target.is_file():
                errors.append(f"{where}: path not found in the package: {asset.get('path')}")
                continue
            committed.add(target.resolve())
            content = target.read_bytes()
            if hashlib.sha256(content).hexdigest() != str(asset.get("sha256")).lower():
                errors.append(f"{where}: sha256 does not match the file")
            if len(content) != asset.get("size_bytes"):
                errors.append(f"{where}: size_bytes does not match the file")
        elif storage == "referenced":
            if not asset.get("retrieval"):
                errors.append(f"{where}: referenced assets need 'retrieval'")
            if not asset.get("sha256"):
                warnings.append(f"{where}: no sha256, so its integrity cannot be checked later")
        elif storage != "missing":
            errors.append(f"{where}: storage must be committed, referenced or missing")
    for path in sorted((root / "originals").rglob("*")):
        if path.is_file() and path.resolve() not in committed:
            warnings.append(f"{path.relative_to(root).as_posix()}: not listed in the manifest's assets")
    return len(ids)


def check_files(root):
    total = 0
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        name = relative.as_posix()
        if path.name.lower() in ACTIVE_NAMES:
            errors.append(f"{name}: would be active in the repository; rename it (see the protocol)")
        if path.is_symlink():
            errors.append(f"{name}: is a symbolic link; copy the file instead")
            continue
        if not path.is_file():
            continue
        size = path.stat().st_size
        total += size
        if re.fullmatch(r"\.env(\..+)?", path.name.lower()):
            errors.append(f"{name}: environment files must not be exported")
        if size > MAX_FILE:
            errors.append(f"{name}: {size / 2**20:.1f} MiB is over the 10 MiB limit; reference it instead")
        elif SECRETS.search(path.read_bytes()):
            errors.append(f"{name}: looks like it contains a secret (value not shown)")
    if total > MAX_PACKAGE:
        errors.append(f"package is {total / 2**20:.1f} MiB, over the 100 MiB limit")


def git(root, *arguments):
    result = subprocess.run(["git", "-C", str(root), "-c", "core.quotepath=off", *arguments],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", "replace").strip())
    return result.stdout.decode("utf-8", "replace").strip()


def check_git(root, branch):
    try:
        top = Path(git(root, "rev-parse", "--show-toplevel"))
        current = git(top, "rev-parse", "--abbrev-ref", "HEAD")
        if current != branch:
            errors.append(f"git: on branch {current}, expected {branch}")
        added = git(top, "log", "--diff-filter=A", "--format=%H", "--", "migration/MIGRATION_PROTOCOL.md")
        if not added:
            errors.append("git: initialization commit not found (shallow clone, or wrong starting point)")
            return
        start = added.splitlines()[-1]
        prefix = f"migration/inbox/{root.name}/"
        changed = git(top, "diff", "--name-only", "--no-renames", start, "HEAD").splitlines()
        if not changed:
            errors.append("git: nothing has been committed on this branch yet")
        for name in changed:
            if not name.startswith(prefix):
                errors.append(f"git: changed outside the package: {name}")
        if git(top, "status", "--porcelain", "--ignored", "--", prefix):
            errors.append("git: the package has uncommitted or ignored files")
    except (RuntimeError, OSError) as error:
        errors.append(f"git: {error}")


def main():
    parser = argparse.ArgumentParser(description="Check a migration package.")
    parser.add_argument("package", type=Path)
    parser.add_argument("--git", action="store_true", help="also check branch and isolation")
    options = parser.parse_args()
    root = options.package.resolve()
    assigned = assignment(root.name)
    if not root.is_dir() or not assigned:
        sys.exit(f"{options.package}: not a folder named export-NN or local-environment")
    export_id, branch = assigned
    check_files(root)
    summary = root / "SUMMARY.md"
    if not summary.is_file() or not summary.read_text(encoding="utf-8-sig").strip():
        errors.append("SUMMARY.md is missing or empty")
    assets = check_manifest(root, export_id, branch)
    entries = check_entries(root, export_id)
    if options.git:
        check_git(root, branch)
    for message in warnings:
        print("WARNING", message)
    for message in errors:
        print("ERROR  ", message)
    print(f"{'FAILED' if errors else 'OK'}: {export_id}, {entries} entries, {assets} assets, "
          f"{len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

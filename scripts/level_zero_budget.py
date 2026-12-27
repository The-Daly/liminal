"""Read-only storage review of the project's Content/*.umap and *.uasset files.

Run with --json to capture a known-good build on stdout. Pass that snapshot to
--baseline FILE to review growth, not to enforce a cap. This is the editor
package inventory, NOT Level 0 reachability, cooked size or resident memory.
"""

import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ACTIVE_MAP = "Content/Maps/LD_ServiceHalls_Expedition.umap"
GROUPS = ("maps", "textures", "audio", "models", "materials", "other")
SOURCE_TAG = re.compile(rb'"FileMD5"\s*:\s*"([0-9a-fA-F]{32})"')


def _group(path):
    """Project naming conventions, including imports without a UE class prefix."""
    name = path.stem
    folder = path.parent.name
    if path.suffix.lower() == ".umap":
        return "maps"
    if name.startswith(("M_", "MI_", "SSP_")):
        return "materials"
    if name.startswith(("SM_", "SK_", "SKM_")) and not name.endswith(("_Skeleton", "_PhysicsAsset")):
        return "models"
    if folder in ("Audio", "Voices") or name.startswith(("SW_", "SFX_")):
        return "audio"
    if (name.startswith("T_") or name == "brown_eye" or folder == "PackIcons"
            or (folder in ("Surfaces", "Entities") and name.endswith(("_1k", "_2k", "_4k")))):
        return "textures"
    return "other"


def _copies(root, by_size):
    copies = []
    for size, paths in sorted(by_size.items(), reverse=True):
        if not size or len(paths) < 2:
            continue
        matches = defaultdict(list)
        for path in paths:
            with (root / path).open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").digest()
            matches[digest].append(path)
        for same in matches.values():
            if len(same) > 1:
                copies.append({"paths": same, "extra_bytes": size * (len(same) - 1)})
    return copies


def audit(root=ROOT, top=5):
    """Return a deterministic, JSON-ready snapshot. Root is the project directory."""
    root = Path(root)
    if top < 1:
        raise ValueError("top must be positive")
    sizes = defaultdict(list)
    imports = defaultdict(set)
    groups = {key: [] for key in GROUPS}
    active = None
    for path in sorted((root / "Content").rglob("*")):
        if path.suffix.lower() not in (".umap", ".uasset") or not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        size = path.stat().st_size
        sizes[size].append(rel)
        item = {"path": rel, "bytes": size}
        group = _group(path)
        groups[group].append(item)
        if rel == ACTIVE_MAP:
            active = item
        # UE repeats source metadata in the package header. Matching tags are
        # review hints only: separate imports may have intentional overrides.
        if group in ("textures", "audio", "models"):
            with path.open("rb") as stream:
                header = stream.read(65536)
            for tag in SOURCE_TAG.findall(header):
                if tag != b"0" * 32:
                    imports[tag.lower()].add(rel)
    if not sizes:
        raise ValueError(f"No Unreal packages found under {root / 'Content'}")

    totals = {}
    for key, items in groups.items():
        items.sort(key=lambda row: (-row["bytes"], row["path"]))
        totals[key] = {"count": len(items), "bytes": sum(i["bytes"] for i in items),
                       "largest": items[:top]}
    copies = _copies(root, sizes)
    shared = {tuple(sorted(paths)) for paths in imports.values() if len(paths) > 1}
    return {
        "schema": "ld-editor-packages-v1",
        "total_bytes": sum(group["bytes"] for group in totals.values()),
        "active_map": active,
        "groups": totals,
        "duplicates": copies,
        "extra_copy_bytes": sum(item["extra_bytes"] for item in copies),
        "shared_imports": [list(paths) for paths in sorted(shared)],
    }


def _compare(report, previous):
    if not isinstance(previous, dict) or previous.get("schema") != report["schema"]:
        raise ValueError("Expected an ld-editor-packages-v1 --json snapshot")
    deltas = {k: report["groups"][k]["bytes"] - previous["groups"][k]["bytes"] for k in GROUPS}
    deltas["total"] = report["total_bytes"] - previous["total_bytes"]
    if report["active_map"] and previous["active_map"]:
        deltas["active_map"] = report["active_map"]["bytes"] - previous["active_map"]["bytes"]
    return deltas


def _print(report):
    def amount(key, size):
        change = report.get("delta_bytes", {}).get(key)
        return f"{size:,} B" + (f" ({change:+,} B)" if change is not None else "")

    print("Content editor packages (all maps, not runtime RAM/VRAM):", amount("total", report["total_bytes"]))
    active = report["active_map"]
    print(ACTIVE_MAP, amount("active_map", active["bytes"]) if active else "NOT FOUND")
    for key, group in report["groups"].items():
        print(f"{key} ({group['count']}): {amount(key, group['bytes'])}")
        for item in group["largest"]:
            print(f"  {item['bytes']:>12,} B  {item['path']}")
    print(f"Byte-identical extra copies: {report['extra_copy_bytes']:,} B")
    for item in report["duplicates"]:
        print(f"  {item['extra_bytes']:,} B: " + ", ".join(item["paths"]))
    print("Shared import tags (best effort; may be intentional):", len(report["shared_imports"]))
    for paths in report["shared_imports"]:
        print("  " + ", ".join(paths))
    print("Baseline: compare against a verified build. Review growth and references before changing assets.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--top", type=int, default=5, help="largest packages to show per group")
    parser.add_argument("--json", action="store_true", help="emit snapshot on stdout")
    parser.add_argument("--baseline", type=Path, help="prior --json snapshot for signed byte deltas")
    args = parser.parse_args(argv)
    try:
        report = audit(args.root, args.top)
        if args.baseline:
            report["delta_bytes"] = _compare(report, json.loads(args.baseline.read_bytes()))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        _print(report)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DiagonalBlocks AdapterKit Validator (Pure Python 3 Stdlib)
Validates third-party BP/RP packs, texture override packs, and Py2.7 adapter scripts:
1. Pure ASCII paths;
2. Valid UTF-8 JSON/JSONC (strips // and /* */ comments outside strings);
3. manifest.json UUIDv4 checks (rejects placeholders and non-v4 UUIDs);
4. textures/blocks/*.png signature + IHDR width/height <= 64 (NetEase 3.10 netease_block limit);
5. netease_blocks/*.json diagonal variant rules (creative hidden, face_directional, render_layer, clip <= collision);
6. *.py strict Python 2.7 ModSDK sanity checks (auto-skips Python 3 CLI tools with #!/usr/bin/env python3).
"""

import argparse
import ast
import json
import os
import re
import struct
import sys

UUID_V4_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
    re.IGNORECASE,
)
DIAG_VARIANT_RE = re.compile(
    r"_diag(?:0|1|2l|2i|3|4)(?:_flat)?(?:_iso)?(?:_tall)?$"
)
VALID_RENDER_LAYERS = ("opaque", "alpha", "blend", "optionalAlpha")
BANNED_PY_IMPORTS = (
    "os", "sys", "hashlib", "zipfile", "subprocess", "pathlib",
    "typing", "enum", "dataclasses", "asyncio", "concurrent",
)


def _strip_jsonc_comments(text):
    """Strip // line comments and /* */ block comments outside JSON string literals."""
    out = []
    i = 0
    n = len(text)
    in_str = False
    escape = False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
        elif ch == "/" and i + 1 < n and text[i + 1] == "/":
            i += 2
            while i < n and text[i] not in ("\r", "\n"):
                i += 1
        elif ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _load_jsonc(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        raw = f.read()
    return json.loads(_strip_jsonc_comments(raw))


def _check_ascii_path(rel_path, errors):
    try:
        rel_path.encode("ascii")
    except UnicodeEncodeError:
        errors.append("Non-ASCII path: %r" % (rel_path,))


def _check_manifest(manifest_path, errors, allow_template_placeholder=False):
    try:
        data = _load_jsonc(manifest_path)
    except Exception as exc:
        errors.append("Invalid manifest.json (%s): %s" % (manifest_path, exc))
        return

    if allow_template_placeholder:
        return

    header_uuid = data.get("header", {}).get("uuid", "")
    if not isinstance(header_uuid, str) or not UUID_V4_RE.match(header_uuid):
        errors.append("Invalid or placeholder header.uuid in %s: %r" % (manifest_path, header_uuid))

    for idx, mod in enumerate(data.get("modules", [])):
        m_uuid = mod.get("uuid", "")
        if not isinstance(m_uuid, str) or not UUID_V4_RE.match(m_uuid):
            errors.append("Invalid or placeholder modules[%d].uuid in %s: %r" % (idx, manifest_path, m_uuid))


def _check_png(png_path, errors):
    try:
        with open(png_path, "rb") as f:
            head = f.read(24)
    except Exception as exc:
        errors.append("Cannot read PNG %s: %s" % (png_path, exc))
        return

    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        errors.append("Invalid PNG header: %s" % png_path)
        return

    width, height = struct.unpack(">II", head[16:24])
    if width > 64 or height > 64:
        errors.append("PNG exceeds NetEase 3.10 netease_block 64x64 limit (%dx%d): %s" % (width, height, png_path))


def _is_diagonal_variant_block(json_path, ident):
    stem = os.path.splitext(os.path.basename(json_path))[0]
    return bool(DIAG_VARIANT_RE.search(ident) or DIAG_VARIANT_RE.search(stem))


def _check_netease_block(json_path, data, errors):
    blk = data.get("minecraft:block")
    if not isinstance(blk, dict):
        return
    desc = blk.get("description", {})
    comps = blk.get("components", {})
    ident = desc.get("identifier", json_path)

    if not _is_diagonal_variant_block(json_path, str(ident)):
        return

    if desc.get("register_to_creative_menu") is not False or desc.get("register_to_create_menu") is not False:
        errors.append("Diagonal block %s must hide from creative menu (register_to_creative_menu=false)" % ident)

    fd = comps.get("netease:face_directional", {})
    if fd.get("type") != "direction":
        errors.append("Diagonal block %s must set netease:face_directional.type='direction'" % ident)

    rl = comps.get("netease:render_layer", {}).get("value")
    if rl not in VALID_RENDER_LAYERS:
        errors.append("Diagonal block %s has invalid netease:render_layer %r" % (ident, rl))

    aabb = comps.get("netease:aabb", {})
    cols = aabb.get("collision", [])
    clips = aabb.get("clip", [])
    if not cols or len(cols) != len(clips):
        errors.append("Diagonal block %s must have matching non-empty collision/clip AABB lists" % ident)
        return
    for i, (co, cl) in enumerate(zip(cols, clips)):
        if cl.get("max", [0, 0, 0])[1] > co.get("max", [0, 0, 0])[1] + 1e-6:
            errors.append("Diagonal block %s AABB[%d] clip max Y exceeds collision max Y" % (ident, i))
            break


def _check_python_file(py_path, errors):
    try:
        src = open(py_path, "r", encoding="utf-8-sig").read()
    except Exception as exc:
        errors.append("Cannot read Python file %s: %s" % (py_path, exc))
        return

    first_line = src.splitlines()[0] if src else ""
    if first_line.startswith("#!") and "python3" in first_line.lower():
        return

    try:
        tree = ast.parse(src, filename=py_path)
    except SyntaxError as exc:
        errors.append("Python syntax error in %s: %s" % (py_path, exc))
        return

    match_cls = getattr(ast, "Match", None)
    named_expr_cls = getattr(ast, "NamedExpr", None)

    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            errors.append("f-string forbidden in Py2.7 ModSDK script: %s:%d" % (py_path, node.lineno))
        elif isinstance(node, (ast.AsyncFunctionDef, ast.AsyncFor, ast.AsyncWith, ast.Await)):
            errors.append("async/await syntax forbidden in Py2.7 ModSDK script: %s:%d" % (py_path, node.lineno))
        elif isinstance(node, ast.YieldFrom):
            errors.append("yield from forbidden in Py2.7 ModSDK script: %s:%d" % (py_path, node.lineno))
        elif named_expr_cls is not None and isinstance(node, named_expr_cls):
            errors.append("walrus operator (:=) forbidden in Py2.7 ModSDK script: %s:%d" % (py_path, node.lineno))
        elif match_cls is not None and isinstance(node, match_cls):
            errors.append("match/case forbidden in Py2.7 ModSDK script: %s:%d" % (py_path, node.lineno))
        elif isinstance(node, ast.AnnAssign):
            errors.append("variable type annotation forbidden in Py2.7 ModSDK script: %s:%d" % (py_path, node.lineno))
        elif isinstance(node, ast.FunctionDef):
            if node.returns is not None or any(a.annotation is not None for a in node.args.args):
                errors.append("function type annotation forbidden in Py2.7 ModSDK script: %s:%d" % (py_path, node.lineno))
            if getattr(node.args, "kwonlyargs", None):
                errors.append("keyword-only args forbidden in Py2.7 ModSDK script: %s:%d" % (py_path, node.lineno))
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "super" and not node.args and not node.keywords:
                errors.append("zero-arg super() forbidden in Py2.7 ModSDK script: %s:%d" % (py_path, node.lineno))
        elif isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top in BANNED_PY_IMPORTS:
                    errors.append("Banned ModSDK/Py3 import %r in %s:%d" % (top, py_path, node.lineno))
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                top = node.module.split(".")[0]
                if top in BANNED_PY_IMPORTS:
                    errors.append("Banned ModSDK/Py3 import %r in %s:%d" % (top, py_path, node.lineno))


def validate_target(target_path):
    errors = []
    checked = {"json": 0, "png": 0, "py": 0}
    target_path = os.path.abspath(target_path)

    if not os.path.exists(target_path):
        return ["Target path does not exist: %s" % target_path], checked

    if os.path.isfile(target_path):
        _check_ascii_path(os.path.basename(target_path), errors)
        low = target_path.lower()
        if low.endswith(".py"):
            checked["py"] += 1
            _check_python_file(target_path, errors)
        elif low.endswith(".json"):
            checked["json"] += 1
            try:
                data = _load_jsonc(target_path)
                if "/netease_blocks/" in ("/" + target_path.replace("\\", "/")):
                    _check_netease_block(target_path, data, errors)
            except Exception as exc:
                errors.append("Invalid JSON %s: %s" % (target_path, exc))
        elif low.endswith(".png"):
            checked["png"] += 1
            _check_png(target_path, errors)
        return errors, checked

    for root, dirs, files in os.walk(target_path):
        dirs[:] = [d for d in sorted(dirs) if d != "__pycache__"]
        for fn in sorted(files):
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, target_path).replace("\\", "/")
            _check_ascii_path(rel, errors)
            low = fn.lower()

            if low == "manifest.json":
                checked["json"] += 1
                _check_manifest(full, errors, allow_template_placeholder=("/templates/" in ("/" + rel)))
            elif low.endswith(".json"):
                checked["json"] += 1
                try:
                    data = _load_jsonc(full)
                    if "/netease_blocks/" in ("/" + rel):
                        _check_netease_block(full, data, errors)
                except Exception as exc:
                    errors.append("Invalid JSON %s: %s" % (rel, exc))
            elif low.endswith(".png") and "/textures/blocks/" in ("/" + rel):
                checked["png"] += 1
                _check_png(full, errors)
            elif low.endswith(".py"):
                checked["py"] += 1
                _check_python_file(full, errors)

    return errors, checked


def main():
    parser = argparse.ArgumentParser(description="Validate DiagonalBlocks third-party BP/RP or adapter script")
    parser.add_argument("--target", required=True, help="Target pack directory or .py/.json/.png file")
    args = parser.parse_args()

    errors, checked = validate_target(args.target)
    if errors:
        print("VALIDATION FAILED (%d errors, checked=%s):" % (len(errors), checked))
        for err in errors:
            print("  -", err)
        sys.exit(1)
    print("VALIDATION PASSED (0 errors, checked=%s)." % checked)


if __name__ == "__main__":
    main()

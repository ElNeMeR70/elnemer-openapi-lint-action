#!/usr/bin/env python3
import os, sys, json

HTTP_METHODS = {"get", "post", "put", "patch", "delete", "options", "head"}


def lint_openapi(spec: dict):
    warnings = []
    if not str(spec.get("openapi", "")).startswith("3."):
        warnings.append("Missing or non-3.x `openapi` version field")
    paths = spec.get("paths") or {}
    op_ids = set()
    for route, ops in paths.items():
        if not isinstance(ops, dict):
            continue
        for method, meta in ops.items():
            if method.lower() not in HTTP_METHODS or not isinstance(meta, dict):
                continue
            oid = meta.get("operationId")
            if not oid:
                warnings.append(f"{method.upper()} {route}: missing operationId")
            elif oid in op_ids:
                warnings.append(f"{method.upper()} {route}: duplicate operationId '{oid}'")
            else:
                op_ids.add(oid)
            resps = meta.get("responses") or {}
            if not any(str(code).startswith(("4", "5")) or code == "default" for code in resps):
                warnings.append(f"{method.upper()} {route}: missing 4xx/5xx error response schema")
    return {"endpoints": len(op_ids), "warnings": warnings}


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("INPUT_SPEC", "openapi.json")
    strict = os.environ.get("INPUT_STRICT", "false").lower() == "true"
    if not os.path.exists(path):
        print(f"::notice::No OpenAPI file at {path}; skipping.")
        return 0
    data = json.load(open(path, encoding="utf-8"))
    rep = lint_openapi(data)
    for w in rep["warnings"]:
        print(f"::warning file={path}::{w}")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.write(f"warnings-count={len(rep['warnings'])}\n")
    print(json.dumps(rep, indent=2))
    return 1 if (strict and rep["warnings"]) else 0


if __name__ == "__main__":
    sys.exit(main())

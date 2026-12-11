"""Static checks for Roblox Luau code: luau-lsp (syntax + types), Selene (lint), optional StyLua.

Input is a folder of .luau/.lua files in Rojo layout (X.server.luau = Script, X.client.luau =
LocalScript, X.luau = ModuleScript, folder with init.* = script with children). The first
level of folders under the source root is treated as services (ServerScriptService, ...).

Usage:
  python -I luau_check.py <src_dir> [--project default.project.json] [--sourcemap sm.json]
                          [--ignore GLOB ...] [--format] [--out DIR] [--max-show 40]

Exit codes: 0 = no syntax/type errors, 1 = syntax or type errors found, 2 = setup problem.
Writes <out>/report.txt and <out>/report.json (default out: <src_dir>/../.luau-check).
"""
import argparse, fnmatch, json, os, re, subprocess, sys
from collections import Counter, defaultdict

HOME = os.path.expanduser("~")
TOOLS = os.path.join(HOME, ".luau-tools")
BIN = os.path.join(TOOLS, "bin")
DEFS = os.path.join(TOOLS, "globalTypes.d.luau")
SELENE_DEFAULT = os.path.join(TOOLS, "selene")
EXE = lambda n: os.path.join(BIN, n + (".exe" if os.name == "nt" else ""))

SCRIPT_RE = re.compile(r"^(?P<name>.+?)(?P<kind>\.server|\.client)?\.(luau|lua)$")
SERVICE_CLASSES = {
    "Workspace", "ReplicatedFirst", "ReplicatedStorage", "ServerScriptService", "ServerStorage",
    "StarterGui", "StarterPack", "StarterPlayer", "Lighting", "SoundService", "Teams", "Chat",
    "TextChatService", "MaterialService",
}
STARTER_PLAYER_CHILDREN = {"StarterPlayerScripts", "StarterCharacterScripts"}

# luau-lsp: "<abs path> [game/x/y](l,c): Kind: msg"  or  "<rel path>(l,c): Kind: msg"
LSP_RE = re.compile(r"^(?P<file>.+?)(?: \[[^\]]*\])?\((?P<line>\d+),(?P<col>\d+)\): (?P<kind>\w+): (?P<msg>.*)$")

SEVERITY_ORDER = {"syntax": 0, "type": 1, "lint-error": 2, "strict": 3, "lint": 4, "format": 5}


def run(cmd, cwd=None, timeout=900):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout, stdin=subprocess.DEVNULL)
    return p.returncode, p.stdout, p.stderr


def class_for_file(fname):
    m = SCRIPT_RE.match(fname)
    if not m:
        return None, None
    kind = m.group("kind")
    return m.group("name"), {"server": "Script", ".server": "Script", ".client": "LocalScript"}.get(kind, "ModuleScript")


def build_sourcemap(root, ignore):
    """Rojo-compatible sourcemap from a folder layout, without needing a project file."""

    def node_for_dir(path, name, class_name):
        node = {"name": name, "className": class_name, "children": []}
        entries = sorted(os.listdir(path))
        init = next((e for e in entries if SCRIPT_RE.match(e) and class_for_file(e)[0] == "init"), None)
        if init:
            node["className"] = class_for_file(init)[1]
            node["filePaths"] = [os.path.relpath(os.path.join(path, init), root).replace("\\", "/")]
        for e in entries:
            full = os.path.join(path, e)
            rel = os.path.relpath(full, root).replace("\\", "/")
            if any(fnmatch.fnmatch(rel, g) for g in ignore):
                continue
            if os.path.isdir(full):
                if e.startswith("."):
                    continue
                child_class = "Folder"
                if class_name == "StarterPlayer" and e in STARTER_PLAYER_CHILDREN:
                    child_class = e
                node["children"].append(node_for_dir(full, e, child_class))
            elif e != init:
                n, cls = class_for_file(e)
                if n:
                    node["children"].append({"name": n, "className": cls, "filePaths": [rel]})
        return node

    top = {"name": "Game", "className": "DataModel", "children": []}
    for e in sorted(os.listdir(root)):
        full = os.path.join(root, e)
        if os.path.isdir(full) and not e.startswith("."):
            top["children"].append(node_for_dir(full, e, e if e in SERVICE_CLASSES else "Folder"))
    return top


def norm(path, root):
    p = path.strip()
    if os.path.isabs(p) or re.match(r"^[a-zA-Z]:", p):
        try:
            p = os.path.relpath(p, root)
        except ValueError:
            pass
    return p.replace("\\", "/")


def run_lsp(root, sourcemap, ignore):
    targets = [d for d in sorted(os.listdir(root)) if os.path.isdir(os.path.join(root, d)) and not d.startswith(".")]
    cmd = [EXE("luau-lsp"), "analyze", "--platform=roblox", f"--sourcemap={sourcemap}",
           f"--definitions=@roblox={DEFS}"]
    for g in ignore:
        cmd.append(f"--ignore={g}")
    cmd += targets
    code, out, err = run(cmd, cwd=root)
    findings = []
    for line in (out + "\n" + err).splitlines():
        m = LSP_RE.match(line.strip())
        if not m:
            # multi-line messages ("... in union:" + details) continue on the next lines
            if findings and line.strip() and not line.startswith("[") and len(findings[-1]["message"]) < 400:
                findings[-1]["message"] += " " + line.strip()
            continue
        kind = m.group("kind")
        sev = "syntax" if kind == "SyntaxError" else "type" if kind == "TypeError" else "lint"
        findings.append({"tool": "luau-lsp", "severity": sev, "rule": kind, "file": norm(m.group("file"), root),
                         "line": int(m.group("line")), "col": int(m.group("col")), "message": m.group("msg")})
    return findings


STRICT_RE = re.compile(r"^(\s*--!)strict\b", re.M)


def split_strict(root, sourcemap, ignore, findings):
    """Files marked --!strict report many errors that are only strict-mode typing (mixed tables,
    optional fields). Re-run luau-lsp on a copy with --!strict turned into --!nonstrict: findings
    that survive are probable bugs ("type"); the rest become "strict" (typing debt, lower rank)."""
    import shutil, tempfile
    strict_files = []
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if SCRIPT_RE.match(f):
                p = os.path.join(dp, f)
                with open(p, encoding="utf-8", errors="replace") as fh:
                    if STRICT_RE.search(fh.read(4096)):
                        strict_files.append(os.path.relpath(p, root).replace("\\", "/"))
    if not strict_files:
        return findings, 0
    tmp = tempfile.mkdtemp(prefix="luau-check-")
    try:
        copy = os.path.join(tmp, "src")
        shutil.copytree(root, copy, ignore=shutil.ignore_patterns(".git", "node_modules"))
        for rel in strict_files:
            p = os.path.join(copy, rel)
            with open(p, encoding="utf-8", errors="replace") as fh:
                s = fh.read()
            with open(p, "w", encoding="utf-8", newline="") as fh:
                fh.write(STRICT_RE.sub(r"\1nonstrict", s, count=1))
        loose = run_lsp(copy, sourcemap, ignore)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    keep = {(f["file"], f["line"], f["message"]) for f in loose if f["severity"] == "type"}
    for f in findings:
        if f["tool"] == "luau-lsp" and f["severity"] == "type" and f["file"] in strict_files \
                and (f["file"], f["line"], f["message"]) not in keep:
            f["severity"] = "strict"
    return findings, len(strict_files)


def run_selene(root, config_dir, ignore):
    targets = [d for d in sorted(os.listdir(root)) if os.path.isdir(os.path.join(root, d)) and not d.startswith(".")]
    code, out, err = run([EXE("selene"), "--display-style=json2", "--no-summary"] + [os.path.join(root, t) for t in targets],
                         cwd=config_dir)
    findings = []
    for line in out.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") != "Diagnostic":
            continue
        lab = d["primary_label"]
        f = norm(lab["filename"], root)
        if any(fnmatch.fnmatch(f, g) for g in ignore):
            continue
        sev = d["severity"]
        if d["code"] == "parse_error":
            s = "syntax"
        else:
            s = "lint-error" if sev == "Error" else "lint"
        findings.append({"tool": "selene", "severity": s, "rule": d["code"], "file": f,
                         "line": lab["span"]["start_line"] + 1, "col": lab["span"]["start_column"] + 1,
                         "message": d["message"]})
    return findings


def run_stylua(root, config):
    cmd = [EXE("stylua"), "--check", "--output-format=summary"]
    if config:
        cmd += ["--config-path", config]
    code, out, err = run(cmd + ["."], cwd=root)
    files = re.findall(r"^(.+\.(?:luau|lua))\s*$", out, re.M)
    return [{"tool": "stylua", "severity": "format", "rule": "format", "file": norm(f, root), "line": 0, "col": 0,
             "message": "not formatted per stylua.toml"} for f in files]


def dedupe(findings):
    """luau-lsp and selene both report unused locals and parse errors; keep one per file/line/topic."""
    seen, out = set(), []
    for f in sorted(findings, key=lambda x: (SEVERITY_ORDER[x["severity"]], x["tool"] != "luau-lsp")):
        r = f["rule"].lower()
        if "unused" in r:
            key = (f["file"], f["line"], "unused")
        elif f["severity"] == "syntax":
            # selene reports every token after a parse error; luau-lsp's first error is enough
            key = (f["file"], "syntax", f["tool"] if f["tool"] == "luau-lsp" else "x")
            if f["tool"] == "selene" and any(k[0] == f["file"] and k[1] == "syntax" for k in seen):
                continue
        elif r in ("undefined_variable",) or "unknown global" in f["message"].lower():
            key = (f["file"], f["line"], "undefined")
        else:
            key = (f["file"], f["line"], f["col"], f["tool"], f["rule"], f["message"])
        if key in seen:
            continue
        seen.add(key)
        out.append(f)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--project", help="Rojo project file; its sourcemap is used when given")
    ap.add_argument("--sourcemap", help="existing sourcemap.json (e.g. from a Studio export)")
    ap.add_argument("--selene-config", help="folder holding selene.toml (default: the project's, else ~/.luau-tools/selene)")
    ap.add_argument("--ignore", nargs="*", default=[], help="globs relative to src, e.g. '**/Backup_*/**'")
    ap.add_argument("--format", action="store_true", help="also run StyLua --check")
    ap.add_argument("--stylua-config")
    ap.add_argument("--out")
    ap.add_argument("--max-show", type=int, default=40)
    ap.add_argument("--no-strict-split", action="store_true",
                    help="report every strict-mode type error as 'type' instead of splitting off 'strict'")
    a = ap.parse_args()

    root = os.path.abspath(a.src)
    for t in ("luau-lsp", "selene", "stylua", "rojo"):
        if not os.path.exists(EXE(t)):
            print(f"missing tool {EXE(t)} - see the luau-check skill's install section", file=sys.stderr)
            return 2
    if not os.path.isdir(root):
        print(f"not a folder: {root}", file=sys.stderr)
        return 2
    out_dir = os.path.abspath(a.out or os.path.join(os.path.dirname(root), ".luau-check"))
    os.makedirs(out_dir, exist_ok=True)

    # sourcemap
    sm_path = os.path.join(out_dir, "sourcemap.json")
    if a.sourcemap:
        sm_path = os.path.abspath(a.sourcemap)
    elif a.project:
        proj = os.path.abspath(a.project)
        code, o, e = run([EXE("rojo"), "sourcemap", proj, "--output", sm_path], cwd=os.path.dirname(proj))
        if code != 0:
            print("rojo sourcemap failed:\n" + e, file=sys.stderr)
            return 2
        # rojo paths are relative to the project folder; luau-lsp runs from src, so rebase them
        with open(sm_path, encoding="utf-8") as fh:
            sm = json.load(fh)
        base = os.path.dirname(proj)

        def rebase(n):
            if "filePaths" in n:
                n["filePaths"] = [os.path.relpath(os.path.join(base, p), root).replace("\\", "/") for p in n["filePaths"]]
            for c in n.get("children", []):
                rebase(c)
        rebase(sm)
        with open(sm_path, "w", encoding="utf-8") as fh:
            json.dump(sm, fh)
    else:
        with open(sm_path, "w", encoding="utf-8") as fh:
            json.dump(build_sourcemap(root, a.ignore), fh)

    selene_dir = a.selene_config
    if not selene_dir:
        for cand in (root, os.path.dirname(root)):
            if os.path.exists(os.path.join(cand, "selene.toml")):
                selene_dir = cand
                break
    selene_dir = selene_dir or SELENE_DEFAULT

    lsp = run_lsp(root, sm_path, a.ignore)
    n_strict = 0
    if not a.no_strict_split:
        lsp, n_strict = split_strict(root, sm_path, a.ignore, lsp)
    findings = lsp + run_selene(root, selene_dir, a.ignore)
    if a.format:
        findings += run_stylua(root, a.stylua_config)
    findings = dedupe(findings)
    findings.sort(key=lambda f: (SEVERITY_ORDER[f["severity"]], f["file"], f["line"]))

    n_files = sum(1 for dp, dn, fn in os.walk(root) for f in fn if SCRIPT_RE.match(f)
                  and not any(fnmatch.fnmatch(os.path.relpath(os.path.join(dp, f), root).replace("\\", "/"), g) for g in a.ignore))
    by_sev = Counter(f["severity"] for f in findings)
    by_rule = Counter(f"{f['severity']}:{f['rule']}" for f in findings)
    by_file = Counter(f["file"] for f in findings if f["severity"] in ("syntax", "type"))

    lines = [f"Luau check: {root}", f"Files checked: {n_files} ({n_strict} marked --!strict)",
             "Summary: " + ", ".join(f"{k} {by_sev.get(k, 0)}" for k in SEVERITY_ORDER), ""]
    if by_file:
        lines.append("Files with syntax/type errors (most first):")
        lines += [f"  {c:4d}  {f}" for f, c in by_file.most_common(15)]
        lines.append("")
    lines.append("Top rules:")
    lines += [f"  {c:4d}  {r}" for r, c in by_rule.most_common(15)]
    lines.append("")
    lines.append(f"First {min(a.max_show, len(findings))} findings (worst first):")
    for f in findings[: a.max_show]:
        lines.append(f"  [{f['severity']}] {f['file']}:{f['line']}:{f['col']} {f['rule']}: {f['message']}")
    text = "\n".join(lines)

    with open(os.path.join(out_dir, "report.txt"), "w", encoding="utf-8") as fh:
        fh.write(text + "\n\nALL FINDINGS\n" + "\n".join(
            f"[{f['severity']}] {f['file']}:{f['line']}:{f['col']} {f['tool']}/{f['rule']}: {f['message']}" for f in findings))
    with open(os.path.join(out_dir, "report.json"), "w", encoding="utf-8") as fh:
        json.dump({"root": root, "files": n_files, "summary": dict(by_sev), "findings": findings}, fh, indent=1)

    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    print(f"\nFull report: {os.path.join(out_dir, 'report.txt')}")
    return 1 if by_sev.get("syntax") or by_sev.get("type") else 0


if __name__ == "__main__":
    sys.exit(main())

"""Export the prompts typed into Claude Code in this project to PROMPTS.md.

Reads only *.jsonl transcripts under ~/.claude/projects. A session belongs to
the project when its first recorded working directory is the project folder or
one of its subfolders.
"""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PASTE_TAG = re.compile(r'\n?</pasted_content id="[0-9a-f]+">|<pasted_content id="[0-9a-f]+">\n?')
SLASH = re.compile(r"^/[\w:-]+(\s|$)")
ANSWER_KEY = re.compile(r'"(fakes|salt|truth)\\?"\s*:')
SECRETS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S),
    re.compile(r"\b(sk-[\w-]{16,}|gh[pousr]_\w{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}"
               r"|AIza[\w-]{30,}|xox[abprs]-[\w-]{10,}|eyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]+)"),
    re.compile(r"(?i)\bbearer\s+[\w.~+/=-]{16,}"),
    re.compile(r"(?i)\b(password|passwd|pwd|token|secret|api[_-]?key)\b"
               r"(\s*[:=]\s*|\s+is\s+)[\"']?[^\s\"']+"),
    re.compile(r"(?<=://)[^/\s:@]+:[^/\s@]+(?=@)"),
    re.compile(r"\b[0-9a-fA-F]{32,}\b"),
]


def redact(text):
    if ANSWER_KEY.search(text):
        return "[prompt withheld: it contains answer-key data]"
    for pattern in SECRETS:
        text = pattern.sub("[redacted]", text)
    return text


def typed_text(record):
    """Return the text of a prompt typed by a person, or None for anything else."""
    if record.get("isSidechain") or record.get("isMeta") or record.get("isCompactSummary"):
        return None
    if record.get("type") == "user":
        source, content = record, record.get("message", {}).get("content")
    elif record.get("type") == "attachment":  # a prompt typed while Claude was busy
        source = record.get("attachment", {})
        if source.get("type") != "queued_command" or source.get("isMeta"):
            return None
        content = source.get("prompt")
    else:
        return None
    if (source.get("origin") or {}).get("kind") != "human":
        return None
    if isinstance(content, list):
        if any(block.get("type") == "tool_result" for block in content):
            return None
        content = "\n".join(b["text"] for b in content if b.get("type") == "text")
    text = PASTE_TAG.sub("", content or "")
    if not text.strip() or SLASH.match(text.strip()) or text.startswith(("<command-", "<bash-")):
        return None
    return text


def read_records(path):
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:  # a live session may end mid-line
                continue


def in_project(cwd):
    path = Path(cwd)
    return path == ROOT or ROOT in path.parents


def collect(projects):
    """Return ({session label: count}, [(time, label, text)])."""
    counts, prompts, seen = {}, [], set()
    for path in sorted(projects.glob("*/*.jsonl")):
        records = list(read_records(path))
        cwd = next((r["cwd"] for r in records if r.get("cwd")), None)
        if not cwd or not in_project(cwd):
            continue
        titles = {r["type"]: r.get("customTitle") or r.get("aiTitle")
                  for r in records if r.get("type") in ("custom-title", "ai-title")}
        name = titles.get("custom-title") or titles.get("ai-title") or "unnamed"
        label = f"{redact(name)} ({path.stem[:8]})"
        counts[label] = 0
        for record in records:
            text = typed_text(record)
            uid = record.get("uuid")
            if text is None or uid in seen:  # resumed sessions repeat history
                continue
            seen.add(uid)
            when = datetime.fromisoformat(record["timestamp"].replace("Z", "+00:00"))
            prompts.append((when.astimezone(), label, redact(text)))
            counts[label] += 1
    return counts, sorted(prompts, key=lambda p: p[0])


def render(prompts):
    lines = ["# Prompts", "", "Every prompt typed into Claude Code for this project, oldest first.", ""]
    for when, label, text in prompts:
        longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
        fence = "`" * max(3, longest + 1)
        offset = when.strftime("%z")
        stamp = f"{when:%Y-%m-%d %H:%M:%S} UTC{offset[:3]}:{offset[3:]}"
        lines += [f"## {stamp} — {label}", "", fence + "text", text, fence, ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Export typed Claude Code prompts to Markdown.")
    parser.add_argument("--out", type=Path, default=ROOT / "PROMPTS.md", help="output file")
    args = parser.parse_args()
    counts, prompts = collect(Path.home() / ".claude" / "projects")
    args.out.write_text(render(prompts), encoding="utf-8", newline="\n")
    for label, count in sorted(counts.items()):
        print(f"{count:4d}  {label}")
    print(f"{len(prompts):4d}  total")


if __name__ == "__main__":
    main()

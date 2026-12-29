"""Local writing input and word counts. No profile writes or UI here."""

from collections import Counter
from functools import partial
import os
from pathlib import Path
import re
import stat
from time import monotonic

from . import english


TOKENIZERS = {"en-writing-v1": partial(english.tokens, writing=True)}


def _linked(info):
    return (stat.S_ISLNK(info.st_mode)
            or bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT))


def _profile_folder(path):
    return (path / "profile.json").is_file() and (path / "results").is_dir()


def folder(value, profile_root):
    """Reject redirected roots before resolving the path, including Windows junctions."""
    try:
        path = Path(value).expanduser().absolute()
        if not str(value).strip() or any(_linked(p.lstat()) for p in (path, *path.parents)):
            raise ValueError("Choose a writing folder without links or junctions.")
        path = path.resolve(strict=True)
        if (not path.is_dir() or path.is_relative_to(profile_root.resolve())
                or any(_profile_folder(p) for p in (path, *path.parents))):
            raise ValueError("Choose a writing folder outside Lattice profiles.")
        with os.scandir(path):
            pass
        return path
    except (OSError, RuntimeError):
        raise ValueError("Writing folder unavailable. Choose a readable folder.") from None


def folders(values, profile_root):
    """Validate the whole selection before scanning and preserve input order."""
    if isinstance(values, (str, Path)):
        values = [values]
    selected = {}
    for number, value in enumerate(values, 1):
        try:
            selected[folder(value, profile_root)] = None
        except ValueError as error:
            raise ValueError(f"Folder {number}: {error}") from None
    if not selected:
        raise ValueError("No writing folder configured. Supply --root PATH.")
    return list(selected)


def _markdown_prose(stream, parser):
    # Markdown references and fenced blocks can span multiple lines.
    text = stream.read()
    if text.startswith("---\n"):
        end = re.compile(r"^(?:---|\.\.\.)[ \t]*$", re.MULTILINE).search(text, 4)
        if end:
            text = text[end.end():]
    for block in parser.parse(text):
        if block.type != "inline":
            continue
        # Keep formatting inside a word from introducing an artificial boundary.
        parts = []
        autolink = False
        for item in block.children:
            if item.type == "link_open":
                autolink = item.markup == "autolink"
            elif item.type == "link_close":
                autolink = False
            elif item.type == "text" and not autolink:
                parts.append(item.content)
            elif item.type in ("softbreak", "hardbreak", "code_inline", "image"):
                parts.append(" ")
        yield "".join(parts)


def _paths(roots, excluded, policy, skipped, tick):
    # Each explicitly selected root gets its own turn, even inside another root.
    pending = list(reversed(roots))
    selected = set(roots)
    while pending:
        directory = pending.pop()
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    tick()
                    path = Path(entry.path)
                    try:
                        info = entry.stat(follow_symlinks=False)
                        if _linked(info):
                            skipped["link"] += 1
                        elif stat.S_ISDIR(info.st_mode):
                            if path == excluded or _profile_folder(path):
                                skipped["profile"] += 1
                            elif policy["recursive"] and path not in selected:
                                pending.append(path)
                        elif stat.S_ISREG(info.st_mode) and path.suffix.lower() in policy["extensions"]:
                            yield path
                    except OSError:
                        skipped["inaccessible_entry"] += 1
        except OSError:
            if directory in selected:
                raise ValueError(f"Cannot read writing folder {roots.index(directory) + 1}.") from None
            skipped["inaccessible_folder"] += 1


def scan(roots, profile_root, policy, tokenizer, emit):
    """Count each path once. Only merge a file after successful decoding."""
    parser = None
    if ".md" in policy["extensions"]:
        try:
            from markdown_it import MarkdownIt
        except ImportError:
            raise ValueError("Markdown support is missing. Install the Lattice dependencies.") from None
        parser = MarkdownIt("commonmark").enable("table")

    counts, spread, skipped = Counter(), Counter(), Counter()
    read = matched = total = 0
    next_update = 0

    def tick(force=False):
        nonlocal next_update
        now = monotonic()
        if force or now >= next_update:
            emit(f"Scanning  |  Matched {matched:,}  |  Read {read:,}  |  "
                 f"Skipped entries {sum(skipped.values()):,}  |  Words {total:,}")
            next_update = now + 1

    tick()
    for path in _paths(roots, profile_root.resolve(), policy, skipped, tick):
        matched += 1
        local = Counter()
        try:
            with path.open("r", encoding=policy["encoding"], errors="strict") as stream:
                parts = _markdown_prose(stream, parser) if path.suffix.lower() == ".md" else stream
                for part in parts:
                    local.update(tokenizer(part))
                    tick()
        except UnicodeDecodeError:
            skipped["invalid_utf8"] += 1
            continue
        except OSError:
            skipped["unreadable_file"] += 1
            continue
        counts.update(local)
        spread.update(local.keys())
        total += local.total()
        read += 1
    tick(force=True)
    if not matched:
        raise ValueError("No matching writing files found. No analysis saved.")
    if not read:
        raise ValueError("No readable UTF-8 files. No analysis saved.")
    if not total:
        raise ValueError("No words found in the readable files. No analysis saved.")
    return counts, spread, dict(roots=len(roots), matched=matched, read=read, skipped_files=matched - read,
                                skipped_by_reason=dict(skipped))


def observed_usage(counts, spread, diagnostics):
    forms = [{"form": word, "occurrences": count, "files_using_form": spread[word]}
             for word, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]
    summary = dict(diagnostics, tokens=counts.total(), distinct_forms=len(forms))
    return {"summary": summary, "forms": forms}

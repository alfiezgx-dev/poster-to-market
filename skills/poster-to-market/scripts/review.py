#!/usr/bin/env python3
"""Check an editorial brief against its own source and permissions, offline.

Each copy row is a single claim. Include the relevant part, limit and unit in
one allowed phrase when the association matters. Every required phrase on
every referenced fact must occur in that row. The editor owns the mappings.
An empty result does not verify translation, meaning, legal use or artwork.
"""
import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata


HAN = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af，。；：！？、【】《》]")
# Catch added operators, ranges, rates, units on bare numbers and model suffixes.
LEFT = re.compile(r"(?:[+−<>~≈≤≥£$€¥/]|[-–—]|\b(?:up to|at least|over|under|about|"
                  r"around|more than|less than|from|nearly|above|below))\s*$", re.I)
RIGHT = re.compile(r"^(?:\s*[%+×±/−–]|-[\w]|\s*-\s*\d|\s+to\s+\d|\.\d)")
UNIT = re.compile(r"^\s*(?:kg|g|lb[s]?|km|kmh|miles?|mph|m|cm|mm|w|kw|mw|v|"
                  r"ah|mah|wh|kwh|h|hrs?|hours?|mins?|minutes?|s|sec|seconds?|"
                  r"l|litres?|liters?|°[cf])\b", re.I)


def clean(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())


def phrase(text):
    return re.compile((r"(?<!\w)" if text[0].isalnum() else "") + re.escape(text)
                      + (r"(?!\w)" if text[-1].isalnum() else ""))


def slogan(text):
    return re.sub(r"[\s\-‐‑–—]+", " ", text.casefold())


def unapproved(text, allowed):
    """Cover digit positions only with whole, scoped, case-sensitive phrases."""
    uncovered = {i for i, char in enumerate(text) if char.isdigit()}
    for grant in allowed:
        for match in phrase(grant).finditer(text):
            start, end = match.span()
            if LEFT.search(text[:start]) or RIGHT.search(text[end:]):
                continue
            if grant[-1].isdigit() and UNIT.match(text[end:]):
                continue
            uncovered.difference_update(range(start, end))
    if uncovered:
        i = min(uncovered)
        return text[max(i - 12, 0):i + 18]
    return None


def review(data) -> list[str]:
    """Return blockers. Ignore extra production or layout fields."""
    errors = []

    def string(value, path):
        if not isinstance(value, str) or not clean(value):
            errors.append(f"{path} must be a non-empty string")
            return ""
        return clean(value)

    def array(value, path, required=False):
        if not isinstance(value, list) or (required and not value):
            errors.append(f"{path} must be {'a non-empty' if required else 'an'} array")
            return []
        return value

    def strings(obj, key, path, required=False):
        items = array(obj.get(key), path + key, required)
        return [s for n, val in enumerate(items)
                if (s := string(val, f"{path}{key}[{n}]"))]

    def rows(key):
        ids = set()
        for i, row in enumerate(array(data.get(key), key, True)):
            path = f"{key}[{i}]"
            if not isinstance(row, dict):
                errors.append(f"{path} must be an object")
                continue
            name = string(row.get("id"), path + ".id")
            if name in ids:
                errors.append(f"{path} repeats id {name!r}")
            ids.add(name)
            yield row, name, f"{path} ({name})."

    if not isinstance(data, dict):
        return ["Brief must be a JSON object"]
    master, source, _, _ = [string(data.get(k), k)
                            for k in ("master", "source_zh", "market", "audience")]
    banned = strings(data, "ban", "")
    facts = {}
    for row, name, path in rows("facts"):
        excerpt = string(row.get("source"), path + "source")
        if excerpt and excerpt not in source:
            errors.append(path + "source is missing from source_zh")
        facts[name] = (strings(row, "allowed", path), strings(row, "required", path))

    for row, name, path in rows("copy"):
        if string(row.get("master"), path + "master") != master:
            errors.append(f"{path}master differs from {master!r}")
        text = string(row.get("en"), path + "en")
        if text and HAN.search(row["en"]):
            errors.append(path + "en contains residual Chinese text or punctuation")
        for term in banned:
            if phrase(slogan(term)).search(slogan(text)):
                errors.append(f"{path}en contains banned wording {term!r}")
        allowed = set()
        for fact in strings(row, "facts", path, True):
            if fact not in facts:
                errors.append(f"{path}facts cites unknown fact {fact!r}")
                continue
            grants, needed = facts[fact]
            allowed.update(grants)
            for term in needed:
                if not phrase(term.casefold()).search(text.casefold()):
                    errors.append(f"{path}en needs {term!r} for {fact!r}")
        fragment = unapproved(text, allowed)
        if fragment:
            errors.append(f"{path}en has an unapproved number, unit or model near {fragment!r}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    args = parser.parse_args()
    try:
        problems = review(json.loads(args.brief.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Cannot read brief: {exc}", file=sys.stderr)
        return 2
    if problems:
        for message in problems:
            print(f"BLOCK: {message}", file=sys.stderr)
        return 1
    print("Mechanical checks passed. Human review of meaning, sources and artwork is still required.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Produce the pandoc metadata file for one CV profile from src/cv.yaml.

Usage: build-data.py <profile> <output.yaml>

src/cv.yaml holds every fact once. A profile (profiles.<name>) lists, per
section, the ids of the entries it shows, in display order. An entry's
top-level fields apply to every profile; variants.<profile> adds or replaces
fields for that profile. Anything missing or unused is an error.
"""
import sys
import yaml

SOURCE = "src/cv.yaml"

# Fields each emitted entry must carry, per section.
REQUIRED = {
    "experience": ["year", "organization", "role", "description"],
    "software_development": ["year", "project", "client", "role", "description"],
    "consulting": ["year", "client", "topic"],
    "training_topics": ["topic", "description", "clients"],
    "opensource": ["name", "url", "description"],
    "writings": ["year", "title"],
    "education": ["year", "degree", "institution"],
    "publications": ["year", "title", "authors", "venue", "url"],
    "teaching": ["code", "course", "programme", "semester"],
    "community_service": ["year", "title", "partner", "description"],
    "speaking": ["year", "title", "event"],
    "intellectual_property": ["year", "title", "kind"],
}
PROFILE_KEYS = {"title", "summary", "skills", "sections", "labels", "language", "personal"}


def fail(message):
    sys.exit(f"build-data: {message}")


def main():
    if len(sys.argv) != 3:
        fail("usage: build-data.py <profile> <output.yaml>")
    profile_name, output = sys.argv[1], sys.argv[2]

    with open(SOURCE, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    profiles = data["profiles"]
    if profile_name not in profiles:
        fail(f"unknown profile '{profile_name}'; known: {', '.join(profiles)}")

    # Every entry must be shown by at least one profile, and every id a
    # profile names must exist.
    used = {}
    for name, profile in profiles.items():
        unknown_keys = set(profile) - PROFILE_KEYS
        if unknown_keys:
            fail(f"profile '{name}': unknown keys {sorted(unknown_keys)}")
        for section, ids in profile["sections"].items():
            if section not in REQUIRED:
                fail(f"profile '{name}': unknown section '{section}'")
            if section not in data:
                fail(f"profile '{name}': section '{section}' is not in {SOURCE}")
            known = [entry["id"] for entry in data[section]]
            if len(known) != len(set(known)):
                fail(f"section '{section}': duplicate ids")
            for entry_id in ids:
                if entry_id not in known:
                    fail(f"profile '{name}': no entry '{entry_id}' in section '{section}'")
                used.setdefault(section, set()).add(entry_id)
    for section in REQUIRED:
        for entry in data.get(section, []):
            if entry["id"] not in used.get(section, set()):
                fail(f"entry '{entry['id']}' in section '{section}' is shown by no profile")
            for variant in entry.get("variants", {}):
                if variant not in profiles:
                    fail(f"entry '{entry['id']}': variant for unknown profile '{variant}'")

    profile = profiles[profile_name]
    personal = dict(data["personal"])
    personal.update(profile.get("personal", {}))
    personal["title"] = profile["title"]
    result = {
        "personal": personal,
        "style": data["style"],
        "summary": profile["summary"],
    }
    for key in ("skills", "labels", "language"):
        if key in profile:
            result[key] = profile[key]

    for section, ids in profile["sections"].items():
        by_id = {entry["id"]: entry for entry in data[section]}
        emitted = []
        for entry_id in ids:
            entry = by_id[entry_id]
            merged = {k: v for k, v in entry.items() if k not in ("id", "variants")}
            merged.update(entry.get("variants", {}).get(profile_name, {}))
            missing = [field for field in REQUIRED[section] if field not in merged]
            if missing:
                fail(f"profile '{profile_name}': entry '{entry_id}' in '{section}' lacks {missing}")
            emitted.append(merged)
        result[section] = emitted

    with open(output, "w", encoding="utf-8") as f:
        # Quote every string: pandoc reads YAML 1.2, where an unquoted value such
        # as 0408067907 is a number and loses its leading zero.
        yaml.safe_dump(result, f, sort_keys=False, allow_unicode=True, width=10000, default_style='"')


if __name__ == "__main__":
    main()

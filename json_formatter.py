"""
JSON Formatter & Toolkit - A comprehensive JSON utility.
Format, validate, query, compare, and transform JSON data.

Uses only Python built-in: json, math, collections
"""

import json
import math
from collections import OrderedDict


# ─── JSON FORMATTING ─────────────────────────────────────────────────────────

def format_json(data, indent=2, sort_keys=False, compact=False):
    """Format Python object as pretty-printed JSON string.

    Args:
        data: Python object (dict, list, str, int, float, bool, None)
        indent: Number of spaces per level (default 2)
        sort_keys: Sort dictionary keys alphabetically
        compact: Use compact single-line format

    Returns:
        Formatted JSON string
    """
    if compact:
        return json.dumps(data, sort_keys=sort_keys, separators=(',', ':'), ensure_ascii=False)
    return json.dumps(data, indent=indent, sort_keys=sort_keys, ensure_ascii=False)


def minify_json(json_str):
    """Minify a JSON string (remove all whitespace).

    Args:
        json_str: JSON string

    Returns:
        Minified JSON string
    """
    try:
        data = json.loads(json_str)
        return json.dumps(data, separators=(',', ':'), ensure_ascii=False)
    except json.JSONDecodeError as e:
        return f"Error: {e}"


def prettify_json(json_str, indent=2):
    """Prettify a JSON string.

    Args:
        json_str: JSON string (possibly minified)
        indent: Spaces per level

    Returns:
        Pretty-printed JSON string
    """
    try:
        data = json.loads(json_str)
        return json.dumps(data, indent=indent, ensure_ascii=False)
    except json.JSONDecodeError as e:
        return f"Error: {e}"


# ─── JSON VALIDATION ─────────────────────────────────────────────────────────

def validate_json(json_str):
    """Validate a JSON string and return detailed error info.

    Args:
        json_str: JSON string to validate

    Returns:
        Dict with 'valid', 'error', 'error_position', 'data' keys
    """
    try:
        data = json.loads(json_str)
        return {
            "valid": True,
            "error": None,
            "error_position": None,
            "data": data,
        }
    except json.JSONDecodeError as e:
        return {
            "valid": False,
            "error": e.msg,
            "error_position": {"line": e.lineno, "column": e.colno},
            "data": None,
        }


def validate_schema(data, schema):
    """Basic JSON schema validation.

    Validates a data structure against a simple schema definition.
    Schema format:
        {"type": "object", "required": ["name", "age"],
         "properties": {"name": {"type": "string"}, "age": {"type": "number"}}}

    Args:
        data: Python data to validate
        schema: Schema dict

    Returns:
        Dict with 'valid' and 'errors' list
    """
    errors = []

    expected_type = schema.get("type")
    if expected_type:
        type_map = {
            "string": str, "number": (int, float), "integer": int,
            "boolean": bool, "array": list, "object": dict, "null": type(None),
        }
        expected_cls = type_map.get(expected_type)
        if expected_cls and not isinstance(data, expected_cls):
            errors.append(f"Expected type '{expected_type}', got '{type(data).__name__}'")

    if isinstance(data, dict) and schema.get("properties"):
        for key, prop_schema in schema["properties"].items():
            if key in data:
                sub_result = validate_schema(data[key], prop_schema)
                errors.extend([f"{key}.{e}" for e in sub_result["errors"]])
            elif key in schema.get("required", []):
                errors.append(f"Missing required field: '{key}'")

    if isinstance(data, dict) and schema.get("required"):
        for req in schema["required"]:
            if req not in data:
                errors.append(f"Missing required field: '{req}'")

    if isinstance(data, list) and schema.get("items"):
        for i, item in enumerate(data):
            sub_result = validate_schema(item, schema["items"])
            errors.extend([f"[{i}].{e}" for e in sub_result["errors"]])

    return {"valid": len(errors) == 0, "errors": errors}


# ─── JSON PATH QUERIES ──────────────────────────────────────────────────────

def json_path(data, path):
    """Query nested JSON data using a simple path syntax.

    Path syntax:
        "name"           -> data["name"]
        "users[0]"       -> data["users"][0]
        "users[0].name"  -> data["users"][0]["name"]
        "a.b.c.d"        -> nested access

    Args:
        data: Python dict/list
        path: Dot/bracket notation path string

    Returns:
        Value at path, or None if not found
    """
    current = data
    tokens = []

    # Tokenize path
    i = 0
    while i < len(path):
        if path[i] == '.':
            i += 1
        elif path[i] == '[':
            j = path.index(']', i)
            tokens.append(path[i+1:j])
            i = j + 1
        else:
            j = i
            while j < len(path) and path[j] not in '.[]':
                j += 1
            tokens.append(path[i:j])
            i = j

    for token in tokens:
        if current is None:
            return None
        if isinstance(current, dict):
            current = current.get(token)
        elif isinstance(current, list):
            try:
                idx = int(token)
                current = current[idx] if 0 <= idx < len(current) else None
            except (ValueError, IndexError):
                return None
        else:
            return None

    return current


def json_search(data, key, results=None):
    """Recursively search for all values of a given key in JSON data.

    Args:
        data: Python dict/list to search
        key: Key name to find
        results: Internal accumulator

    Returns:
        List of (path, value) tuples
    """
    if results is None:
        results = []

    if isinstance(data, dict):
        for k, v in data.items():
            if k == key:
                results.append(v)
            json_search(v, key, results)
    elif isinstance(data, list):
        for item in data:
            json_search(item, key, results)

    return results


def flatten_json(data, prefix="", separator="."):
    """Flatten a nested JSON object into dot-notation keys.

    Args:
        data: Python dict/list
        prefix: Key prefix for recursion
        separator: Separator between levels

    Returns:
        Dict with dot-notation keys
    """
    result = {}

    if isinstance(data, dict):
        for key, value in data.items():
            new_key = f"{prefix}{separator}{key}" if prefix else key
            if isinstance(value, (dict, list)) and value:
                result.update(flatten_json(value, new_key, separator))
            else:
                result[new_key] = value
    elif isinstance(data, list):
        for i, value in enumerate(data):
            new_key = f"{prefix}{separator}{i}" if prefix else str(i)
            if isinstance(value, (dict, list)) and value:
                result.update(flatten_json(value, new_key, separator))
            else:
                result[new_key] = value
    else:
        result[prefix] = data

    return result


# ─── JSON COMPARISON ──────────────────────────────────────────────────────────

def json_diff(json_str1, json_str2):
    """Compare two JSON strings and find differences.

    Args:
        json_str1, json_str2: JSON strings to compare

    Returns:
        Dict with 'added', 'removed', 'changed' keys
    """
    try:
        data1 = json.loads(json_str1)
        data2 = json.loads(json_str2)
    except json.JSONDecodeError as e:
        return {"error": str(e)}

    flat1 = flatten_json(data1)
    flat2 = flatten_json(data2)

    keys1 = set(flat1.keys())
    keys2 = set(flat2.keys())

    added = {k: flat2[k] for k in keys2 - keys1}
    removed = {k: flat1[k] for k in keys1 - keys2}
    changed = {}
    for k in keys1 & keys2:
        if flat1[k] != flat2[k]:
            changed[k] = {"old": flat1[k], "new": flat2[k]}

    return {
        "added": added,
        "removed": removed,
        "changed": changed,
        "total_differences": len(added) + len(removed) + len(changed),
    }


def json_type_stats(data, prefix=""):
    """Analyze the types and structure of JSON data.

    Args:
        data: Python object
        prefix: Internal key prefix

    Returns:
        Dict with type distribution and structure info
    """
    stats = {
        "string": 0, "number": 0, "integer": 0,
        "boolean": 0, "null": 0, "array": 0, "object": 0,
        "total_keys": 0, "max_depth": 0, "max_array_len": 0,
    }

    def _walk(obj, depth=0):
        if isinstance(obj, dict):
            stats["object"] += 1
            stats["total_keys"] += len(obj)
            stats["max_depth"] = max(stats["max_depth"], depth)
            for v in obj.values():
                _walk(v, depth + 1)
        elif isinstance(obj, list):
            stats["array"] += 1
            stats["max_array_len"] = max(stats["max_array_len"], len(obj))
            stats["max_depth"] = max(stats["max_depth"], depth)
            for item in obj:
                _walk(item, depth + 1)
        elif isinstance(obj, str):
            stats["string"] += 1
        elif isinstance(obj, bool):
            stats["boolean"] += 1
        elif isinstance(obj, int):
            stats["integer"] += 1
        elif isinstance(obj, float):
            stats["number"] += 1
        elif obj is None:
            stats["null"] += 1

    _walk(data)
    stats["total_values"] = sum(v for k, v in stats.items()
                                  if k in ("string", "number", "integer", "boolean", "null"))
    return stats


# ─── JSON TRANSFORMATIONS ─────────────────────────────────────────────────────

def filter_json(data, keys_to_keep):
    """Filter a JSON object, keeping only specified keys (recursive).

    Args:
        data: Python dict/list
        keys_to_keep: Set or list of keys to retain

    Returns:
        Filtered data structure
    """
    if isinstance(data, dict):
        return {k: filter_json(v, keys_to_keep) for k, v in data.items() if k in keys_to_keep}
    elif isinstance(data, list):
        return [filter_json(item, keys_to_keep) for item in data]
    else:
        return data


def remove_nulls(data):
    """Remove all null values from a JSON structure recursively.

    Args:
        data: Python dict/list

    Returns:
        Cleaned data structure
    """
    if isinstance(data, dict):
        return {k: remove_nulls(v) for k, v in data.items() if v is not None}
    elif isinstance(data, list):
        return [remove_nulls(item) for item in data if item is not None]
    else:
        return data


def sort_json(data, by_key=None, reverse=False):
    """Sort a JSON structure.

    Args:
        data: Python dict or list
        by_key: If sorting list of dicts, sort by this key
        reverse: Sort in descending order

    Returns:
    Sorted data structure
    """
    if isinstance(data, dict):
        return OrderedDict(sorted(data.items(), reverse=reverse))
    elif isinstance(data, list) and by_key and all(isinstance(item, dict) for item in data):
        return sorted(data, key=lambda x: x.get(by_key, ""), reverse=reverse)
    elif isinstance(data, list):
        return sorted(data, reverse=reverse)
    return data


def json_to_table(data, columns=None):
    """Convert a list of JSON objects to an ASCII table.

    Args:
        data: List of dicts
        columns: Optional list of column keys to display

    Returns:
        List of strings forming the table
    """
    if not data or not isinstance(data, list):
        return ["  (no tabular data)"]

    if columns is None:
        all_keys = set()
        for item in data:
            if isinstance(item, dict):
                all_keys.update(item.keys())
        columns = sorted(all_keys)

    # Calculate column widths
    widths = {col: len(str(col)) for col in columns}
    for item in data:
        if isinstance(item, dict):
            for col in columns:
                val = str(item.get(col, ""))
                widths[col] = max(widths[col], len(val))

    # Build separator
    sep = "+" + "+".join("-" * (widths[col] + 2) for col in columns) + "+"

    # Header
    header = "|" + "|".join(f" {col:<{widths[col]}} " for col in columns) + "|"

    lines = [sep, header, sep]

    # Rows
    for item in data:
        if isinstance(item, dict):
            row = "|" + "|".join(
                f" {str(item.get(col, '')):<{widths[col]}} " for col in columns
            ) + "|"
            lines.append(row)

    lines.append(sep)
    return lines


def json_tree(data, prefix="", is_last=True, connector=""):
    """Render JSON data as an ASCII tree structure.

    Args:
        data: Python object to render
        prefix: Indentation prefix
        is_last: Whether this node is the last sibling
        connector: Custom connector character

    Returns:
        List of strings forming the tree
    """
    lines = []

    if isinstance(data, dict):
        items = list(data.items())
        for i, (key, value) in enumerate(items):
            is_last_item = (i == len(items) - 1)
            branch = "\u2514\u2500\u2500 " if is_last_item else "\u251c\u2500\u2500 "
            new_prefix = prefix + ("    " if is_last_item else "\u2502   ")

            if isinstance(value, (dict, list)) and value:
                type_label = f"({len(value)} items)" if isinstance(value, list) else f"({len(value)} keys)"
                lines.append(f"{prefix}{branch}{key}: {type_label}")
                lines.extend(json_tree(value, new_prefix))
            else:
                val_str = f"{value}"
                type_str = f" [{type(value).__name__}]"
                lines.append(f"{prefix}{branch}{key}: {val_str}{type_str}")

    elif isinstance(data, list):
        for i, value in enumerate(data):
            is_last_item = (i == len(data) - 1)
            branch = "\u2514\u2500\u2500 " if is_last_item else "\u251c\u2500\u2500 "
            new_prefix = prefix + ("    " if is_last_item else "\u2502   ")

            if isinstance(value, (dict, list)) and value:
                type_label = f"({len(value)} items)" if isinstance(value, list) else f"({len(value)} keys)"
                lines.append(f"{prefix}{branch}[{i}] {type_label}")
                lines.extend(json_tree(value, new_prefix))
            else:
                val_str = f"{value}"
                type_str = f" [{type(value).__name__}]"
                lines.append(f"{prefix}{branch}[{i}] {val_str}{type_str}")

    return lines


def demo():
    """Run all JSON toolkit demonstrations."""
    print("=" * 60)
    print("  JSON FORMATTER & TOOLKIT")
    print("  Format, validate, query, compare & transform JSON!")
    print("=" * 60)
    print()
    print("  Features:")
    print("    - Pretty print, minify, and format JSON")
    print("    - Validate JSON with error details")
    print("    - Schema validation")
    print("    - JSON path queries & recursive search")
    print("    - Flatten nested JSON")
    print("    - Diff two JSON documents")
    print("    - ASCII tree view & table view")
    print("    - Filter, sort, transform utilities")
    print()

    # Sample data
    sample = {
        "name": "Shahid ALI",
        "age": 19,
        "is_student": True,
        "skills": ["Python", "C++", "JavaScript"],
        "address": {
            "city": "Karachi",
            "country": "Pakistan",
            "coords": {"lat": 24.86, "lng": 67.01}
        },
        "projects": [
            {"name": "Calculator", "stars": 15, "active": True},
            {"name": "Web Scraper", "stars": 8, "active": False},
            {"name": "AI Chatbot", "stars": 42, "active": True},
        ],
        "social": {
            "github": "Shahid-ALI12",
            "discord": "Mr.Stranger"
        }
    }

    # 1. Format & Minify
    print("[1] FORMAT & MINIFY")
    print("\n  Pretty printed:")
    pretty = format_json(sample, indent=2)
    for line in pretty.split("\n")[:15]:
        print(f"    {line}")
    print("    ...")

    minified = minify_json(pretty)
    print(f"\n  Minified ({len(minified)} chars):")
    print(f"    {minified[:100]}...")
    print(f"  Size reduction: {len(pretty)} -> {len(minified)} chars ({(1 - len(minified)/len(pretty))*100:.0f}% smaller)")

    # 2. Validation
    print("\n\n[2] JSON VALIDATION")
    valid = validate_json(pretty)
    print(f"  Valid JSON: {valid['valid']}")

    invalid_json = '{"name": "test", "age": }'
    result = validate_json(invalid_json)
    print(f"\n  Invalid JSON test: '{invalid_json}'")
    print(f"  Valid: {result['valid']}, Error: {result['error']}")
    print(f"  Position: Line {result['error_position']['line']}, Col {result['error_position']['column']}")

    # 3. Schema validation
    print("\n\n[3] SCHEMA VALIDATION")
    schema = {
        "type": "object",
        "required": ["name", "age"],
        "properties": {
            "name": {"type": "string"},
            "age": {"type": "number"},
            "skills": {"type": "array", "items": {"type": "string"}},
        }
    }
    sv = validate_schema(sample, schema)
    print(f"  Sample data valid against schema: {sv['valid']}")
    if sv["errors"]:
        for err in sv["errors"]:
            print(f"    Error: {err}")

    bad_data = {"name": 123, "missing_age": True}
    sv2 = validate_schema(bad_data, schema)
    print(f"\n  Bad data valid: {sv2['valid']}")
    for err in sv2["errors"]:
        print(f"    Error: {err}")

    # 4. Path queries
    print("\n\n[4] JSON PATH QUERIES")
    queries = [
        ("name", "Direct key access"),
        ("address.city", "Nested key"),
        ("address.coords.lat", "Deep nesting"),
        ("projects[0].name", "Array index + key"),
        ("projects[2].stars", "Another array item"),
        ("social.github", "Object in object"),
        ("skills[1]", "Array element"),
    ]
    print(f"  {'Path':>25} | {'Value':>20} | {'Description'}")
    print(f"  {'-'*25} | {'-'*20} | {'-'*25}")
    for path, desc in queries:
        val = json_path(sample, path)
        print(f"  {path:>25} | {str(val):>20} | {desc}")

    # 5. Search
    print("\n\n[5] RECURSIVE KEY SEARCH")
    results = json_search(sample, "name")
    print(f"  All values for key 'name': {results}")
    results2 = json_search(sample, "active")
    print(f"  All values for key 'active': {results2}")

    # 6. Flatten
    print("\n\n[6] FLATTEN JSON")
    flat = flatten_json(sample)
    for key, val in flat.items():
        print(f"    {key:<30} = {val}")

    # 7. Diff
    print("\n\n[7] JSON DIFF")
    data_v1 = '{"name": "Ali", "age": 20, "city": "Karachi", "active": true}'
    data_v2 = '{"name": "Ali", "age": 21, "country": "Pakistan", "active": false}'
    diff = json_diff(data_v1, data_v2)
    print(f"  V1: {data_v1}")
    print(f"  V2: {data_v2}")
    print(f"  Total differences: {diff['total_differences']}")
    if diff["added"]:
        for k, v in diff["added"].items():
            print(f"    + {k}: {v}")
    if diff["removed"]:
        for k, v in diff["removed"].items():
            print(f"    - {k}: {v}")
    if diff["changed"]:
        for k, v in diff["changed"].items():
            print(f"    ~ {k}: {v['old']} -> {v['new']}")

    # 8. Type stats
    print("\n\n[8] TYPE STATISTICS")
    stats = json_type_stats(sample)
    print(f"    Strings:     {stats['string']}")
    print(f"    Integers:    {stats['integer']}")
    print(f"    Booleans:    {stats['boolean']}")
    print(f"    Nulls:       {stats['null']}")
    print(f"    Arrays:      {stats['array']} (max length: {stats['max_array_len']})")
    print(f"    Objects:     {stats['object']}")
    print(f"    Total keys:  {stats['total_keys']}")
    print(f"    Total values:{stats['total_values']}")
    print(f"    Max depth:   {stats['max_depth']}")

    # 9. Table view
    print("\n\n[9] TABLE VIEW (Projects)")
    table = json_to_table(sample["projects"], columns=["name", "stars", "active"])
    for line in table:
        print(f"  {line}")

    # 10. Tree view
    print("\n\n[10] TREE VIEW")
    tree_lines = json_tree(sample)
    for line in tree_lines:
        print(f"  {line}")

    # 11. Transformations
    print("\n\n[11] TRANSFORMATIONS")
    filtered = filter_json(sample, {"name", "skills", "projects"})
    print(f"  Filtered (keep name, skills, projects):")
    print(f"    {format_json(filtered, indent=4)}")

    sorted_projects = sort_json(sample["projects"], by_key="stars", reverse=True)
    print(f"\n  Projects sorted by stars (desc):")
    for p in sorted_projects:
        print(f"    {p['name']}: {p['stars']} stars")

    data_with_nulls = {"a": 1, "b": None, "c": {"d": None, "e": 5}, "f": [None, 3, None]}
    cleaned = remove_nulls(data_with_nulls)
    print(f"\n  Remove nulls: {format_json(cleaned)}")

    print("\n" + "=" * 60)
    print("  All JSON toolkit demos completed!")
    print("=" * 60)


if __name__ == "__main__":
    demo()

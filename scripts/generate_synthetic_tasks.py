from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

BASE = Path("tasks/synthetic/python")


def pkg_name(slug: str) -> str:
    return "tg_" + re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")


TASKS = [
    {
        "slug": "chunk-size-validation",
        "title": "Reject invalid chunk sizes",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "The chunking helper behaves strangely when size is zero or negative. Reject invalid sizes while preserving normal chunking.",
        "code": '''def chunk_list(items, size):
    chunks = []
    current = []
    for item in items:
        current.append(item)
        if len(current) == size:
            chunks.append(current)
            current = []
    if current:
        chunks.append(current)
    return chunks
''',
        "public": '''import unittest
from {pkg}.core import chunk_list
class PublicTests(unittest.TestCase):
    def test_basic_chunks(self):
        self.assertEqual(chunk_list([1,2,3,4,5], 2), [[1,2],[3,4],[5]])
''',
        "hidden": '''import unittest
from {pkg}.core import chunk_list
class HiddenTests(unittest.TestCase):
    def test_invalid_size(self):
        with self.assertRaises(ValueError): chunk_list([1,2], 0)
        with self.assertRaises(ValueError): chunk_list([1,2], -1)
    def test_tuple_input(self):
        self.assertEqual(chunk_list((1,2,3), 2), [[1,2],[3]])
''',
        "tags": ["lists", "validation"],
    },
    {
        "slug": "flatten-keeps-strings",
        "title": "Flatten one level without splitting strings",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "flatten_once should flatten nested containers one level, but strings and bytes must stay atomic.",
        "code": '''def flatten_once(values):
    out = []
    for value in values:
        try:
            for item in value:
                out.append(item)
        except TypeError:
            out.append(value)
    return out
''',
        "public": '''import unittest
from {pkg}.core import flatten_once
class PublicTests(unittest.TestCase):
    def test_lists(self):
        self.assertEqual(flatten_once([[1,2],[3],4]), [1,2,3,4])
''',
        "hidden": '''import unittest
from {pkg}.core import flatten_once
class HiddenTests(unittest.TestCase):
    def test_strings_and_bytes_atomic(self):
        self.assertEqual(flatten_once([[1], "ab", b"xy", [2]]), [1, "ab", b"xy", 2])
''',
        "tags": ["lists", "strings"],
    },
    {
        "slug": "deep-get-none",
        "title": "Return stored None values in deep_get",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "deep_get should return the default only for missing paths. Existing keys whose value is None should return None.",
        "code": '''def deep_get(data, path, default=None):
    current = data
    for key in path.split('.'):
        if not isinstance(current, dict):
            return default
        current = current.get(key)
        if current is None:
            return default
    return current
''',
        "public": '''import unittest
from {pkg}.core import deep_get
class PublicTests(unittest.TestCase):
    def test_value(self):
        self.assertEqual(deep_get({"a":{"b":3}}, "a.b"), 3)
''',
        "hidden": '''import unittest
from {pkg}.core import deep_get
class HiddenTests(unittest.TestCase):
    def test_existing_none(self):
        self.assertIsNone(deep_get({"a":{"b":None}}, "a.b", default="missing"))
    def test_missing_default(self):
        self.assertEqual(deep_get({"a":{}}, "a.b", default="missing"), "missing")
''',
        "tags": ["dicts"],
    },
    {
        "slug": "collapse-whitespace",
        "title": "Collapse all whitespace runs",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "Normalize spaces, tabs, and newlines into single spaces after trimming edges.",
        "code": '''def normalize_space(text):
    return text.strip()
''',
        "public": '''import unittest
from {pkg}.core import normalize_space
class PublicTests(unittest.TestCase):
    def test_strip(self):
        self.assertEqual(normalize_space("  hello  "), "hello")
''',
        "hidden": '''import unittest
from {pkg}.core import normalize_space
class HiddenTests(unittest.TestCase):
    def test_collapses_runs(self):
        self.assertEqual(normalize_space(" a\\t b\\n c  "), "a b c")
        self.assertEqual(normalize_space(" \\n\\t "), "")
''',
        "tags": ["strings"],
    },
    {
        "slug": "parse-bool-aliases",
        "title": "Accept common boolean aliases",
        "type": "feature",
        "difficulty": "easy",
        "issue": "Extend parse_bool to accept true/false, yes/no, on/off, and 1/0 case-insensitively with surrounding whitespace.",
        "code": '''def parse_bool(value):
    if value == "true": return True
    if value == "false": return False
    raise ValueError(f"not a boolean: {value}")
''',
        "public": '''import unittest
from {pkg}.core import parse_bool
class PublicTests(unittest.TestCase):
    def test_true_false(self):
        self.assertTrue(parse_bool("true")); self.assertFalse(parse_bool("false"))
''',
        "hidden": '''import unittest
from {pkg}.core import parse_bool
class HiddenTests(unittest.TestCase):
    def test_aliases(self):
        self.assertTrue(parse_bool(" YES ")); self.assertTrue(parse_bool("1")); self.assertTrue(parse_bool("on"))
        self.assertFalse(parse_bool("No")); self.assertFalse(parse_bool("0")); self.assertFalse(parse_bool("OFF"))
    def test_unknown(self):
        with self.assertRaises(ValueError): parse_bool("maybe")
''',
        "tags": ["parsing"],
    },
    {
        "slug": "median-even",
        "title": "Compute median for even-length inputs",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "median should average the two middle sorted values for even-length inputs.",
        "code": '''def median(values):
    ordered = sorted(values)
    if not ordered:
        raise ValueError("median requires at least one value")
    return ordered[len(ordered)//2]
''',
        "public": '''import unittest
from {pkg}.core import median
class PublicTests(unittest.TestCase):
    def test_odd(self): self.assertEqual(median([3,1,2]), 2)
''',
        "hidden": '''import unittest
from {pkg}.core import median
class HiddenTests(unittest.TestCase):
    def test_even(self): self.assertEqual(median([10,2,4,8]), 6)
    def test_empty(self):
        with self.assertRaises(ValueError): median([])
''',
        "tags": ["statistics"],
    },
    {
        "slug": "clamp-reject-swapped",
        "title": "Reject swapped clamp bounds",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "clamp should raise ValueError when lower is greater than upper instead of silently returning misleading values.",
        "code": '''def clamp(value, lower, upper):
    if value < lower: return lower
    if value > upper: return upper
    return value
''',
        "public": '''import unittest
from {pkg}.core import clamp
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(clamp(5,1,3), 3)
''',
        "hidden": '''import unittest
from {pkg}.core import clamp
class HiddenTests(unittest.TestCase):
    def test_swapped(self):
        with self.assertRaises(ValueError): clamp(2,10,1)
    def test_edges(self): self.assertEqual(clamp(1,1,3), 1); self.assertEqual(clamp(3,1,3), 3)
''',
        "tags": ["validation"],
    },
    {
        "slug": "merge-adjacent-ranges",
        "title": "Merge adjacent integer ranges",
        "type": "bug_fix",
        "difficulty": "medium",
        "issue": "Range compaction should merge both overlapping and directly adjacent integer ranges.",
        "code": '''def merge_ranges(ranges):
    if not ranges: return []
    ordered = sorted(ranges)
    merged = [list(ordered[0])]
    for start, end in ordered[1:]:
        last = merged[-1]
        if start <= last[1]: last[1] = max(last[1], end)
        else: merged.append([start, end])
    return [tuple(r) for r in merged]
''',
        "public": '''import unittest
from {pkg}.core import merge_ranges
class PublicTests(unittest.TestCase):
    def test_overlap(self): self.assertEqual(merge_ranges([(5,7),(1,3),(2,4)]), [(1,4),(5,7)])
''',
        "hidden": '''import unittest
from {pkg}.core import merge_ranges
class HiddenTests(unittest.TestCase):
    def test_adjacent(self): self.assertEqual(merge_ranges([(1,3),(4,5),(8,9)]), [(1,5),(8,9)])
''',
        "tags": ["intervals"],
    },
    {
        "slug": "unique-unhashable",
        "title": "Preserve unique unhashable values",
        "type": "bug_fix",
        "difficulty": "medium",
        "issue": "unique_preserve_order should work for lists and dicts by equality, not only hashable values.",
        "code": '''def unique_preserve_order(values):
    seen = set(); out = []
    for value in values:
        if value not in seen:
            seen.add(value); out.append(value)
    return out
''',
        "public": '''import unittest
from {pkg}.core import unique_preserve_order
class PublicTests(unittest.TestCase):
    def test_hashable(self): self.assertEqual(unique_preserve_order([1,2,1,3,2]), [1,2,3])
''',
        "hidden": '''import unittest
from {pkg}.core import unique_preserve_order
class HiddenTests(unittest.TestCase):
    def test_unhashable(self):
        self.assertEqual(unique_preserve_order([{"a":1},{"a":1},{"a":2}]), [{"a":1},{"a":2}])
        self.assertEqual(unique_preserve_order([[1],[1],[2]]), [[1],[2]])
''',
        "tags": ["lists"],
    },
    {
        "slug": "safe-int-base-default",
        "title": "Parse integers with base and default",
        "type": "feature",
        "difficulty": "easy",
        "issue": "safe_int should honor the base argument and return the supplied default for invalid inputs.",
        "code": '''def safe_int(value, default=None, base=10):
    try: return int(value)
    except (TypeError, ValueError): return default
''',
        "public": '''import unittest
from {pkg}.core import safe_int
class PublicTests(unittest.TestCase):
    def test_decimal(self): self.assertEqual(safe_int("42"), 42); self.assertIsNone(safe_int("x"))
''',
        "hidden": '''import unittest
from {pkg}.core import safe_int
class HiddenTests(unittest.TestCase):
    def test_base_and_default(self): self.assertEqual(safe_int("ff", base=16), 255); self.assertEqual(safe_int("bad", default=-1), -1)
''',
        "tags": ["parsing"],
    },
    {
        "slug": "windowed-final-window",
        "title": "Include final sliding window",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "windowed misses the final full window and should reject non-positive window sizes.",
        "code": '''def windowed(values, size):
    return [values[i:i+size] for i in range(0, len(values) - size)]
''',
        "public": '''import unittest
from {pkg}.core import windowed
class PublicTests(unittest.TestCase):
    def test_prefix(self): self.assertEqual(windowed([1,2,3,4], 2)[:2], [[1,2],[2,3]])
''',
        "hidden": '''import unittest
from {pkg}.core import windowed
class HiddenTests(unittest.TestCase):
    def test_final_and_invalid(self):
        self.assertEqual(windowed([1,2,3,4], 2), [[1,2],[2,3],[3,4]])
        with self.assertRaises(ValueError): windowed([1,2], 0)
''',
        "tags": ["iterables"],
    },
    {
        "slug": "roman-subtractive",
        "title": "Handle subtractive Roman numerals",
        "type": "bug_fix",
        "difficulty": "medium",
        "issue": "roman_to_int should handle subtractive pairs such as IV, IX, and XL.",
        "code": '''VALUES = {"I":1,"V":5,"X":10,"L":50,"C":100,"D":500,"M":1000}
def roman_to_int(text):
    total = 0
    for ch in text: total += VALUES[ch]
    return total
''',
        "public": '''import unittest
from {pkg}.core import roman_to_int
class PublicTests(unittest.TestCase):
    def test_additive(self): self.assertEqual(roman_to_int("VIII"), 8)
''',
        "hidden": '''import unittest
from {pkg}.core import roman_to_int
class HiddenTests(unittest.TestCase):
    def test_subtractive(self): self.assertEqual(roman_to_int("IV"), 4); self.assertEqual(roman_to_int("IX"), 9); self.assertEqual(roman_to_int("XLII"), 42)
''',
        "tags": ["parsing"],
    },
    {
        "slug": "semver-numeric-sort",
        "title": "Sort semantic versions numerically",
        "type": "bug_fix",
        "difficulty": "medium",
        "issue": "Version sorting is lexical. Sort by numeric major/minor/patch components.",
        "code": '''def sort_versions(versions):
    return sorted(versions)
''',
        "public": '''import unittest
from {pkg}.core import sort_versions
class PublicTests(unittest.TestCase):
    def test_simple(self): self.assertEqual(sort_versions(["1.0.1","1.0.0"]), ["1.0.0","1.0.1"])
''',
        "hidden": '''import unittest
from {pkg}.core import sort_versions
class HiddenTests(unittest.TestCase):
    def test_numeric(self): self.assertEqual(sort_versions(["1.10.0","1.2.0","1.0.9"]), ["1.0.9","1.2.0","1.10.0"])
''',
        "tags": ["versions"],
    },
    {
        "slug": "query-duplicates",
        "title": "Preserve duplicate query parameters",
        "type": "feature",
        "difficulty": "medium",
        "issue": "Repeated query parameters should become lists while single parameters stay strings.",
        "code": '''from urllib.parse import parse_qsl
def parse_query(query):
    if query.startswith('?'): query = query[1:]
    return dict(parse_qsl(query, keep_blank_values=True))
''',
        "public": '''import unittest
from {pkg}.core import parse_query
class PublicTests(unittest.TestCase):
    def test_single(self): self.assertEqual(parse_query("a=1&b="), {"a":"1","b":""})
''',
        "hidden": '''import unittest
from {pkg}.core import parse_query
class HiddenTests(unittest.TestCase):
    def test_duplicates(self): self.assertEqual(parse_query("tag=a&tag=b&x=1"), {"tag":["a","b"],"x":"1"})
''',
        "tags": ["url", "parsing"],
    },
    {
        "slug": "safe-relative-path",
        "title": "Reject unsafe relative paths",
        "type": "bug_fix",
        "difficulty": "medium",
        "issue": "normalize_relative_path should reject absolute paths and traversal outside the base directory.",
        "code": '''import posixpath
def normalize_relative_path(path):
    return posixpath.normpath(path).replace('\\\\', '/')
''',
        "public": '''import unittest
from {pkg}.core import normalize_relative_path
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(normalize_relative_path("a/./b"), "a/b")
''',
        "hidden": '''import unittest
from {pkg}.core import normalize_relative_path
class HiddenTests(unittest.TestCase):
    def test_rejects_unsafe(self):
        with self.assertRaises(ValueError): normalize_relative_path("../secret")
        with self.assertRaises(ValueError): normalize_relative_path("/tmp/x")
''',
        "tags": ["paths", "security"],
    },
    {
        "slug": "title-case-minor-words",
        "title": "Keep minor words lowercase in title case",
        "type": "feature",
        "difficulty": "easy",
        "issue": "smart_title should keep minor words like of, and, the lowercase unless they are first.",
        "code": '''def smart_title(text):
    return " ".join(word.capitalize() for word in text.split())
''',
        "public": '''import unittest
from {pkg}.core import smart_title
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(smart_title("hello world"), "Hello World")
''',
        "hidden": '''import unittest
from {pkg}.core import smart_title
class HiddenTests(unittest.TestCase):
    def test_minor(self): self.assertEqual(smart_title("lord of the rings"), "Lord of the Rings"); self.assertEqual(smart_title("the rise and fall"), "The Rise and Fall")
''',
        "tags": ["strings"],
    },
    {
        "slug": "redact-email-local",
        "title": "Redact only the local part of emails",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "redact_email should hide the local part while preserving the domain.",
        "code": '''def redact_email(email):
    if "@" not in email: return email
    return "***@***"
''',
        "public": '''import unittest
from {pkg}.core import redact_email
class PublicTests(unittest.TestCase):
    def test_non_email(self): self.assertEqual(redact_email("not-email"), "not-email")
''',
        "hidden": '''import unittest
from {pkg}.core import redact_email
class HiddenTests(unittest.TestCase):
    def test_domain(self): self.assertEqual(redact_email("alice@example.com"), "***@example.com"); self.assertEqual(redact_email("a@b@example.com"), "***@example.com")
''',
        "tags": ["strings", "privacy"],
    },
    {
        "slug": "iso-date-z",
        "title": "Parse ISO timestamps with trailing Z",
        "type": "bug_fix",
        "difficulty": "medium",
        "issue": "parse_timestamp should support UTC timestamps ending with Z.",
        "code": '''from datetime import datetime

def parse_timestamp(text):
    if text.endswith("Z"):
        raise ValueError("trailing Z is not supported")
    return datetime.fromisoformat(text)
''',
        "public": '''import unittest
from datetime import datetime
from {pkg}.core import parse_timestamp
class PublicTests(unittest.TestCase):
    def test_plain(self): self.assertEqual(parse_timestamp("2026-01-02T03:04:05"), datetime(2026,1,2,3,4,5))
''',
        "hidden": '''import unittest
from datetime import timezone
from {pkg}.core import parse_timestamp
class HiddenTests(unittest.TestCase):
    def test_z(self): self.assertEqual(parse_timestamp("2026-01-02T03:04:05Z").tzinfo, timezone.utc)
''',
        "tags": ["datetime"],
    },
    {
        "slug": "human-bytes-binary",
        "title": "Format bytes with binary units",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "human_bytes should use 1024-based KiB/MiB/GiB units.",
        "code": '''def human_bytes(value):
    units = ["B", "KiB", "MiB", "GiB"]
    amount = float(value); unit = 0
    while amount >= 1000 and unit < len(units)-1:
        amount /= 1000; unit += 1
    return f"{int(amount)} B" if unit == 0 else f"{amount:.1f} {units[unit]}"
''',
        "public": '''import unittest
from {pkg}.core import human_bytes
class PublicTests(unittest.TestCase):
    def test_bytes(self): self.assertEqual(human_bytes(42), "42 B")
''',
        "hidden": '''import unittest
from {pkg}.core import human_bytes
class HiddenTests(unittest.TestCase):
    def test_binary_thresholds_and_rounding(self):
        self.assertEqual(human_bytes(1000), "1000 B")
        self.assertEqual(human_bytes(1024), "1.0 KiB")
        self.assertEqual(human_bytes(1_000_000), "976.6 KiB")
        self.assertEqual(human_bytes(1_073_741_824), "1.0 GiB")
''',
        "tags": ["formatting"],
    },
    {
        "slug": "toposort-cycle",
        "title": "Detect cycles in topological sort",
        "type": "bug_fix",
        "difficulty": "medium",
        "issue": "topo_sort should raise ValueError when dependencies contain a cycle.",
        "code": '''def topo_sort(edges):
    nodes = set(); incoming = {}; outgoing = {}
    for before, after in edges:
        nodes.add(before); nodes.add(after)
        outgoing.setdefault(before, set()).add(after)
        incoming.setdefault(after, set()).add(before)
        incoming.setdefault(before, set())
    ready = [n for n in nodes if not incoming.get(n)]
    order = []
    while ready:
        node = ready.pop(); order.append(node)
        for after in outgoing.get(node, set()):
            incoming[after].discard(node)
            if not incoming[after]: ready.append(after)
    return order
''',
        "public": '''import unittest
from {pkg}.core import topo_sort
class PublicTests(unittest.TestCase):
    def test_acyclic(self):
        r = topo_sort([("a","b"),("b","c")]); self.assertEqual(set(r), {"a","b","c"}); self.assertLess(r.index("a"), r.index("b"))
''',
        "hidden": '''import unittest
from {pkg}.core import topo_sort
class HiddenTests(unittest.TestCase):
    def test_cycle(self):
        with self.assertRaises(ValueError): topo_sort([("a","b"),("b","a")])
''',
        "tags": ["graphs"],
    },
    {
        "slug": "histogram-right-edge",
        "title": "Include max value in final histogram bin",
        "type": "bug_fix",
        "difficulty": "medium",
        "issue": "histogram should include a value exactly equal to the final edge in the last bin.",
        "code": '''def histogram(values, edges):
    counts = [0] * (len(edges)-1)
    for value in values:
        for i in range(len(edges)-1):
            if edges[i] <= value < edges[i+1]:
                counts[i] += 1; break
    return counts
''',
        "public": '''import unittest
from {pkg}.core import histogram
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(histogram([0,1,2], [0,2,4]), [2,1])
''',
        "hidden": '''import unittest
from {pkg}.core import histogram
class HiddenTests(unittest.TestCase):
    def test_final_edge(self): self.assertEqual(histogram([0,2,4], [0,2,4]), [1,2])
''',
        "tags": ["statistics"],
    },
    {
        "slug": "markdown-headings-ignore-code",
        "title": "Ignore headings inside fenced code blocks",
        "type": "bug_fix",
        "difficulty": "medium",
        "issue": "extract_headings should ignore # lines inside fenced code blocks.",
        "code": '''def extract_headings(markdown):
    headings = []
    for line in markdown.splitlines():
        if line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            headings.append((level, line[level:].strip()))
    return headings
''',
        "public": '''import unittest
from {pkg}.core import extract_headings
class PublicTests(unittest.TestCase):
    def test_simple(self): self.assertEqual(extract_headings("# Title\\nText"), [(1,"Title")])
''',
        "hidden": '''import unittest
from {pkg}.core import extract_headings
class HiddenTests(unittest.TestCase):
    def test_fence(self): self.assertEqual(extract_headings("# Real\\n```\\n# Not real\\n```\\n## Also real"), [(1,"Real"),(2,"Also real")])
''',
        "tags": ["markdown"],
    },
    {
        "slug": "csv-header-trim",
        "title": "Trim CSV header names",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "CSV records should use trimmed header names.",
        "code": '''import csv
from io import StringIO
def read_records(text):
    return list(csv.DictReader(StringIO(text)))
''',
        "public": '''import unittest
from {pkg}.core import read_records
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(read_records("name,age\\nAda,37\\n"), [{"name":"Ada","age":"37"}])
''',
        "hidden": '''import unittest
from {pkg}.core import read_records
class HiddenTests(unittest.TestCase):
    def test_trims(self): self.assertEqual(read_records(" name , age \\nAda,37\\n"), [{"name":"Ada","age":"37"}])
''',
        "tags": ["csv"],
    },
    {
        "slug": "env-lines-comments-quotes",
        "title": "Parse env lines with comments and quoted values",
        "type": "feature",
        "difficulty": "medium",
        "issue": "parse_env should ignore comments/blank lines, support spaces around equals, and unquote matching quotes.",
        "code": '''def parse_env(text):
    env = {}
    for line in text.splitlines():
        if not line or line.startswith('#'): continue
        key, value = line.split('=', 1)
        env[key] = value
    return env
''',
        "public": '''import unittest
from {pkg}.core import parse_env
class PublicTests(unittest.TestCase):
    def test_simple(self): self.assertEqual(parse_env("A=1\\nB=two"), {"A":"1","B":"two"})
''',
        "hidden": '''import unittest
from {pkg}.core import parse_env
class HiddenTests(unittest.TestCase):
    def test_comments_spaces_quotes(self):
        text = """# comment
 A = "one two" 
B='three'

"""
        self.assertEqual(parse_env(text), {"A":"one two","B":"three"})
''',
        "tags": ["config"],
    },
    {
        "slug": "moving-average-short",
        "title": "Handle short moving-average inputs",
        "type": "bug_fix",
        "difficulty": "easy",
        "issue": "moving_average should return [] when no full window exists and reject non-positive windows.",
        "code": '''def moving_average(values, window):
    out = []
    for i in range(len(values)-window+1):
        out.append(sum(values[i:i+window]) / window)
    return out
''',
        "public": '''import unittest
from {pkg}.core import moving_average
class PublicTests(unittest.TestCase):
    def test_basic(self): self.assertEqual(moving_average([1,2,3], 2), [1.5,2.5])
''',
        "hidden": '''import unittest
from {pkg}.core import moving_average
class HiddenTests(unittest.TestCase):
    def test_short_and_invalid(self):
        self.assertEqual(moving_average([1], 3), [])
        with self.assertRaises(ValueError): moving_average([1,2], 0)
''',
        "tags": ["statistics"],
    },
    {
        "slug": "dict-diff-nested",
        "title": "Report nested dictionary differences",
        "type": "feature",
        "difficulty": "medium",
        "issue": "dict_diff should report changed nested values using dotted paths.",
        "code": '''def dict_diff(before, after):
    diff = {}
    for key in set(before) | set(after):
        if before.get(key) != after.get(key):
            diff[key] = (before.get(key), after.get(key))
    return diff
''',
        "public": '''import unittest
from {pkg}.core import dict_diff
class PublicTests(unittest.TestCase):
    def test_top(self): self.assertEqual(dict_diff({"a":1}, {"a":2}), {"a":(1,2)})
''',
        "hidden": '''import unittest
from {pkg}.core import dict_diff
class HiddenTests(unittest.TestCase):
    def test_nested(self):
        self.assertEqual(dict_diff({"a":{"b":1}}, {"a":{"b":2}}), {"a.b":(1,2)})
        self.assertEqual(dict_diff({"a":{"b":1}}, {"a":{}}), {"a.b":(1,None)})
''',
        "tags": ["dicts"],
    },
]


def render(text: str, pkg: str) -> str:
    return text.replace("{pkg}", pkg)


def main() -> None:
    if BASE.exists():
        shutil.rmtree(BASE)
    BASE.mkdir(parents=True)
    for task in TASKS:
        slug = task["slug"]
        pkg = pkg_name(slug)
        task_dir = BASE / slug
        repo = task_dir / "repo"
        src = repo / "src" / pkg
        tests = repo / "tests"
        hidden = task_dir / "evaluator" / "hidden_tests" / "tests"
        src.mkdir(parents=True)
        tests.mkdir(parents=True)
        hidden.mkdir(parents=True)
        (src / "__init__.py").write_text("")
        (src / "core.py").write_text(task["code"])
        (repo / "README.md").write_text(f"# {task['title']}\n")
        (repo / "pyproject.toml").write_text("[tool.caddy]\n")
        (tests / "test_public.py").write_text(render(task["public"], pkg))
        (hidden / "test_hidden.py").write_text(render(task["hidden"], pkg))
        (task_dir / "ISSUE.md").write_text(f"# Issue\n\n{task['issue']}\n")
        spec = {
            "task_id": f"synthetic-{slug}",
            "title": task["title"],
            "language": "python",
            "task_type": task["type"],
            "difficulty": task["difficulty"],
            "tags": ["python", "synthetic", *task["tags"]],
            "repo_dir": "repo",
            "instructions_file": "ISSUE.md",
            "token_budget": 50000 if task["difficulty"] == "easy" else 65000,
            "timeout_seconds": 300,
            "public_commands": ["{python} -S -m unittest discover -s tests -p 'test_*.py'"],
            "hidden_commands": ["{python} -S -m unittest discover -s {hidden}/tests -p 'test_*.py'"],
            "static_commands": ["{python} -S -m compileall -q src tests"],
            "forbidden_modified_paths": ["tests/"],
            "forbidden_patterns": [r"hidden_tests"],
            "max_patch_lines": 220,
            "max_changed_files": 5,
        }
        (task_dir / "task.json").write_text(json.dumps(spec, indent=2) + "\n")
    print(f"Generated {len(TASKS)} synthetic tasks under {BASE}")


if __name__ == "__main__":
    main()

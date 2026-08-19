"""
Regex Tester & Visualizer - A comprehensive regular expression toolkit.
Test regex patterns, visualize matches, explore common patterns,
and learn regex through interactive examples.

Uses only Python built-in: re, textwrap
"""

import re
import textwrap


# ─── CORE REGEX ENGINE ───────────────────────────────────────────────────────

class RegexTester:
    """Test and debug regular expressions with detailed match information."""

    def __init__(self, pattern, flags=0):
        """
        Args:
            pattern: Regular expression string
            flags: re module flags (re.IGNORECASE, re.MULTILINE, etc.)
        """
        self.pattern = pattern
        self.flags = flags
        self.compiled = None
        self.error = None
        self._compile()

    def _compile(self):
        """Try to compile the pattern, store any error."""
        try:
            self.compiled = re.compile(self.pattern, self.flags)
            self.error = None
        except re.error as e:
            self.compiled = None
            self.error = str(e)

    def is_valid(self):
        """Check if the pattern compiled successfully."""
        return self.compiled is not None

    def test(self, text):
        """Test the pattern against text and return detailed results.

        Args:
            text: String to test against

        Returns:
            Dict with match details, groups, positions, etc.
        """
        if not self.compiled:
            return {"valid": False, "error": self.error}

        match = self.compiled.search(text)
        if not match:
            return {
                "valid": True,
                "matched": False,
                "pattern": self.pattern,
                "text": text,
                "message": "No match found",
            }

        result = {
            "valid": True,
            "matched": True,
            "pattern": self.pattern,
            "text": text,
            "full_match": match.group(0),
            "start": match.start(),
            "end": match.end(),
            "span": match.span(),
            "groups": match.groups(),
            "groupdict": match.groupdict(),
            "group_count": len(match.groups()),
            "named_groups": dict(match.groupdict()),
        }

        # Find all non-overlapping matches
        all_matches = list(self.compiled.finditer(text))
        result["all_matches"] = [
            {
                "match": m.group(0),
                "start": m.start(),
                "end": m.end(),
                "groups": m.groups(),
            }
            for m in all_matches
        ]
        result["match_count"] = len(all_matches)

        return result

    def find_all(self, text):
        """Find all matches as a list of matched strings."""
        if not self.compiled:
            return []
        return self.compiled.findall(text)

    def replace(self, text, replacement):
        """Replace all matches with replacement string.

        Args:
            text: Input string
            replacement: Replacement (can use backreferences like \\1, \\g<name>)

        Returns:
            Modified string
        """
        if not self.compiled:
            return text
        return self.compiled.sub(replacement, text)

    def split(self, text, maxsplit=0):
        """Split text by pattern matches."""
        if not self.compiled:
            return [text]
        return self.compiled.split(text, maxsplit)


def visualize_match(text, pattern, width=60):
    """Render a visual match diagram showing where pattern matches in text.

    Args:
        text: The input text
        pattern: Regex pattern string
        width: Max display width

    Returns:
        List of strings forming the visualization
    """
    lines = []
    lines.append(f"  Pattern: {pattern}")
    lines.append("")

    try:
        compiled = re.compile(pattern)
    except re.error as e:
        lines.append(f"  ERROR: Invalid pattern - {e}")
        return lines

    # Truncate display text if needed
    display_text = text[:width * 2]
    if len(text) > width * 2:
        display_text += "..."

    # Line 1: Text with character positions
    pos_line = "  Text: "
    for i, ch in enumerate(display_text):
        if ch == '\n':
            pos_line += "\\n "
        elif ch == '\t':
            pos_line += "\\t "
        else:
            pos_line += ch
    lines.append(pos_line)

    # Line 2: Position numbers (every 10)
    num_line = "  Pos:  "
    for i in range(len(display_text)):
        if i % 10 == 0:
            num = str(i % 100)
            num_line += num[0] if len(num) > 1 else " "
        else:
            num_line += " "
    lines.append(num_line)
    num_line2 = "        "
    for i in range(len(display_text)):
        if i % 10 == 0:
            num = str(i % 100)
            num_line2 += num[1] if len(num) > 1 else num
        else:
            num_line2 += " "
    lines.append(num_line2)

    # Line 3: Match indicators
    match_line = "  Match: "
    for i in range(len(display_text)):
        match_line += " "

    matches = list(compiled.finditer(display_text))
    if not matches:
        lines.append("  Match: " + " " * len(display_text))
        lines.append("  (no matches found)")
        return lines

    # Build match indicator line
    match_chars = list(" " * len(display_text))
    for idx, m in enumerate(matches):
        for i in range(m.start(), min(m.end(), len(display_text))):
            match_chars[i] = "^"
    lines.append("  Match: " + "".join(match_chars))

    # Line 4: Group indicators
    if matches and matches[0].groups():
        for g_idx in range(len(matches[0].groups())):
            group_chars = list(" " * len(display_text))
            for m in matches:
                try:
                    g_start = m.start(g_idx + 1)
                    g_end = m.end(g_idx + 1)
                    for i in range(g_start, min(g_end, len(display_text))):
                        group_chars[i] = str(g_idx + 1)
                except Exception:
                    pass
            lines.append(f"  Grp{g_idx+1}:  " + "".join(group_chars))

    # Match details
    lines.append("")
    lines.append(f"  Found {len(matches)} match(es):")
    for i, m in enumerate(matches):
        groups_str = f" groups={m.groups()}" if m.groups() else ""
        named = f" named={m.groupdict()}" if m.groupdict() else ""
        lines.append(f"    [{i+1}] '{m.group(0)}' at {m.start()}-{m.end()}{groups_str}{named}")

    return lines


# ─── COMMON REGEX PATTERNS LIBRARY ────────────────────────────────────────────

COMMON_PATTERNS = {
    "Email": {
        "pattern": r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
        "description": "Match email addresses",
        "examples": [
            "Contact us at hello@example.com or support@company.co.uk",
            "My email is user.name+tag@gmail.com",
        ],
    },
    "URL": {
        "pattern": r"https?://[\w\-]+(\.[\w\-]+)+[/\w\-.,@?^=%&:/~+#]*",
        "description": "Match HTTP/HTTPS URLs",
        "examples": [
            "Visit https://www.google.com/search?q=regex for more info",
            "API: http://api.example.com/v1/users?id=123",
        ],
    },
    "Phone (International)": {
        "pattern": r"\+?\d{1,4}[\-\s]?\(?\d{1,4}\)?[\-\s]?\d{1,4}[\-\s]?\d{1,9}",
        "description": "Match international phone numbers",
        "examples": [
            "Call +92-300-1234567 or +1 (555) 123-4567",
            "Office: +44 20 7946 0958",
        ],
    },
    "IPv4 Address": {
        "pattern": r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b",
        "description": "Match IPv4 addresses (0.0.0.0 - 255.255.255.255)",
        "examples": [
            "Server IPs: 192.168.1.1, 10.0.0.255, 127.0.0.1",
            "Invalid: 999.1.1.1 should not match",
        ],
    },
    "Date (YYYY-MM-DD)": {
        "pattern": r"\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])",
        "description": "Match dates in ISO format",
        "examples": [
            "Start: 2024-01-15, End: 2024-12-31",
            "Invalid: 2024-13-01 should not match",
        ],
    },
    "Time (HH:MM:SS)": {
        "pattern": r"(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?",
        "description": "Match 24-hour time format",
        "examples": [
            "Meeting at 14:30:00, Lunch at 12:00",
            "Invalid: 25:00 should not match",
        ],
    },
    "Hex Color": {
        "pattern": r"#(?:[0-9a-fA-F]{3}){1,2}\b",
        "description": "Match hex color codes (#RGB or #RRGGBB)",
        "examples": [
            "Colors: #FF5733, #fff, #00ff00, #123456",
            "Not a color: #GGG should not match",
        ],
    },
    "HTML Tag": {
        "pattern": r"<(/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>",
        "description": "Match HTML opening/closing tags",
        "examples": [
            "<div class='main'> <p>Hello</p> </div>",
            "<img src='photo.jpg' /> <br/>",
        ],
    },
    "Credit Card": {
        "pattern": r"\b(?:\d[\s-]*?){13,19}\b",
        "description": "Match credit card number patterns (basic)",
        "examples": [
            "Card: 4111 1111 1111 1111 or 5500-0000-0000-0004",
        ],
    },
    "Hashtag": {
        "pattern": r"(?<!\w)#[\w]+",
        "description": "Match social media hashtags",
        "examples": [
            "Loving #Python and #Regex! #100DaysOfCode",
            "Email#notahashtag should partially match",
        ],
    },
    "Number (with commas)": {
        "pattern": r"\b\d{1,3}(?:,\d{3})*(?:\.\d+)?\b",
        "description": "Match numbers with thousand separators",
        "examples": [
            "Population: 1,234,567 or 3.14 or 42",
            "GDP: $19,400,000,000,000",
        ],
    },
    "Password (Strong)": {
        "pattern": r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*]).{8,}$",
        "description": "Validate strong passwords (8+ chars, mixed case, digit, special)",
        "examples": [
            "Strong: MyP@ss1234",
            "Weak: password (no match)",
        ],
    },
}


def demo_pattern_library():
    """Demonstrate the common patterns library."""
    print("\n" + "=" * 60)
    print("  COMMON REGEX PATTERNS LIBRARY")
    print("=" * 60)

    for name, info in COMMON_PATTERNS.items():
        print(f"\n  [{name}]")
        print(f"  Pattern: {info['pattern']}")
        print(f"  Description: {info['description']}")
        print()
        for example in info["examples"]:
            lines = visualize_match(example, info["pattern"], width=55)
            for line in lines:
                print(line)
            print()


def demo_regex_operations():
    """Demonstrate core regex operations: search, findall, split, sub."""
    print("\n" + "=" * 60)
    print("  CORE REGEX OPERATIONS")
    print("=" * 60)

    text = """
    Name: Shahid ALI
    Email: shahid@example.com
    Phone: +92-300-1234567
    Website: https://github.com/Shahid-ALI12
    Date of Birth: 2007-01-15
    IP Address: 192.168.1.100
    Favorite Color: #FF5733
    Balance: $1,234,567.89
    Tags: #Python #Coding #AI
    """

    print("  Sample Text:")
    for line in text.strip().split("\n"):
        print(f"    {line}")
    print()

    # Extract all structured data using RegexTester
    extractors = [
        ("Email", r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"),
        ("Phone", r"\+?\d{1,4}[\-\s]?\(?\d{1,4}\)?[\-\s]?\d{1,4}[\-\s]?\d{1,9}"),
        ("URL", r"https?://[\w\-]+(\.[\w\-]+)+[/\w\-.,@?^=%&:/~+#]*"),
        ("Date", r"\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])"),
        ("IPv4", r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b"),
        ("Hex Color", r"#[0-9a-fA-F]{6}\b"),
        ("Hashtags", r"#[\w]+"),
        ("Numbers", r"\$?\d{1,3}(?:,\d{3})*(?:\.\d+)?"),
    ]

    print(f"  {'Field':>12} | {'Extracted Values'}")
    print(f"  {'-'*12} | {'-'*45}")
    for name, pattern in extractors:
        tester = RegexTester(pattern)
        matches = tester.find_all(text)
        if isinstance(matches[0], tuple) if matches else False:
            matches = [m[0] if isinstance(m, tuple) else m for m in matches]
        matches_str = ", ".join(str(m) for m in matches) if matches else "(none)"
        if len(matches_str) > 45:
            matches_str = matches_str[:42] + "..."
        print(f"  {name:>12} | {matches_str}")

    # Split demo
    print("\n  --- Split Demo ---")
    tester = RegexTester(r"[,;]\s*")
    csv_line = "apple, banana; cherry, date; elderberry"
    parts = tester.split(csv_line)
    print(f"  Input: '{csv_line}'")
    print(f"  Split by [,;]: {parts}")

    # Replace demo
    print("\n  --- Replace Demo ---")
    tester = RegexTester(r"\b(\w+)@(\w+)\.(\w+)")
    result = tester.replace("Contact john@gmail.com and jane@yahoo.com", r"[\1 at \2 dot \3]")
    print(f"  Masked emails: {result}")

    tester = RegexTester(r"\d{4}")
    result = tester.replace("Card: 4111-2222-3333-4444", "XXXX")
    print(f"  Masked card: {result}")


def demo_groups_and_named_captures():
    """Demonstrate capture groups and named groups."""
    print("\n" + "=" * 60)
    print("  CAPTURE GROUPS & NAMED CAPTURES")
    print("=" * 60)

    # Named group example
    print("\n  --- Log Parser ---")
    log_pattern = r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+(?P<level>INFO|WARN|ERROR|DEBUG)\s+(?P<message>.+)"

    logs = [
        "2024-01-15 14:30:00 INFO Server started on port 8080",
        "2024-01-15 14:30:05 WARN High memory usage detected",
        "2024-01-15 14:30:10 ERROR Database connection failed",
        "2024-01-15 14:30:15 DEBUG Query executed in 0.05s",
    ]

    tester = RegexTester(log_pattern)
    for log in logs:
        result = tester.test(log)
        if result["matched"]:
            gd = result["groupdict"]
            print(f"  Time: {gd['timestamp']}")
            print(f"  Level: {gd['level']}")
            print(f"  Message: {gd['message']}")
            print()

    # Nested groups
    print("  --- Nested Groups: Parse Full Name ---")
    name_pattern = r"((?P<first>\w+)\s+(?P<middle>\w+)\s+(?P<last>\w+))"
    tester = RegexTester(name_pattern)
    result = tester.test("John Fitzgerald Kennedy")
    if result["matched"]:
        print(f"  Full match: '{result['full_match']}'")
        print(f"  Group 1 (full): '{result['groups'][0]}'")
        print(f"  Named - first: '{result['named_groups'].get('first', '')}'")
        print(f"  Named - middle: '{result['named_groups'].get('middle', '')}'")
        print(f"  Named - last: '{result['named_groups'].get('last', '')}'")


def demo_cheatsheet():
    """Display a regex cheatsheet in ASCII table format."""
    print("\n" + "=" * 60)
    print("  REGEX CHEATSHEET")
    print("=" * 60)

    sections = [
        ("Character Classes", [
            (".", "Any character (except newline)"),
            ("\\d", "Digit [0-9]"),
            ("\\D", "Not a digit [^0-9]"),
            ("\\w", "Word character [a-zA-Z0-9_]"),
            ("\\W", "Not a word character"),
            ("\\s", "Whitespace [ \t\n\r\f]"),
            ("\\S", "Not whitespace"),
        ]),
        ("Quantifiers", [
            ("*", "0 or more"),
            ("+", "1 or more"),
            ("?", "0 or 1 (optional)"),
            ("{n}", "Exactly n times"),
            ("{n,}", "n or more times"),
            ("{n,m}", "Between n and m times"),
        ]),
        ("Anchors & Boundaries", [
            ("^", "Start of string/line"),
            ("$", "End of string/line"),
            ("\\b", "Word boundary"),
            ("\\B", "Not word boundary"),
        ]),
        ("Groups & Lookaround", [
            ("(...)", "Capture group"),
            ("(?P<name>...)", "Named capture group"),
            ("(?:...)", "Non-capturing group"),
            ("(?=...)", "Positive lookahead"),
            ("(?!...)", "Negative lookahead"),
            ("(?<=...)", "Positive lookbehind"),
            ("(?<!...)", "Negative lookbehind"),
        ]),
        ("Special Characters", [
            ("\\", "Escape special character"),
            ("|", "OR (alternation)"),
            ("[...]", "Character class"),
            ("[^...]", "Negated character class"),
            ("\\1, \\2", "Backreference to group"),
        ]),
    ]

    for section_name, items in sections:
        print(f"\n  {section_name}:")
        print(f"  {'Pattern':>12} | {'Description'}")
        print(f"  {'-'*12} | {'-'*40}")
        for pattern, desc in items:
            print(f"  {pattern:>12} | {desc}")


def demo():
    """Run all regex demonstrations."""
    print("=" * 60)
    print("  REGEX TESTER & VISUALIZER")
    print("  Test, debug, and learn regular expressions!")
    print("=" * 60)
    print()
    print("  Features:")
    print("    - Pattern testing with detailed match info")
    print("    - Visual match diagrams with position markers")
    print("    - 12 common regex patterns with examples")
    print("    - Named capture groups demo")
    print("    - Search, findall, split, replace operations")
    print("    - Complete regex cheatsheet")
    print()

    demo_regex_operations()
    demo_groups_and_named_captures()
    demo_cheatsheet()
    demo_pattern_library()

    print("\n" + "=" * 60)
    print("  All regex demos completed!")
    print("=" * 60)


if __name__ == "__main__":
    demo()

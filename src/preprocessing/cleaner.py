"""
Text cleaning utilities for XRPLBuilder preprocessing.
"""

import re
from typing import Optional


class TextCleaner:
    NOISE_PATTERNS = [
        # GitHub UI
        r"Skip to content", r"Navigation Menu", r"Toggle navigation",
        r"Sign in", r"Sign up", r"Footer",
        r"© \d{4} GitHub, Inc\.",
        # Common nav
        r"Previous\s*Next", r"On this page", r"Table of contents",
        r"Edit this page", r"View on GitHub",
        # Cookie/privacy
        r"We use.*?cookies.*?(?:\.|$)", r"Accept all cookies",
        # Doc nav artifacts
        r"Search\.\.\.", r"Ctrl\s*K", r"⌘\s*K",
        # XRPL-specific noise
        r"Powered by ReadMe", r"Updated \d+ \w+ ago",
        r"Suggest Edits", r"Did this page help you\?",
        r"Built with VitePress",
    ]

    MARKDOWN_CLEANUP = [
        (r"\n{3,}", "\n\n"),
        (r"[ \t]+", " "),
        (r"^[ \t]+|[ \t]+$", ""),
        (r"\[\s*\]\(\s*\)", ""),
        (r"^#+\s*$", ""),
    ]

    def __init__(self, remove_code_blocks: bool = False):
        self.remove_code_blocks = remove_code_blocks
        self.noise_regex = [re.compile(p, re.IGNORECASE | re.MULTILINE) for p in self.NOISE_PATTERNS]
        self.cleanup_regex = [(re.compile(p, re.MULTILINE), r) for p, r in self.MARKDOWN_CLEANUP]

    def clean(self, text: str) -> str:
        if not text:
            return ""
        for pattern in self.noise_regex:
            text = pattern.sub("", text)
        if self.remove_code_blocks:
            text = re.sub(r"```[\s\S]*?```", "", text)
            text = re.sub(r"`[^`]+`", "", text)
        for pattern, replacement in self.cleanup_regex:
            text = pattern.sub(replacement, text)
        return text.strip()

    def clean_code(self, code: str, language: Optional[str] = None) -> str:
        if not code:
            return ""
        lines = code.splitlines()
        result, blank_count = [], 0
        for line in lines:
            line = line.rstrip()
            if not line.strip():
                blank_count += 1
                if blank_count <= 2:
                    result.append(line)
            else:
                blank_count = 0
                result.append(line)
        return "\n".join(result).strip()

    def extract_title(self, text: str) -> Optional[str]:
        match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
        if match:
            return match.group(1).strip()
        for line in text.splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                return line[:100]
        return None

    def remove_frontmatter(self, text: str) -> str:
        return re.sub(r"^---\s*\n[\s\S]*?\n---\s*\n", "", text)

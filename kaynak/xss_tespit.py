"""XSS (Cross-Site Scripting) tespit modülü."""

import re

XSS_KURALLARI = [
    re.compile(r"<\s*script\b", re.I),          # <script>
    re.compile(r"javascript\s*:", re.I),        # javascript: bağlantısı
    re.compile(r"\bon\w+\s*=", re.I),           # onerror=, onload= ...
    re.compile(r"<\s*(iframe|object|embed)\b", re.I),
]


def xss_tespit(metin):
    if not metin:
        return False
    for oruntu in XSS_KURALLARI:
        if oruntu.search(metin):
            return True
    return False
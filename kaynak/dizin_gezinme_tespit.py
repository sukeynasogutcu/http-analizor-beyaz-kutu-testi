"""Path Traversal (dizin gezinme) tespit modülü."""

import re

DIZIN_KURALLARI = [
    re.compile(r"\.\.[/\\]"),                         # ../  veya ..\
    re.compile(r"/etc/(passwd|shadow)\b", re.I),      # Unix hassas dosya
    re.compile(r"[a-z]:\\windows\\", re.I),           # Windows sistem dizini
]


def dizin_gezinme_tespit(metin):
    if not metin:
        return False
    for oruntu in DIZIN_KURALLARI:
        if oruntu.search(metin):
            return True
    return False
"""Command Injection (komut enjeksiyonu) tespit modülü."""

import re

KOMUTLAR = r"(rm|cat|ls|wget|curl|nc|bash|sh|whoami)"
KOMUT_KURALLARI = [
    re.compile(r"[;&|]\s*" + KOMUTLAR + r"\b", re.I),  # ; rm  | cat  && ls
    re.compile(r"`[^`]+`"),                            # `komut`
    re.compile(r"\$\([^)]+\)"),                        # $(komut)
]


def komut_tespit(metin):
    if not metin:
        return False
    for oruntu in KOMUT_KURALLARI:
        if oruntu.search(metin):
            return True
    return False
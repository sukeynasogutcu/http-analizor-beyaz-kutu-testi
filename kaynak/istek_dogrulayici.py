"""İstek doğrulama modülü.

Eksik veya biçimsel olarak geçersiz istekleri, güvenlik kurallarına
gönderilmeden önce ayıklar.
"""

GECERLI_METOTLAR = {"GET", "POST", "PUT", "PATCH", "DELETE",
                    "HEAD", "OPTIONS", "TRACE", "CONNECT"}
GOVDELI_METOTLAR = {"POST", "PUT", "PATCH"}
MAKS_URL_UZUNLUGU = 2048


def istegi_dogrula(istek):
    """(gecerli_mi, sebep) ikilisi döndürür."""
    if istek is None:
        return False, "BOS_ISTEK"
    if not istek.metot or istek.metot.upper() not in GECERLI_METOTLAR:
        return False, "GECERSIZ_METOT"
    if not istek.url or not istek.url.startswith("/"):
        return False, "GECERSIZ_URL"
    if len(istek.url) > MAKS_URL_UZUNLUGU:
        return False, "URL_COK_UZUN"
    if istek.metot.upper() in GOVDELI_METOTLAR and \
            "Content-Type" not in istek.basliklar:
        return False, "EKSIK_CONTENT_TYPE"
    return True, "GECERLI"
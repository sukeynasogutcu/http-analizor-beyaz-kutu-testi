"""SQL Injection tespit modülü.

Kural tablosundaki her örüntü metinde aranır; eşleşen kuralların adları
liste olarak döndürülür (boş liste = tehdit bulunmadı). Örüntüler
açıklanabilir ve deterministiktir; gerçek dünyadaki tüm saldırıları
yakaladığı iddia edilmez.
"""

import re

SQL_KURALLARI = [
    # ' or 1=1  /  ' OR '1'='1  -> her zaman doğru koşul
    ("TOTOLOJI", re.compile(r"'\s*or\s+'?\d+'?\s*=\s*'?\d+", re.I)),
    # union select / union all select -> başka tablodan veri çekme
    ("UNION_SELECT", re.compile(r"\bunion\s+(all\s+)?select\b", re.I)),
    # ; drop / ; delete / ; truncate -> yıkıcı ikinci sorgu
    ("YIKICI_SORGU", re.compile(r";\s*(drop|delete|truncate)\b", re.I)),
    # -- veya /* -> sorgunun geri kalanını yorum satırına çevirme
    ("YORUM", re.compile(r"--|/\*")),
]


def sql_enjeksiyonu_tespit(metin):
    if not metin:
        return []
    bulunanlar = []
    for ad, oruntu in SQL_KURALLARI:
        if oruntu.search(metin):
            bulunanlar.append(ad)
    return bulunanlar
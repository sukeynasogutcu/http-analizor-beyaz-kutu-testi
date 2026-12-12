"""Yol tanımları - CFG'den çıkarılan yolların satır dizileriyle eşlenmesi.

Derin analiz yapılan 4 fonksiyonun her biri için:
  *_YOLLAR      : CFG analiziyle belirlenen UYGULANABİLİR yollar
  *_ULASILAMAZ  : CFG'de bulunan ama hiçbir girdiyle çalıştırılamayan yollar
  siniflandir() : yol izleyicinin kaydettiği satır dizisini yol kimliğine
                  (P1, P2, ...) çevirir.

Satır numaraları elle yazılmaz; kaynak kodda metin aranarak bulunur.
Böylece kodda satır kayması olsa bile sınıflandırma bozulmaz.
"""

import inspect

from kaynak import (guvenlik_motoru, istek_normallestirici, risk_analizci,
                    risk_analizci_v1, sql_tespit)


def _satir(fonksiyon, metin):
    kaynak, ilk = inspect.getsourcelines(fonksiyon)
    bulunan = [ilk + i for i, s in enumerate(kaynak) if metin in s]
    if len(bulunan) != 1:
        raise LookupError(f"'{metin}' tekil değil: {bulunan}")
    return bulunan[0]



# F1  istegi_analiz_et  (güvenlik motoru) - erken dönüşlü karar zinciri

_MO = guvenlik_motoru.istegi_analiz_et
MO_YOLLAR = {
    "P1": ('return "BLOCK", sebep', "Geçersiz istek -> BLOCK"),
    "P2": ('"IZINSIZ_METOT"', "İzin verilmeyen metot -> BLOCK"),
    "P3": ('"SQL_INJECTION"', "SQL Injection -> BLOCK"),
    "P4": ('"XSS"', "XSS -> BLOCK"),
    "P5": ('"PATH_TRAVERSAL"', "Path Traversal -> BLOCK"),
    "P6": ('"COMMAND_INJECTION"', "Command Injection -> BLOCK"),
    "P7": ('return "REVIEW"', "Risk puanı >= 70 -> REVIEW"),
    "P8": ('return "ALLOW"', "Tehdit yok -> ALLOW"),
}
MO_ULASILAMAZ = {}
_MO_SATIR = {y: _satir(_MO, m) for y, (m, _) in MO_YOLLAR.items()}


def mo_siniflandir(satirlar):
    for yol, satir in _MO_SATIR.items():
        if satir in satirlar:
            return yol
    return "?"



# F2  risk_puani_hesapla - art arda 3 bağımsız if: 1 + 2^3 = 9 yol

RA_YOLLAR = {
    "P1": "Negatif uzunluk -> ValueError",
    "P2": "kısa  | kodlama yok | güvenilmez",
    "P3": "kısa  | kodlama yok | güvenilir",
    "P4": "kısa  | aşırı kodl. | güvenilmez",
    "P5": "kısa  | aşırı kodl. | güvenilir",
    "P6": "uzun  | kodlama yok | güvenilmez",
    "P7": "uzun  | kodlama yok | güvenilir",
    "P8": "uzun  | aşırı kodl. | güvenilmez",
    "P9": "uzun  | aşırı kodl. | güvenilir",
}
RA_ULASILAMAZ = {}


def _ra_siniflandirici(fonksiyon):
    s_hata = _satir(fonksiyon, "raise ValueError")
    s_uzun = _satir(fonksiyon, "ceza = (govde_uzunlugu - 5000)")
    s_kodl = _satir(fonksiyon, "puan += 40")
    s_guv = _satir(fonksiyon, "puan -= ceza // 2")

    def siniflandir(satirlar):
        if s_hata in satirlar:
            return "P1"
        b = (s_uzun in satirlar, s_kodl in satirlar, s_guv in satirlar)
        return f"P{2 + 4 * b[0] + 2 * b[1] + b[2]}"

    return siniflandir


ra_siniflandir = _ra_siniflandirici(risk_analizci.risk_puani_hesapla)
ra_v1_siniflandir = _ra_siniflandirici(risk_analizci_v1.risk_puani_hesapla)



# F3  istegi_normallestir - üst sınırlı (MAKS_TUR = 3) döngü
#
# Döngü en fazla 3 kez döner; çıkış ya 'break' ile (metin artık
# değişmiyor) ya da 'tur < 3' koşulunun False olmasıyla olur. Döngüden
# sonraki karar (satır 29) 'tur == 3' koşulunu içerir. 'break' ile
# çıkıldığında tur her zaman < 3 olduğundan, break yollarının satır 29'da
# True dalına gitmesi İMKÂNSIZDIR -> 3 ulaşılamaz yol.

NO_YOLLAR = {
    "P1": "Boş metin -> erken dönüş",
    "P2": "Kodlama yok: 1. turda break (0 çözme)",
    "P3": "1 kat kodlama: 2. turda break",
    "P4": "2 kat kodlama: 3. turda break",
    "P5": "3 kat kodlama: tur sınırı, kalan kodlama yok",
    "P6": ">= 4 kat kodlama: tur sınırı, kalan kodlama VAR (aşırı)",
}
NO_ULASILAMAZ = {
    "X1": "0 çözme + break  -> satır 29 True (aşırı kodlama)",
    "X2": "1 çözme + break  -> satır 29 True (aşırı kodlama)",
    "X3": "2 çözme + break  -> satır 29 True (aşırı kodlama)",
}
_NO = istek_normallestirici.istegi_normallestir
_NO_BOS = _satir(_NO, 'return "", False')
_NO_ARTIS = _satir(_NO, "tur += 1")
_NO_BREAK = _satir(_NO, "break")
_NO_ASIRI = _satir(_NO, "asiri_kodlama = True")


def no_siniflandir(satirlar):
    if _NO_BOS in satirlar:
        return "P1"
    cozme = satirlar.count(_NO_ARTIS)
    kirildi = _NO_BREAK in satirlar
    asiri = _NO_ASIRI in satirlar
    if kirildi and not asiri:
        return f"P{2 + cozme}"
    if kirildi and asiri:
        return f"X{1 + cozme}"
    return "P6" if asiri else "P5"



# F4  sql_enjeksiyonu_tespit - 4 kurallı tablo üzerinde döngü
#
# Döngü sabit 4 kez döner; her turda bağımsız bir karar vardır.
# Yol = hangi kuralların eşleştiği (2^4 = 16 kombinasyon) + boş girdi.
# Satır dizisinden çözülür: 'if oruntu.search' satırından hemen sonra
# 'append' satırı geldiyse o turdaki kural eşleşmiştir.

SQ_KURALLAR = ["TOTOLOJI", "UNION_SELECT", "YIKICI_SORGU", "YORUM"]
SQ_YOLLAR = {"P1": "Boş metin -> erken dönüş"}
for _i in range(16):
    _bitler = [(_i >> (3 - k)) & 1 for k in range(4)]
    _ad = "+".join(k[:3] for k, b in zip(SQ_KURALLAR, _bitler) if b) or "hiçbiri"
    SQ_YOLLAR[f"P{2 + _i}"] = f"Eşleşen: {_ad}"
SQ_ULASILAMAZ = {}
_SQ = sql_tespit.sql_enjeksiyonu_tespit
_SQ_BOS = _satir(_SQ, "return []")
_SQ_KARAR = _satir(_SQ, "if oruntu.search")
_SQ_EKLE = _satir(_SQ, "bulunanlar.append")


def sq_siniflandir(satirlar):
    if _SQ_BOS in satirlar:
        return "P1"
    bitler = []
    for i, s in enumerate(satirlar):
        if s == _SQ_KARAR:
            sonraki = satirlar[i + 1] if i + 1 < len(satirlar) else None
            bitler.append(1 if sonraki == _SQ_EKLE else 0)
    deger = sum(b << (3 - k) for k, b in enumerate(bitler))
    return f"P{2 + deger}"



FONKSIYONLAR = {
    # kısa kod: (tam ad, sınıflandırıcı, uygulanabilir yollar, ulaşılamaz)
    "MO": ("kaynak.guvenlik_motoru.istegi_analiz_et", mo_siniflandir,
           MO_YOLLAR, MO_ULASILAMAZ),
    "RA": ("kaynak.risk_analizci.risk_puani_hesapla", ra_siniflandir,
           RA_YOLLAR, RA_ULASILAMAZ),
    "NO": ("kaynak.istek_normallestirici.istegi_normallestir",
           no_siniflandir, NO_YOLLAR, NO_ULASILAMAZ),
    "SQ": ("kaynak.sql_tespit.sql_enjeksiyonu_tespit", sq_siniflandir,
           SQ_YOLLAR, SQ_ULASILAMAZ),
    "RA_v1": ("kaynak.risk_analizci_v1.risk_puani_hesapla",
              ra_v1_siniflandir, RA_YOLLAR, RA_ULASILAMAZ),
}
SINIFLANDIRICILAR = {v[0]: v[1] for v in FONKSIYONLAR.values()}
HEDEF_FONKSIYONLAR = [
    guvenlik_motoru.istegi_analiz_et,
    risk_analizci.risk_puani_hesapla,
    risk_analizci_v1.risk_puani_hesapla,
    istek_normallestirici.istegi_normallestir,
    sql_tespit.sql_enjeksiyonu_tespit,
]
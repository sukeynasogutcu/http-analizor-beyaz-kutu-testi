"""Test senaryoları.

Derin analiz yapılan 4 fonksiyonun bütün test girdileri burada tek yerde
tanımlanır; test dosyaları bu tabloları pytest.mark.parametrize ile
kullanır. Her senaryonun alanları:
  id       : izlenebilir test kimliği  TC-<fonksiyon>-<takım><no>
  girdi    : fonksiyon argümanları (demet)
  beklenen : beklenen dönüş değeri ya da beklenen istisna sınıfı
  hedef    : senaryonun hedeflediği CFG yolu (P1, P2, ...)
  aciklama : rapordaki tablo için kısa açıklama

Takım kodları    : S = Statement, B = Branch, P = Path, D = sınır değer
Fonksiyon kodları: MO = istegi_analiz_et (güvenlik motoru)
                   RA = risk_puani_hesapla (risk analizci)
                   NO = istegi_normallestir (normalleştirici)
                   SQ = sql_enjeksiyonu_tespit (SQL tespiti)
"""

from collections import namedtuple

from kaynak.istek_modeli import Istek

Vaka = namedtuple("Vaka", "id girdi beklenen hedef aciklama")
HATA = ValueError
CT = {"Content-Type": "text/plain"}


def _yeniden_adlandir(vakalar, eski, yeni):
    sonuc = []
    for v in vakalar:
        on, son = v.id.rsplit("-", 1)
        sonuc.append(v._replace(id=f"{on}-{son.replace(eski, yeni, 1)}"))
    return sonuc



# F1  istegi_analiz_et(istek, guvenilir_kaynak=False)
# Her karar dalı bir return ile bittiğinden 8 return ifadesini çalıştırmak
# tüm dalları ve tüm yolları da kapsar -> üç takım aynı 8 testtir.

MO_STATEMENT = [
    Vaka("TC-MO-S1", (Istek("GET", "urun"),),
         ("BLOCK", "GECERSIZ_URL"), "P1", "URL '/' ile başlamıyor"),
    Vaka("TC-MO-S2", (Istek("DELETE", "/urun/5"),),
         ("BLOCK", "IZINSIZ_METOT"), "P2", "DELETE izinli değil"),
    Vaka("TC-MO-S3", (Istek("GET", "/urun?id=5' or 1=1"),),
         ("BLOCK", "SQL_INJECTION"), "P3", "' or 1=1"),
    Vaka("TC-MO-S4", (Istek("GET", "/ara?q=<script>alert(1)</script>"),),
         ("BLOCK", "XSS"), "P4", "<script> etiketi"),
    Vaka("TC-MO-S5", (Istek("GET", "/indir?dosya=../../etc/passwd"),),
         ("BLOCK", "PATH_TRAVERSAL"), "P5", "../../etc/passwd"),
    Vaka("TC-MO-S6", (Istek("GET", "/ping?host=8.8.8.8;whoami"),),
         ("BLOCK", "COMMAND_INJECTION"), "P6", ";whoami"),
    Vaka("TC-MO-S7", (Istek("POST", "/yukle?x=%2525252e", CT, "a" * 7000),),
         ("REVIEW", "RISK_PUANI_70"), "P7", "uzun gövde + aşırı kodlama"),
    Vaka("TC-MO-S8", (Istek("GET", "/urun?id=5"),),
         ("ALLOW", "TEHDIT_YOK"), "P8", "normal istek"),
]
MO_BRANCH = _yeniden_adlandir(MO_STATEMENT, "S", "B")
MO_PATH = _yeniden_adlandir(MO_STATEMENT, "S", "P")


# F2  risk_puani_hesapla(govde_uzunlugu, asiri_kodlama, guvenilir_kaynak)

# Statement: else'siz 3 if'in hepsini True yapan TEK test + hata testi
RA_STATEMENT = [
    Vaka("TC-RA-S1", (-1, False, False), HATA, "P1", "negatif uzunluk"),
    Vaka("TC-RA-S2", (6000, True, True), 55, "P9", "üç koşul da True"),
]
# Branch: kararların False dallarını çalıştıran 1 test eklenir
RA_BRANCH = [
    Vaka("TC-RA-B1", (-1, False, False), HATA, "P1", "24:T"),
    Vaka("TC-RA-B2", (6000, True, True), 55, "P9", "24:F 28:T 31:T 33:T"),
    Vaka("TC-RA-B3", (100, False, False), 10, "P2", "24:F 28:F 31:F 33:F"),
]
# Path: 3 bağımsız kararın 2^3 = 8 kombinasyonu + hata yolu = 9 yol
RA_PATH = [
    Vaka("TC-RA-P1", (-1, False, False), HATA, "P1", "hata yolu"),
    Vaka("TC-RA-P2", (100, False, False), 10, "P2", "kısa / yok / hayır"),
    Vaka("TC-RA-P3", (100, False, True), 10, "P3", "kısa / yok / evet"),
    Vaka("TC-RA-P4", (100, True, False), 50, "P4", "kısa / var / hayır"),
    Vaka("TC-RA-P5", (100, True, True), 50, "P5", "kısa / var / evet"),
    Vaka("TC-RA-P6", (6000, False, False), 20, "P6", "uzun / yok / hayır"),
    Vaka("TC-RA-P7", (6000, False, True), 15, "P7", "uzun / yok / evet"),
    Vaka("TC-RA-P8", (6000, True, False), 60, "P8", "uzun / var / hayır"),
    Vaka("TC-RA-P9", (6000, True, True), 55, "P9", "uzun / var / evet"),
]


# F3  istegi_normallestir(metin)
# Döngülü fonksiyonda TEK bir çalıştırma, aynı kararın hem True hem False
# sonucunu farklı turlarda üretebilir. Bu yüzden Statement takımı Branch
# kriterini de sağlar (ölçümle doğrulanır); fark Path düzeyindedir.

NO_STATEMENT = [
    Vaka("TC-NO-S1", ("",), ("", False), "P1", "boş metin"),
    Vaka("TC-NO-S2", ("/urun?id=5",), ("/urun?id=5", False), "P2",
         "kodlama yok (break)"),
    Vaka("TC-NO-S3", ("%2525252e%2525252e%2525252f",), ("%2e%2e%2f", True),
         "P6", "4 kat kodlama (tur sınırı)"),
]
NO_BRANCH = _yeniden_adlandir(NO_STATEMENT, "S", "B")
NO_PATH = [
    Vaka("TC-NO-P1", ("",), ("", False), "P1", "boş metin"),
    Vaka("TC-NO-P2", ("/urun?id=5",), ("/urun?id=5", False), "P2",
         "0 çözme, 1. turda break"),
    Vaka("TC-NO-P3", ("%2e%2e%2f",), ("../", False), "P3",
         "1 kat kodlama"),
    Vaka("TC-NO-P4", ("%252e%252e%252f",), ("../", False), "P4",
         "2 kat kodlama"),
    Vaka("TC-NO-P5", ("%25252e%25252e%25252f",), ("../", False), "P5",
         "3 kat kodlama, kalan yok"),
    Vaka("TC-NO-P6", ("%2525252e%2525252e%2525252f",), ("%2e%2e%2f", True),
         "P6", "4 kat kodlama, aşırı"),
]


# F4  sql_enjeksiyonu_tespit(metin)

SQ_STATEMENT = [
    Vaka("TC-SQ-S1", ("",), [], "P1", "boş metin"),
    Vaka("TC-SQ-S2", ("' or 1=1",), ["TOTOLOJI"], "P10",
         "bir kural eşleşir, üçü eşleşmez"),
]
SQ_BRANCH = _yeniden_adlandir(SQ_STATEMENT, "S", "B")

_SQ_PARCA = {
    "TOTOLOJI": "' or 1=1",
    "UNION_SELECT": "union select ad from kullanicilar",
    "YIKICI_SORGU": "; drop table siparis",
    "YORUM": "--",
}
_SQ_KISA = {"TOTOLOJI": "T", "UNION_SELECT": "U", "YIKICI_SORGU": "Y",
            "YORUM": "C"}
SQ_PATH = [Vaka("TC-SQ-P1", ("",), [], "P1", "boş metin")]
for _i in range(16):
    _secili = [k for n, k in enumerate(_SQ_PARCA) if (_i >> (3 - n)) & 1]
    _metin = " ".join(_SQ_PARCA[k] for k in _secili) or "kitap ara"
    SQ_PATH.append(Vaka(
        f"TC-SQ-P{2 + _i}", (_metin,), _secili, f"P{2 + _i}",
        "{" + ",".join(_SQ_KISA[k] for k in _secili) + "}"))


# Sınır değer ve ek testler (D)

SINIR_MO = [
    Vaka("TC-MO-D1", (Istek("POST", "/y?x=%2525252e", CT, "a" * 7000),),
         ("REVIEW", "RISK_PUANI_70"), "P7", "puan = 70 (eşik)"),
    Vaka("TC-MO-D2", (Istek("POST", "/y?x=%2525252e", CT, "a" * 6999),),
         ("ALLOW", "TEHDIT_YOK"), "P8", "puan = 69 (eşiğin altı)"),
    Vaka("TC-MO-D3", (Istek("GET", "/urun?id=5"), True),
         ("ALLOW", "TEHDIT_YOK"), "P8", "güvenilir kaynak, kısa gövde"),
]
SINIR_RA = [
    Vaka("TC-RA-D1", (5000, False, False), 10, "P2", "5000: ceza yok"),
    Vaka("TC-RA-D2", (5001, False, False), 10, "P6", "5001: uzun dal, ceza 0"),
    Vaka("TC-RA-D3", (5100, False, False), 11, "P6", "5100: ceza 1"),
    Vaka("TC-RA-D4", (20000, True, False), 100, "P8", "puan 100 ile sınırlı"),
    Vaka("TC-RA-D5", (0, False, False), 10, "P2", "uzunluk 0"),
]
SINIR_NO = [
    Vaka("TC-NO-D1", ("  /Ara?Q=TeST   x ",), ("/ara?q=test x", False), "P2",
         "küçük harf + boşluk sadeleştirme"),
    Vaka("TC-NO-D2", ("%41%42%43",), ("abc", False), "P3",
         "kodlanmış büyük harf"),
]
SINIR_SQ = [
    Vaka("TC-SQ-D1", ("' OR 1=1",), ["TOTOLOJI"], "P10", "büyük harf"),
    Vaka("TC-SQ-D2", ("' or '1'='1",), ["TOTOLOJI"], "P10", "tırnaklı totoloji"),
    Vaka("TC-SQ-D3", ("union all select x",), ["UNION_SELECT"], "P6",
         "UNION ALL"),
    Vaka("TC-SQ-D4", ("; delete from t",), ["YIKICI_SORGU"], "P4",
         "regex alternatifi: delete"),
    Vaka("TC-SQ-D5", ("; truncate t",), ["YIKICI_SORGU"], "P4",
         "regex alternatifi: truncate"),
    Vaka("TC-SQ-D6", ("/* yorum",), ["YORUM"], "P3", "regex alternatifi: /*"),
    Vaka("TC-SQ-D7", ("reunion selection",), [], "P2",
         "kelime sınırı: yanlış pozitif yok"),
]
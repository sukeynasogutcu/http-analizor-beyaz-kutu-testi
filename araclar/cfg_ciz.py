"""Kontrol akış diyagramlarını (CFG) üretir ve döngüsel karmaşıklığı hesaplar.

Çalıştırma:  python araclar/cfg_ciz.py
Gereksinim : Graphviz (dot komutu)

Her CFG; düğümler (satır numarası + kod), kenarlar (T/F etiketli
geçişler) olarak tanımlanır. Döngüsel karmaşıklık iki yoldan hesaplanır
ve karşılaştırılır:
    V(G) = E - N + 2          (kenar - düğüm + 2)
    V(G) = karar düğümü + 1
Çıktılar: diyagramlar/control_flow/*.png ve cfg_ozet.json
"""

import json
import subprocess
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "diyagramlar" / "control_flow"
CIKTI.mkdir(parents=True, exist_ok=True)

# Düğüm tipleri: G=giriş, C=çıkış, K=karar, I=işlem, R=dönüş
CFG = {
    "MO": {
        "baslik": "istegi_analiz_et()  -  guvenlik_motoru.py",
        "dugumler": {
            "G": ("G", "Giriş"),
            "24": ("I", "24: gecerli, sebep =\nistegi_dogrula(istek)"),
            "25": ("K", "25: not gecerli ?"),
            "26": ("R", "26: return BLOCK, sebep"),
            "27": ("K", "27: metot izinli\ndeğil mi ?"),
            "28": ("R", "28: return BLOCK,\nIZINSIZ_METOT"),
            "29": ("I", "29: metin, asiri_kodlama =\nistegi_normallestir(...)"),
            "30": ("K", "30: SQL tespit ?"),
            "31": ("R", "31: return BLOCK,\nSQL_INJECTION"),
            "32": ("K", "32: XSS tespit ?"),
            "33": ("R", "33: return BLOCK, XSS"),
            "34": ("K", "34: Path Traversal\ntespit ?"),
            "35": ("R", "35: return BLOCK,\nPATH_TRAVERSAL"),
            "36": ("K", "36: Command Inj.\ntespit ?"),
            "37": ("R", "37: return BLOCK,\nCOMMAND_INJECTION"),
            "38": ("I", "38-39: puan =\nrisk_puani_hesapla(...)"),
            "40": ("K", "40: puan >= 70 ?"),
            "41": ("R", "41: return REVIEW"),
            "42": ("R", "42: return ALLOW"),
            "C": ("C", "Çıkış"),
        },
        "kenarlar": [
            ("G", "24", ""), ("24", "25", ""),
            ("25", "26", "T"), ("25", "27", "F"),
            ("27", "28", "T"), ("27", "29", "F"), ("29", "30", ""),
            ("30", "31", "T"), ("30", "32", "F"),
            ("32", "33", "T"), ("32", "34", "F"),
            ("34", "35", "T"), ("34", "36", "F"),
            ("36", "37", "T"), ("36", "38", "F"), ("38", "40", ""),
            ("40", "41", "T"), ("40", "42", "F"),
            *[(r, "C", "") for r in
              ["26", "28", "31", "33", "35", "37", "41", "42"]],
        ],
    },
    "RA": {
        "baslik": "risk_puani_hesapla()  -  risk_analizci.py (v2)",
        "dugumler": {
            "G": ("G", "Giriş"),
            "24": ("K", "24: govde_uzunlugu < 0 ?"),
            "25": ("R", "25: raise ValueError"),
            "26": ("I", "26-27: puan = 10\nceza = 0"),
            "28": ("K", "28: govde_uzunlugu\n> 5000 ?"),
            "29": ("I", "29-30: ceza = (u-5000)//100\npuan += ceza"),
            "31": ("K", "31: asiri_kodlama ?"),
            "32": ("I", "32: puan += 40"),
            "33": ("K", "33: guvenilir_kaynak ?"),
            "34": ("I", "34: puan -= ceza // 2"),
            "35": ("R", "35: return min(puan, 100)"),
            "C": ("C", "Çıkış"),
        },
        "kenarlar": [
            ("G", "24", ""), ("24", "25", "T"), ("24", "26", "F"),
            ("25", "C", ""), ("26", "28", ""),
            ("28", "29", "T"), ("28", "31", "F"), ("29", "31", ""),
            ("31", "32", "T"), ("31", "33", "F"), ("32", "33", ""),
            ("33", "34", "T"), ("33", "35", "F"), ("34", "35", ""),
            ("35", "C", ""),
        ],
    },
    "RA_v1": {
        "baslik": "risk_puani_hesapla()  -  risk_analizci_v1.py (HATALI)",
        "dugumler": {
            "G": ("G", "Giriş"),
            "15": ("K", "15: govde_uzunlugu < 0 ?"),
            "16": ("R", "16: raise ValueError"),
            "17": ("I", "17: puan = 10\n(ceza TANIMLANMIYOR)"),
            "18": ("K", "18: govde_uzunlugu\n> 5000 ?"),
            "19": ("I", "19-20: ceza = (u-5000)//100\npuan += ceza"),
            "21": ("K", "21: asiri_kodlama ?"),
            "22": ("I", "22: puan += 40"),
            "23": ("K", "23: guvenilir_kaynak ?"),
            "24": ("I", "24: puan -= ceza // 2\nUnboundLocalError!"),
            "25": ("R", "25: return min(puan, 100)"),
            "C": ("C", "Çıkış"),
        },
        "kenarlar": [
            ("G", "15", ""), ("15", "16", "T"), ("15", "17", "F"),
            ("16", "C", ""), ("17", "18", ""),
            ("18", "19", "T"), ("18", "21", "F"), ("19", "21", ""),
            ("21", "22", "T"), ("21", "23", "F"), ("22", "23", ""),
            ("23", "24", "T"), ("23", "25", "F"), ("24", "25", ""),
            ("25", "C", ""),
        ],
        # P3 yolu (kısa, kodlama yok, güvenilir) kırmızı vurgulanır
        "vurgu": [("G", "15"), ("15", "17"), ("17", "18"), ("18", "21"),
                  ("21", "23"), ("23", "24")],
        "vurgu_dugum": ["24"],
    },
    "NO": {
        "baslik": "istegi_normallestir()  -  istek_normallestirici.py",
        "dugumler": {
            "G": ("G", "Giriş"),
            "18": ("K", "18: not metin ?"),
            "19": ("R", "19: return \"\", False"),
            "20": ("I", "20-21: sonuc = metin\ntur = 0"),
            "22": ("K", "22: while\ntur < 3 ?"),
            "23": ("I", "23: cozulmus =\nunquote(sonuc)"),
            "24": ("K", "24: cozulmus\n== sonuc ?"),
            "25": ("I", "25: break"),
            "26": ("I", "26-27: sonuc = cozulmus\ntur += 1"),
            "28": ("I", "28: asiri_kodlama = False"),
            "29": ("K", "29: tur == 3 and\nhâlâ çözülebilir ?"),
            "30": ("I", "30: asiri_kodlama = True"),
            "31": ("R", "31: return (normal metin,\nasiri_kodlama)"),
            "C": ("C", "Çıkış"),
        },
        "kenarlar": [
            ("G", "18", ""), ("18", "19", "T"), ("18", "20", "F"),
            ("19", "C", ""), ("20", "22", ""),
            ("22", "23", "T"), ("22", "28", "F"), ("23", "24", ""),
            ("24", "25", "T"), ("24", "26", "F"), ("25", "28", ""),
            ("26", "22", ""), ("28", "29", ""),
            ("29", "30", "T"), ("29", "31", "F"), ("30", "31", ""),
            ("31", "C", ""),
        ],
        "not": "Ulaşılamaz: 25 (break) -> 28 -> 29:T\n"
               "break ile çıkıldığında tur < 3 olduğundan\n"
               "'tur == 3' koşulu True olamaz (X1-X3).",
    },
    "SQ": {
        "baslik": "sql_enjeksiyonu_tespit()  -  sql_tespit.py",
        "dugumler": {
            "G": ("G", "Giriş"),
            "24": ("K", "24: not metin ?"),
            "25": ("R", "25: return []"),
            "26": ("I", "26: bulunanlar = []"),
            "27": ("K", "27: for ad, oruntu in\nSQL_KURALLARI\n(sıradaki kural ?)"),
            "28": ("K", "28: oruntu.search\n(metin) ?"),
            "29": ("I", "29: bulunanlar\n.append(ad)"),
            "30": ("R", "30: return bulunanlar"),
            "C": ("C", "Çıkış"),
        },
        "kenarlar": [
            ("G", "24", ""), ("24", "25", "T"), ("24", "26", "F"),
            ("25", "C", ""), ("26", "27", ""),
            ("27", "28", "T"), ("27", "30", "F"),
            ("28", "29", "T"), ("28", "27", "F"), ("29", "27", ""),
            ("30", "C", ""),
        ],
        "not": "Döngü 4 kez döner (4 kural).\n"
               "Her turda 28. satır T/F -> 2^4 = 16 yol\n"
               "+ boş girdi yolu = 17 uygulanabilir yol.",
    },
}

STIL = {
    "G": 'shape=oval, style=filled, fillcolor="#1f2937", fontcolor=white',
    "C": 'shape=oval, style=filled, fillcolor="#1f2937", fontcolor=white',
    "K": 'shape=diamond, style=filled, fillcolor="#fde68a", color="#b45309"',
    "I": 'shape=box, style="rounded,filled", fillcolor="#e0f2fe", color="#0369a1"',
    "R": 'shape=box, style="rounded,filled", fillcolor="#dcfce7", color="#15803d"',
}


def dot_metni(kod, tanim):
    vurgu = set(tanim.get("vurgu", []))
    s = ["digraph CFG {",
         '  graph [fontname="DejaVu Sans", fontsize=13, labelloc=t, '
         f'label="{tanim["baslik"]}", nodesep=0.35, ranksep=0.32, dpi=200];',
         '  node [fontname="DejaVu Sans Mono", fontsize=10, margin="0.10,0.04"];',
         '  edge [fontname="DejaVu Sans", fontsize=10, arrowsize=0.7];']
    for ad, (tip, etiket) in tanim["dugumler"].items():
        ek = ""
        if ad in tanim.get("vurgu_dugum", []):
            ek = ', fillcolor="#fecaca", color="#b91c1c", penwidth=2'
        etiket = etiket.replace('"', '\\"')
        s.append(f'  "{ad}" [label="{etiket}", {STIL[tip]}{ek}];')
    for a, b, et in tanim["kenarlar"]:
        oz = []
        if et:
            renk = "#15803d" if et == "T" else "#b91c1c"
            oz.append(f'label=" {et}", fontcolor="{renk}"')
        if (a, b) in vurgu:
            oz.append('color="#dc2626", penwidth=3')
        s.append(f'  "{a}" -> "{b}" [{", ".join(oz)}];')
    if "not" in tanim:
        s.append(f'  not [shape=note, fontsize=9, style=filled, '
                 f'fillcolor="#f3f4f6", label="{tanim["not"]}"];')
    s.append("}")
    return "\n".join(s)


def main():
    ozet = {}
    for kod, tanim in CFG.items():
        n = len(tanim["dugumler"])
        e = len(tanim["kenarlar"])
        karar = sum(1 for t, _ in tanim["dugumler"].values() if t == "K")
        v1, v2 = e - n + 2, karar + 1
        assert v1 == v2, f"{kod}: V(G) tutarsız {v1} != {v2}"
        ozet[kod] = {"dugum": n, "kenar": e, "karar": karar, "VG": v1}
        dot = dot_metni(kod, tanim)
        (CIKTI / f"cfg_{kod}.dot").write_text(dot, encoding="utf-8")
        subprocess.run(["dot", "-Tpng", "-o", str(CIKTI / f"cfg_{kod}.png")],
                       input=dot, text=True, encoding="utf-8", check=True)
        print(f"{kod:6} N={n:2} E={e:2} karar={karar}  V(G)={v1}")
    (CIKTI / "cfg_ozet.json").write_text(json.dumps(ozet, indent=1),
                                         encoding="utf-8")


if __name__ == "__main__":
    main()
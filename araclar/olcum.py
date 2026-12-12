"""Ölçüm betiği: Statement / Branch / Path Coverage karşılaştırması.

Çalıştırma (proje kök klasöründen):
    python araclar/olcum.py

Adımlar:
  1. Her test takımı (statement, branch, path) AYRI çalıştırılır:
       a) pytest-cov  -> fonksiyon bazında Statement ve Branch Coverage
       b) yol izleyici -> Path Coverage
  2. Her testin hedeflediği yol ile gerçekte izlediği yol karşılaştırılır
     (izlenebilirlik doğrulaması).
  3. Hatalı v1 risk analizcisi üzerinde üç takım çalıştırılır.
  4. Normalleştiricinin yol uzayı taranarak ulaşılamaz yolların hiçbir
     girdiyle oluşmadığı deneysel olarak doğrulanır.
  5. Tüm testler birlikte çalıştırılıp HTML kapsam raporu ve JUnit XML
     üretilir.
Bütün çıktılar raporlar/ klasörüne yazılır.
"""

import json
import os
import random
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "raporlar"
(CIKTI / "test_sonuclari").mkdir(parents=True, exist_ok=True)
(CIKTI / "coverage").mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(KOK))

from tests import vakalar  # noqa: E402
from yol_izleyici.yol_tanimlari import FONKSIYONLAR  # noqa: E402

TAKIMLAR = ["statement", "branch", "path"]
KAYNAK = {  # kısa kod -> (dosya, fonksiyon adı)
    "MO": ("kaynak/guvenlik_motoru.py", "istegi_analiz_et"),
    "RA": ("kaynak/risk_analizci.py", "risk_puani_hesapla"),
    "NO": ("kaynak/istek_normallestirici.py", "istegi_normallestir"),
    "SQ": ("kaynak/sql_tespit.py", "sql_enjeksiyonu_tespit"),
    "RA_v1": ("kaynak/risk_analizci_v1.py", "risk_puani_hesapla"),
}
ORTAM = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
TS = CIKTI / "test_sonuclari"
CV = CIKTI / "coverage"


def pytest_calistir(argumanlar, log_adi):
    komut = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider",
             "-o", "addopts=", "-v", *argumanlar]
    s = subprocess.run(komut, cwd=KOK, capture_output=True, text=True,
                       env=ORTAM)
    (TS / log_adi).write_text("$ python -m pytest " + " ".join(argumanlar)
                              + "\n\n" + s.stdout + s.stderr, encoding="utf-8")
    satir = [x for x in s.stdout.splitlines() if " in " in x and "==" in x]
    return satir[-1].strip("= ") if satir else "?"


def kapsam_oku(json_yolu, kod):
    dosya, ad = KAYNAK[kod]
    veri = json.loads(Path(json_yolu).read_text(encoding="utf-8"))
    dosyalar = {k.replace("\\", "/"): v for k, v in veri["files"].items()}
    f = dosyalar[dosya]["functions"][ad]
    o = f["summary"]
    return {"ifade": [o["covered_lines"], o["num_statements"]],
            "dal": [o["covered_branches"], o["num_branches"]],
            "eksik_satirlar": f["missing_lines"],
            "eksik_dallar": f.get("missing_branches", [])}


def yol_oku(json_yolu, kod):
    tam_ad, _, yollar, _ = FONKSIYONLAR[kod]
    kayitlar = [k for k in json.loads(Path(json_yolu).read_text("utf-8"))
                if k["fonksiyon"] == tam_ad]
    gorulen = {k["yol"] for k in kayitlar}
    kapsanan = [y for y in yollar if y in gorulen]
    return {"yol": [len(kapsanan), len(yollar)],
            "kapsanan_yollar": kapsanan,
            "kapsanmayan_yollar": [y for y in yollar if y not in gorulen],
            "kayitlar": kayitlar}


def yuzde(c):
    return round(100 * c[0] / c[1], 1) if c[1] else 100.0


def takim_vakalari(takim):
    t = takim.upper()
    return [v for k in ("MO", "RA", "NO", "SQ")
            for v in getattr(vakalar, f"{k}_{t}")]


def test_id(nodeid):
    return nodeid.split("[")[-1].rstrip("]")


def main():
    r = {"takimlar": {}, "v1": {}, "izlenebilirlik": []}

    #  1-2) Takım bazında ölçüm 
    # Her fonksiyon YALNIZCA kendi testleriyle ölçülür (-k filtresi).
    # Aksi hâlde motor testleri risk/normalleştirici/SQL fonksiyonlarını
    # dolaylı olarak çağırıp onların kapsamını yapay biçimde artırır.
    TEST_ADI = {"MO": "test_guvenlik_motoru", "RA": "test_risk_analizci",
                "NO": "test_normallestirici", "SQ": "test_sql_tespit"}
    for takim in TAKIMLAR:
        dosya = f"tests/test_{takim}.py"
        hedef = {v.id: v.hedef for v in takim_vakalari(takim)}
        t = {"fonksiyonlar": {}}
        ozetler = []
        for kod in ("MO", "RA", "NO", "SQ"):
            cj = CV / f"kapsam_{takim}_{kod}.json"
            yj = TS / f"yol_{takim}_{kod}.json"
            ozet = pytest_calistir([dosya, "-k", TEST_ADI[kod],
                                    "--cov=kaynak", "--cov-branch",
                                    f"--cov-report=json:{cj}",
                                    "--cov-report=term-missing"],
                                   f"{takim}_takimi_{kod}_kapsam.txt")
            pytest_calistir([dosya, "-k", TEST_ADI[kod],
                             f"--yol-kaydi={yj}"],
                            f"{takim}_takimi_{kod}_yol.txt")
            ozetler.append(f"{kod}: {ozet}")
            k, y = kapsam_oku(cj, kod), yol_oku(yj, kod)
            t["fonksiyonlar"][kod] = {
                **k, **{a: b for a, b in y.items() if a != "kayitlar"},
                "pytest": ozet,
                "test_sayisi": len(getattr(vakalar, f"{kod}_{takim.upper()}")),
                "ifade_%": yuzde(k["ifade"]), "dal_%": yuzde(k["dal"]),
                "yol_%": yuzde(y["yol"])}
            for kayit in y["kayitlar"]:
                tid = test_id(kayit["test"])
                if tid in hedef and tid.split("-")[1] == kod:
                    r["izlenebilirlik"].append({
                        "takim": takim, "fonksiyon": kod, "test": tid,
                        "hedef": hedef[tid], "gerceklesen": kayit["yol"],
                        "satirlar": kayit["satirlar"],
                        "uyum": hedef[tid] == kayit["yol"]})
        # takımın tamamı (log ve ekran görüntüsü için)
        t["pytest"] = pytest_calistir([dosya, "--cov=kaynak", "--cov-branch",
                                       "--cov-report=term-missing"],
                                      f"{takim}_takimi_tum.txt")
        r["takimlar"][takim] = t
        print(f"[{takim:9}] {t['pytest']} | " + " ; ".join(ozetler))

    # 3) Hatalı v1 deneyi 
    for takim in TAKIMLAR:
        cj, yj = CV / f"kapsam_v1_{takim}.json", TS / f"yol_v1_{takim}.json"
        ozet = pytest_calistir(
            [f"tests/test_{takim}.py", "--surum=v1", "-k", "risk_analizci",
             "--cov=kaynak", "--cov-config=araclar/coveragerc_v1",
             f"--cov-report=json:{cj}"], f"v1_{takim}_takimi.txt")
        pytest_calistir([f"tests/test_{takim}.py", "--surum=v1", "-k",
                         "risk_analizci", f"--yol-kaydi={yj}"],
                        f"v1_{takim}_takimi_yol.txt")
        k, y = kapsam_oku(cj, "RA_v1"), yol_oku(yj, "RA_v1")
        r["v1"][takim] = {
            "pytest": ozet, "ifade_%": yuzde(k["ifade"]),
            "dal_%": yuzde(k["dal"]), "yol_%": yuzde(y["yol"]),
            "yol": y["yol"],
            "hatayi_bulan": [test_id(x["test"]) for x in y["kayitlar"]
                             if "UnboundLocalError" in str(x["sonuc"])]}
        print(f"[v1 {takim:9}] {ozet} | hata bulan: "
              f"{r['v1'][takim]['hatayi_bulan']}")
    r["v1"]["motor_etkisi"] = v1_motor_etkisi()

    # ---------------- 4) Normalleştirici yol uzayı taraması ------------
    r["yol_uzayi"] = yol_uzayi_taramasi()

    # ---------------- 5) Tüm testler -----------------------------------
    ozet = pytest_calistir(
        ["tests", "--cov=kaynak", "--cov-branch",
         f"--cov-report=html:{CV / 'html'}",
         f"--cov-report=json:{CV / 'kapsam_tum.json'}",
         "--cov-report=term-missing",
         f"--junitxml={TS / 'junit_tum_testler.xml'}"],
        "tum_testler.txt")
    r["tum"] = {"pytest": ozet}
    print(f"[tümü     ] {ozet}")

    (CIKTI / "ozet.json").write_text(json.dumps(r, ensure_ascii=False,
                                                indent=1), encoding="utf-8")
    markdown_yaz(r)


def v1_motor_etkisi():
    """v1 risk analizcisi sistemde kullanılsaydı motorun ne yapacağı."""
    from kaynak import guvenlik_motoru, risk_analizci_v1
    from kaynak.istek_modeli import Istek
    orijinal = guvenlik_motoru.risk_puani_hesapla
    guvenlik_motoru.risk_puani_hesapla = risk_analizci_v1.risk_puani_hesapla
    try:
        guvenlik_motoru.istegi_analiz_et(Istek("GET", "/urun?id=5"), True)
        sonuc = "hata yok"
    except Exception as e:  # noqa: BLE001
        sonuc = f"{type(e).__name__}: {e}"
    finally:
        guvenlik_motoru.risk_puani_hesapla = orijinal
    return {"istek": "GET /urun?id=5 (güvenilir kaynak)", "sonuc": sonuc}


def yol_uzayi_taramasi():
    """istegi_normallestir için sistematik + rastgele girdi taraması.

    Amaç: CFG'de bulunan ama 'ulaşılamaz' olarak gerekçelendirilen X1-X3
    yollarının gerçekten hiçbir girdiyle oluşmadığını deneysel olarak
    göstermek.
    """
    from urllib.parse import quote

    from kaynak.istek_normallestirici import istegi_normallestir
    from yol_izleyici.izleyici import YolIzleyici
    from yol_izleyici.yol_tanimlari import no_siniflandir

    girdiler = [""]
    tabanlar = ["../", "a", "<script>", "' or 1=1", "%", "%zz", "100%"]
    for taban in tabanlar:
        metin = taban
        for _ in range(8):                      # 0..7 kat kodlama
            girdiler.append(metin)
            metin = quote(metin, safe="")
    rnd = random.Random(2026)
    alfabe = "%25ab2eF/.0x "
    girdiler += ["".join(rnd.choice(alfabe) for _ in range(rnd.randint(1, 12)))
                 for _ in range(20000)]

    izleyici = YolIzleyici([istegi_normallestir])
    izleyici.baslat("tarama")
    for g in girdiler:
        istegi_normallestir(g)
    izleyici.durdur()
    dagilim = {}
    for k in izleyici.kayitlar:
        y = no_siniflandir(k["satirlar"])
        dagilim[y] = dagilim.get(y, 0) + 1
    return {"girdi_sayisi": len(girdiler),
            "yol_dagilimi": dict(sorted(dagilim.items())),
            "ulasilamaz_gozlenen": [y for y in dagilim if y.startswith("X")]}


def markdown_yaz(r):
    s = ["# Ölçüm Özeti", "",
         "| Takım | Fonksiyon | Test | Statement | Branch | Path |",
         "|---|---|---|---|---|---|"]
    for takim, t in r["takimlar"].items():
        for kod, f in t["fonksiyonlar"].items():
            s.append(f"| {takim} | {kod} | {f['test_sayisi']} | "
                     f"{f['ifade_%']}% ({f['ifade'][0]}/{f['ifade'][1]}) | "
                     f"{f['dal_%']}% ({f['dal'][0]}/{f['dal'][1]}) | "
                     f"{f['yol_%']}% ({f['yol'][0]}/{f['yol'][1]}) |")
    s += ["", "## v1 (hatalı) risk_puani_hesapla", "",
          "| Takım | pytest | Statement | Branch | Path | Hatayı bulan |",
          "|---|---|---|---|---|---|"]
    for takim in TAKIMLAR:
        v = r["v1"][takim]
        s.append(f"| {takim} | {v['pytest']} | {v['ifade_%']}% | "
                 f"{v['dal_%']}% | {v['yol_%']}% | "
                 f"{', '.join(v['hatayi_bulan']) or '-'} |")
    s += ["", f"Motor etkisi: {r['v1']['motor_etkisi']}", "",
          f"Yol uzayı taraması: {r['yol_uzayi']}", "",
          f"İzlenebilirlik: {len(r['izlenebilirlik'])} kayıt, "
          f"{sum(not i['uyum'] for i in r['izlenebilirlik'])} uyumsuz.",
          f"Tüm testler: {r['tum']['pytest']}"]
    (CIKTI / "ozet.md").write_text("\n".join(s), encoding="utf-8")
    print("\n".join(s))


if __name__ == "__main__":
    main()
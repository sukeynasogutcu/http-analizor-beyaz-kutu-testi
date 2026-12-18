# Kural Tabanlı HTTP İstek Güvenlik Analizörü — Beyaz Kutu Birim Testi

Web uygulamasına gelen HTTP isteklerini (metot, URL, başlık, gövde) kural tabanlı
olarak inceleyen ve her istek için **ALLOW / REVIEW / BLOCK** kararı veren bir Python
analizörü. Projenin asıl konusu analizör değil, onun **beyaz kutu yöntemiyle test
edilmesi**: Statement, Branch ve Path Coverage aynı kod üzerinde ölçülüp
karşılaştırılır. Gerçek sunucu ya da ağ trafiği kullanılmaz.

> **Ana bulgu:** Risk analizcisinin hatalı ilk sürümünde (`risk_analizci_v1.py`)
> %100 Statement ve %100 Branch Coverage sağlayan testler geçti. Hatayı
> (`UnboundLocalError`) yalnızca Path testleri (TC-RA-P3, TC-RA-P5) buldu.
> Yüksek kapsam yüzdesi hatanın olmadığını kanıtlamaz.

![Sistem akışı](diyagramlar/sistem_akisi.png)

## Klasör yapısı

```
http_analizor/
├── kaynak/                       Analizör kaynak kodu
│   ├── istek_modeli.py             İstek veri yapısı
│   ├── istek_dogrulayici.py        Eksik/geçersiz istek kontrolü
│   ├── istek_normallestirici.py    URL kod çözme (en fazla 3 tur)      [derin analiz]
│   ├── sql_tespit.py               SQL Injection kuralları             [derin analiz]
│   ├── xss_tespit.py               XSS kuralları
│   ├── dizin_gezinme_tespit.py     Path Traversal kuralları
│   ├── komut_tespit.py             Command Injection kuralları
│   ├── risk_analizci.py            Risk puanı (v2, düzeltilmiş)        [derin analiz]
│   ├── risk_analizci_v1.py         Risk puanı (v1, HATALI - deney için)
│   └── guvenlik_motoru.py          Ana karar fonksiyonu                 [derin analiz]
├── tests/
│   ├── vakalar.py                  Tüm test senaryoları (ID, girdi, beklenen, hedef yol)
│   ├── test_statement.py           Statement Coverage takımı (15 test)
│   ├── test_branch.py              Branch Coverage takımı (16 test)
│   ├── test_path.py                Path Coverage takımı (40 test)
│   ├── test_sinir_degerleri.py     Sınır değer testleri (17 test)
│   ├── test_diger_moduller.py      Diğer modüllerin birim testleri (34 test)
│   └── conftest.py                 --surum ve --yol-kaydi seçenekleri
├── tests_ek/                     Rapor tesliminden sonra eklenen ek motor testleri (3 test)
├── yol_izleyici/                 Path Coverage ölçüm aracı (sys.settrace)
├── araclar/                      Ölçüm, yol raporu, CFG, grafik ve akış betikleri
├── diyagramlar/                  CFG diyagramları (.png ve .dot), sistem akışı
├── raporlar/                     Ölçüm sonuçları, loglar, grafik, HTML kapsam raporu
│                                 (raporlar/coverage/html/index.html)
└── main.py                       Örnek isteklerle demo
```

## Kurulum (Windows, PowerShell)

```powershell
git clone https://github.com/sukeynasogutcu/http-analizor-beyaz-kutu-testi.git
cd http-analizor-beyaz-kutu-testi
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
```

`122 passed` görülürse kurulum tamamdır. Linux/macOS'ta venv'i etkinleştirmek için
`source .venv/bin/activate` kullanılır.

`requirements.txt` içindeki sürümler, rapordaki ölçümlerin yapıldığı ortama
sabitlenmiştir (pytest 9.1.1, pytest-cov 7.1.0, coverage.py 7.17.5). Farklı
sürümler kapsam sonuçlarını değiştirebileceği için bu sürümlerin kurulması önerilir.

> Proje klasörünün adı ya da yeri değiştirilirse `.venv` çalışmaz (Windows'ta
> "Unable to create process" hatası). Bu durumda `.venv` silinip yeniden kurulur.

CFG ve sistem akışı diyagramları için ayrıca **Graphviz** gerekir:

```powershell
winget install graphviz
```

winget kurulumu Graphviz'i PATH'e eklemez. Kalıcı olarak eklenmediyse her yeni
terminalde:

```powershell
$env:Path += ";C:\Program Files\Graphviz\bin"
dot -V
```

## Çalıştırma

```bash
python main.py                      # örnek isteklerle demo
pytest                              # tüm testler (122 test)
pytest --cov=kaynak --cov-branch --cov-report=term-missing

# Yalnızca bir takım:
pytest tests/test_statement.py
pytest tests/test_path.py

# Hatalı v1 sürümünde Branch takımı geçer, Path takımı hatayı bulur:
pytest tests/test_branch.py -k risk_analizci --surum=v1
pytest tests/test_path.py -k risk_analizci --surum=v1

# Path Coverage ölçümü:
pytest tests/test_statement.py --yol-kaydi=yol.json
python araclar/yol_raporu.py yol.json

# Rapor tesliminden sonra eklenen ek testler (rapordaki 122 testten ayrı):
pytest tests_ek
```

### Tüm ölçümleri ve görselleri yeniden üretme

```bash
python araclar/olcum.py             # 3 takım x 4 fonksiyon + v1 deneyi + tarama -> raporlar/ozet.json
                                    # ve HTML kapsam raporu -> raporlar/coverage/html/index.html
python araclar/grafik_ciz.py        # coverage karşılaştırma grafiği
python araclar/cfg_ciz.py           # CFG diyagramları + V(G) (Graphviz gerekir)
python araclar/akis_ciz.py          # sistem akışı (Graphviz gerekir, cfg_ciz.py'den sonra)
```

## Özet sonuçlar (fonksiyon bazında)

| Fonksiyon | Yapı | V(G) | Yol | S / B / P test | Path kapsamı (S / B / P takımı) |
|---|---|---|---|---|---|
| istegi_analiz_et | Erken dönüş zinciri | 8 | 8 | 8 / 8 / 8 | 100% / 100% / 100% |
| risk_puani_hesapla | Bağımsız if'ler | 5 | 9 | 2 / 3 / 9 | 22.2% / 33.3% / 100% |
| istegi_normallestir | Sınırlı döngü | 5 | 6 (+3 ulaşılamaz) | 3 / 3 / 6 | 50.0% / 50.0% / 100% |
| sql_enjeksiyonu_tespit | Kural tablosu döngüsü | 4 | 17 | 2 / 2 / 17 | 11.8% / 11.8% / 100% |

Statement Coverage bütün takımlarda %100'dür. Branch Coverage yalnızca
risk_puani_hesapla'nın Statement takımında %62.5 (5/8), diğerlerinde %100'dür.

![Coverage karşılaştırması](raporlar/grafikler/coverage_karsilastirma.png)

- **İzlenebilirlik:** 71 test çalıştırmasının 71'inde hedeflenen yol ile gerçekleşen yol aynı.
- **Ulaşılamaz yollar:** `istegi_normallestir` 20.057 girdiyle tarandı; X1–X3 yolları hiç oluşmadı.
- **Tüm testler:** 122 test geçer; 10 modülde Statement ve Branch Coverage %100 (121 ifade, 64 dal).
  Ek testlerle birlikte (`pytest tests tests_ek`) 125 test geçer.

Path Coverage, coverage.py tarafından ölçülmez. `yol_izleyici/` modülü her çağrının
satır dizisini kaydeder ve bunu CFG'deki yol kimliğine (P1, P2, ...) eşler. Bir
fonksiyonun yolları yalnızca o fonksiyonun kendi testleriyle sayılır.

## Ek testler (rapor tesliminden sonra)

Rapordaki 122 testin hiçbiri güvenlik motorundaki iki olası hatayı yakalamıyordu.
Bunlar için `tests_ek/test_motor_ek.py` dosyasına 3 test eklendi. Rapordaki test
sayılarını değiştirmemek için ayrı klasörde tutulurlar; `pytest` komutu yalnızca
`tests/` klasörünü çalıştırır, ek testler `pytest tests_ek` ile çalışır.

| Test | Yakaladığı hata | Neden önceki testler yakalamıyordu |
|---|---|---|
| TC-MO-E1 | Motor `guvenilir_kaynak` bilgisini risk analizcisine iletmezse | Tek güvenilir kaynak testi (TC-MO-D3) kısa gövdeli; ceza 0 olduğu için indirim sonucu değiştirmiyor. E1'de uzun gövde + aşırı kodlama var: güvenilir kaynakta puan 60 (ALLOW), değilse 70 (REVIEW). |
| TC-MO-E2, E3 | Motor metodu büyük harfe çevirmezse (`.upper()` kaldırılırsa) | Motor testlerinin hepsi büyük harfli metot kullanıyor; küçük harf testi (TC-DO-10) yalnızca doğrulayıcı için var. |

Doğrulama: motorda bu iki hata kasıtlı olarak oluşturulduğunda rapordaki 122 testin
hepsi geçti, ek testler ise hatayı yakaladı (sırasıyla 1 ve 2 test kaldı). Ek testler
eklendikten sonra `python araclar/olcum.py` ile ölçülen kapsam değerleri rapordaki
Tablo 12 ile aynıdır.

## Windows uyumluluğu için yapılan düzeltmeler

Ölçüm ve çizim betikleri Windows'ta iki sorun veriyordu. Analizör ve testler etkilenmez.

| Betik | Sorun | Düzeltme |
|---|---|---|
| `araclar/olcum.py` | coverage.py Windows'ta JSON'a dosya yolunu `kaynak\x.py` diye yazıyor, `KeyError` oluşuyordu | `kapsam_oku` içinde anahtarlardaki `\` işaretleri `/` yapıldı |
| `araclar/cfg_ciz.py`, `akis_ciz.py` | Türkçe Windows metni cp1254 ile gönderiyor, Graphviz UTF-8 beklediği için Türkçe harfler bozuluyordu | Graphviz'e metin UTF-8 olarak verildi |

## Görev dağılımı

| Öğrenci | Geliştirilen modüller | Test ve analiz sorumluluğu |
|---|---|---|
| Sukeyna Söğütçü | istek_modeli, istek_dogrulayici, istek_normallestirici, guvenlik_motoru | istegi_analiz_et ve istegi_normallestir CFG + testleri, sistem akışı |
| Sena Doğan | sql_tespit, xss_tespit | sql_enjeksiyonu_tespit CFG + testleri, tespit kurallarının belirlenmesi |
| Hüsna Nur Ulu | dizin_gezinme_tespit, komut_tespit, risk_analizci | risk_puani_hesapla CFG + testleri, v1 hata deneyi |
| Ortak | — | Testlerin birlikte çalıştırılması, coverage ölçümü, kod incelemesi, rapor |

## Katkı akışı

`main` dalına doğrudan yazılmaz. Her değişiklik ayrı bir dalda yapılır ve pull
request ile en az bir ekip üyesinin onayından sonra birleştirilir.

```bash
git switch main
git pull
git switch -c ad/kisa-aciklama      # örn. sena/xss-testleri
# ... değişiklik, ardından: pytest
git add .
git commit -m "Ne değişti, kısa açıklama"
git push -u origin ad/kisa-aciklama
```

Ardından GitHub'da **Compare & pull request** ile PR açılır. Bir ekip üyesi inceleyip
onaylar, sonra **Merge** edilir.

## Sınırlılıklar

- Bileşik koşulların alt koşulları (koşul kapsamı, MC/DC) ölçülmemiştir.
- Branch Coverage regex alternatiflerini (`drop|delete|truncate`) tek karar sayar; bu açık sınır değer testleriyle kapatılmıştır, ancak hiçbir araç bunu otomatik raporlamaz.
- Dedektörler mock ile yalıtılmamıştır.
- Örüntü tabanlı tespit yanlış pozitif ve yanlış negatif üretebilir; gerçek dünyadaki bütün saldırıları yakaladığı iddia edilmez.
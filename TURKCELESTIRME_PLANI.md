# PyBot — Türkçeleştirme İlerleme ve Uygulama Planı

> Bu dosya Aşama 0 (depoyu tanıma) sonunda oluşturuldu ve depo köküne taşındı.
> Çalışma ilerledikçe her tamamlanan aşamada burada güncellenir.

- **Son güncelleme:** 2026-12-05
- **Aktif aşama:** Aşama 0 tamamlandı; plan depoya taşındı ve `origin/main`e push edildi (uygulama henüz başlamadı)
- **Son commit:** `5e41478 docs: Türkçeleştirme ilerleme ve uygulama planı eklendi`
- **Genel ilerleme (dosya bazlı):** ~%2 (530 dosyadan 8'i Türkçe ağırlıklı, 2'si karışık, 516'sı İngilizce ağırlıklı)

---

## 0. YÖNETİCİ ÖZETİ — KRİTİK BULGULAR

1. **Proje şu an hiç çalışmıyor.** `python -m pybot -p "merhaba"` → `Hello!`. İngilizce girdi
   (`hello`) dâhil her girdi `Hello!` dönüyor; `candidates=0`.
2. **Neden:** `bot/understanding/lexicon.py` satır 15 sözdizimi hatası → `bot.understanding`
   import edilemiyor → `bot.compose`, `bot.memory` de ona bağlı olduğu için çöküyor →
   110 modülün **92'si** yüklenemiyor. Kalan 17 modül de yanıt üretmiyor.
3. **Bozuk dosyalar HEAD'de zaten bozuk:** `lexicon.py`, `normalize.py`, `knowledge/babyfood.py`.
   Çalışma kopyasında buna `knowledge/bikes.py` eklendi.
4. **Çeviri oranı sanıldığından çok düşük:** HEAD'deki "localization foundations" commit'i
   12 dosyaya dokunmuş; depoda **530 `.py` dosya** ve **~622 bin satır İngilizce metin** var.
   `knowledge/` içinde tek başına **6.383 `entry()` kaydı** ve **406 bin İngilizce kelime** var.
5. **Mimari engel:** Bilgi tabanındaki eşleştirme anahtarları (`key=`) **İngilizce**.
   Yanıt metni Türkçeleştirilse bile anahtarlar İngilizce kalırsa Türkçe soru hiçbir kayda
   ulaşmaz. Türkçeleştirme = anahtar + yanıt + normalizasyon birlikte.
6. **Testler İngilizce metne kilitli:** `tests/test_cli.py` `"user: "`, İngilizce tagline vb.
   bekliyor. Türkçeleştirme sonrası bu testler **bilinçli olarak** güncellenmeli.
7. **Yarım kalmış çalışma kopyası:** 6 dosyada commit edilmemiş değişiklik var; 2'si sözdizimi
   hatası içeriyor (`babyfood`, `bikes`), ayrıca Çince karakter sızıntısı (`子供lar`) ve
   100+ satırda trailing whitespace.

---

## 1. PROJE MİMARİSİ

Saf Python 3.8+, **sıfır bağımlılık**, ağırlık/eğitim yok — tamamen kural tabanlı.

| Bileşen | Yol | Dosya | Satır | Rol |
|---|---|---:|---:|---|
| Anlama motoru | `bot/understanding/` | 13 | 16.605 | Normalizasyon, sözlük, konu, zamir, yazım düzeltme |
| Bellek | `bot/memory/` | 117 | 109.319 | Konuşma hafızası, olgu takibi |
| Bilgi tabanı | `bot/knowledge/` | 159 | 313.718 | 6.383 `entry()` kaydı, dünya bilgisi |
| Yanıt oluşturucu | `bot/compose/` | 126 | 104.295 | Cümle kalıpları, üslup |
| Modüller | `bot/modules/` | 110 | 80.926 | Orkestrasyon, hakem (`arbiter.py`) |
| Çekirdek | `bot/runtime.py`, `__init__`, `__main__` | 3 | 140 | Sabit arayüz, tur döngüsü |
| CLI | `pybot.py` | 1 | 197 | Komut satırı, REPL |
| Testler | `tests/` | 1 | ~180 | CLI testleri (12 test) |
| **Toplam** | | **530** | **~625.000** | |

**Tur akışı (runtime.py):** `observe()` → `respond()` (her modül aday üretir) →
`arbiter.choose()` (aday seçer) → `after()` → `memory["turns"]`.

**Bilgi eşleştirme (knowledge/lookup.py):** `entry(id, key, reply, avoid, ask, guard, ...)`.
`key` = eşleşme kelimeleri (İngilizce). `find()` satırı anahtarlarla karşılaştırır,
`MIN_SCORE=4`, tek kelime=2, kalıp=3.

---

## 2. GIT DURUMU (Aşama 0 anı)

```
HEAD: 5e41478 docs: Türkçeleştirme ilerleme ve uygulama planı eklendi
8d23984 feat: localize additional knowledge base files
2c2ec91 feat: initialize Turkish localization foundations
7d63c7f Merge pull request #11 (üst akış: huggingface/pybot)
```

> **Güncelleme (2026-12-05):** Aşama 0'da görülen 6 dosyalık commit edilmemiş çalışma kopyası, `origin/main` üzerindeki `8d23984` commit'inde zaten kayıtlıydı (önceki oturum push etmişti). Yerel `main`, `origin/main` üzerine rebase edildi ve plan commit'i push edildi; çalışma kopyası artık temiz. Aynı commit'te `business.py`, `cakes.py`, `caring.py` de Türkçeleştirilmiş durumda. Güvenlik için `stash@{0}` korundu (içeriği HEAD ile aynı; `git stash drop` ile silinebilir).

**Durum (2026-12-05): 6 dosya artık `8d23984` commit'inde kayıtlı.** Aşağıdaki tablo, o commit'in
Aşama 0 sırasında ölçülen içerik durumunu gösterir; "Çalışma" sütunu güncel HEAD ile aynıdır.

| Dosya | HEAD | Çalışma | Değişim | Değerlendirme |
|---|---|---|---|---|
| `babyfood.py` | ✗ SYNTAX | ✗ SYNTAX | +1/−1 | Çince `子供lar` sızıntısı → `çocuklar`; **satır 304 sözdizimi hatası (HEAD'de de var)** |
| `bake_faults.py` | ✓ | ✓ | 140/181 | **Sağlam çeviri**; sadece trailing whitespace var |
| `bikes.py` | ✓ | ✗ SYNTAX | 428/1106 | Çeviri kapsamlı ama **satır 536 kapanış parantezi hatası** |
| `body.py` | ✓ | ✓ | 41/71 | **Kısmi, tutarsız** (docstring İngilizce, sabitler Türkçe) |
| `body_energy.py` | ✓ | ✓ | 48/47 | **Sağlam çeviri**, trailing whitespace |
| `build_jobs.py` | ✓ | ✓ | 118/130 | **Sağlam çeviri**, trailing whitespace |

> **Karar (2026-12-05):** Bu değişiklikler `origin/main`de zaten commit edilmiş olduğu için
> İP-00 kapsamında geri alınacak bir şey yok; yalnızca içerikteki sözdizimi hataları ve
> yarım çeviriler (bikes, babyfood, body) İP-01/İP-10'da ele alınacak. **Hiçbiri silinmeyecek.**

**HEAD'de bozuk (doğrulandı):** `bot/knowledge/babyfood.py` (L304),
`bot/understanding/lexicon.py` (L15 — fazladan `)`), `bot/understanding/normalize.py` (L96 — `」。`).

**Test durumu:** `python -m unittest discover -s tests` → **3 FAIL, 1 SKIP, 8 PASS**.
Kalan 3 hata Türkçeleştirmenin doğal sonucu (etiket/tagline İngilizce bekliyor).

---

## 3. TÜRKÇELEŞTİRME KAPSAMI

### 3.1 Ölçülen mevcut durum

| Paket | Dosya | İng. ağırlıklı | Karışık | Türkçe ağırlıklı |
|---|---:|---:|---:|---:|
| `knowledge/` | 159 | 150 | 7 | 2 |
| `compose/` | 126 | 126 | 0 | 0 |
| `memory/` | 117 | 117 | 0 | 0 |
| `modules/` | 110 | 109 | 0 | 1 |
| `understanding/` | 13 | 12 | 1 | 0 |
| **Toplam** | **525** | **514** | **8** | **3** |

Türkçe karakter içermeyen dosya sayısı: **83** (43 knowledge, 35 modules, 5 çekirdek).

### 3.2 Hâlihazırda Türkçeleşmiş / kısmen Türkçeleşmiş

| Dosya | Skor* | Durum |
|---|---:|---|
| `knowledge/a_plain_noise_word_on_a_machine.py` | 0.09 | Tamamlanmış |
| `knowledge/animals.py` | 0.11 | Tamamlanmış (1.496→545 satır) |
| `knowledge/bake_faults.py` | 0.20 | Çalışma kopyasında, sağlam |
| `understanding/lexicon.py` | 0.22 | Türkçe ama **bozuk**, 1.733 satır silinmiş |
| `knowledge/body_energy.py` | 0.24 | Çalışma kopyasında, sağlam |
| `knowledge/bikes.py` | 0.25 | Çalışma kopyasında, **bozuk** |
| `knowledge/affording.py` | 0.27 | Tamamlanmış |
| `knowledge/babyfood.py` | 0.32 | Kısmi, **bozuk** |
| `knowledge/build_jobs.py` | 0.36 | Çalışma kopyasında, sağlam |
| `knowledge/appointments.py` | 0.64 | Kısmi |
| `understanding/normalize.py` | 0.93 | **Çökertilmiş** (7.093→405 satır; morfoloji yok) |

\* skor = İngilizce kelime / (İngilizce + Türkçe) — düşük = daha Türkçe.

### 3.3 Çevrilmemesi gerekenler (dokunulmayacak)

- `LICENSE` — Apache 2.0 metni.
- `.github/dependabot.yml` — yapılandırma.
- `assets/*.png` — ikili dosyalar.
- Tüm **kod tanımlayıcıları**: modül adları, fonksiyon/değişken/sınıf adları, `mem["..."]`
  anahtarları, `PRIORITY`, `ANSWERS`, `ENTRIES`, `entry(id=...)` kimlikleri.
- `pyproject.toml` paket/komut adları, `pybot.py` `SOURCE_COMMIT`, CLI bayrakları (`-p`, `-s`...).
- URL'ler, dosya yolları, kod blokları.

---

## 4. RİSKLER

| # | Risk | Etki | Önlem |
|---|---|---|---|
| R1 | Bilgi anahtarları İngilizce; sadece yanıt çevrilirse eşleşme sıfırlanır | Yüksek | Anahtar + yanıt birlikte çevrilecek; her paket sonunda gerçek soru testleri |
| R2 | `normalize.py` morfoloji desteği yok (agglutination) | Yüksek | Türkçe ek soyma/üretme katmanı yeniden kurulacak |
| R3 | Bozuk import zinciri her şeyi durduruyor | Kritik | **İlk iş:** sözdizimi onarımı (İP-01) |
| R4 | 1 MiB dosya sınırı (`cooking.py` notunda geçiyor) | Orta | Çeviride dosyalar şişerse böl; sınırı aşma |
| R5 | Türkçe metin İngilizce'den ~%15–25 uzun; `compose/` ekran/format varsayımları | Orta | Satır genişliği ve kalıp testleri |
| R6 | Testler İngilizce metne kilitli | Orta | İP-08'de testler Türkçeye güncellenecek |
| R7 | Toplu find-replace ile kod kırılması (geçmişte kanıtlandı) | Kritik | Yasak; dosya bazlı, `ast.parse` kapılı |
| R8 | Türkçe I/İ büyük-küçük harf tuzağı | Yüksek | `turkish_lower` her yerde; regresyon testleri |
| R9 | Çalışma kopyasındaki yarım iş kaybı | Orta | `git stash`/ayrı commit ile korunacak |
| R10 | Ölçek: ~622 bin satır | Yüksek | Paketleme, öncelik sırası, ilerleme dosyası |

---

## 5. ÇEVİRİ SÖZLÜĞÜ (başlangıç, genişletilecek)

| İngilizce | Türkçe | Not |
|---|---|---|
| reply / answer | yanıt | |
| entry | kayıt, girdi | kod içinde `entry()` korunur |
| key | anahtar | kod tanımlayıcısı korunur |
| fallback | yedek yanıt | |
| module | modül | |
| memory | bellek | |
| topic | konu | |
| slip / misspelling | yazım hatası | |
| guard / avoid | koruyucu / hariç tut | parametre adları korunur |
| arbiter | hakem | |
| turn | tur | |
| understood | anlaşılan | `memory["understood"]` **korunur** |
| prompt | istem / komut satırı | |
| weights / training | ağırlık / eğitim | |
| rules | kurallar | |
| chat | sohbet | |
| reset | sıfırla | |
| diy | kendin yap | |

---

## 6. İŞ PAKETLERİ

| İP | Ad | Kapsam | Önkoşul | Durum |
|---|---|---|---|---|
| İP-00 | Çalışma kopyası kararı | 6 dosyalık diff incelemesi; sağlam olanlar ayrı commit, bozuklar onarılana dek dokunulmaz | — | Bekliyor |
| İP-01 | **Altyapı onarımı (kritik)** | `lexicon.py` L15, `normalize.py` L96, `babyfood.py` L304, `bikes.py` L536 sözdizimi; `ast.parse` 530/530 | İP-00 | Bekliyor |
| İP-02 | Çalışır taban doğrulaması | `python -m pybot -p ...` gerçek yanıt üretiyor mu; EN/TR smoke test; modül yükleme 110/110 | İP-01 | Bekliyor |
| İP-03 | Türkçe normalizasyon + sözlük | `normalize.py`, `lexicon.py` morfoloji (ek soyma), TR case folding, chat-speak | İP-02 | Bekliyor |
| İP-04 | Dokümantasyon | `README.md` (yeniden gözden geçir), `AGENTS.md`, CLI yardım metinleri | İP-02 | Bekliyor |
| İP-05 | CLI / kullanıcı arayüzü | `pybot.py` (tagline, LOGO altı, `/reset`, `/help`, hata mesajları) | İP-02 | Bekliyor |
| İP-06 | `modules/` çevirisi | 110 dosya, 5–10 dosyalık gruplar; `arbiter`, `safety` öncelikli | İP-03 | Bekliyor |
| İP-07 | `compose/` çevirisi | 126 dosya, kalıp grupları; `fallback.py` (16.9k) öncelikli | İP-03 | Bekliyor |
| İP-08 | `memory/` çevirisi | 117 dosya, 5–10 dosyalık gruplar | İP-03 | Bekliyor |
| İP-09 | `knowledge/` — pilot | 3 büyük alan (örn. `home`, `cooking`, `health`) — anahtar+yanıt birlikte | İP-03 | Bekliyor |
| İP-10 | `knowledge/` — kalan | 156 dosya, alan alan (aile, seyahat, para, bilim…) | İP-09 | Bekliyor |
| İP-11 | Testlerin Türkçeleştirilmesi | `tests/test_cli.py` etiket/tagline; TR karakter ve case-folding testleri | İP-05 | Bekliyor |
| İP-12 | Bütünlük taraması | Kalan İngilizce metin, mojibake, yarım çeviri, interpolasyon kontrolü | İP-06..10 | Bekliyor |
| İP-13 | Son test + rapor | Tam test, smoke, dökümantasyon | İP-12 | Bekliyor |

### Tahmini efor (göreli)

| İP | Ağırlık | Neden |
|---|---|---|
| İP-01/02 | 1 | Küçük ama her şeyin kilidi |
| İP-03 | 4 | Türkçe morfoloji sıfırdan |
| İP-04/05/11 | 2 | Az dosya, yüksek görünürlük |
| İP-06/07/08 | 3+3+3 | 353 dosya |
| İP-09/10 | 9 | 6.383 kayıt, 406 bin kelime — işin ~%65'i |
| İP-12/13 | 2 | Denetim |

---

## 7. GIT STRATEJİSİ

- Her İP = **en az bir commit**; büyük paketler dosya grubu başına commit.
- Commit mesajları Türkçe, Conventional Commits önekiyle:
  `fix:`, `docs:`, `feat:`, `refactor:`, `test:`, `chore:`.
- Commit öncesi zorunlu: `git status`, `git diff`, `git diff --check`,
  `python -c "import ast; ast.parse(open(...))"` (değişen her dosya), smoke test.
- **Yasak:** `git reset --hard`, `git clean`, `git checkout -- <dosya>`, force-push,
  geçmiş yeniden yazma, kullanıcı diff'lerinin üzerine yazma.
- Yarım iş koruması: İP-00'da sağlam dosyalar kendi commit'ine, bozuklar `git stash`
  yerine **ayrı `wip:` commit** ile dondurulur (silme yok).
- Push: yalnızca `origin` (kişisel çatal), `main` dalı.

---

## 8. SUBAGENT GÖREVLENDİRME

- **Sınır: aynı anda en fazla 2.**
- Dosya çakışması yasak: her subagent'a **ayrık dosya listesi**.
- Subagent **commit atmaz**; değişiklikleri ana ajan denetler ve commit eder.
- Ana ajan her subagent çıktısı için: `git diff` incelemesi → `ast.parse` → smoke test.

**Uygun olduğu alanlar:** İP-06, İP-07, İP-08, İP-10 (bağımsız dosya grupları, tekrar eden
mekanik iş). **Uygun olmadığı alanlar:** İP-01, İP-03, İP-09 (mimari karar ve pilot),
İP-11, İP-13 (tek elden doğrulama).

---

## 9. BİLİNEN SORUNLAR

- [ ] S1 — `lexicon.py` L15 sözdizimi hatası (HEAD) → tüm import zinciri çökük
- [ ] S2 — `normalize.py` L96 bozuk karakter (HEAD)
- [ ] S3 — `babyfood.py` L304 sözdizimi (HEAD) + `子供lar` Çince sızıntısı
- [ ] S4 — `bikes.py` L536 sözdizimi (`8d23984`te commit edildi, hâlâ bozuk)
- [ ] S5 — `pybot.py` tagline mojibake (kaynak UTF-8 sağlam; görüntü terminal kodlaması)
- [ ] S6 — `body.py` yarım çeviri (docstring İngilizce, sabitler Türkçe)
- [ ] S7 — `tests/test_cli.py` İngilizce metne kilitli (3 FAIL)
- [ ] S8 — trailing whitespace: 100+ satır (bake_faults, bikes, body, body_energy, build_jobs)
- [ ] S9 — `normalize.py` morfoloji yok: `_inflections` yalnızca `-ler/-lar`
- [ ] S10 — `runtime.py` `FALLBACK = "Hello!"` (Türkçeleştirilmeli)

---

## 10. SONRAKİ ADIM

İP-00 → İP-01. Uygulama moduna geçilmesi gerekiyor (Plan modunda dosya değiştirilmiyor).

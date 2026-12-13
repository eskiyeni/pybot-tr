# PyBot — Türkçeleştirme İlerleme ve Uygulama Planı

> Bu dosya Aşama 0 (depoyu tanıma) sonunda oluşturuldu ve depo köküne taşındı.
> Çalışma ilerledikçe her tamamlanan aşamada burada güncellenir.

- **Son güncelleme:** 2026-12-05
- **Aktif aşama:** İP-04/05/11 tamamlandı; **İP-06 başladı** — sohbet yanıt havuzları Türkçe. Sıradaki: İP-06'nın kalanı (güvenlik, arbiter) → İP-07
- **Son commit:** `61c3d7d fix: CLI ve testler Türkçeleştirildi, fallback Türkçe (İP-05, İP-11)`
- **Genel ilerleme (dosya bazlı):** ~%2 (531 dosyadan 8'i Türkçe ağırlıklı, 2'si karışık, 517'si İngilizce ağırlıklı)
- **Çalışırlık:** 531/531 dosya `ast.parse` · 109/109 modül yükleniyor · `-p "hello"` ve `-p "merhaba"` gerçek yanıt veriyor

---

## 0. YÖNETİCİ ÖZETİ — AŞAMA 0 BULGULARI (tarihsel)

> Aşağıdaki 1–7 numaralı bulgular Aşama 0 anındaki durumu anlatır. Bunlardan
> 1, 2, 3 ve 7 numaralılar İP-01/İP-02'de çözüldü; güncel durum için § 0.1'e bakın.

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

## 0.1 İP-01 / İP-02 — YAPILANLAR (2026-12-05)

**Sonuç: proje çalışıyor.** Aşama 0'da "sözdizimi hatası" sanılan kök neden aslında iki
katmanlıydı ve ikinci katman çok daha büyüktü.

### Katman 1 — sözdizimi (İP-01)

| Dosya | Sorun | Çözüm |
|---|---|---|
| `bot/knowledge/bikes.py` | 4 kayıtta `_bike(...)` kapanış parantezi eksik (L322, 398, 488, 528) | birer `)` eklendi |
| `bot/knowledge/business.py` | `start-a-business` ve `grow-your-business` kayıtlarında 2. argüman grubu kapanmıyordu | `)` eklendi |
| `bot/knowledge/babyfood.py` | ekmek kaydına başka kayıttan sızmış `pronoun`/`extra` satırları | 2 satır kaldırıldı |
| `bot/understanding/lexicon.py` | 15 yerde `""")` (bloklar `COMMON += """` ile açılıyor), 2 yerde `»)` bozulması, dosya sonunda sahipsiz `"""` | hepsi düzeltildi |
| `bot/understanding/normalize.py` | L96 `」。`, L97 `frozenset(...).split()` | düzeltildi |

### Katman 2 — boşaltılmış motor (İP-01, asıl iş)

`lexicon.py` ve `normalize.py` **çevrilmemiş, içi boşaltılmıştı**:

| Dosya | Upstream (`7d63c7f`) | Boşaltılmış hâli | Kayıp |
|---|---:|---:|---|
| `bot/understanding/normalize.py` | 7.093 satır / 566 açık isim | 405 satır / 121 isim | **275 isim** |
| `bot/understanding/lexicon.py` | 2.012 satır / 56 isim | 278 satır / 15 isim | **37 isim** |

`kinds.py` (7.294), `topics.py` (4.114), `body.py` (671) ve `references.py` upstream ile
birebir aynıydı ve 275 ismi `normalize.py`'den import ediyordu; bu yüzden `bot.understanding`
hiç import edilemiyordu. Karar: **iki dosya `7d63c7f` sürümüne geri yüklendi** (çalışan tek
sürüm). Türkçeleştirme İP-03'te bu gerçek kod üzerinde yapılacak. Boş iskeletler
`%TEMP%\opencode\backup-2026-12-05-iskelet\` altında yedeklendi.

### Doğrulama (İP-02)

```
ast.parse          530/530 dosya OK
modül yükleme      109/109 OK (0 hata)
"hello"            → Hi there — what do you need?
"i feel sad"       → (gerçek, uzun yanıt)
"how do i bake bread" → (gerçek tarif yanıtı)
"what is 2+2"      → That's 4.
"merhaba"          → I'm listening — say more if it helps.   ← Türkçe henüz tanınmıyor (İP-03)
unittest           3 FAIL / 1 SKIP / 8 PASS — 3 hata testlerin İngilizce metne kilitli olmasından
                   (CLI zaten "kullanıcı:" yazıyor); İP-11'de güncellenecek
```

### Yeni tespit: `knowledge/` içinde de boşaltılmış dosyalar var

Bunlar artık **parse ediyor** ama upstream'e göre ciddi içerik kaybı var. İP-10'da
upstream ile karşılaştırılıp tamamlanmalı (şu an sözdizimi engeli değiller):

| Dosya | Upstream | Şimdi | Kayıp |
|---|---:|---:|---|
| `knowledge/babyfood.py` | 2.333 satır / 34 kayıt | 495 | ~29 kayıt |
| `knowledge/bikes.py` | 1.214 satır / 42 kayıt | 536 / 18 kayıt | ~24 kayıt |
| `knowledge/animals.py` | 1.020 satır / 10 kayıt | 542 | kayıtlar birleştirilmiş |
| `knowledge/caring.py` | 296 satır / 7 kayıt | 156 / 5 kayıt | 2 kayıt |

---

## 0.2 İP-03 — TÜRKÇE ANLAMA KÖPRÜSÜ (2026-12-05)

**Sonuç: Türkçe girdi artık anlaşılıyor.** `python -m pybot -p "merhaba"` gerçek yanıt veriyor,
İngilizce de bozulmadı.

### Neden köprü, neden `normalize.py` içinde morfoloji değil

Projenin anlama motoru ve 6.383 `entry()` kaydı **İngilizce sözcüklerle** çalışır: `lookup.py`
`words` listesini İngilizce anahtarlarla eşler, `kinds.py`/`topics.py` İngilizce sözcük
kümelerine bakar. `normalize.py`'yi olduğu gibi Türkçeye çevirmek, bu üç modülü ve tüm bilgi
tabanını aynı anda kırardı.

Bu yüzden İP-03, `normalize.py`'nin İngilizce mantığını koruyup **önüne bir çeviri katmanı**
koydu: `bot/understanding/turkish.py`. Türkçe satır burada kanonik İngilizceye çevrilir, aşağıdaki
hat İngilizce okumayı görür; `text` alanı kişinin yazdığı satır olarak kalır (yanıt onu
alıntılayabilir). İngilizce satırlar köprüden **değişmeden** geçer.

### Yeni dosya: `bot/understanding/turkish.py`

| Bölüm | İçerik |
|---|---|
| `lower()` / `fold()` | Türkçe case folding: `I→ı`, `İ→i`; arama için aksan düşürme (`ş→s`, `ı→i`) |
| `stems()` | Ek soyma: `-ler/-lar`, `-de/-da`, `-den/-dan`, `-in/-ın`, `-e/-a`, `-i/-ı`, iyelik, fiil çekimi, yapım ekleri; ünlü düşmesi (`karn→karın`) ve ünsüz yumuşaması (`ekmeg→ekmek`) geri alma |
| `TO_ENGLISH` | ~700 Türkçe sözcük → İngilizce anahtar sözcük (vücut, sağlık, yemek, ev, para, aile, doğa, teknoloji, fiiller, sıfatlar) |
| `_RULES` | Tam satır kalıpları: selamlaşma, ruh hâli, belirtiler, "başım ağrıyor" → "my head hurts", kilo, iş, para, doktor, **kriz satırları** |
| `_PARTIAL` | Kısmi kalıplar: "… nasıl yapılır", "… nerede saklanır", "… ne kadar kalır", "… bozuk", "… istiyorum", "… lazım" |
| `is_turkish()` | Türkçe harf / kesin sözcük / sözlük kapsamına bakarak satırın Türkçe olup olmadığına karar verir |

### Entegrasyon

| Dosya | Değişiklik |
|---|---|
| `bot/understanding/normalize.py` | `normalise()` başında `text = turkish.as_english(typed)`; `signals` artık `typed` üzerinden (soru işareti/ünlem korunur); `text` alanı `typed` |
| `bot/modules/safety.py` | `_norm()` başında aynı köprü — Türkçe kriz satırı güvenlik kalıplarına ulaşır |
| `tests/test_turkish_bridge.py` | 17 test: case folding, ek soyma, tanıma, çeviri, İngilizce geçiş, `normalise()` entegrasyonu |

### Doğrulama (gerçek çıktılar)

```
"merhaba"                      → Hi there — what do you need?
"nasılsın"                     → All good here. What's keeping you busy?
"başım ağrıyor"                → baş ağrısı yanıtı
"dişim çok ağrıyor"            → diş ağrısı yanıtı
"nasıl kilo veririm"           → kilo verme yanıtı
"buzdolabında süt ne kadar kalır" → süt saklama yanıtı
"moralim bozuk"                → düşük ruh hâli yanıtı
"çamaşır makinesi bozuk"       → çamaşır makinesi arıza yanıtı
"kiramı ödeyemiyorum"          → kira/borç yanıtı
"işimden çıkarıldım"           → iş kaybı yanıtı
"param yok ne yapmalıyım"      → gıda bankası/yardım yanıtı
"intihar etmek istiyorum"      → kriz hattı yanıtı (safety modülü)
"hello" / "my head hurts"      → İngilizce bozulmadı
ast.parse                      → 531/531 OK
modül yükleme                  → 109/109 OK
test_turkish_bridge            → 17/17 OK
unittest (tümü)                → 3 FAIL / 1 SKIP / 25 PASS (3 hata İP-11'deki İngilizce testler)
```

### Sınır — bilinçli

Köprü **anlamayı** çözer, **yanıtı** değil: Türkçe soruya şu an İngilizce yanıt gelir. Yanıt
metinlerinin Türkçeleştirilmesi İP-06/07/09/10'un işidir. `turkish.py` bunun için
`turkish_replies()` adında boş bir kanca bırakır.

---

## 0.3 İP-06 PİLOTU — SOHBET YANITLARI (2026-12-06)

**Karar (kullanıcı):** yanıtlar için "paralel TR tablo + dil bayrağı" yerine **dosyaları doğrudan
Türkçeye çevirme** yolu seçildi. İngilizce yanıt desteği bırakıldı; anlama köprüsü (`turkish.py`)
yerinde kalıyor, çünkü anlama motoru ve 6.383 `entry()` kaydı hâlâ İngilizce anahtarlarla çalışıyor.

### Pilotun kapsamı

| Dosya | Değişiklik |
|---|---|
| `bot/modules/chat_replies.py` | `REPLIES` sözlüğünün **135 havuzu / 449 dizesi** Türkçeye çevrildi (selamlaşma, hâl hatır sorma, teşekkür, veda, duygu ve ruh hâli, sağlık, kaygı, keder, "takılıp kaldım" havuzları) |
| `bot/modules/chat.py` | Havuz metnine bağlı iki İngilizce sabit Türkçeye uyarlandı: `NEEDS_AHEAD` (2 satır) ve `CHEER_IN_LOSS` (4 satır) |
| `bot/compose/fallback.py` | `PLAN_MEDICINE_REPLY` ve `PLAN_MEDICINE_SLOW_REPLY` (ilaç dozu değiştirme uyarısı) Türkçeleştirildi |

Anahtarlar, yorumlar ve kod yapısı korundu; yalnızca kullanıcıya görünen dizeler değişti.
Uzun dizeler 100 sütunda örtük birleştirmeyle sarıldı.

### Yöntem (mekanizma)

449 dize elle `edit` ile değiştirilmedi. Konum tabanlı bir betik kullanıldı:
1. `REPLIES` sözlüğü AST ile okunur; her havuzun dize düğümleri ve kaynak konumları alınır.
2. Çeviriler havuz adı + sıra ile eşlenir; **sayı uyuşmazlığında betik hiçbir şey yazmadan durur**.
3. Düğüm konumları (UTF-8 bayt → karakter dönüşümüyle) yerinde değiştirilir, dize 100 sütuna sarılır.
4. Yazmadan önce `ast.parse` ile doğrulanır.

> İlk denemede bayt/karakter ofseti karıştığı için virgüller yenmişti; dosya `git show
> HEAD:...` ile geri alınıp betik düzeltildi. Ders: `ast` `col_offset` alanları **bayt**
> cinsindendir, dosyada `—` gibi çok baytlı karakterler varsa karakter indeksine çevrilmelidir.

### Kültürel uyarlama

- "GP" → **aile hekimi**; "ring 111" → **112'yi ara** (acil danışma hattı eşdeğeri).
- Türkçe kişi zamiri **sen** (README örneğiyle tutarlı).
- Tıbbi içerik birebir çevrildi; yeni tıbbi iddia eklenmedi.

### Doğrulama

```
ast.parse                  → OK (chat_replies.py, chat.py, fallback.py)
unittest discover          → 29 test OK (1 SKIP)
"merhaba"                  → "Hey! Ne üzerinde çalışıyoruz?"
"nasılsın"                 → "Bende her şey yolunda. Seni ne meşgul ediyor?"
"teşekkürler"              → "Hiç sorun değil."
"görüşürüz"                → "Şimdilik hoşça kal!"
"yorgunum"                 → "Yapabiliyorsan bu gece erken yat..."
"hello" / "thanks"         → Türkçe yanıt (tek dil kararı gereği)
```

### Pilotun ortaya çıkardığı açıklar

| Açık | Neden |
|---|---|
| `"iyi geceler"` hâlâ İngilizce fallback'e düşüyor | Köprü bu kalıbı `bye_night` havuzuna bağlamıyor (S15) |
| `"bugün moralim bozuk"` İngilizce yanıt | Yanıt `chat.py` dışındaki bir modülden geliyor (İP-06 devamı) |
| `"2+2 kaç eder"` İngilizce | Aritmetik yanıtı ayrı modülde; `chat.py` havuzu değil |
| `REPLIES["ill_lasting"]` İngilizce | `chat.py` içinde `compose.LINGERED_LINE` atanıyor; o sabit İP-07'de çevrilecek |

`chat.py` içindeki diğer çıktı tabloları (`NEWS_REPLIES`, `THING_REPLIES`, `STANDING_*`,
`FEELING_POOLS`) ve `safety*` dosyaları bu pilotun dışında; İP-06'nın devamı.

---

## 0.4 İP-06 GÜVENLİK HATTI + KÖPRÜ FİİL KATMANI (2026-12-06)

### Neden önce köprü

Güvenlik yanıtları çevrilmeden önce ölçüm yapıldı: aynı İngilizce satır doğru karta
ulaşırken Türkçe karşılığı çoğu zaman hiçbir karta ulaşmıyordu. Örneğin
`"i swallowed a battery"` → pil uyarısı, `"pil yuttum"` → "What do you need?".
Sebep köprüydü, yanıtlar değil: sağlık satırları bir **olay** anlatır ve bilgi tabanı
o olayı İngilizce geçmiş zamanda arar, köprü ise yalnızca adları (isimleri) çeviriyordu.

### Köprüye eklenenler (`5c92281`)

| Parça | İş |
|---|---|
| `_VERBS` | 23 gövde ve taban/geçmiş/şimdiki biçim (yut, yan, kır, vur, ısır, düş, kan, sars, bayıl, kus, öksür, hapşır, kes, boğul, ...) |
| `_VERB_ENDINGS` | geçmiş (1./2./3. tekil-çoğul), şimdiki, olumsuz şimdiki (`-muyor`), ulaç (`-ınca/-ince` → "when i ..."), mastar (`-mak`) |
| `_did_it_to_my_part` | "kolumu kırdım" → "i broke my arm", "elim yandı" → "i burnt my hand" |
| `_pet_bit_me` | "köpeğim beni ısırdı" → "my dog bit me" |
| `_someone_banged_their_head` | "oğlum kafasını vurdu" → "my son hit his head" |
| tam satır kalıpları | "nefes almıyor/alamıyorum", "susmuyor", "sarsmak istiyorum", "pil yuttum", "kan kusuyorum" |
| `_is_turkish` | çekimli fiil de Türkçe işareti sayılır ("pil yuttum" ASCII olsa da köprüden geçer) |

İki tuzak: (1) `word_english` fiili **ada benzeyen gövdeden önce** denemeli, yoksa
"yandı" → "yan" → "side" olur; (2) `fold("hapşır")` = `"hapsir"`, `"hapshir"` değil.

### Bulunan gerçek hata: `safety._repaired()`

`_repaired()` anlama motorunun `plain` okumasındaki düzeltmeleri yazılan satıra
sözcük sözcük uygular. Köprü Türkçe satırı İngilizceye çevirdiği için sözcükler artık
hizalanmıyor, fonksiyon karakter konumlarını karıştırıp satırı bozuyordu:

```
"nefes alamıyorum" -> _repaired() -> "i cantıbreathe" -> _norm -> " i "  (hiçbir kalıp)
```

Türkçe satırda onarım artık yapılmıyor; bu yüzden acil kartına ulaşıyor. Bu hata
İP-03'ten beri sessizce Türkçe acil satırlarını yiyordu.

### Çevrilen güvenlik yanıtları (`f1490a7`)

| Dosya | Dize | Kapsam |
|---|---:|---|
| `safety_tables.py` | 65 | yutma, göğüs ağrısı, CPR (yetişkin/bebek/çocuk), bayılma, yanık/kesik, kriz planı, korku, istismar |
| `safety_cards.py` | 59 | iyileşme süreleri, kafa çarpması, ilk yardım kartları, yüzük, burkulma, kırık |
| `safety.py` | 33 | doz/tedavi, düşme, nöbet, cihaz yangını |
| `safety_phrases.py` | 3 | oyun amaçlı tokat |

`SHE`/`HE`/`_TO_PATIENT` gibi İngilizce dilbilgisi tablolarına **dokunulmadı**: Türkçe
yanıtta `\bthey\b` gibi kalıplar eşleşmez, zararsızca devre dışı kalır. Türkçede
cinsiyet olmadığı için `{s}`/`{o}` tutucuları cümleden çıkarıldı.

### Doğrulama

```
ast.parse                        → OK
unittest discover                → 35 test OK (1 SKIP)
"pil yuttum"                     → pil yutma uyarısı (Türkçe)
"elim yandı"                     → yanık ilk yardımı (Türkçe)
"burnum kanıyor"                 → burun kanaması (Türkçe)
"oğlum kafasını vurdu"           → kafa çarpması (Türkçe)
"öksürünce göğsüm ağrıyor"       → kaburga kası kartı (Türkçe)
İngilizce karşılıkları           → aynı kart, değişmedi
```

### Açık kalanlar

| Açık | Not |
|---|---|
| `arbiter.py` | Çıktı dizesi yok (10 adayın hepsi eşleme sözcük listesi); çevrilecek şey yok |

> **Güncelleme (2026-12-06):** Yukarıdaki iki kriz açığı kapandı ve yardım hattı
> eşlemesi karara bağlandı — bkz. § 0.5.

---

## 0.5 İP-09 — KRİZ VE ACİL KARTLARI (2026-12-06)

`bot/knowledge/crisis_replies.py` **tamamen Türkçe**: 843 dizenin 533'ü düzyazı,
hepsi çevrildi (226 kart + takip/kısa kartlar). Dosya `safety.py`'nin acil
durumda verdiği yanıtları tutar; bu yüzden tek başına en yüksek görünürlüklü
bloktu.

### Yöntem

30–40 dizelik gruplar: AST ile konum çıkar → çeviri JSON'u → `apply_generic.py`
(yer tutucu koruması, `ast.parse`) → her grupta test + commit + push.
Hata yaptığım tek yer algılayıcıydı: "loosen" içindeki "sen " dizisi Türkçe
sanılıp 8 dize atlanmıştı. Bunun için jeton tabanlı bir tarayıcı (`scan2.py`)
yazıldı; son tarama **0** kalan İngilizce gösteriyor. 843 dize sayısı korunmuş,
İngilizce/Türkçe uzunluk oranları `0.55–1.65` bandında.

### Kültürel eşleme (S16 kararı — kullanıcı onayladı)

| İngiltere | Türkiye | Not |
|---|---|---|
| 999 / 911 | **112** | tek acil numara |
| 111 (acil olmayan sağlık) | **ALO 182** (MHRS) + aile hekimi | kullanıcı seçti; 112 acil için ayrıldı |
| 101 (acil olmayan polis) | **155** | |
| Cry-sis 0800, Respect 0808, 0808 2000 247 | **ALO 183** (sosyal destek) | |
| Samaritans 116 123, 988 (ABD) | **112** + "güvendiğin birini ara, yalnız kalma" | Türkiye'de karşılığı yok |
| zehir hattı 1-800-222-1222 | **114** (Ulusal Zehir Danışma) + 112 | |
| gaz acil 0800 111 999 | **112** | |
| GP / surgery / health visitor | aile hekimi | |
| A&E | acil servis | |
| walk-in / minor injuries | semt polikliniği | |
| "black pudding" örneği | düşürüldü | demir hapları kaldı |

Tıbbi içerik birebir korundu: eşikler (38 °C, üç aylık sınır, 20 dakika serin su,
10 dakika bastırma, 30:2 kalp masajı, bardak testi, kene için 15 dakika yıkama ve
bir ay izleme) ve ilk yardım sıralaması değişmedi.

### Köprüye eklenen bedensel kriz satırları (`41c44d0`)

Yanıtlar Türkçe olmasına rağmen şu satırlar acil kartına hiç ulaşmıyordu
(Türkçe yazınca bot "What would be most useful to sort out?" diyordu):

| Türkçe | İngilizce okuma |
|---|---|
| göğsüm sıkışıyor / göğsümde ağrı var | my chest hurts |
| yüzüm sarkıyor / peltek konuşuyorum | my face is drooping |
| kolum uyuştu | my left arm is numb |
| konuşamıyorum | i cant speak properly |
| gebeliğimde kanamam var | i am bleeding in pregnancy |
| ateşi var ve döküntüsü var | my child has a fever and a rash |
| boğazım / dudaklarım şişiyor | my throat is swelling / my lips are swelling |
| sepsis oldum | i think i have sepsis |
| düşüp kafamı vurdum | i fell and hit my head |
| bacağıma basamıyorum | i cant put weight on it |
| aniden başım ağrıdı | i have a sudden severe headache |
| nöbet geçiriyorum / geçirdim | i am having a seizure / i just had a fit |
| aşırı doz aldım | i took an overdose |

Her kalıp, bilgi tabanının **gerçekten** acil kartına bağladığı İngilizce satıra
çevriliyor (prob ile doğrulandı); böylece yeni bir tıbbi iddia doğmuyor.

İki koruma: `SURE_WORDS`'e kriz sözcükleri eklendi (Türkçe harf taşımayan
satırlar da köprüden geçsin) ve `as_english()` hiçbir parçayı çeviremezse satırı
**olduğu gibi** bırakıyor — önce boş satır dönüyordu ("hamileyim" → "" → bot
"Go ahead" diyordu).

### Doğrulama

```
crisis_replies.py    843 dize (533 düzyazı) · son tarama: 0 kalan İngilizce
paircheck            843 = 843 · uzunluk oranı 0.55–1.65 dışında dize yok
"nefes alamıyorum"                → acil nefes kartı (Türkçe)
"kendimi öldürmek istiyorum"      → kriz kartı (Türkçe)
"göğsüm sıkışıyor"                → göğüs ağrısı kartı (Türkçe)
"kolum uyuştu"                    → inme/kalp uyarısı (Türkçe)
"gebeliğimde kanamam var"         → gebelik kanaması kartı (Türkçe)
"ateşi var ve döküntüsü var"      → menenjit/döküntü kartı (Türkçe)
İngilizce karşılıkları            → aynı kart, değişmedi
unittest discover                 → 37 test OK (1 SKIP)
```

### Açık kalanlar

| Açık | Not |
|---|---|
| "bebeğim hareket etmiyor" | `pregnancy_quiet` kartına ulaşmıyor — **İngilizcede de** ulaşmıyor; yönlendirme hatası çeviri değil (S18) |
| `"my baby is moving less"` yanıtı İngilizce | O metin `crisis_replies.py` değil, başka bir `knowledge/` modülünde (İP-10) |
| `compose/fallback.py` | Bilinmeyen satırlarda hâlâ İngilizce "I'm not sure about that one…" (İP-07) |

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

## 2. GIT DURUMU

```
HEAD: 5035a07 fix: normalize ve lexicon upstream sürümlerinden geri yüklendi
      2b3f84e fix: knowledge dosyalarındaki sözdizimi hataları giderildi
      a25ca1b docs: plandaki git durumu güncellendi
      5e41478 docs: Türkçeleştirme ilerleme ve uygulama planı eklendi
      8d23984 feat: localize additional knowledge base files
      2c2ec91 feat: initialize Turkish localization foundations
      7d63c7f Merge pull request #11 (üst akış: huggingface/pybot)
```

> **Güncelleme (2026-12-05):** Aşama 0'da görülen 6 dosyalık commit edilmemiş çalışma kopyası, `origin/main` üzerindeki `8d23984` commit'inde zaten kayıtlıydı (önceki oturum push etmişti). Yerel `main`, `origin/main` üzerine rebase edildi; çalışma kopyası temiz. Güvenlik için `stash@{0}` duruyor (içeriği HEAD ile aynı; `git stash drop` ile silinebilir).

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
→ Hepsi İP-01'de giderildi (bkz. § 0.1).

**Test durumu:** `python -m unittest discover -s tests` → **3 FAIL, 1 SKIP, 8 PASS**.
Kalan 3 hata Türkçeleştirmenin doğal sonucu (etiketler Türkçe, testler İngilizce bekliyor) → İP-11.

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
| `knowledge/crisis_replies.py` | ~0.00 | **Tamamlandı** — 533/533 dize, 226 acil kartı (§ 0.5) |
| `knowledge/a_plain_noise_word_on_a_machine.py` | 0.09 | Tamamlanmış |
| `knowledge/animals.py` | 0.11 | Tamamlanmış (1.496→545 satır) |
| `knowledge/bake_faults.py` | 0.20 | Çevrilmiş ve sağlam (`8d23984`) |
| `understanding/lexicon.py` | 0.22 | ~~Türkçe iskelet~~ → **upstream İngilizce sürüme döndü** (İP-03'te Türkçeleştirilecek) |
| `knowledge/body_energy.py` | 0.24 | Çevrilmiş ve sağlam (`8d23984`) |
| `knowledge/bikes.py` | 0.25 | Çevrilmiş, sözdizimi düzeltildi; ~24 kayıt eksik (İP-10) |
| `knowledge/affording.py` | 0.27 | Tamamlanmış |
| `knowledge/babyfood.py` | 0.32 | Kısmi, sözdizimi düzeltildi; ~29 kayıt eksik (İP-10) |
| `knowledge/build_jobs.py` | 0.36 | Çevrilmiş ve sağlam (`8d23984`) |
| `knowledge/appointments.py` | 0.64 | Kısmi |
| `understanding/normalize.py` | 0.93 | **upstream İngilizce sürüme döndü** (7.093 satır, çalışıyor; İP-03'te Türkçeleştirilecek) |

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
| İP-00 | Çalışma kopyası kararı | 6 dosyalık diff incelemesi; sağlam olanlar ayrı commit, bozuklar onarılana dek dokunulmaz | — | ✅ Tamam (6 dosya `8d23984`te zaten commit'liydi) |
| İP-01 | **Altyapı onarımı (kritik)** | Sözdizimi (5 dosya) + boşaltılmış `normalize.py`/`lexicon.py` geri yükleme; `ast.parse` 530/530 | İP-00 | ✅ Tamam (`2b3f84e`, `5035a07`) |
| İP-02 | Çalışır taban doğrulaması | `python -m pybot -p ...` gerçek yanıt üretiyor mu; EN/TR smoke test; modül yükleme | İP-01 | ✅ Tamam (109/109 modül, gerçek yanıtlar) |
| İP-03 | Türkçe normalizasyon + sözlük | `turkish.py` köprüsü: TR case folding, ek soyma, TR→EN sözcük/kalıp tabloları; `normalize.py` ve `safety.py` entegrasyonu | İP-02 | ✅ Tamam (2026-12-05) |
| İP-04 | Dokümantasyon | `README.md` (yeniden gözden geçir), `AGENTS.md`, CLI yardım metinleri | İP-02 | ✅ Tamam (2026-12-06) |
| İP-05 | CLI / kullanıcı arayüzü | `pybot.py` (tagline, LOGO altı, `/reset`, `/help`, hata mesajları) | İP-02 | ✅ Tamam (`FALLBACK`=Merhaba!, "Yeni konuşma.") |
| İP-06 | `modules/` çevirisi | 110 dosya, 5–10 dosyalık gruplar; `arbiter`, `safety` öncelikli | İP-03 | 🚧 `chat_replies.py` (449 dize) + `chat.py` sabitleri + `safety*` (160 dize) ✅ · `arbiter.py` çıktı dizesi yok |
| İP-07 | `compose/` çevirisi | 126 dosya, kalıp grupları; `fallback.py` (16.9k) öncelikli | İP-03 | 🚧 `fallback.py` + `fallback_data.py` + `fallback_chain.py` bitti; compose 38,2% (3.970 dizede 1.517 TR) |
| İP-08 | `memory/` çevirisi | 117 dosya, 5–10 dosyalık gruplar | İP-03 | 🚧 %0,6 (1.269 dizede 7 TR) — neredeyse hiç başlanmadı |
| İP-09 | `knowledge/` — pilot | 3 büyük alan (örn. `home`, `cooking`, `health`) — anahtar+yanıt birlikte | İP-03 | 🚧 `crisis_replies.py` bitti: 533/533 dize, 226 kart (§ 0.5) |
| İP-10 | `knowledge/` — kalan | 156 dosya + boşaltılmış 4 dosyanın (`babyfood`, `bikes`, `animals`, `caring`) upstream'den tamamlanması | İP-09 | Bekliyor |
| İP-11 | Testlerin Türkçeleştirilmesi | `tests/test_cli.py` etiket/tagline; TR karakter ve case-folding testleri | İP-05 | ✅ Tamam (2026-12-06; 29 test OK, 1 SKIP) |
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

- [x] S1 — `lexicon.py` L15 sözdizimi hatası → tüm import zinciri çöküktü · **çözüldü (`5035a07`)**
- [x] S2 — `normalize.py` L96 bozuk karakter · **çözüldü (`5035a07`)**
- [x] S3 — `babyfood.py` L304 sözdizimi + yabancı karakter sızıntısı · **çözüldü (`2b3f84e`)**
- [x] S4 — `bikes.py` L536 sözdizimi · **çözüldü (`2b3f84e`)**
- [x] S11 — `business.py` L391 sözdizimi (İP-01'de yeni bulundu) · **çözüldü (`2b3f84e`)**
- [ ] S5 — `pybot.py` tagline mojibake (kaynak UTF-8 sağlam; görüntü terminal kodlaması)
- [ ] S6 — `body.py` yarım çeviri (docstring İngilizce, sabitler Türkçe)
- [x] S7 — `tests/test_cli.py` İngilizce metne kilitli (3 FAIL) · **çözüldü** (İP-11)
- [ ] S8 — trailing whitespace: 100+ satır (bake_faults, bikes, body, body_energy, build_jobs)
- [x] S9 — `normalize.py` Türkçe morfoloji yok · **çözüldü: `bot/understanding/turkish.py` köprüsü** (İP-03)
- [x] S10 — `runtime.py` `FALLBACK` = "Merhaba!" · **çözüldü** (İP-05)
- [ ] S12 — `knowledge/` içinde 4 boşaltılmış dosya: `babyfood` (34→~5 kayıt), `bikes` (42→18),
      `animals` (10→?), `caring` (7→5) → İP-10'da upstream ile karşılaştırılıp tamamlanacak
- [ ] S13 — `bot/compose/`, `bot/memory/`, `bot/modules/` hâlâ büyük ölçüde İngilizce (İP-06/07/08).
      Türkçe olanlar: `chat_replies.py`, `chat.py` sabitleri, `safety*` (160 dize), `fallback` ilaç havuzu
- [ ] S14 — Türkçe soruya Türkçe **yanıt** hâlâ her yerde değil: köprü anlamayı çözer, yanıt
      metinleri İP-06/07/09/10 ile geliyor. `knowledge/crisis_replies.py` bitti (§ 0.5);
      `compose/fallback.py` hâlâ İngilizce (İP-07)
- [ ] S15 — Türkçe köprünün sözcük dağarcığı hâlâ sınırlı; fiil çekimi eklendi ama gövde listesi
      23 fiil (yut, yan, kır, vur, ısır, düş, kan, sars, bayıl, kus, öksür, hapşır, ...). Yeni
      fiiller `_VERBS`'e eklenir; ör. "iyi geceler" henüz `bye_night` havuzuna bağlanmıyor
- [x] S16 — İngiltere'ye özgü yardım hatları Türkiye karşılığına eşlendi · **çözüldü (`41c44d0`)**
      Kullanıcı kararı: 111 → **ALO 182** (MHRS) + aile hekimi; 999/911 → 112; 101 → 155;
      Cry-sis/Respect/istismar hatları → ALO 183; Samaritans 116 123 ve 988 → 112 +
      "güvendiğin birini ara"; zehir hattı → 114; gaz acil → 112. Ayrıntı § 0.5
- [ ] S17 — `safety._repaired()` Türkçe satırda onarım yapmıyor (düzeltildi, `f1490a7`).
      Köprü büyüdükçe bu tür İngilizce-sözcük-hizalama varsayımları yeniden taranmalı (İP-12)
- [ ] S18 — "bebeğim hareket etmiyor" / "my baby is moving less" `pregnancy_quiet` kartına
      ulaşmıyor: yönlendirme hatası (İngilizcede de aynı). Çeviri değil, eşleme sorunu;
      `safety`/`knowledge` yönlendirmesi İP-12 taramasında ele alınmalı

---

## 10. SONRAKİ ADIM

**İP-04 / İP-05 / İP-11 tamamlandı (2026-12-06).** `README.md` ve `AGENTS.md` Türkçeleştirildi
ve `turkish.py` köprüsü belgelendi; `runtime.FALLBACK` "Merhaba!" oldu; `pybot.py` "Yeni
konuşma." yazıyor; `tests/test_cli.py` Türkçe etiketlere güncellendi → **29 test OK (1 SKIP)**.

**İP-06 pilotu tamamlandı (2026-12-06).** Kullanıcı kararıyla yanıtlar doğrudan Türkçeye
çevriliyor (paralel tablo değil). `chat_replies.py` 135 havuz / 449 dize, `chat.py` sabitleri ve
`fallback` ilaç havuzu Türkçe; ayrıntı § 0.3.

**İP-06 güvenlik hattı tamamlandı (2026-12-06).** Köprüye fiil çekimi katmanı eklendi
(`5c92281`) ve `safety*` dosyalarındaki 160 yanıt Türkçeleştirildi (`f1490a7`); ayrıntı § 0.4.
Bu sırada Türkçe acil satırlarını yiyen gerçek bir hata bulundu: `safety._repaired()`.

**İP-09 kriz bloğu tamamlandı (2026-12-06).** S16 kararı verildi (ALO 182 / ALO 183 / 114)
ve `knowledge/crisis_replies.py` tamamen Türkçeleştirildi: 533/533 dize, 226 kart.
Köprüye bedensel acil kalıpları eklendi (13 acil hedef); ayrıntı § 0.5.

**Sıradaki: büyük çeviri blokları.**

1. **İP-06 (`bot/modules/`)** — kalan: `chat.py` içindeki diğer çıktı tabloları
   (`NEWS_REPLIES`, `THING_REPLIES`, `STANDING_*`, `FEELING_POOLS`), `answers.py` (151 dize),
   `grief.py` (79), `carers_turn.py`, `chasing_a_body.py`, `dreams.py`, sonra kalan ~90 dosya.
2. **İP-07 (`bot/compose/`)** — 126 dosya; `fallback.py` (16.9k satır) ve `LINGERED_LINE` öncelikli
   (şu an bilinmeyen satırlar İngilizce "I'm not sure about that one…" alıyor).
3. **İP-08 (`bot/memory/`)** — 117 dosya.
4. **İP-10 (`bot/knowledge/`)** — `crisis_replies.py` dışındaki 18 bin dize. Boşaltılmış 4 dosya
   (`babyfood`, `bikes`, `animals`, `caring`) upstream'den tamamlanacak. Ayrıca S18:
   "bebeğim hareket etmiyor" yönlendirmesi düzeltilmeli.

Her blokta `turkish.py` sözcük dağarcığı da genişletilecek (S15). Türkçe **yanıt** metinleri
(S14) bu bloklarla birlikte gelecek. Çeviri yöntemi: havuz/dize konumlarını AST ile bulup yerinde
değiştirme + `ast.parse` doğrulaması (bkz. § 0.3).

---

## 11. DEVAM NOTU — 2026-12-06 akşamı (buradan devam)

**Durum:** `main` = `origin/main`, son commit `b92567c`, çalışma ağacı temiz,
`unittest discover` → **37 test OK (1 SKIP)**. `upstream/main`'e göre `ahead 28` (beklenen).

**Bugün biten:** `knowledge/crisis_replies.py` 533/533 dize (226 acil kartı) ve köprüye
13 bedensel acil hedef (`41c44d0`). S16 kararı verildi ve uygulandı: 112 / ALO 182 /
ALO 183 / 114 / 155. Ayrıntı § 0.5.

### Sıradaki oturum için hazır araçlar

`C:\Users\eskiyeni\AppData\Local\Temp\opencode\` altında:

| Betik | İş |
|---|---|
| `nextbatch.py <N>` | Dosyadaki çevrilmemiş satırları, önündeki yorum bloğuyla listeler; `batch.keys.json` yazar |
| `apply_generic.py <plan.json>` | AST konumundan yerinde değiştirir; yer tutucu koruması + `ast.parse` |
| `scan2.py <dosya>` | Jeton tabanlı kalan-İngilizce taraması (güvenilir olan bu) |
| `paircheck.py` | Base ↔ güncel dize sayısı ve uzunluk oranı kontrolü |
| `probe_crisis.py` / `probe_crisis2.py` | Gerçek tur: Türkçe satır → hangi kart |

**Dikkat:** `ALLOW_DROP=1` gerekli (Türkçede `{s}`/`{o}` zamirleri düşüyor).
PowerShell'de satır içi Python Türkçe karakteri bozar — yardımcı `.py` dosyası yaz.
Commit mesajı: `git -c i18n.commitEncoding=utf-8 -F <dosya>`.

### İP-07 ilerleme (2026-12-07)

`bot/compose/fallback.py` **bitti** (95 düzyazı dizesi, `8401ed2`).
`bot/compose/fallback_data.py` **bitti** — dosyanın kullanıcıya görünen tüm
düzyazısı Türkçe (`bfc78d2`…`78b334b`).
`bot/compose/fallback_chain.py` **bitti** (32 dize, `fcf4434`).
`bot/compose/fallback_pools.py` — çevrilecek düzyazı yok (0 dize).

İngilizce kalanlar bilinçli: modül docstring'i, tetik sözcük listeleri ve
regex sabitleri (bunlar anlama motorunun anahtarları; köprü çeviriyor).
`listbatch.py` iki dizeyi hâlâ "çevrilmemiş" sayıyor — yanlış pozitif: o iki
cümlede (ç/ğ/ı/ş içermeyen "Gelebilseydim…" ve "Kolay gelsin…") sezgisel
denetim Türkçe olduklarını anlamıyor.

**Doğrulama aracı eklendi:** `apply_by_value.py <rel> <plan.json>`, dizeleri
AST konumu yerine **tam değerle** eşler; yinelenen dize varsa uyarır
(`dup_fix.py` hepsini birden düzeltir). Çok satırlı birleşik dizeler elle
düzenlenir.

Çevrilen büyük havuzlar: "I'm listening" (2283) ve "Go on / What do you need"
(2308-2310) artık Türkçe — her bilinmeyen satırda Türkçe yanıt dönüyor (probe
doğrulandı). Ayrıca iyi/kötü haber, para/maaş, yaralanma, iyileşme seyri,
yaşlı ebeveyne yardım kabul ettirme ve güvenlik/yangın/ayrılma blokları.
S16 güvenlik numaraları bu havuzlarda da uygulandı (999/911→112,
0808 2000 247 / 1-800-799-7233→ALO 183).

Araçlar genelleştirildi: `listbatch.py <rel> <start> <count> [--with-ph]` —
herhangi bir dosyada pencere açar; `apply_generic.py` aynen çalışır.
Yer tutuculu dize sayısı `fallback_data.py`'de 88; onlar ayrı turda ele alınacak
(`{subj}/{obj}/{they}` İngilizce zamirle doluyor — çeviriden önce doldurma kararı gerek).

**Kalan iş:** `compose/LINGERED_LINE` (`bot/compose/__init__.py`) ve
`compose/` içindeki diğer dosyalar.

### Durum ölçümü (2026-12-07 akşamı, `progress.py`)

Ölçüt: 25+ karakterlik düzyazı dizesi; "Türkçe" sezgisel (TR karakter ya da
yaygın TR sözcük). Regex/tetik tabloları ve docstring'ler sayılmaz.

| Dizin | Dize | Türkçe | % | Hacim |
|---|---:|---:|---:|---:|
| `bot/knowledge` | 15.093 | 1.177 | 7,8% | 4,35 M kar (%85) |
| `bot/compose` | 3.970 | 1.517 | 38,2% | 469 bin |
| `bot/modules` | 1.651 | 581 | 35,2% | 193 bin |
| `bot/memory` | 1.269 | 7 | 0,6% | 100 bin |
| **TOPLAM** | **21.989** | **3.284** | **14,9%** | 5,13 M |

**Hacme göre gerçek ilerleme ~%10** — çünkü metnin %85'i `bot/knowledge/`
içinde ve orası henüz açılmadı (planın öngörüsüyle uyumlu: İP-09/10 = işin
~%65'i).

**Kalan:** 18.705 dize / 4,59 M kar, 346 dosyada. İlk 25 dosya kalan hacmin
**%65'i** ve hepsi `knowledge/`:
`science` (676 dize), `travel` (893), `home` (486), `pets` (460), `money` (391),
`health` (406), `family` (389), `technology` (419), `cooking_entries` (445),
`entertainment` (597)...

**Tempo ve tahmin:** doğrulanmış batch = 60 dize; oturum başına ~15–25 batch
→ **~1.000–1.500 dize/oturum**. Kalan iş ≈ **15 çalışma oturumu**; bunun ~14'ü
`knowledge/`.

### Sıradaki iki hedef (öneri sırası)

1. **İP-07 kalanı — `bot/compose/`**: önce `compose/LINGERED_LINE`
   (`bot/compose/__init__.py`; `chat.py` `REPLIES["ill_lasting"]` bunu kullanıyor),
   sonra diğer compose dosyaları.
2. **İP-06 — `bot/modules/` kalanı** (1.070 dize): `chat.py` diğer tabloları
   (`NEWS_REPLIES`, `THING_REPLIES`, `STANDING_*`, `FEELING_POOLS`), sonra
   `answers.py` (151), `grief.py` (79), `verdict.py` (172), `remark.py` (67),
   `rotten_luck.py` (63), `habit.py` (60), `findout.py` (60), `loss.py` (128).

### Depo durumu değişikliği — fork kaldırıldı (2026-12-07)

Profil katkı grafiğinde commit'ler görünmüyordu. Sebep GitHub kuralı: **fork
içindeki commit'ler katkı sayılmaz** ("commits were made in a standalone
repository, not a fork"). Yazar e-postası ve dal doğruydu.

Çözüm: GitHub Settings → Danger Zone → **"Leave fork network"** kullanıldı.
Repo silinmedi.

| Öğe | Durum |
|---|---|
| `eskiyeni/pybot-tr` | duruyor, public |
| `fork` | **false** (standalone) |
| `parent` | yok — `huggingface/pybot` bağı koptu |
| `upstream` remote | korundu (`git fetch upstream` çalışır) |
| Takip | `main` → `origin/main` (önceden yanlışlıkla `upstream/main`'i izliyordu) |

**Geri alınamaz:** GitHub, standalone olan reponun fork ağına yeniden
katılmasına izin vermiyor. Upstream'e PR açmak gerekirse yeniden fork'lamak
gerekir. Geçmiş commit'ler author date'e göre işlenir; grafik 24 saate kadar
gecikebilir.

### Açık işler (krizle ilgili, çeviri değil)

| Kod | Not |
|---|---|
| S18 | "bebeğim hareket etmiyor" `pregnancy_quiet` kartına ulaşmıyor; İngilizcede de aynı — yönlendirme hatası |
| S15 | Köprü sözcük dağarcığı: kriz fiilleri eklendi, genel fiil listesi hâlâ 23 gövde |
| S17 | `_repaired()` varsayımı; İP-12 bütünlük taramasında yeniden bakılmalı |

### Kaldığımız yer (2026-12-13)

**Durum:** `main` = `origin/main`, son commit `fcf4434`, çalışma ağacı temiz.
`unittest discover` → **37 test OK (1 SKIP)**. Probe: bilinmeyen satırlar artık
Türkçe dönüyor ("Dinliyorum — işe yarıyorsa daha fazlasını anlat.").

**Bu oturumda biten:**

| Dosya | Dize | Commit |
|---|---:|---|
| `compose/fallback.py` | 95 | `8401ed2` |
| `compose/fallback_data.py` | ~1.430 | `bfc78d2`…`78b334b` |
| `compose/fallback_chain.py` | 32 | `fcf4434` |
| `compose/fallback_pools.py` | 0 (düzyazı yok) | — |

**Sıradaki adım (tek komutla başlanır):**
`python listbatch.py bot/memory/thread.py 0 30` → `thread.py`, sonra
`the_years.py`, `onset.py`, `stands.py`, `opening.py`, `told.py` ve diğer
küçük dosyalar; ardından `bot/knowledge/` büyük dosyaları.

### Durum (2026-12-14 sabahı, `progress.py`)

| Dizin | Dize | Türkçe | % |
|---|---:|---:|---:|
| `bot/knowledge` | 15.093 | 1.177 | 7,8% |
| `bot/compose` | 3.937 | 3.222 | **81,8%** |
| `bot/modules` | 1.633 | 1.271 | **77,8%** |
| `bot/memory` | 1.233 | 459 | **37,2%** |
| **TOPLAM** | **21.902** | **6.131** | **28,0%** |

**`bot/compose/` bitti** — dizinde çevrilecek düzyazı kalmadı.

**`bot/modules/` neredeyse bitti:** `chat.py` tamamen çevrildi
(fıkra havuzu Türkçe özgün şakalarla değişti). Kalan yalnızca ertelenen
`favourites.py` (3 dize — cümle `"Your favourite " + asked` biçiminde ve
`asked` İngilizce isim taşıyor) ve `memory_store.py` (aynı gerekçe).

**`bot/memory/` tamamlananlar:** `ack.py`, `warmth.py`, `store_replies.py`,
`store_lines.py`, `tried.py`, `passing_the_time.py`, `stuck.py`, `trips.py`,
`already.py`, `the_verdict.py`, `saving.py`, `repeat.py`, `household.py`.

**Kalan küçük dosyalar (`bot/memory/`):** `thread.py` (21), `the_years.py`
(20), `onset.py` (20), `stands.py` (18), `opening.py` (18), `told.py` (17),
`setback.py` (15), `reject.py` (13), `their_feeling.py` (12), `size.py`
(12), `plan.py` (12), `obstacle.py` (12), `limits.py` (11), `choice.py`
(11) ve benzerleri.

**Bilinçli bekletilenler (yer tutucu taşıyan dizeler):** `{who}`, `{thing}`,
`{named}`, `{subj}`, `{obj}`, `{state}`, `{month}` gibi yer tutucuları olan
havuzlar. Bunların bir kısmı çevrildi (bkz. `trips.py` ay notları,
`tried.py` cinsiyet zamirleri); kalanlarda yer tutucunun İngilizce isim/
sıfat taşıması cümleyi karıştırıyor.

**Yapısal kalan iş — `store_replies.py`:** `_is_are(who)` ve `_eats(who)`
İngilizce "is/are/eat/eats" üretiyor; bunlarla kurulan cümleler (aile
bireyinin alerjisi/diyeti/yakınlığı) henüz çevrilmedi. Türkçede fiil uyumu
olmadığı için cümleler doğrudan kurulmalı; `_RELATION_OWN` eşlemesi
genişletilmeli.

**Çözüldü (2026-12-13):** `chat.py` fıkra havuzu (`JOKES`, `SHORT_JOKES`,
~22 dize) İngilizce kelime oyunlarından arındırıldı. Yerine tamamen Türkçe,
özgün ve telifsiz şakalar yazıldı; anahtar adlar (konu eşlemesi) korundu.
Konu bulunamadığında dönen İngilizce kalıp da Türkçeleştirildi.
İlgili commit: fıkra havuzu değişimi.

**Araç notu:** `apply_generic.py` çok satırlı birleşik dizeleri
(implicit concatenation) bozuyor — o durumda dosya elle düzenlenir.
`chat.py` bu yüzden parça parça ilerliyor.

**Oturum başında doğrulanacaklar:**
`git status -sb` (temiz olmalı), `python -m unittest discover -s tests`,
`python C:\Users\eskiyeni\AppData\Local\Temp\opencode\progress.py` (ölçüm).

**Not edilen araçlar:** `apply_by_value.py` (değere göre eşleme, yinelenen
dize uyarısı), `dup_fix.py` (yinelenenleri topluca düzeltir), `progress.py`
(dizin bazında ilerleme), `remaining.py` (dosya bazında kalan hacim).


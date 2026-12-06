# PyBot Türkçeleştirme Projesi

## Genel Bakış
Bu proje, PyBot'u Türkçe konuşan kullanıcılar için tamamen yerelleştirmeyi ve kültürel olarak
uyarlamayı amaçlar. Kelime kelime çeviri yerine, Türkçe dil kurallarına ve kültürel bağlama
uyan, yerli hissiyatlı bir sonuç hedeflenir.

## Hedefler
- Diyalog ve bilgi tabanlarının kapsamlı kültürel uyarlaması.
- `tr-TR` yerel ayar standartları (Tarih: `GG.AA.YYYY`, Saat: `SS:dd`, Ondalık: `,`, Binlik: `.`, Para: `₺`).
- Türkçe karakter kümesinin tam desteği (ç, ğ, ı, İ, ö, ş, ü).
- Türkçeye özgü büyük/küçük harf katlamasının doğru işlenmesi (I $\rightarrow$ ı, İ $\rightarrow$ i).
- Türkçe metinlerin daha uzun olabilmesine rağmen arayüzün (UI/UX) kararlı kalması.
- Tüm özgün teknik tanımlayıcıların, API sözleşmelerinin ve iş mantığının korunması.

## Mimari ve Bileşen Sorumlulukları
PyBot kural tabanlı bir sistemdir. Zekâsı büyük ölçüde şu bileşenlere dayanır:
- `bot/understanding/`: Girdiyi ayrıştırır ve normalleştirir.
    - `turkish.py`: **Türkçe → İngilizce anlama köprüsü.** Türkçe büyük/küçük harf katlaması,
      ek soyma, sözcük/kalıp tabloları. Türkçe satırı kanonik İngilizceye çevirir; İngilizce
      satırlar değişmeden geçer (iki dilli davranış).
    - `lexicon.py`: Yaygın sözcükleri ve sohbet dilini iç tetikleyicilere eşler.
    - `normalize.py`: Girdiyi temizler ve morfolojik normalleştirme yapar. İngilizce mantığı
      korunur; `normalise()` başında `turkish.as_english()` köprüsü çağrılır.
- `bot/knowledge/`: Olgusal verileri ve varlık tanımlarını saklar.
- `bot/compose/`: Nihai yanıt dizelerini üretir.
- `bot/modules/`: Hangi bileşenlerin tetikleneceğini ve nasıl etkileşeceğini düzenler.

### Neden köprü, neden `normalize.py` içinde çeviri değil
Anlama motoru (`kinds.py`, `topics.py`) ve yaklaşık 6.383 `entry()` kaydı **İngilizce
sözcüklerle** çalışır. `normalize.py`'yi olduğu gibi Türkçeye çevirmek bu modülleri ve tüm
bilgi tabanını aynı anda kırardı. Bu yüzden Türkçe girdi, hat üzerinde çevrilmeden önce
`bot/understanding/turkish.py` köprüsünden geçirilir. `text` alanı kişinin yazdığı satır olarak
kalır; yanıt onu alıntılayabilir.

## Türkçe Dil Uyarlama Kuralları
- **Eklemeli yapı (agglutination)**: Türkçe son derece eklemelidir. Normalleştirme, kök anlamı
  bozmadan ekleri hesaba katmalıdır (`stems()` yinelemeli ek soyma yapar).
- **Büyük/küçük harf katlaması**: Türkçe farkındalıklı küçük/büyük harf dönüşümü kullanılmalıdır
  (`turkish.lower()` / `turkish.fold()`).
- **Ton**: Ton, persona ile tutarlı kalmalıdır: yardımcı, sohbet eden, ama düzenli.
- **İki dillilik**: İngilizce satırlar köprüden değişmeden geçmeli; İngilizce davranış
  bozulmamalıdır.

## Geliştirme Akışı
1. **Analiz**: Kod veya veri dosyalarındaki İngilizce dizeleri tespit et.
2. **Yerelleştirme**: Dizeleri çevir ve uyarla.
3. **Doğrulama**: `bot/understanding/` içindeki tetikleyicilerin normalleştirme değişikliklerinden
   sonra hâlâ doğru tetiklendiğini test et.
4. **Entegrasyon**: Nihai çıktı için `bot/compose/` içine uygula.

## Git Akışı ve Eşitleme
Proje çatallama (fork) tabanlı bir akış kullanır. Tüm değişiklikler `origin` (kişisel çatal)
üzerine itilir, asla doğrudan `upstream` (özgün depo) üzerine değil.

### Commit Süreci
Commit'ler her mantıksal olarak bağımsız geliştirme görevinden sonra yapılır.
1. **İnceleme**: Değişen tüm dosyaları ve tam diff'i gözden geçir.
2. **Doğrulama**: Uygun testleri ve tutarlılık kontrollerini çalıştır.
3. **Gizli Bilgi Taraması**: Sahnelenen ve sahnelenmeyen dosyaları API anahtarları, parolalar,
   `.env` dosyaları ve diğer hassas veriler için iyice tara.
4. **Sahneleme**: Yalnızca doğrulanmış ve ilgili dosyaları ekle.
5. **Commit**: Conventional Commits öneklerini kullan:
    - `feat:` Yeni işlevsellik/yerelleştirme eklentisi.
    - `fix:` Mantık veya çeviri hatalarının düzeltilmesi.
    - `refactor:` İç kod yeniden yapılandırması.
    - `docs:` Dokümantasyon güncellemeleri (`README.md`, `AGENTS.md`).
    - `test:` Test ekleme veya değiştirme.
    - `chore:` Rutin bakım.
6. **Push**: Commit'i hemen `origin` üzerindeki `main` dalına it.

### Güvenlik Politikası (En Yüksek Öncelik)
Hassas bilgileri ASLA commit etme veya itme. Buna API anahtarları, token'lar, parolalar, SSH
anahtarları, veritabanı dizeleri ve `.env` dosyaları dahildir.
- Sahnelenen değişikliklerde bir gizli bilgi tespit edilirse, commit İPTAL EDİLMELİDİR.
- Gizli dosyaların izlenmesini önlemek için `.gitignore` kullan.
- Daha önce bir gizli bilgi commit'lendiyse, kimlik bilgilerinin döndürülmesi için derhal bildir.

### Çakışma Çözümü ve Bakım
- Temiz bir geçmiş koru. Açık yetki olmadan force-push yapma.
- Yerelleştirme çalışmasını geri almayacak şekilde `upstream` ile çakışmaları dikkatle çöz.
- Çekirdek iyileştirmeleri almak için `upstream/main` ile düzenli olarak eşitle.

## Mevcut Durum (Son Eşitleme: 2026-12-06)
- [x] Başlangıç analizi.
- [x] Temel CLI yerelleştirmesi (`pybot.py`).
- [x] `README.md` Türkçeleştirildi.
- [x] Altyapı onarımı: sözdizimi düzeltmeleri, `normalize.py`/`lexicon.py` upstream'den geri yükleme.
- [x] Çalışır taban doğrulaması (531/531 `ast.parse`, 109/109 modül).
- [x] **Türkçe anlama köprüsü** (`bot/understanding/turkish.py`) — Türkçe girdi artık anlaşılıyor.
- [ ] `bot/knowledge/` yerelleştirmesi (devam ediyor).
- [ ] `bot/compose/` yerelleştirmesi (bekliyor).
- [ ] `bot/memory/` yerelleştirmesi (bekliyor).
- [ ] Türkçe **yanıt** metinleri (köprü yalnızca anlamayı çözer).
- [ ] Son denetim ve doğrulama (bekliyor).

## Teknik Notlar
- **Köprü mimarisi**: `bot/understanding/turkish.py` Türkçe satırı İngilizce okumaya çevirir;
  anlama motoru ve bilgi tabanı İngilizce anahtarlarla çalışmaya devam eder.
- **Normalleştirme**: Duyarlılık ve geri çağırma arasında denge için `turkish.py` içinde yinelemeli
  ek soyma (`stems()`) uygulanır.
- **Bilgi Tabanı**: Çoğunlukla Python sözlükleri/listeleri içerir. Çeviri, kullanıcıya gösterilen
  değerlere ve etiket işlevi gören anahtarlara odaklanmalıdır.
- **Yanıtlar**: `turkish.turkish_replies()` şu an boş bir kanca; Türkçe yanıt üretimi ileride buradan
  veya `bot/compose/` üzerinden gelecek.
- **Testler**: `python -m unittest discover -s tests`; Türkçe köprü testleri
  `tests/test_turkish_bridge.py` içinde.

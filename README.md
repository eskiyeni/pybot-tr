<p align="center"><img src="assets/banner.png" alt="PyBot: ağırlık yok, eğitim yok, sadece kurallar" width="100%"></p>

<div align="center">
  <a href="https://huggingface.co/spaces/HuggingFaceSwarms/PyBot" target="_blank">
    <img alt="Hugging Face Alanı: PyBot demosu" src="https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-Demo-ffc107?color=ffc107&logoColor=white" />
  </a>
</div>

# PyBot: Sadece Python kullanarak bir sohbet robotu yapılabilir mi?

Günümüzün sohbet robotlarını ve ajanlarını Büyük Dil Modelleri (LLM) yürütüyor ancak sohbet robotlarının geçmişi çok daha eskiye dayanıyor. Altmış yıl önce [ELIZA](https://en.wikipedia.org/wiki/ELIZA), kullanıcının yazdığı metindeki kalıpları eşleştirerek ve önceden tanımlanmış şablonlarla yanıt vererek konuşmalar sürdürüyordu. Etkileyici görünebilirdi ama repertuarı dardı ve onu geliştirmek, elle daha fazla kural yazmak anlamına geliyordu. Peki ya bu işi bir ajan sürüsü üstlenseydi, kural tabanlı bir sohbet robotu nereye kadar gidebilirdi?

1.000'den fazla ajandan oluşan bir sürüye meydan okuduk: Tamamı Python ile yazılmış bir sohbet robotu inşa etmek. Hiçbir ağırlık (weights) yok, eğitim (training) yok; sadece if-else dallanmaları, regex kalıpları ve arama tabloları. Ajanlar 5.000'den fazla versiyon yazıp değerlendirdiler ve bir LLM hakeminin her yanıtı referans cevapla karşılaştırdığı [SmolTalkBench](https://huggingface.co/datasets/HuggingFaceSwarms/SmolTalkBench) üzerindeki başarı oranı %0'dan %26'ya yükseldi. Bu sonuç, birkaç yıl öncesine kadar 1 milyarın altındaki parametrelere sahip modeller arasında modern standart kabul edilen SmolLM-360M-Instruct ile benzer seviyededir.

![PyBot'un değerlendirilen commit'ler üzerinden başarı oranının logaritmik ölçekteki grafiği: her commit bir nokta, şu ana kadarki en iyi sonuç bir çizgi, üç SmolLM baz çizgisi kesikli çizgiler ve sağ eksende gri renkle PyBot'un Python kod satır sayısı şeklinde gösterilmiştir](assets/progress.png)

Sonuç PyBot: Günlük soruları yanıtlayabilen, ajanların kendilerinin yazdığı 550 bin satırlık testlerle desteklenen, yaklaşık 640 bin satırlık bir kod bloğu.

## Deneyin

PyBot'u aşağıdaki terminalinizde veya her yanıtın hangi modül tarafından üretildiğini görebileceğiniz [Hugging Face](https://huggingface.co/spaces/HuggingFaceSwarms/PyBot) tarayıcı demosunda deneyebilirsiniz.

PyBot sadece Python 3.8 veya daha yeni bir sürüm gerektirir; başka hiçbir paketi yüklemenize veya model indirmenize gerek yoktur.

```sh
git clone https://github.com/huggingface/pybot
cd pybot
python -m pybot
```

Bu komut terminalde bir sohbet başlatır:

```text
    ____        ____        __
   / __ \__  __/ __ )____  / /_
  / /_/ / / / / __  / __ \/ __/
 / ____/ /_/ / /_/ / /_/ / /_
/_/    \__, /_____/\____/\__/
      /____/

Saf Python ile yazılmış bir sohbet robotu. Ağırlık yok, eğitim yok, sadece kurallar.
Bir mesaj yazın ve Enter'a basın. /reset konuşmayı sıfırlar, /exit çıkar.

kullanıcı: selam, ben Selin
pybot: Tanıştığımıza memnun oldum Selin. Sana nasıl yardımcı olabilirim?

kullanıcı: su ısıtıcım kireç dolmuş, nasıl temizlerim?
pybot: Su ısıtıcısını yarıya kadar eşit miktarda su ve beyaz sirke veya sitrik asit tozuyla doldurun, kaynatın ve yarım saat bekletin, ardından boşaltın ve tekrar kullanmadan önce iki kez taze su kaynatın. Sert su bölgelerinde bunu birkaç ayda bir yapın: kireç, sert sudaki kalsiyum nedeniyle oluşur ve kalın bir tabaka ısıtıcıyı yavaşlatıp çayın üzerinde tortu bırakır.

kullanıcı: bu ne kadar sürer?
pybot: Yarım saat.

kullanıcı: benim adım ne?
pybot: Senin adın Selin.
```

Ekranı temizlemek ve yeni bir konuşma başlatmak için `/reset`, çıkmak için `/exit` yazın. PyBot'un başlaması birkaç saniye sürer çünkü yaklaşık 640.000 satır kodu yüklemesi gerekir; yanıt vermesi ise yaklaşık bir saniyeyi bulur.

Tek bir soru sormak ve çıkmak veya mesajları boru hattıyla (pipe) gönderip her satıra bir yanıt almak için:

```sh
python -m pybot -p "Soğanlar neden bizi ağlatır?"
echo "yumurta ne kadar süre haşlanmalı" | python -m pybot
```

| Seçenek | Ne İşlemi Yapar |
|---|---|
| `-p METİN`, `--prompt METİN` | tek bir mesaja yanıt verir ve çıkar |
| `-i`, `--interactive` | `-p` ile beraber kullanılır: ilk yanıttan sonra sohbete devam eder |
| `-s N`, `--seed N` | kelime seçimlerini sabitler, böylece aynı yanıtları tekrar alırsınız |
| `-v`, `--verbose` | her yanıttan sonra yanıtı üreten modülü ve geçen süreyi gösterir |

`pybot` komutunu herhangi bir yerden çalıştırabilmek için klonu `pip install .` ile yükleyin.

## Depoda neler var?

| Yol | Ne İçerdiği |
|---|---|
| `bot/` | PyBot'un kendisi: ajan sürüsünün yazdığı haliyle 528 Python dosyası ve yaklaşık 640.000 satır kod |
| `pybot.py` | yukarıdaki komut satırı arayüzü. Kendi içinde chatbot mantığı barındırmaz |
| `tests/` | komut satırı testleri: `python -m unittest discover -s tests` |
| `assets/` | banner resmi ve grafik |

## Türkçeleştirme Durumu

Bu çatal (fork), PyBot'u Türkçe kullanıcılar için yerelleştirir. **Şu an iki dilli çalışır:**
Türkçe yazarsanız anlaşılır, İngilizce satırlar da eskisi gibi çalışmaya devam eder.

Türkçe girdi, anlama motorunun İngilizce anahtarlarla çalışması nedeniyle
`bot/understanding/turkish.py` köprüsünden geçirilir. Bu köprü Türkçe büyük/küçük harf
katlamasını (I→ı, İ→i), ek soymayı ve Türkçe → İngilizce sözcük/kalıp tablolarını uygular.
`normalise()` ve güvenlik modülü bu köprüyü kullanır.

```sh
python -m pybot -p "başım ağrıyor"      # Türkçe soru, anlaşılır
python -m pybot -p "my head hurts"      # İngilizce de çalışır
```

> **Not:** Köprü **anlamayı** çözer; yanıt metinleri şu an hâlâ İngilizcedir. Yanıtların
> Türkçeleştirilmesi `bot/compose/`, `bot/modules/` ve `bot/knowledge/` çevirisiyle birlikte
> ilerleyen aşamalarda gelecek. Ayrıntılı plan için `TURKCELESTIRME_PLANI.md` dosyasına bakın.

Her turda, `bot/modules/` içindeki her modül bir yanıt önerebilir ve bir hakem (`bot/modules/arbiter.py`) hangi yanıtın size ulaşacağını seçer. Modüller dört ortak yapı üzerine kuruludur:

| Bölüm | Yer | Satır Sayısı |
|---|---|---:|
| Anlama Motoru: ne yazdığınızı ve ne kastettiğinizi, yazım hatalarını, internet dilini, konuyu ve "o/bu" gibi zamirlerin neyi işaret ettiğini çözer | `bot/understanding/` | 25.000 |
| Bellek Deposu: sizin ve PyBot'un şimdiye kadar ne söylediğini tutar | `bot/memory/` | 109.000 |
| Bilgi Tabanı: dünya hakkındaki gerçekleri veri olarak tutar | `bot/knowledge/` | 317.000 |
| Yanıt Oluşturucu: yanıtın nasıl ifade edildiğini ve uygun bir şey bulunamadığında ne söyleneceğini belirler | `bot/compose/` | 104.000 |

Modüllerin kendileri ise ek olarak 81.000 satırdan oluşmaktadır.

## Lisans

Apache Lisansı 2.0. Bkz. [LICENSE](LICENSE).

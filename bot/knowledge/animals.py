"""Hayvanlar ve vahşi yaşam: insanların çevrelerindeki canlılar hakkında sorduğu sorular.

Yanıt yolu (answers lane) bu alanı yönetir. İnsanlar bunları bir şey izlerken, çocuğuna kitap okurken
veya ödev cevaplarken sorarlar: bir hayvanın ne kadar yaşadığı, ne kadar büyük veya hızlı olduğu,
hangisinin en hızlısı olduğu ve bir hayvanın neden tuhaf şeyler yaptığı. Gerçekler okul düzeyindedir,
yanıt önce sayıyı verir ve hayvanın o soru için bir satırı yoksa gerçek yanıtta yer almaz; böylece
bu tablonun yanıtlayamadığı bir cümle tahmin yürütmek yerine başka bir alana aktarılır.

Veri olarak tutulur: hayvan başına bir satır (insanların ona verdiği isimler ve bildiğimiz gerçekler)
ve merak konusu başına bir satır (hayvan, sorulan kelimeler ve yanıt). Girişler bu tablolardan
oluşturulduğu için yeni bir satır eklemek başka bir hayvanı yanıtlamak için yeterlidir ve hiçbir giriş
belirli bir kalıp içermez.
"""
import re

from .lookup import entry

ANSWERS = ("nature-and-weather", "science")

# Hayvan başına bir satır. "names" insanın kullandığı tüm kelimeleri (tekil ve çoğul) içerir, çünkü
# anahtar kelime formlarıyla eşleşir ve çoğu cümle çoğuldur ("filler ne kadar yaşar").
# Satırda bulunmayan bir gerçek yanıtlanmaz: sadece yaşam süresini bilen bir satırdan
# gözlerle ilgili bir soruya cevap alınamaz.
ANIMALS = (
    {"names": ("fil", "filler", "afrika fili", "afrika filleri"),
     "life": "Filler yabani doğada 60 ila 70 yıl yaşarlar ve büyük bir erkek fil 70 yıla ulaşabilir.",
     "gestation": "Bir fil yavrusunu yaklaşık 22 ay taşır, ki bu kara hayvanları arasındaki en uzun süredir - "
                  "doğumda yaklaşık 100 kg ağırlığında tek bir yavru dünyaya gelir ve sürü, anne doğum yaparken "
                  "etrafında bekler.",
     "size": "Afrika fili en büyük kara hayvanıdır: büyük bir erkek fil omuz hizasında yaklaşık 3 metre boyunda "
             "ve 6 ton ağırlığındadır; yeni doğmuş bir yavru ise yaklaşık 100 kg'dır.",
     "speed": "Bir fil yaklaşık 40 km/sa hızla hücum edebilir, bu da bir insanın koşabileceği hızdan daha fazladır."},
    {"names": ("aslan", "aslanlar"),
     "life": "Aslanlar yabani doğada yaklaşık 10 ila 14 yıl yaşarlar; hayvanat bahçelerinde 20 yıla ulaşabilirler.",
     "size": "Erkek bir aslan yaklaşık 190 kg'dır ve omuz hizasında 1,2 metre boyundadır; yaşlandıkça yelesi "
             "daha koyulaşır.",
     "speed": "Bir aslan 80 km/sa hıza kadar koşabilir, ancak bunu sadece birkaç saniye sürdürebilir: "
             "Avına önce gizlice yaklaşarak avlanır."},
    {"names": ("kaplan", "kaplanlar"),
     "life": "Kaplanlar yabani doğada yaklaşık 10 ila 15 yıl yaşarlar.",
     "size": "Erkek Sibirya kaplanı en büyük kedidir; burnundan kuyruğuna kadar 3 metre uzunluğunda ve "
             "300 kg ağırlığa ulaşabilir; bir Bengal kaplanı ise yaklaşık 220 kg'dır.",
     "speed": "Bir kaplan yaklaşık 60 km/sa hızla kısa mesafe sprint yapabilir."},
    {"names": ("çita", "çitalar"),
     "life": "Çitalar yabani doğada yaklaşık 10 ila 12 yıl yaşarlar.",
     "speed": "Çita en hızlı kara hayvanıdır: yaklaşık 110 km/sa hıza ulaşır ve 0'dan 100 km/sa hıza "
             "yaklaşık üç saniyede çıkar. Bunu sadece 20 ila 30 saniye boyunca sürdürebilir, bu yüzden "
             "önce sinsice yaklaşarak avlanır."},
    {"names": ("zürafa", "zürafalar"),
     "life": "Zürafalar yabani doğada yaklaşık 25 yıl yaşarlar.",
     "gestation": "Bir zürafa yavrusunu yaklaşık 15 ay taşır ve yavru doğduğunda yere neredeyse iki metre "
                  "yüksekten düşer, ardından bir saat içinde ayağa kalkar.",
     "size": "Zürafa en uzun hayvandır: erkekler yaklaşık 5,5 metreye ulaşır ve bunun üçte birinden fazlası "
             "boyundur. Boynu yedi kemikten oluşur, tıpkı sizinki gibi.",
     "speed": "Bir zürafa yaklaşık 50 km/sa hızla koşabilir ve bacakları o kadar uzundur ki bir tekmesi "
             "bir aslanı öldürebilir."},
    {"names": ("zebra", "zebralar"),
     "life": "Zebralar yabani doğada yaklaşık 20 ila 25 yıl yaşarlar.",
     "speed": "Bir zebra 65 km/sa hıza kadar koşar ve giderken zigzag çizer; bu, bir aslanın düz bir sprinti "
             "takip etmesinden daha zordur."},
    {"names": ("gergedan", "gergedanlar", "rhinoceros"),
     "life": "Gergedanlar 40 ila 50 yıl yaşarlar.",
     "gestation": "Bir gergedan yavrusunu yaklaşık 16 ay taşır, yani bir yılı aşkın süre; iki ila dört yılda "
                  "bir tek yavru dünyaya getirmesi normaldir.",
     "size": "Beyaz gergedan, yaklaşık 2.300 kg ile ikinci en büyük kara hayvanıdır; siyah gergedan daha küçük, "
             "yaklaşık 1.000 kg'dır ve daha uzun bir boynuza sahiptir.",
     "speed": "Bir gergedan yaklaşık 50 km/sa hızla koşabilir ve bu büyüklükteki bir şeye göre beklenenden daha "
             "hızlı döner."},
    {"names": ("hipopotam", "hipopotamlar", "su aygırı", "su aygırları"),
     "life": "Hipopotamlar yaklaşık 40 ila 50 yıl yaşarlar.",
     "size": "Bir hipopotam yaklaşık 1.500 kg'dır ve omuz hizasında 1,5 metredir; dişleri yarım metre uzunluğa "
             "ulaşabilir.",
     "speed": "Bir hipopotam karada yaklaşık 30 km/sa hızla koşabilir ve Afrika'da insanları en çok öldüren "
             "hayvandır."},
    {"names": ("goril", "goriller"),
     "life": "Goriller yabani doğada 35 ila 40 yıl yaşarlar.",
     "size": "Yetişkin bir erkek goril yaklaşık 1,7 metre boyunda ve 160 ila 200 kg ağırlığındadır; kolları ortalama "
             "bir insandan iki kat daha güçlüdür."},
    {"names": ("şempanze", "şempanzeler"),
     "life": "Şempanzeler yabani doğada 40 ila 50 yıl yaşarlar.",
     "size": "Ayaktaki bir şempanze yaklaşık 1,2 metre boyunda ve 40 ila 60 kg ağırlığındadır; aynı boyuttaki "
             "bir insandan yaklaşık dört kat daha güçlüdür."},
    {"names": ("panda", "pandalar", "dev panda", "dev pandalar"),
     "life": "Dev pandalar yabani doğada yaklaşık 20 yıl, hayvanat bahçesinde ise 30 yıla yakın yaşarlar.",
     "size": "Bir dev panda yaklaşık 100 ila 115 kg'dır ve bambu ona çok az enerji verdiği için günde 12 kg'a "
             "kadar bambu yer."},
    {"names": ("koala", "koalalar"),
     "life": "Koalalar yabani doğada 10 ila 15 yıl yaşarlar.",
     "size": "Bir koala yaklaşık 60 ila 85 cm ve 4 ila 15 kg ağırlığındadır; okaliptus yaprakları ona çok az "
             "enerji verdiği için günde yaklaşık 18 saat uyur."},
    {"names": ("kanguru", "kangurular"),
     "life": "Kızıl kangurular yaklaşık 20 ila 25 yıl yaşarlar.",
     "size": "Erkek bir kızıl kanguru yaklaşık 1,6 metre boyundadır ve 85 kg'a kadar çıkabilir; tek bir sıçrayışta "
             "8 metre katedebilir.",
     "speed": "Kızıl bir kanguru ani bir atakla yaklaşık 70 km/sa hıza ulaşabilir ve mesafe konusunda bir attan "
             "daha hızlıdır."},
    {"names": ("balina", "balinalar"),
     "life": "Balinalar uzun yaşarlar: bir mavi balina 80 ila 90 yıl, bir kambur balina yaklaşık 45 ila 50 yıl yaşar.",
     "gestation": "Bir balina 10 ila 12 ay taşır; yavru kuyruk önce doğar ve saniyeler içinde ilk nefesini almak "
                      "için yüzeye yüzer.",
     "size": "Mavi balina yaşayan en büyük hayvandır ve şimdiye kadar yaşamış en büyük canlıdır: 30 metreye kadar "
              "boyu ve yaklaşık 150 ton ağırlığı vardır; kalbi küçük bir araba boyutundadır.",
     "speed": "Bir mavi balina yaklaşık 8 km/sa hızla yüzer ve korktuğunda yaklaşık 30 km/sa hıza çıkabilir."},
    {"names": ("mavi balina", "mavi balinalar"),
     "life": "Mavi balinalar 80 ila 90 yıl yaşarlar ve bazıları 100 yaşı geçmiş olabilir.",
     "gestation": "Bir mavi balina yavrusunu 10 ila 12 ay taşır; yavru doğduğunda yaklaşık 7 metre uzunluğunda "
                  "ve 2,5 ton ağırlığındadır.",
     "size": "Mavi balina yaşayan en büyük hayvandır ve şimdiye kadar yaşamış en büyük canlıdır: 30 metreye kadar "
              "boyu ve yaklaşık 150 ton ağırlığı vardır; kalbi küçük bir araba boyutundadır.",
     "speed": "Bir mavi balina yaklaşık 8 km/sa hızla yüzer ve korktuğunda yaklaşık 30 km/sa hıza çıkabilir."},
    {"names": ("yunus", "yunuslar", "şişe burunlu yunus", "şişe burunlu yunuslar"),
     "life": "Şişe burunlu yunuslar 40 ila 50 yıl yaşarlar.",
     "gestation": "Bir şişe burunlu yunus yavrusunu yaklaşık 12 ay taşır ve ondan sonra bir buçuk ile iki yıl arası "
                   "onu sütle besler.",
     "size": "Şişe burunlu bir yunus yaklaşık 2,5 ila 3 metre boyunda ve 200 ila 300 kg ağırlığındadır."},
    {"names": ("köpekbalığı", "köpekbalıkları"),
     "life": "Köpekbalıklarının çoğu 20 ila 30 yıl yaşar; Grönland köpekbalığı ise yaklaşık 400 yıl yaşayabilir, "
              "bu da onu omurgalı hayvanlar arasında en uzun yaşayan canlı yapar.",
     "size": "Büyük beyaz köpekbalığı 4,5 ila 6 metre arasındadır ve 1.100 kg'a kadar çıkabilir; 12 metre ve 20 "
              "tonluk balina köpekbalığı en büyük balıktır ve sadece planktonla beslenir."},
    {"names": ("ahtapot", "ahtapotlar"),
     "life": "Ahtapotların çoğu sadece bir veya iki yıl yaşar ve çiftleştikten kısa süre sonra ölürler.",
     "size": "Sıradan ahtapot yaklaşık bir metre genişliğinde ve 3 kg'dır; dev Pasifik ahtapotu kol ucundan kol "
              "ucuna 5 metreye ulaşabilir."},
    {"names": ("penguen", "penguenler", "imparator penguen", "imparator penguenler"),
     "life": "Penguenler yabani doğada 15 ila 20 yıl yaşarlar.",
     "size": "En büyüğü, yaklaşık 1,1 metre ve 40 kg ağırlığındaki imparator penguendir; küçük mavi penguen "
              "yaklaşık 40 cm ve 1 kg civarındadır."},
    {"names": ("papağan", "papağanlar", "gri papağan", "ara papağanı", "ara papağanları"),
     "life": "Papağanlar uzun yaşarlar: bir gri papağan sık sık 50 ila 60 yıla ulaşır ve bir ara papağanı 80 yılı "
              "geçebilir."},
    {"names": ("kaplumbağa", "kaplumbağalar", "galapagos kaplumbağası", "dev kaplumbağa"),
     "life": "Kaplumbağalar en uzun yaşayan kara hayvanlarıdır: bir dev kaplumbağa sık sık 100 yıla ulaşır ve "
              "bazıları 150 yılı aşmıştır."},
    {"names": ("timsah", "timsahlar", "aligatör", "aligatörler"),
     "life": "Timsahlar 70 ila 100 yıl yaşarlar ve tüm bu süre boyunca yavaşça büyümeye devam ederler.",
     "size": "Nil timsahı yaklaşık 5 metreye ve 500 kg'a ulaşır; tuzlu su timsahı 6 metreyi geçerek tüm sürüngenlerin "
              "en büyüğü olur."},
    {"names": ("yılan", "yılanlar"),
     "life": "Yılanların çoğu yabani doğada 10 ila 20 yıl yaşar ve evcil bir mısır yılanı 20 yılı geçebilir."},
    {"names": ("kuğu", "kuğular"),
     "life": "Kuğular yabani doğada 10 ila 15 yıl yaşarlar.",
     "size": "Dumb kuğu yaklaşık 1,5 metre uzunluğunda ve 2,2 metre kanat açıklığına sahiptir; ağırlığı 10 ila "
              "12 kg arasındadır."},
    {"names": ("tilki", "tilkiler"),
     "life": "Bir tilki yabani doğada genellikle sadece 3 ila 5 yıl yaşar, ancak esaret altında olanlar 12 yıla "
              "ulaşabilir."},
    {"names": ("kirpi", "kirpiler"),
     "life": "Kirpiler yabani doğada genellikle sadece 3 ila 5 yıl yaşarlar; en büyük tehlike yollardır."},
    {"names": ("sincap", "sincaplar", "gri sincap", "gri sincaplar"),
     "life": "Gri sincaplar yabani doğada yaklaşık 3 ila 5 yıl yaşarlar."},
    {"names": ("porsuk", "porsuklar"),
     "life": "Porsuklar yabani doğada genellikle 3 ila 5 yıl yaşarlar ve esaret altında 10 yıla ulaşabilirler."},
    {"names": ("geyik", "kızıl geyik", "Roe geyiği"),
     "life": "Bir kızıl geyik yaklaşık 15 yıl, bir Roe geyiği ise yaklaşık 7 yıl yaşar."},
    {"names": ("kartal", "kartallar", "altın kartal", "altın kartallar", "kel kartal", "kel kartallar"),
     "life": "Altın kartal yabani doğada yaklaşık 20 ila 25 yıl yaşar.",
     "size": "Bir altın kartalın kanat açıklığı yaklaşık 2,2 metredir; bir kel kartalınki yaklaşık 2,3 metredir ve "
             "3 ila 6 kg ağırlığındadır."},
    {"names": ("baykuş", "baykuşlar", "peçeli baykuş", "peçeli baykuşlar"),
     "life": "Peçeli bir baykuş yabani doğada genellikle sadece dört yıl yaşar, ancak bir ahırda veya rehabilitasyon "
             "merkezinde 15 yıla ulaşabilir."},
    {"names": ("arı", "arılar", "bal arısı", "bal arıları"),
     "life": "Bir işçi arı, gün boyu uçtuğu yaz mevsiminde yaklaşık altı hafta yaşar; bir kraliçe arı ise üç ila beş "
              "yıl yaşar."},
    {"names": ("karınca", "karıncalar"),
     "life": "Bir işçi karınca bir veya iki yıl yaşar; bir kraliçe onlarca yıl yaşayabilir.",
     "speed": "Bir karınca saniyede yaklaşık 5 cm koşar; bu, 5 mm uzunluğundaki bir yaratık için bir insanın hafif "
              "tempoda koşmasıyla aynıdır."},
    {"names": ("kelebek", "kelebekler"),
     "life": "Yetişkin bir kelebek genellikle sadece birkaç hafta yaşar, ancak yetişkin olarak kışı geçiren bir "
              "kelebek birçok ay yaşayabilir."},
    {"names": ("fare", "fareler"),
     "life": "Yabani bir fare genellikle bir yıldan az yaşar, evcil olanlar ise iki ila üç yıl yaşar."},
    {"names": ("sıçan", "sıçanlar"),
     "life": "Yabani bir sıçan genellikle yaklaşık bir yıl yaşar, evcil olanlar ise iki ila üç yıl yaşar."},
    {"names": ("inek", "inekler", "sığır", "süt ineği", "süt inekleri"),
     "gestation": "Bir inek yavrusunu yaklaşık 283 gün taşır, yani dokuz ay bir hafta - veteriner bunu daha net "
                   "belirleyebilir ve ilk yavrusunu taşıyan bir düve genellikle birkaç gün gecikebilir. Yaklaştığının "
                   "belirtileri: şişmiş bir meme, gevşemiş arka kısım ve doğumdan önceki gün huzursuzluktur."},
    {"names": ("koyun", "koyunlar", "koç", "koçlar", "kuzu", "kuzular"),
     "gestation": "Bir koyun kuzularını yaklaşık 147 gün, yani beş ay taşır ve ikiz veya üçüz taşıyan bir koyun "
                   "genellikle birkaç gün erken doğurur. Son hafta günde iki kez takip edilmesi gerekir, çünkü "
                   "doğumda sorun yaşayan bir koyun hızla kötüleşebilir."},
    {"names": ("domuz", "domuzlar", "domuzcuk", "domuzcuklar", "anaç domuz", "anaç domuzlar", "erkek domuz", "erkek domuzlar"),
     "gestation": "Bir domuz yavrularını 115 gün taşır - üç ay, üç hafta ve üç gün; domuz yetiştiricilerinin kullandığı "
                   "kural budur - ve bir batında 8 ila 12 domuzcuk olur."},
    {"names": ("tavuk", "tavuklar", "horoz", "horozlar"),
     "gestation": "Bir tavuk asla hamile kalmaz: günde bir yumurta yumurtlar ve civciv onun dışında gelişir. Yumurtanın "
                   "çıkması, kuluçkaya yatmış bir tavuğun altında veya 37,5°C'deki bir inkübatörde, günde tek sayıda "
                   "çevrilerek 21 gün sürer."},
    {"names": ("keçi", "keçiler", "erkek keçi", "dişi keçi"),
     "gestation": "Bir keçi yavrularını yaklaşık 150 gün, yani beş ay taşır ve ikizler yaygın bir durumdur. Memeleri "
                   "son iki haftada dolar ve yalnız kalacağı bir köşe aramaya başlar - işte o gün onu rahat bırakma "
                   "zamanıdır."},
    {"names": ("poni", "poniler"),
     "gestation": "Bir at veya poni yavrusunu yaklaşık 340 gün, yani on bir ay taşır ve 320 ile 370 gün arası "
                   "normaldir - bu yüzden veteriner tahmin yürütmek yerine döllemeden itibaren tarih belirler. "
                   "Bir kısrak hızlıca doğurur, genellikle geceleyin, ve yavru iki saat içinde ayağa kalkıp "
                   "beslenmeye başlamalıdır."},
    {"names": ("at", "atlar", "kısrak", "kısraklar", "tay", "taylar"),
     "gestation": "Bir at yavrusunu yaklaşık 340 gün, yani on bir ay taşır ve 320 ile 370 gün arası normaldir - bu "
                   "yüzden veteriner tahmin yürütmek yerine döllemeden itibaren tarih belirler. Bir kısrak hızlıca "
                   "doğurur, genellikle geceleyin, ve yavru iki saat içinde ayağa kalkıp beslenmeye başlamalıdır."},
    {"names": ("köpek", "köpekler", "yavru köpek", "yavru köpekler", "labrador", "spaniel"),
     "gestation": "Bir köpek yaklaşık 63 gün, yani dokuz hafta hamile kalır ve 58 ile 68 gün arası normaldir - tarih "
                   "bir penceredir, tek bir gün değildir. Yavru sayısını belirlemek için genellikle 55. gün civarında "
                   "ultrason veya röntgen çekilir ve doğumdan bir hafta önce sessiz bir kutu ister."},
    {"names": ("tavşan", "tavşanlar", "tavşancık", "tavşancıklar"),
     "gestation": "Bir tavşan çiftleşmeden yaklaşık 31 gün sonra, yani bir ay sonra doğum yapar - bu yüzden yalnız "
                   "sandığınız bir tavşan, hamile olduğunu fark etmeden önce bir batın yavru verebilir. Onu yuva "
                   "kutusuyla yalnız bırakın ve yavrular geldikten sonra birkaç gün boyunca kutuyu temizlemeyin."},
    {"names": ("kobay", "kobaylar", "cavy", "cavies"),
     "gestation": "Bir kobay yavrularını 63 ila 70 gün, yani yaklaşık dokuz ila on hafta taşır ve batın genellikle "
                   "iki ila dört yavrudan oluşur - tüylü, gözleri açık ve birkaç saat içinde beslenebilir halde doğarlar."},
    {"names": ("hamster", "hamsterlar"),
     "gestation": "Bir hamster sadece 16 gün, yani zar zor iki hafta artı kadar hamile kalır ve batımlar beş ila "
                   "dokuz yavrudan oluşur. Babasının doğumdan önce çıkarılması gerekir, çünkü yavrular geldiğinde "
                   "kovalanacak ve ısırılacaktır."},
    {"names": ("gelincik", "gelincikler"),
     "gestation": "Bir gelincik yaklaşık 42 gün, yani altı hafta hamile kalır ve bir dişi gecikebilir: yılın sonunda "
                   "çiftleştiyse batın bahara kadar bekler."},
    {"names": ("orka", "orkalar", "katil balina", "katil balinalar"),
     "gestation": "Bir orka yavrusunu 15 ila 18 ay taşır, ki bu yunuslar arasındaki en uzun süredir ve yavru yıllarca "
                   "annesinin yanında kalır."},
    {"names": ("eşek", "eşekler")},
    {"names": ("kertenkele", "kertenkeleler", "sakallı ejder", "leopard geko")},
    {"names": ("kutup ayısı", "kutup ayıları")},
    {"names": ("tazı", "tazılar"),
     "speed": "Tazı en hızlı köpektir, yaklaşık 70 km/sa hıza ulaşır ve durduğu yerden altı adımda bu hıza çıkar."},
    {"names": ("at", "atlar"),
     "speed": "Bir yarış atı yaklaşık 70 km/sa hıza ulaşabilir ve bunu birkaç saniye değil, birkaç dakika boyunca "
              "dörtnala sürdürebilir."},
    {"names": ("devekuşu", "devekuşları"),
     "size": "Devekuşu en büyük kuştur: 2,7 metre boyunda ve 150 kg ağırlığa kadar çıkabilir. Uçamaz ancak yaklaşık "
              "70 km/sa hızla koşar, bu da karadaki kuşların en hızlısıdır.",
     "speed": "Bir devekuşu kısa mesafede yaklaşık 70 km/sa, daha uzun sürelerde ise 40 ila 50 km/sa hızla koşar; "
              "bu karadaki kuşların en hızlısıdır."},
)

# Rekor soruları, neyin sorulduğu ve nerede olduğuna göre: genel, karada, suda veya kuşlarda.
# Yer belirtilmeyen cümleler "any" sonucunu alır.
RECORDS = {
    ("speed", "any"): ("Gökdoğan en hızlı hayvandır: avcı dalışı sırasında 240 km/sa hızı geçer, ancak karadaki en "
                       "hızlısı yaklaşık 110 km/sa ile çitadır."),
    ("speed", "land"): ("Çita en hızlı kara hayvanıdır: yaklaşık 110 km/sa hıza ulaşır, 0'dan 100'e yaklaşık üç "
                        "saniyede çıkar, ancak bunu sefer başına sadece 20 ila 30 saniye sürdürebilir."),
    ("speed", "sea"): ("Yelken balığı genellikle en hızlı balık olarak adlandırılır; kısa patlamalarda yaklaşık 100 "
                       "km/sa hıza ulaşır, ancak bunu ölçmek zordur ve sıkça tartışılır."),
    ("speed", "bird"): ("Dalışta 240 km/sa hızı geçen gökdoğan; düz uçuşta ise yaklaşık 110 km/sa ile ebabil en "
                        "hızlısıdır."),
    ("big", "any"): ("Mavi balina yaşayan en büyük hayvandır ve şimdiye kadar yaşamış en büyük canlıdır: 30 metreye "
                     "kadar boyu ve yaklaşık 150 ton ağırlığı vardır."),
    ("big", "sea"): ("Mavi balina: 30 metreye kadar boyu ve yaklaşık 150 ton ağırlığı vardır; kalbi küçük bir araba "
                     "boyutundadır ve dili bir fil kadar ağırdır."),
    ("big", "land"): ("Afrika fili en büyük kara hayvanıdır: büyük bir erkek fil omuz hizasında yaklaşık 3 metre "
                      "boyunda ve 6 tondur."),
    ("big", "bird"): ("Devekuşu en büyük kuştur; 2,7 metre boyunda ve 150 kg ağırlığındadır ve uçamaz. Gezgin "
                      "albatros ise yaklaşık 3,5 metre ile en geniş kanat açıklığına sahiptir."),
    ("tall", "any"): ("Zürafa: bir erkek yaklaşık 5,5 metreye ulaşır ve bunun üçte birinden fazlası boyundur."),
    ("tall", "bird"): ("Devekuşu, 2,7 metreye kadar; uçan en uzun kuş ise yaklaşık 1,8 metre ile turnadır."),
    ("life", "any"): ("Grönland köpekbalığı, yaklaşık 400 yıl ile omurgalı hayvanlar arasında en uzun yaşayan canlıdır. "
                      "Bir dev kaplumbağa 150 yılı geçebilir, bir mavi balina ise 80 ila 90 yıl yaşar."),
    ("life", "land"): ("Dev kaplumbağa: genellikle 100 yılı aşkın süre yaşar ve bilinen en yaşlısı 190 yıla ulaşmıştır."),
    ("strong", "any"): ("Bir karınca kendi ağırlığının 10 ila 50 katını taşıyabilir ve bir bok böceği kendi ağırlığının "
                        "1.000 katından fazlasını çekebilir, bu da onu boyutuna göre en güçlüsü yapar."),
    ("weak", "any"): ("Ağırlık oranına göre bir karınca en fazlasını taşır: vücut ağırlığının 10 ila 50 katı. "
                      "Bir bok böceği kendi ağırlığının 1.000 katından fazlasını çekebilir."),
    ("danger", "any"): ("Açık ara sivrisinek: sıtma, dang ve sarı hummayı yayar ve bunlar toplamda yılda yüz binlerce "
                        "insanı öldürür. Öldüren ısırığın kendisi değildir, bu yüzden ağlar ve kovucular çözümdür."),
}

# Vahşi bir hayvanın ne yediği; "porsuklar ne yer" sorusunun diğer yarısıdır.
DIET_CUES = ("yer", "yiyor", "yedi", "yemek", "diyeti", "beslenir", "besleme", "beslendi", "beslendiği", "gıdası", "menü")

# Beslenme tablosu, basit bir "eat" (yemek) fiiline dayanan seyahat satırıyla rekabet ettiği için sorgu kelimelerine ihtiyaç duyar.
EATS = {
    "elephant": "Ot, yaprak, ağaç kabuğu ve meyveler: Büyük bir erkek fil günde 150 kg bitki yer ve yaklaşık 100 litre su içer.",
    "lion": "Et ve sadece et - zebra, gnu, antilop ve manda; dişiler tarafından grup avıyla yakalanır. Aslan günde yaklaşık 5 ila 7 kg yer ve bir hafta aç kalabilir.",
    "tiger": "Et: geyik, yabani domuz ve yabani sığırlar; tek başına ve çoğunlukla gece avlanır. Bir kaplan tek seferde 40 kg'a kadar yiyebilir ve ardından birkaç gün bir şey yemeyebilir.",
    "cheetah": "Et ve mutlaka taze olmalı: tavşanlar, genç antiloplar ve kuşlar; sprintle yakalanır ve aslan veya sırtlan çalmadan hızlıca yenir. Bir çita günde yaklaşık 3 kg yer.",
    "giraffe": "Yapraklar, çoğunlukla akasya: dil ve dudaklar dikenli dalları zarar görmeden soyabilecek kadar dayanıklıdır. Bir zürafa günde yaklaşık 34 kg yaprak yer ve sadece birkaç günde bir su içer.",
    "zebra": "Ot, neredeyse tamamı ot: bir zebra günde 16 saate kadar otlar ve her bir iki günde bir suya ihtiyaç duyar.",
    "rhino": "Beyaz gergedan için ot, kafasını aşağıda tutarak otlar; siyah gergedan ise dudağını dala dolayarak çalılıkları ve yaprakları tercih eder. Her ikisi de günde yaklaşık 50 kg yer.",
    "hippo": "Ot, ve neredeyse hepsini gece karada yer: bir hipopotam bir gecede 40 kg yiyebilir ve gündüzlerini suda geçirir.",
    "gorilla": "Bitkiler - yapraklar, filizler, saplar ve meyveler - büyük bir erkek için günde yaklaşık 20 kg, arada sırada birkaç böcekle birlikte. Dağ gorilleri çok az et yer.",
    "chimpanzee": "Çoğunlukla meyve, ayrıca yapraklar, tohumlar ve böcekler; ara sıra avladıkları bir maymunun eti, ki bu bol gürültülü bir grup etkinliğidir.",
    "panda": "Bambu, neredeyse başka hiçbir şey: günde 12 ila 38 kg; bambu çok az enerji verdiği için bir panda zamanının 14 saatini yemekle geçirir.",
    "koala": "Sadece okaliptus yaprakları ve onların da sadece birkaç türü: bir koala günde yaklaşık yarım kilo yer ve 18 ila 20 saat uyur.",
    "kangaroo": "Gün doğumu ve gün batımında otlanan ot ve yapraklar; kanguruların suya az ihtiyacı vardır ve çoğunu bitkilerden alır.",
    "whale": "Balinalar filtresi olanlar için kril ve küçük balıklar, ağızlarındaki plakalar aracılığıyla süzülür; dişli balinalar balık ve kalamar yer.",
    "blue whale": "Kril ve beslenme sezonunda günde 4 tona kadar, balen plakalarıyla süzülmüş kril; mavi balina göç ederken çok az yer veya hiç yemez.",
    "dolphin": "Balık ve kalamar, bütün olarak yutulur veya önce parçalanır: bir yunus günde yaklaşık 10 ila 20 kg balık yer.",
    "shark": "Türüne göre balık, kalamar, foklar ve leşler: büyük beyaz fokları avlar, güneş balığı solungaçlarıyla plankton süzer ve hemşire köpekbalığı deniz tabanındaki kabukluları emer.",
    "octopus": "Yengeçler, kabuklular ve küçük balıklar; gagasıyla kırılır ve parçalanır; ahtapotlar gece avlanır ve kollarıyla tad alabildikleri bilinir.",
    "penguin": "Dalarak yakalanan balıklar, kalamarlar ve kriller: bir imparator penguen 500 metreye kadar dalabilir ve 20 dakika su altında kalabilir.",
    "tortoise": "Akdeniz kaplumbağası için yapraklar, yabani otlar ve çiçekler - karahindiba, sinirlenme otu, yonca, sarmaşık - meyve ve köpek maması verilmemelidir. Evcil bir kaplumbağa günde bir kez kabuğu boyutunda bir yığınla beslenir.",
    "crocodile": "Et: balıklar, kuşlar, kaplumbağalar ve su içmeye gelen her şey; tek bir hamlede yakalanır ve parçalar halinde yutulur. Bir timsah öğünler arasında aylar geçirebilir.",
    "eagle": "Türüne göre et: tavşanlar, balıklar, kuşlar veya leşler; pençelerle yakalanır ve tünekte parçalanır.",
    "ostrich": "Çoğunlukla bitkiler - ot, tohum, yaprak ve çiçekler - arada sırada böcek veya kertenkele; devekuşunun dişi yoktur ve yiyeceklerini öğütmek için küçük taşlar yutar.",
    "horse": "Gün boyu ot veya saman: bir at günlük vücut ağırlığının yaklaşık %2'sini yer, yani 500 kg'lık bir at için günde 10 kg saman; su her zaman hazır olmalıdır.",
    "greyhound": "Tamamlayıcı köpek maması ve boyutunun gösterdiğinden daha az: yaklaşık 30 kg'lık emekli bir yarışçı, günde iki öğüne bölünmüş 400 ila 500 g mama yer.",
    "bee": "Nektar ve polen: yetişkinler nektarla beslenir, larvalar ise polen ve balla. Bir koloni bir yılda 20 ila 30 kg polen toplayabilir.",
    "ant": "Hemen hemen her şey - diğer böcekler, tohumlar, nektar ve yaprak bitlerinin ballı çiği. Bazı karıncalar bunlar için yaprak bitlerini çiftleştirir, bazıları ise yapraklarda mantar yetiştirir.",
    "cow": "Ot ve saman, hem de çok miktarda: bir süt ineği günde yaklaşık 20 kg kuru madde yer, bu da neredeyse bir saman balyasına denk gelir ve 60 ila 100 litre su içer.",
    "sheep": "Çoğunlukla ot, artı içindeki yonca ve yabani otlar: bir koyun günde yaklaşık 2 kg kuru madde yer ve zamanının 8 ila 10 saatini otlayarak geçirir.",
    "pig": "Omnivor olmanın anlamı olan hemen her şey: bir domuz günde 2 ila 3 kg yem yer ve kazmak için tasarlanmış burnuyla kurtçuklar, kökler ve düşmüş meyveler arar. Terleyemediği için soğumak için çamura yatar. İngiltere'de mutfak artıkları ve herhangi bir etin domuzlara yedirilmesi yasaktır, domuz hummasını uzak tutan kural budur. Aynı hayvan olan yabani domuzlar ise çok daha geniş bir alanda kökler, meşe palamudu, kurtçuklar ve leşlerle beslenir.",
    "chicken": "Temel olarak yumurta piliçleri peleti veya karma yem, tavuk başına günde yaklaşık 120 g, artı otlar, yabani otlar, böcekler ve sebze artıkları; kum ve ezilmiş istiridye kabuğu yumurta kabuklarını sert tutar. Ekmek ve mısır yemden ziyade ödül niteliğindedir; avokado, narenciye kabuğu, tuz ve küflü her şey onlar için uygun değildir.",
    "goat": "Önce çalılar, ot değil: böğürtlenler, çitler, yapraklar, kabuklar, yabani otlar ve deve dikeni, ardından saman - günde yaklaşık 2 kg saman artı bir mineral yalama taşı ve su. Keçilerin sindirim sistemi lifler içindir, bu yüzden zengin otlar veya çok fazla tahıl onları hasta eder ve fırsat bulursa bahçeyi çit hattına kadar sıyırır.",
    "pony": "Ot ve saman, ve insanların sandığından daha azı: 300 kg'lık bir poninin günde yaklaşık 6 kg kuru samana, artı su ve tuz yalama taşına ihtiyacı vardır ve iyi ottaki yerli bir poninin başka hiçbir şeye ihtiyacı yoktur - bu yüzden baharda lamine olan poni, fazla kilo almış olandır. Ağır yemler otlayan değil, çalışan poniler içindir.",
    "donkey": "Saman ve kuru ot, ve aynı boydaki bir poniden daha azı: eşeklerin daha yavaş bir sindirim sistemi vardır ve iyi otta kolayca kilo alırlar, bu yüzden onları beslemekten ziyade kaba saman ve çıplak bir mera ile zayıf tutmak önemlidir.",
    "lizard": "Hemen hemen hepsine böcekler - cekirgeler, çekirgeler ve un kurdu, üzerine kalsiyum tozu serpilmiş haldeler - yeşil olanlar ise yapraklar ve sebzelerle beslenir. Sindirebilmeleri için doğru ısıya ihtiyaç duyarlar, bu yüzden lamba yemek kadar önemlidir.",
    "polar bear": "Foklar, özellikle halkalı foklar: bir kutup ayısı nefes deliğinde bekler ve fok yüzeye çıktığında onu yakalar, ardından önce yağ tabakasını yer. Öğünler arasında günler geçirebilir ve buz kütleleri arasında uzun mesafeler yüzer.",
}

# Bazı hayvanlar aynı zamanda akşam yemeğidir.
EATS_ITSELF = {
    "chicken": ("yemek için uygun", "güvenli", "hala uygun", "onu yemek", "yenebilir", "yiyebilir miyim", "pembe",
                "çiğ", "pişmiş", "az pişmiş", "kuru", "dışarıda kalmış", "tarihi geçmiş", "son tüketim",
                "buzdolabında", "dondurucuda", "fırında", "ne kadar süre", "kaç kişi",
                "bütün", "kızarmış", "tarif", "pişirmek", "pişirme", "but", "butlar", "göğüs",
                "göğüsler", "kanat", "kanatlar", "nuget", "nugetler", "et suyu", "çorba", "kemik", "kemikler",
                "sos", "sandviç", "köri", "turta", "kalori", "protein", "çözündürmek", "akşam yemeği",
                "çay saati", "pazar yemeği", "beslemek", "köpeğim", "kedim"),
    "hen": ("yemek için uygun", "güvenli", "hala uygun", "yemek için", "pembe", "çiğ", "pişmiş", "kızarmış",
             "kaç kişi", "bütün", "fırında", "ne kadar süre", "kaç yumurta", "yumurtlama",
             "yumurtlamayı bıraktı", "yumurtlamıyor", "kuluçkada", "hasta", "rahatsız", "iyi değil", "yemek yemiyor"),
    "pig": ("domuz eti", "pastırma", "jambon", "füme", "sosis", "sosisler", "pirzola", "pirzolalar", "karın",
             "çıtırtı", "kızarmış", "fırında", "ne kadar süre", "yemek için uygun", "güvenli", "pembe"),
    "goat": ("süt", "peynir", "köri", "fırında", "ne kadar süre", "yemek için uygun", "güvenli",
              "sabır taşım taştı", "günah keçisi", "keçi sakalı"),
    "pony": ("binmek", "binmek", "pansiyon", "takti", "eyer", "ne kadar uzun", "boy", "nal",
              "yarış", "yarışçılık", "bahis", "iddaa"),
}

# Beslenmesi hakkındaki soruları ayırt eden kelimeler.
EAT_CUES = ("yer", "yiyor", "yemiş", "yemek", "gıdası", "diyeti", "beslendi", "beslemek", "besleme",
             "avlar", "avlıyor", "avlanma", "avı")

EAT_ASK = ("ne", "nasıl", "midir", "mudur", "mu", "mü", "yapmalı", "hangi", "isterim", "öyle mi", "söyler misin", "merak ediyorum")

DIET_ASK = ("ne", "nasıl", "yapmalı", "midi", "mudi", "mi", "mü", "hangi", "herhangi",
             "midir", "mudur", "en iyi", "iyi", "beslemek", "asla", "değil")
DIET_AVOID = ("çöp", "çöp kutusu", "çöp torbası", "pislik", "devirmek", "çarpmak",
               "kurtulmak", "uzak tutmak", "yaklaşmasını önlemek", "girmesini engellemek", "durdurmak", "kovmak",
               "tuzak", "tuzaklar", "zehir", "vurmak", "avlamak", "lisans", "koruma altında",
               "çimen", "çimendeki delikler", "kazma", "kazmış", "yuva", "yuvalar", "tavan arasında", "çatı katında",
               "çatıda", "kulübede", "evimde", "mutfakta", "dışkı", "fare var",
               "sıçan var", "farelerimiz var", "sıçanlarımız var", "nasıl yaparım", "nasıl kurtulurum")

EAT_AVOID = DIET_AVOID + ("köpeğim", "kedim", "yavru köpeğim", "yavru kedim", "tavşanım", "kobayım",
                           "hamsterım", "atım", "ponim", "kaplumbağam", "yılanım",
                           "beardiem", "yavru köpek", "yavru kedi", "ne kadar", "ne sıklıkla",
                           "kaç kez", "porsiyon", "porsiyon boyutu", "gram", "günlük gıda",
                           "yemek için güvenli", "dışarıda kaldı", "artan", "artıklar", "yeniden ısıtmak",
                           "son tüketim", "bozulmuş", "tarihi geçmiş", "hala uygun")


DIETS = (
    (("tilki", "tilkiler"), DIET_CUES,
     "Hemen hemen her şeyi ve çoğunlukla dışarıda bıraktığımız şeyleri yer: çimlerdeki solucanlar, böcekler, sümüklüböcekler "
     "ve kurtçuklar, küçük kemirgenler, kuşlar ve yumurtaları, meyveler ve meyveler, ve her türlü gıda atığı - bu yüzden "
     "dışarıda bırakılan bir çöp torbası aynı öğündür ve ulaşması daha kolaydır. Kedi bu listede yoktur: yetişkin bir "
     "kedi kendi başının çaresine bakabilir ve bir tilki geri çekilir."),
    (("porsuk", "porsuklar"), DIET_CUES,
     "Çoğunluğu toprak solucanlarıdır: bir porsuk bir gecede yüzden fazla solucan yiyebilir, bu yüzden küçük konik deliklerle "
     "dolu bir çimenlik bir haşere değil, porsuk işidir. Geri kalanı böcekler ve kurtçuklar, sümüklüböcekler, kökler, "
     "düşmüş meyveler ve ara sıra yumurtalar veya civcivlerdir, artı bir çöp torbasının sunduğu her şey."),
    (("sincap", "sincaplar", "gri sincap", "gri sincaplar"), DIET_CUES,
     "Öncelikle tohumlar ve kuruyemişler - meşe palamudu, fındık, kayın tohumu, ayçiçeği tohumları - ardından mantarlar, "
     "tomurcuklar, filizler ve meyveler; bir kuş besleyici ise aynı yiyeceğin daha kolay ulaşılan yeridir. Sonbaharda bir "
     "gri sincap binlerce fındığı tek tek gömer ve çoğunun nerede olduğunu hatırlar."),
    (("baykuş", "baykuşlar", "punlu baykuş", "peçeli baykuş", "peçeli baykuşlar", "punlu baykuşlar"), DIET_CUES,
     "Küçük memeliler: punlu bir baykuş fareler, tarla fareleri ve peltek farelerle beslenir, arada sırada küçük kuşlar, "
     "kurbağalar veya böcekler yer; peçeli bir baykuş ise neredeyse tamamen tarla fareleriyle beslenir. Avını bütün olarak "
     "yutar ve tüy ve kemikleri pelet şeklinde geri çıkarır, ki tüneklerin altında bulduğunuz şey budur."),
    (("geyik", "geyikler", "Roe geyiği", "muntjak", "dama geyiği"), DIET_CUES,
     "Otlar, yapraklar, filizler, tomurcuklar, sarmaşıklar ve böğürtlenler, ve sonbaharda meyveler - bir geyik otlamak yerine "
     "çitin yüksekliğindeki yaprakları yer, bu yüzden güller çizgi şeklinde sıyrılır ve elma ağacınızdaki tomurcuklar önce gider. "
     "Muntjak ayrıca mavi çan çiçekleri ve kuş yumurtalarını da yer."),
    (("fare", "fareler", "ev faresi", "ev fareleri", "tarla faresi", "tarla fareleri"), DIET_CUES,
     "Çoğunlukla tohumlar ve tahıllar, bu yüzden mutfak bir hazinedir: tahıllar, kırıntılar, kuruyemişler, çikolata, evcil "
     "hayvan maması ve arada sırada böcekler. Bir ev faresi günde sadece yaklaşık 3 g yer ve çok az su içer, bu yüzden "
     "küçük bir döküntü koca bir aileyi doyurur."),
    (("sıçan", "sıçanlar", "kahverengi sıçan", "kahverengi sıçanlar"), DIET_CUES,
     "Hemen hemen her şey, günde yaklaşık 25 ila 30 g, artı su: tahıl, meyve, artıklar, evcil hayvan maması, yumurtalar, hatta "
     "sabun ve mumlar. Bu çeşitlilik, sıçan yeminin zaten sevdikleri bir şeyle çalışmasının ve çöp kutusu ile kuş "
     "besleyicisinin ilk gittikleri iki yer olmasının sebebidir."),
    (("kurbağa", "kurbağalar", "kara kurbağası", "kara kurbağaları"), DIET_CUES,
     "Ağzına sığabilecek hareketli avlar: sümüklüböcekler, salyangozlar, solucanlar, böcekler, sinekler, örümcekler ve "
     "tırtıllar; yaklaşık saniyenin onda birinde yapışkan bir dille yakalanırlar. İribaşlar bunun yerine algler ve "
     "bitki maddeleriyle beslenir, bu yüzden içinde birkaç yaprak olan bir gölet onları doyurur."),
    (("yarasa", "yarasalar", "pipistrelle", "pipistrelleler"), DIET_CUES,
     "Uçuştayken ekolokasyon ile yakalanan böcekler: tek bir pipistrelle bir gecede yaklaşık 3.000 tatarcık ve sivrisinek "
     "yer, bu yüzden bahçenin üzerindeki yarasalar daha az ısırılma anlamına gelir. Tropiklerdeki meyve yarasaları "
     "meyve ve nektarla beslenir."),
    (("yılan", "yılanlar", "sulu yılan", "sulu yılanlar", "engerek", "engerekler"), DIET_CUES,
     "Tek seferde yutulan bütün avlar: sulu yılan kurbağaları, kara kurbağalarını, semenderleri, küçük balıkları, fareleri "
     "ve ara sıra kuş yumurtalarını yer; engerek ise tarla farelerini, fareleri, kertenkeleleri ve genç kuşları alır. "
     "Öğünler arasında günler veya haftalar geçirebilir, ardından sindirmek için sıcak bir yerde hareketsizce bekler."),
    (("martı", "martılar", "martı", "martılar", "gümüş martı", "gümüş martılar"), DIET_CUES,
     "Kazanamayacağı hiçbir şey yoktur: balıklar ve kabuklular, sürülmüş bir tarladaki solucanlar ve böcekler, diğer "
     "kuşların yumurtaları ve yavruları, patates kızartmaları ve çöp kutusunda ne varsa. Bir gümüş martı, kabuğu kırmak "
     "için bir otoparkın üzerine bırakır; bu bir taktiktir, arabalara olan ilgi değildir."),
    (("güvercin", "güvercinler", "güvercin", "güvercinler", "orman güvercini", "orman güvercinleri"),
     DIET_CUES,
     "Tohumlar ve tahıllar, ardından yapraklar, tomurcuklar, meyveler ve lahanagiller - bir orman güvercini lahana sırasını "
     "tamamen sıyırabilir - ve şehirdeki yabanileşmiş güvercinler artıklar ve ekmekle beslenir. Ekmek hiçbirleri için "
     "iyi değildir: bezelye, yulaf veya kuş yemi koymak daha iyidir."),
    (("ördek", "ördekler", "yeşilbaş", "yeşilbaşlar"), DIET_CUES,
     "Su bitkileri ve tohumları, tahıl, ot, böcekler, salyangozlar ve ara sıra küçük balıklar. Onlara ekmek vermeyi "
     "bırakmalısınız: ekmek ördeğin karnını doyurmadan şişirir ve suyu kirletir. Yulaf, bezelye, şeker mısır veya kuş "
     "yemi iş görür ve yerken suyun üzerinde yüzer."),
    (("balıkçıl", "balıkçıllar", "gri balıkçıl", "gri balıkçıllar"), DIET_CUES,
     "Öncelikle balıklar ve kurbağalar, ardından yılan balıkları, su fareleri, böcekler ve baharda ördek ve sutrakuşu "
     "yavruları. Balıkçıl, sığlıklarda hareketsiz durup saldırarak avlanır, bu yüzden bitkilendirilmiş kenarları ve derin "
     "suyu olan bir gölet, balıklara saklanacak bir yer verir."),
    (("kuğu", "kuğular", "dumb kuğu", "dumb kuğular"), DIET_CUES,
     "Dipten çekilen su bitkileri, artı otlar, tahıllar ve ara sıra böcekler veya salyangozlar. Ekmek yanlış yiyecektir: "
     "ihtiyaç duydukları pek çok şeyden yoksundur ve suyu kirletir, bu yüzden tahıl, yulaf veya ince kıyılmış yeşillikler "
     "daha iyi bir tekliftir."),
    (("kelebek", "kelebekler", "tırtıl", "tırtıllar"), DIET_CUES,
     "Tek bir ömürde iki farklı diyet: tırtıl yaprak yer ve her tür kendi bitkisini ister - tavuskuşu ve küçük kaplumbağa "
     "kelebeği için ısırgan otları, mavi kelebek için yetişkin ataşı, kükürt kelebeği için kızılcık çalısı - kelebek ise lavanta, "
     "budleja ve sedum gibi çiçeklerden nektar içer."),
    (("sığırcık", "sığırcıklar"), DIET_CUES,
     "Çimlerden ve gübreden gelen böcekler ve solucanlar, ardından meyveler, tohumlar ve artıklar; sonbaharda meyvelere ve "
     "meyve bahçelerine yönelirler, bu dönemde konaklamadan önce toplu uçuşlar gerçekleşir. Sığırcık ayrıca besleyiciden "
     "yağ topları ve mutfak artıkları da alır."),
    ((" kızılgerdan", "kızılgerdanlar"), DIET_CUES,
     "Yılın çoğunda böcekler, solucanlar, örümcekler ve tırtıllar, kışın toprak sertleştiğinde ise meyveler ve meyveler. "
     "Un kurdu, iç yağı ve birkaç kuru üzüm koymanın tam zamanıdır ve bir kızılgerdan birkaç hafta içinde bunları "
     "elden almaya başlayacaktır."),
    (("saksağan", "saksağanlar"), DIET_CUES,
     "Böcekler, leşler, tohumlar ve meyveler, artı baharda yumurtalar ve yuvadaki yavrular; bu yüzden küçük kuşlar bir "
     "saksağana topluca saldırır ve saksağanın yuva yaptığı bir bahçe birkaç haftaca sessizliğe bürünür. Ayrıca dışarıda "
     "bırakılan artıklar ve evcil hayvan mamalarını da alır."),
)

# Çiftlik ve hayvanat bahçesindeki hayvanlar.
FARM_DIETS = (
    (("at", "atlar", "poni", "poniler"), DIET_CUES,
     "Ot ve saman, günde yaklaşık vücut ağırlığının yüzde 2'si kadar kuru madde: 500 kg'lık bir at yaklaşık 10 kg saman "
     "artı su ve tuz yalama taşı tüketir ve yulaf veya arpa gibi ağır yemler diyetten ziyade çalışma içindir. Baharın "
     "bereketli otları, laminite yol açacak kadar şeker içerir, bu yüzden kilolu ponilere rasyon uygulanmalıdır.",
     ("yarış", "yarışçılık", "yarış atı", "bahis", "iddaa", "karşılıklı", "binmek", "pansiyon", "takti",
      "nal", "nallar", "boy", "ne kadar uzun")),
    (("inek", "inekler", "sığır", "düve", "düveler", "boğa", "boğalar"), DIET_CUES,
     "Toplu halde ot ve silaj: bir süt ineği günde 50 ila 60 kg taze ot veya silaj yer ve 60 ila 100 litre su içer. Rumen ve "
     "içindeki bakteriler otu parçalayan şeydir, bu yüzden biraz tahıl bir takviyedir, diyet değil. İngiltere'de çiftlik "
     "hayvanlarına mutfak artıkları vermek 2001'den beri yasaktır.",
     ("deli dana", "inek pisliği", "inek kaka", "süt", "sağmak", "mandıra", "inek zili",
      "dana eti", "bonfile", "bonfileler", "kıyma", "döş", "kızarmış", "fırında", "ne kadar süre",
      "yemek için uygun", "güvenli", "pembe", "protein", "kalori")),
    (("domuz", "domuzlar", "domuzcuk", "domuzcuklar", "anaç domuz", "erkek domuz"), DIET_CUES,
     "Omnivor olmanın anlamı olan hemen her şey: bir domuz günde 2 ila 3 kg yem yer ve kazmak için tasarlanmış burnuyla "
     "kurtçuklar, kökler ve düşmüş meyveler arar. Terleyemediği için soğumak için çamura yatar. İngiltere'de domuza mutfak "
     "artıkları ve herhangi bir et yedirmek yasaktır ve domuz hummasını uzak tutan kural budur.",
     ("kobay", "kobay fare", "kobay fareler", "kumbaralar", "kendini doyurmak", "kabarmak", "kobay-fare",
      "domuz eti", "pastırma", "jambon", "füme", "sosis", "sosisler", "pirzola", "pirzolalar", "karın",
      "çıtırtı", "kızarmış", "fırında", "ne kadar süre", "yemek için uygun", "güvenli", "pembe")),
    (("koyun", "dişi koyun", "dişi koyunlar", "kuzu", "kuzular"), DIET_CUES,
     "Ot, ve çoğunlukla ot: bir dişi koyun günde vücut ağırlığının yaklaşık yüzde 2'si kadar kuru madde yer, yani 1,5 ila 2 kg, "
     "artı bir mineral yalama taşı ve temiz su. Geç hamilelik daha fazlasını ister ve çok zengin bahar otları veya ani yem "
     "değişiklikleri ikiz kuzu hastalığına ve şişkinliğe neden olur, bu yüzden her değişiklik bir haftaya yayılır.",
     ("saymak", "saymak", "sayıldı", "koyun derisi", "yün", "çoban köpeği", "çoban köpeği", "bollard",
      "kara koyun", "kuzu", "kuzu pirzola", "kuzu pirzolalar", "kızarmış", "yemek için uygun", "güvenli",
      "pembe", "fırında", "ne kadar süre", "omuz", "bacaktan")),
    (("tavuk", "tavuklar", "horoz", "horozlar"), DIET_CUES,
     "Temel olarak yumurta piliçleri peleti veya karma yem, tavuk başına günde yaklaşık 120 g, artı otlar, yabani otlar, böcekler "
     "ve sebze artıkları; kum ve ezilmiş istiridye kabuğu yumurta kabuklarını sert tutar. Ekmek, makarna ve mısır ödüllerdir, "
     "avokado, narenciye kabuğu, tuz ve küflü her şey onlar için uygun değildir.",
     ("çiçek", "su çiçeği", "pişirmek", "pişmiş", "pişirme", "çiğ", "tarif", "kızarmış",
      "akşam yemeği", "but", "butlar", "göğüs", "göğüsler", "kanat", "kanatlar", "nuget", "nugetler",
      "et suyu", "çorba", "kemik", "kemikler", "sos", "sandviç", "köri", "turta",
      "yemek için uygun", "güvenli", "hala uygun", "onu yemek", "yenebilir", "yiyebilir miyim", "pembe", "kuru",
      "dışarıda kalmış", "tarihi geçmiş", "son tüketim", "buzdolabında", "dondurucuda", "fırında",
      "ne kadar süre", "kaç kişi", "bütün", "çay saati", "akşam yemeği", "pazar yemeği", "beslemek",
      "köpek", "kedi", "yavru köpek", "yavru kedi", "kalori", "protein", "çözündürmek")),
    (("keçi", "keçiler", "yavru keçi", "yavru keçiler", "bebek keçi", "bebek keçiler", "genç keçi",
      "genç keçiler", "erkek keçi", "dişi keçi"), DIET_CUES,
     "Önce çalılar, ot değil: böğürtlenler, çitler, yapraklar, kabuklar, yabani otlar ve deve dikeni, ardından saman - "
     "günde yaklaşık 2 kg saman artı bir mineral yalama taşı ve su. Keçiler lifler için mideye sahiptir, bu yüzden "
     "zengin otlar veya çok fazla tahıl onları hasta eder ve fırsat bulursa bahçeyi çit hattına kadar sıyırır.",
     ("sabır taşım taştı", "günah keçisi", "keçi sakalı", "çocuk partisi", "keçi körisi",
      "keçi peyniri", "keçi peyniri", "süt", "fırında", "ne kadar süre", "yemek için uygun")),
    (("aslan", "aslanlar", "dişi aslan", "dişi aslanlar"), DIET_CUES,
     "Et ve bolca et: bir aslan günde ortalama 5 ila 7 kg yer; zebra, gnu, manda ve daha küçük avlardan elde eder "
     "ve öldürmeler arasında birkaç gün geçirdikten sonra tek oturuşta 30 kg yiyebilir. Avın çoğunu dişiler yapar "
     "ve sürü leşi paylaşır.",
     ("aslan bar", "aslanlar kulübü", "yele", "kükremek", "kükreme", "dövme")),
    (("fil", "filler"), DIET_CUES,
     "Muazzam miktarda bitki: yetişkin bir fil günde 100 ila 150 kg ot, yaprak, ağaç kabuğu ve meyve yer ve 100 ila 200 "
     "litre su içer; bu yüzden günün 16 saatini beslenerek geçirir ve yemek bulmak için seyahat eder. Gübresi bir tohum "
     "bankasıdır ve açtığı yollar boyunca ormanlar büyür.",
     ("beyaz fil", "odadaki fil", "fildişi", "diş", "dişler", "hamile", "hamilelik")),
    (("zürafa", "zürafalar"), DIET_CUES,
     "Dört beş metre yukarıdaki akasya yaprakları: bir zürafa 45 cm'lik dili ve dikenler için yeterince dayanıklı dudakları "
     "ile günde 45 kg'a kadar yaprak yer ve yapraklar çok fazla su tuttuğu için sadece birkaç günde bir su içer. Suya "
     "ulaşmak için ön bacaklarını açar.",
     ("boyun", "ne kadar uzun", "boy", "uzun")),
)

# Merak soruları.
CURIOSITIES = (
    (("yarasa", "yarasalar"), ("kör", "körlük", "görmek", "görü", "görüş"),
     "Yarasalar kör değildir: loş ışıkta yaklaşık bir kedi kadar iyi görürler. Onları özel yapan şey ekolokasyondur; "
     "insan kulağının duyamayacağı kadar yüksek çığlıklar atarlar, bu sesler geri döner ve karanlıkta nesnelerin nerede "
     "olduğunu söyler."),
    (("zebra", "zebralar"), ("çizgi", "çizgiler", "çizgili"),
     "Kimse kesin olarak bilmiyor ama en iyi kanıtlar kamuflajdan ziyade sineklere ve ısıya işaret ediyor: çizgiler "
     "ısıran sinekleri şaşırtıyor ve hayvanın ısı kaybetmesine yardımcı oluyor görünüyor; ayrıca her zebranın deseni "
     "bir parmak izi kadar benzersizdir."),
    (("penguen", "penguenler"), ("kuzey kutbu", "arktika", "güney kutbu", "antarktika", "nerede",
                                "penguenler nerede yaşar", "hangi kutup"),
     "Penguenler dünyanın güney yarımküresinde yaşarlar: Antarktika, Güney Amerika, Afrika, Avustralya ve Yeni Zelanda "
     "kıyıları. Kuzey Kutbu'nda hiç penguen yoktur; oradaki kuşlar penguen olmayan puffinlerdir."),
    (("penguen", "penguenler"), ("nefesini tutmak", "nefesini tutar", "nefes", "dalmak", "dalış",
                               "derin", "yüzmek", "yüzme"),
     "Bir imparator penguen nefesini yaklaşık 20 dakika tutabilir ve 500 metrenin altına dalabilir; çoğu dalış bir ila "
     "beş dakika sürer ve 100 metreden daha sığdır."),
    (("penguen", "penguenler"), ("sıcak", "soğuk", "donmak", "hayatta kalmak", "kümelenmek", "kümelenmeler"),
     "Dört şey: bir yağ tabakası, suyun cilde asla ulaşamadığı kadar sıkı paketlenmiş tüyler, kanı sıcak tutan ısı değişimli "
     "ayaklar ve yüzgeçler ve kümelenme. Kümelenmede her kuş sırayla dondurucu dış kısımda yer alır."),
    (("karınca", "karıncalar"), ("kış", "soğuk", "hayatta kalmak", "hayatta kalır", "kış uykusu", "kış uykusuna yatmak"),
     "Yavaşlarlar ve derine inerler: bir koloni yuvanın donmayan en düşük kısmına taşınır, birbirine kümelenir ve depolanmış "
     "yiyeceklerle beslenir, kraliçe ise merkezdedir. Tam anlamıyla kış uykusuna yatmazlar, sadece hava ısınana kadar "
     "hareketsiz kalırlar."),
    (("karınca", "karıncalar"), ("güçlü", "daha güçlü", "güç", "taşımak", "kaldırmak", "ne kadar taşıyabilir"),
     "Bir karınca kendi vücut ağırlığının 10 ila 50 katını taşır ve pürüzsüz yüzeyleri kavrayan ayaklarla tutunur, "
     "bu yüzden bir karınca koca bir cipsle yürüyüp gidebilir."),
    (("ahtapot", "ahtapotlar"), ("kalp", "kalpler", "kaç tane"),
     "Üç tane: ikisi kanı solungaçlara pompalar ve biri kanı vücudun geri kalanına pompalar. Kanları mavidir, çünkü oksijen "
     "taşımak için demir yerine bakır kullanırlar."),
    (("ahtapot", "ahtapotlar"), ("kol", "kollar", "bacak", "bacaklar", "kaç tane"),
     "Sekiz kol ve her birinde iki sıra vantuz bulunur, toplamda yaklaşık 2.000 vantuz vardır. Her biri dokunduğu şeyi "
     "tadabilir."),
    (("balık", "balıklar", "japon balığı"), ("nefes almak", "solunum", "solungaçlar", "su altında", "su altında",
                                       "oksijen", "oksijene ihtiyaç", "sudaki oksijen", "hava"),
     "Havadan değil, sudan oksijen alırlar: su ağızdan girer, solungaçların üzerinden geçer ve solungaçlar oksijeni çekip "
     "karbondioksiti geri verir."),
)

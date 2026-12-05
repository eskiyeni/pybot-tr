"""Bisikletler: İnsanların sıkça sorduğu günlük bakım işlemleri ve sesler.

Bu alan Yanıtlar (answers) sistemi tarafından yönetilir. Girdiler, kelime seçiminden ziyade 
parça ve probleme (patlak lastik, zincir atlaması, sürtünen frenler) göre anahtarlanmıştır; 
böylece "bisiklet lastiğim sürekli iniyor" ve "patlağı nasıl onarırım" soruları aynı bilgiye ulaşır.

Neden ayrı bir alan: Bisiklet bir otomobil değildir. Otomobil lastiklerinin yasal diş derinliği sınırı 
vardır ancak bisiklette yoktur; otomobildeki zincir bir triger kayışıdır, basınç değerleri ise on kat 
farklıdır. Bu nedenle cars.py, NOT_BIKE filtresiyle iki tekerleklileri dışarıda bırakır ve bu tablo 
onları yanıtlar. Motosikletler kapsam dışıdır: Motosiklet; aküsü, zincir aktarması ve ehliyet gereksinimi 
olan bir motorlu taşıttır ve otomobil yanıtları ona bu tablodan daha yakındır.
"""
import re

from .lookup import entry as _entry

# Bisikletle ilgili satırlar araba konusuna da ulaşır ("bisiklet frenlerim sürtüyor" bir fren sorusudur),
# bu nedenle bu alan hem araba hem de ev-ve-kendin-yap (home-and-diy) ve fitness konularını yanıtlar.
ANSWERS = ("cars", "home-and-diy", "fitness")

# Herhangi bir yanıtın devreye girmesi için satırda mutlaka bir bisiklet ifadesi geçmelidir.
# Araba lastiği ve bisiklet lastiğinin ikisi de "sürekli iner"; frenler her ikisinde de "gıcırdar".
# Filtreleme olmazsa "lastik basıncını ne sıklıkla kontrol etmeliyim" sorusuna otomobil yerine 
# bisiklet rakamı verilebilir. Parça isimleri ortak olduğu için "iki tekerlekli" vurgusu şarttır.
_IS_A_BIKE = ("bisiklet", "bisikletler", "bisikletçilik", "bisikletçi", "bisikletçiler", 
               "sürmek", "sürüş", "e-bisiklet", "elektrikli bisiklet", "iki teker",
               # Kelime geçmese bile sadece bisiklette bulunan parçalar
               "gidon", "gidonlar", "aynakol", "pedallar", "sele", "heybe", "heybeler",
               # Gidon çeşitleri (bunlar sorulduğunda genellikle "bisiklet" kelimesi kullanılmaz)
               "drop gidon", "düz gidon", "riser gidon", "gidon uçları", "aero bar", "koç boynuzu gidon",
               "üst boru", "zincir dişlisi", "aktarıcı",
               # Sadece bisiklette olan diğer parçalar
               "iç lastik", "iç lastikler", "tubeless", "mandallı sistem", "bisiklet askısı",
               # "Zincirim paslandı" cümlesi bisiklet kelimesini içermeyebilir; günlük konuşmada 
               # "zincir" dendiğinde bisiklet anlaşılır. Aşağıdaki filtreler diğer zincir türlerini eler.
               "zincir", "zincirler")

# Lastik, iç lastik veya zincir değil, fakat satırda "indi" veya "patladı" diyor: 
# Aküsü inen (biten) bir şey motor veya telefondur; çalışmayan ışık ampuldür.
# "Bisiklet aküm sürekli bitiyor" ifadesi, filtreleme olmazsa patlak lastik yanıtına gider.
# Batarya girişi zaten aşağıda mevcut olduğundan, sadece lastik girdileri bunları reddeder.
# "Charge" (şarj/ücret) kelimesine dikkat: Bisikletçinin aldığı ücret (money) ile pil şarjı karıştırılmamalıdır.
_NOT_A_TYRE = ("batarya", "pil", "şarj", "şarj etmek", "şarj cihazı", "motor", "ekran",
               "telefon", "laptop", "ışık", "aydınlatma", "lamba", "far", "dinamo")
_NOT_A_TYRE_PRICE = tuple(word for word in _NOT_A_TYRE
                          if word not in ("şarj", "şarj etmek", "şarj cihazı"))

# Her yanıt bisikletle ilgilidir, bu yüzden araba, panelvan veya motosiklet satırları geçilir.
# Debriyaj, muayene veya diş derinliği zincir ve patlakla ilgili değildir.
# Yaralanmalar ilk yardım sorusudur; beden ölçüsü ve taşıma kapasitesi ise satın alma/montajla ilgilidir.
_A_HURT_PART = ("incinmiş", "acıyor", "acıyan", "yaralanmış", "sıyrık", "sıyrılmış", "çizilmiş",
                "kanama", "kanıyor")

_NOT_A_BIKE = ("araba", "otomobil", "arabalar", "panelvan", "motosiklet", "motor", "moped", "scooter", 
               "kamyon", "tır", "motor", "muayene", "debriyaj", "şanzıman", "dizel", "benzin", "km/s",
               "diş derinliği", "hız göstergesi", "ön cam", "panel", "garaj",
               # Çocuk scooter'ı, kaykay ve market arabasının da tekerleği vardır
               "kaykay", "çocuk scooter", "market arabası", "tekerlekli sandalye", "bebek arabası", "puset",
               # Diğer zincirler: testere, kapı, bahçe kapısı ve takılar
               "zincirli testere", "kapı zinciri", "güvenlik zinciri", "bahçe zinciri",
               "kolye", "kolyeler", "bileklik", "bileklikler", "mücevher", "takı",
               # Metal vurgusu, isim verilmese bile takı olduğunu gösterir: "gümüş zinciri nasıl temizlerim"
               "altın", "gümüş", "kolye ucu", "küpe", "bilezik", "broş",
               "cep saati zinciri", "makam zinciri", "besin zinciri", "zincirleme reaksiyon",
               # Ve diğer döngüler (cycles): yıkama, sıkma ve eko döngüleri makinelere aittir.
               "bulaşık makinesi", "çamaşır makinesi", "kurutma makinesi", "buzdolabı",
               "dondurucu", "fırın", "ocak", "mikrodalga", "su ısıtıcısı", "ekmek kızartma makinesi",
               "yıkama döngüsü", "sıkma döngüsü", "eko döngü", "kurutma döngüsü", "döngü başına")

# Elektrikli bisiklet, motorlu bir taşıttan ziyade motorlu bir bisiklettir.
_IS_AN_EBIKE = ("e-bisiklet", "elektrikli bisiklet", "elektrikli bisikletler", "pedal desteği", 
                "pedal destekli", "elektrikli cycle")

# Moped, scooter ve motosiklet motorlu taşıtlardır: Ehliyet, sigorta ve hız sınırı araba kategorisinin konusudur.
_NOT_AN_EBIKE = ("moped", "//mopeds", "motosiklet", "motor", "dört teker", "quad", "panelvan", "kamyon", "tır",
                 "motor", "debriyaj", "şanzıman", "dizel", "muayene")

# Bisiklette çocuk taşımak sele veya römorkla ilgilidir, çocuğun bisiklet boyutuyla değil.
# Çocuk koltuğu kadroya sabitlenir; buna karşın iç bacak boyu ölçüsü buradaki hiçbirine uymaz.
_CARRYING = ("çocuk koltuğu", "çocuk koltuğu", "bisiklet çocuk koltuğu", "bisiklet koltuğu",
             "çocuk için koltuk", "yürümeye başlayanlar için koltuk", "taşıyıcı", "bisiklet taşıyıcı",
             "çocuk taşıyıcı", "römork", "bisiklet römorku", "arkasında", "bisikletimin arkasında",
             "çocuk taşımak", "çocuğumu taşımak", "çocuğu taşımak", "ikiz taşımak",
             "çocuk taşıma", "çocukları taşıma", "ikisini taşıma",
             "yürümeye başlayan çocuğu taşıma", "çocuğumu götürmek", "çocukları götürmek",
             "bir çocuğu götürmek",
             # Bir ebeveynin kullandığı ifadeler: Burada "koltuk" demesine gerek yoktur.
             "bisiklette çocuk", "bisikletimde çocuk", "bisiklette çocuklar", "bisikletimde çocuklar",
             "bisiklette çocuk", "bisikletlerde çocuklar", "bisikletimde yürümeye başlayan çocuk",
             "bisiklette bebek", "bisikletimde bebek", "arkada binmek",
             "bisikletle gitmek", "bisikletimle gitmek", "bisiklete binmek", "bisikletin arkasında")


def _bike(needs):
    """Problemin kendi kelimeleri. Bisikletin kendisi girişin `ask` kısmıdır."""
    return tuple(needs)


_BIKE_PACK_FAULT = (
    "Sürekli biten bir batarya ya yıpranmıştır ya da yanlış şarj ediliyordur: Bir e-bisiklet pili "
    "yaklaşık 300 ila 500 tam şarj için uygundur. Dört veya beş yıldır aktif olarak kullanılan bir "
    "bisikletin menzili, pil tamamen bozulmadan önce azalır. Pilini oda sıcaklığında, evin içinde şarj edin, "
    "kısa gezilerde şarj seviyesini %20 ile %80 arasında tutun ve kışın tamamen boşaltmak yerine "
    "yüzde elli dolulukta saklayın. Donmuş bir bataryayı şarj cihazının başlatmaması normaldir - pilin bir "
    "saat ısınmasını bekleyin - ancak birkaç dakika sonra kapanan bir şarj cihazı genellikle bataryayı değil, "
    "şarj cihazının kendisini işaret eder.")
_BIKE_PACK_PRICE = ("Yeni bir e-bisiklet bataryası genellikle markasına ve kapasitesine göre oldukça maliyetlidir; "
                    "kaliteli markalarda fiyatlar artar ve bazen toplam bisiklet maliyetinin yarısına yaklaşabilir. "
                    "Bataryayı uzman bir serviste revize ettirmek (hücre değişimi) daha ucuz bir alternatif olabilir.")
_BIKE_PACK_RANGE = ("Menzil yaklaşık olarak her 10Wh başına 1,6 km'dir. Dolayısıyla 400Wh'lik bir batarya, "
                    "karışık destek moduyla yaklaşık 48 ila 64 km, engebeli arazilerde ise 32 km yol gidebilir.")
_BIKE_PACK_LIFE = ("Bir batarya yaklaşık 300 ila 500 tam şarj için uygundur, bu da çoğu sürücü için 3 ila 5 yıl "
                   "demektir; menzil yaklaşık beşte bir oranında düştüğünde batarya yıpranmış sayılır.")
_BIKE_PACK_CARE = ("Pilini kulübede değil evin içinde şarj edin, aylarca bekleyecekse yarı dolu ile tam dolu "
                    "arasında tutun ve bisikletle birlikte gelen orijinal şarj cihazını kullanın: Pazaryeri "
                    "satıcılarından alınan ucuz ve aynı voltajdaki cihazlar yangın riski oluşturur.")

# Fiyat, menzil veya kullanım ömrü soran kelimeler. Bunun dışındaki batarya soruları (şarj olmaması, menzil kaybı)
# bir kusur veya bakım sorusudur ve hata paragrafı bunları yanıtlar.
_PRICE_ASK = ("maliyet", "fiyat", "ne kadar", "en ucuz", "değer mi", "yeni batarya", "değiştirmek",
              "yedek", "revizyon")
_RANGE_ASK = ("ne kadar uzağa", "menzil", "kilometre", "mesafe", "bir şarjla ne kadar", "kaç kilometre")
_LIFE_ASK = ("ne kadar süre", "ömür", "dayanmak", "dayanır", "yıllar", "kaç şarj")


def _bike_battery(memory, understood):
    """Kullanıcının istediği yanıt tipine göre (fiyat, menzil, ömür veya hata çözümü) yanıt döner."""
    clean = (understood.get("clean") or "").lower()
    if any(word in clean for word in _PRICE_ASK):
        return " ".join((_BIKE_PACK_PRICE, _BIKE_PACK_RANGE, _BIKE_PACK_CARE))
    if any(word in clean for word in _RANGE_ASK):
        return " ".join((_BIKE_PACK_RANGE, _BIKE_PACK_LIFE, _BIKE_PACK_PRICE))
    if any(word in clean for word in _LIFE_ASK):
        return " ".join((_BIKE_PACK_LIFE, _BIKE_PACK_PRICE, _BIKE_PACK_CARE))
    return _BIKE_PACK_FAULT


def _bike_battery_earlier(memory, understood):
    """Takip soruları için aynı yanıtlar, ancak sohbet hâlâ bisikletle ilgili olduğu sürece."""
    said = [str((understood or {}).get("clean") or "")]
    for one in (memory or {}).get("turns") or []:
        if isinstance(one, dict):
            said.append(str(one.get("user") or ""))
    said = " ".join(said).lower()
    if not any(word in said for word in _IS_A_BIKE):
        return ""
    return _bike_battery(memory, understood)


# Ne giyileceğine dair yanıtlar. Sıcak günler için özel bir versiyonu vardır.
_BIKE_WEAR_ANY = (
    "Terleyebileceğiniz kıyafetler giyin ve iş yerinde üzerinizi değiştirin: Nefes alabilen sıradan bir üst, "
    "pedal çevirebileceğiniz rahat pantolonlar veya şortlar ve yağmur için cebe giren ince bir yağmurluk yeterlidir. "
    "Düz spor ayakkabılar şehir içi ulaşım için uygundur; kilitli pedallar veya pedli şortlar başlangıç için şart değildir. "
    "Soğuk havalarda kalın bir palto yerine eldiven, kask altına ince bir bere ve rüzgar kesici bir katman daha etkilidir. "
    "Parlak renkli bir üst ve arka ışık, alabileceğiniz her türlü ekipmandan daha önemlidir.")
_BIKE_WEAR_HOT = (
    "Mümkün olduğunca hafif giyinin ve geri kalanını yanınızda taşıyın: Hafif, nefes alan bir üst, şort veya ince "
    "pantolon ve kask altına bir şapka veya buff. Güneş gözlüğü, ensenize ve dizlerinize güneş kremi sürün ve "
    "kadroya bir matara takın. Sırt çantası sırtınızı terlettiği için yazın heybe veya gidon çantası kullanmak "
    "çok daha rahattır; cepte taşıyacağınız ince uzun kollu bir üst, dönüş yolunda güneş yanıklarından sizi korur.")
_HOT_WEATHER = ("yaz", "sıcak", "ılık", "sıcak hava dalgası", "güneşli", "güneş",
                "kavurucu", "nemli")
_HOT_WEATHER_RE = re.compile(r"\b(?:" + "|".join(_HOT_WEATHER) + r")\b")


def _bike_wear(memory, understood):
    """Günün kıyafetleri: Satırda sıcak havayla ilgili bir vurgu varsa sıcak versiyonunu, yoksa genel olanı döner."""
    clean = (understood.get("clean") or "").lower()
    if _HOT_WEATHER_RE.search(clean):
        return _BIKE_WEAR_HOT
    return _BIKE_WEAR_ANY


# Servis işlemleri, fiyatları ve sıklığı. İki farklı satır kullanılır çünkü sorulan şeye göre 
# (fiyat mı, ne zaman mı) yanıtın ilk cümlesi değişmelidir.
BIKE_SERVICE = (
    "Temel bir servis (rulmanlar, vitesler, frenler ve jant ayarları) genellikle uygun bir ücretle yapılır; "
    "tam bir sökme ve yeniden toplama işlemi ise daha maliyetlidir. Genelde yılda bir kez servis önerilir, "
    "ancak yağmurlu havada sürüyorsanız veya çok yüksek kilometrelere çıktıysanız bu süre kısalmalıdır. "
    "Vitesler atlamaya başladığında veya frenler süngerimsi hissettirdiğinde servis zamanı gelmiş demektir. "
    "Zinciri, rubleyi, fren pabuçlarını ve lastikleri kendiniz kontrol edin ve rezervasyon yapmadan önce "
    "fiyata nelerin dahil olduğunu sorun.")
BIKE_SERVICE_WHEN = (
    "Genellikle yılda bir kez servis yapılması önerilir, ancak yağmurlu havalarda sürüyorsanız veya yıllık "
    "kilometreniz çok yüksekse daha sık yaptırmalısınız: Temel bir servis rulmanları, vitesleri, frenleri ve "
    "jant ayarlarını kapsar. Zincir kontrol aleti ve cetvel kullanarak zinciri, rubleyi, fren pabuçlarını ve "
    "lastikleri kendiniz kontrol edin ve randevu almadan önce hizmet kapsamını öğrenin.")

# Servisin adı geçtiğinde tetiklenecek kelimeler.
_BIKE_SERVICE_SAID = ("servis", "bakım", "ayar", "revizyon", "ustaya götürmek", "bisikletçi", "kontrol ettirmek",
                      # Yıllardır bekleyen bisikletler için kullanılan ifadeler.
                      "bekliyor", "beklemiş", "yıllardır yatıyor", "yıllardır bekliyor", "kullanılmamış", 
                      "bekletilmiş", "yollara döndürmek", "depodan çıkarmak", "garaja kaldırmış",
                      "depoda yıllarca kalmış", "garajda yıllarca kalmış")

# Frekans soruları.
_BIKE_SERVICE_WHEN_SAID = ("ne sıklıkla", "ne kadar düzenli", "ne zaman", "ihtiyacım var mı", "vakti geldi mi", 
                           "yılda kaç kez", "yıllık", "her yıl", "seneye bir")

# Fiyat ve kapsam soruları.
_BIKE_SERVICE_PRICE_SAID = ("maliyet", "ücret", "fiyat", "ne kadar", "değer mi", "dahil", "kapsıyor", "yapar mı", 
                            "nasıl", "kilometre", "yıllar",
                            # Bekleyen bisikletlerin durumunu düzeltmek için sorulanlar.
                            "ne yaptırmalıyım", "ne yapılmalı", "yıllardır yatıyor", "yollara döndürmek")

_BIKE_SERVICE_WHEN_BIAS = 4

# Kilitleme soruları servis değil, güvenlik konusudur.
_BIKE_SERVICE_AVOID = ("kilit", "kilitlemek", "kilitli", "u-kilit", "zincir kilit",
                       "kablo kilit", "asma kilit", "güvenli", "çalınma", "hırsızlık", "dükkan önüne")


def _bike_fit(memory, understood):
    """Hangi gidonu seçmeli, mevcut gidon nasıl ayarlanmalı veya önce sele ayarı."""
    reading = understood or {}
    said = str(reading.get("clean") or reading.get("text") or "").lower()
    if not said:
        said = " ".join(str(one) for one in (reading.get("words") or ())).lower()
    words = set(str(one).lower() for one in (reading.get("words") or ()))
    names_bars = bool(words & _BAR_WORDS) or bool(_A_BAR_NAMED.search(said))
    names_seat = bool(words & _SEAT_WORDS)
    if names_bars and not names_seat:
        if _BAR_MOVE.search(said) and not _BAR_CHOICE.search(said):
            return MOVING_BARS
        return WHICH_BARS
    return SADDLE_FIRST


_BAR_WORDS = frozenset(("gidon", "gidonlar", "handlebars", "handlebar", "drop gidon", "düz gidon",
                        "riser gidon", "gidon uçları", "aero bar", "koç boynuzu gidon", "boğaz",
                        "erişim", "üstler", "hoods"))
_SEAT_WORDS = frozenset(("sele", "koltuk", "sele borusu", "sele yüksekliği", "seat post"))
_A_BAR_NAMED = re.compile(r"\bgidon(lar)?\b", re.I)
_BAR_CHOICE = re.compile(r"\b(?:veya|yerine|hangisi|daha iyi|en iyi|değer|konforlu|konfor|"
                         r"almak|satın almak|değiştirmek|swap|geçmek)\b")
_BAR_MOVE = re.compile(r"\b(?:çok\s+(?:alçak|yüksek|uzak|uzun|yakın|kısa)|alçak|yüksek|uzak|yükseltmek|"
                      r"indirmek|ayarlamak|hareket ettirmek|uyuşma|karıncalanma|ağrı|sızı)\b")

WHICH_BARS = (
    "Drop gidonlar elleriniz için üç veya dört farklı konum sunar, bu da onları uzun sürüşlerde daha "
    "konforlu kılar ve rüzgar direncini azaltır; düz gidonlar ise daha fazla kontrol sağlar ve trafik "
    "içinde daha iyi bir görüş sunar, bu yüzden şehir bisikletleri için doğru tercihtir. Eğer açık yollarda "
    "bir saat veya daha fazla sürüyorsanız, drop gidonlara alışmaya değer; eğer sürüşleriniz kısaysa veya "
    "trafikteyse, gidon uçları olan düz gidonlar daha kolay bir seçimdir. Genişlik de en az şekil kadar "
    "önemlidir: Yaklaşık omuz genişliğinizde olmalı, arazi sürüşleri için biraz daha geniş tercih edilmelidir.")

MOVING_BARS = (
    "Yükseklik gidon boğazı (stem) ile ayarlanır: Yan taraftaki iki civatayı gevşetin ve altındaki spacer "
    "pulları ekleyin veya çıkarın; bu, gidonu her seferinde 5 ila 10 mm hareket ettirir. Civataları tam "
    "sıkmadan önce gidonun özgürce döndüğünden emin olun. Gidon çok uzaktaysa daha kısa bir boğaz (10 veya "
    "20 mm daha kısa) veya daha az erişimli bir gidon tercih edin; çok alçaktaysa daha fazla spacer ekleyin. "
    "Boğazda yer kalmadıysa riser gidon veya dik açılı bir boğaz aynı işi görür. Ellerdeki uyuşma veya "
    "karıncalanma, gidonun çok uzak veya çok alçak olduğunu ya da selenin burnunun aşağı baktığını gösterebilir; "
    "bu durum uzun sürüşlerden önce düzeltilmelidir.")

SADDLE_FIRST = (
    "Önce sele yüksekliğini ayarlayın: Pedal en alt noktadayken topuğunuz pedalın üzerinde olduğunda bacağınız "
    "tam düz olmalıdır; böylece ayağınızın ön tarafı pedaldayken diziniz hafif kırık kalır. Çok alçak sele dizin "
    "ön kısmını ağrıtır, çok yüksek sele ise kalçayı sarsar ve diz arkasını incitir. Ardından seleyi, diziniz "
    "pedal milinin üzerine gelecek şekilde kaydırın. Ellerinizde veya boynunuzda oluşan ağrılar gidonun çok "
    "uzak olduğunu gösterir. El, ayak veya kasık bölgesindeki uyuşmalar ise asla görmezden gelinmemesi gereken "
    "durumlardır.")

ENTRIES = [
    # --- Patlak Lastik ---------------------------------------------------------
    _entry("bike-puncture",
           (("patlak", "patlaklar", "patlamış", "lastik patladı", "lastik indi", "lastik iniyor", "indi",
             "yavaş patlak", "iç lastik", "tube",
             "lastik değişimi", "lastiği değiştirmek", "yeni lastik",
             "tubeless", "levye", "lastik levyesi",
             "lastik", "lastikler", "tekerlek", "jant"),
            _bike(("tamir", "onar", "yama", "değiştir", "nasıl", "tekrar", "neden", "her",
                   "hafta", "gün", "iniyor", "lastik", "tekerlek",
                   "var", "sahibim", "oldu", "aldım", "bugün", "dün"))),
            "Tekerleği çıkarın, iki levye yardımıyla lastiğin bir yanını janttan ayırın, iç lastiği çekip "
            "çıkarın ve şişirip dinleyerek veya suya daldırarak deliği bulun. Yamayın veya yeni bir iç "
            "lastik takın; ardından lastiğin iç kısmını parmağınızla kontrol ederek deliğe neden olan diken "
            "veya cam parçalarını temizleyin, aksi takdirde yeni lastik de aynı yerden patlar. Sürekli inen "
            "lastiklerde genellikle delici cisim hala içeridedir veya iç lastik levye ile sıkışmıştır.",
            ask=_IS_A_BIKE, avoid=_NOT_A_BIKE + _NOT_A_TYRE, bias=2),

    # Lastik veya iç lastik fiyatı
    _entry("bike-puncture-price",
           (("patlak", "patlaklar", "patlamış", "lastik indi", "yavaş patlak", "iç lastik", "patlak tamiri", "yamama"),
            _bike(("ne kadar", "maliyet", "fiyat", "ücret", "ödeme", "harcamak", "değer mi", "pahalı", "ucuz", "mağaza"))),
            "Bir bisiklet mağazasında patlak tamiri genellikle uygun bir ücretle yapılır: Çoğu yer yeni bir "
            "iç lastik takar ve lastiği kontrol eder. Yama işlemi daha ucuzdur veya tüpü oradan aldıysanız ücretsiz "
            "yapılabilir. Kendiniz yaparsanız sadece iç lastik ve levye masrafınız olur. Sürekli tekrarlayan "
            "patlaklar genellikle lastikteki yabancı maddelerden kaynaklanır; ustalardan içini kontrol etmelerini "
            "isteyin. Kesik veya incelmiş bir lastiği değiştirmek en güvenlisidir.",
            ask=_IS_A_BIKE, avoid=_NOT_A_BIKE + _NOT_A_TYRE_PRICE, bias=2),
    _entry("bike-tyre-price",
           (("lastik", "lastikler", "iç lastik", "patlamaya dirençli", "yeni lastik"),
            _bike(("ne kadar", "maliyet", "fiyat", "pahalı", "ucuz", "en ucuz", "bütçe", "ödeme", "harcamak", "değer"))),
            "Kaliteli bir bisiklet lastiği ve iç lastiği belli bir maliyet tutar; mağazada montaj ücreti eklenir. "
            "Patlamaya dirençli modeller (Schwalbe Marathon veya Continental Gatorskin gibi) başlangıçta daha "
            "pahalı olsa da daha az patlak verdikleri için kendini amorti eder. Lastik yanağındaki boyutu "
            "not alın (örn. 700x25c veya 26x1.75) ve jant genişliğinize ve kullanım amacınıza uygun olanı seçin.",
            ask=_IS_A_BIKE, avoid=_NOT_A_BIKE + _NOT_A_TYRE, bias=2),
    _entry("bike-tyre-pressure",
           (("lastik basıncı", "ne kadar sert", "ne kadar hava", "lastikleri şişirmek",
             "basınç",
             "lastik şişirmek", "psi", "bar", "lastikler sert", "lastik yumuşak", "esnek"),
            _bike(("nasıl", "ne kadar", "meli", "malı", "lastik", "tekerlek", "basınç"))),
            "Lastiğin yan duvarında yazan basınç aralığına göre şişirin; ağır bir sürücüyseniz veya asfalt yolda "
            "sürüyorsanız üst sınıra yakın, hafifseniz veya ıslak çimende sürüyorsanız alt sınıra yakın basınç kullanın. "
            "Basıncı haftada bir kez bir pompa/ölçer ile kontrol edin çünkü lastikler zamanla hava kaybeder ve "
            "yumuşak lastikler 'pinch flat' denilen sıkışma patlaklarına neden olur. Lastiği başparmağınızla "
            "bastırdığınızda kolayca eziliyorsa hava basma vakti gelmiştir.",
            ask=_IS_A_BIKE, avoid=_NOT_A_BIKE, bias=2),

    # --- Zincir ve Vitesler -------------------------------------------
    _entry("bike-battery",
           (("batarya", "pil", "batarya bitti", "batarya iniyor",
             "bir şarj", "şarjda", "tek şarj", "şarj başına", "tam şarj", "şarj tutuyor", "şarj etmek", "şarj cihazı",
             "menzil", "motor", "destek", "güç"),
            _bike(("bitmiş", "iniyor", "sürekli iniyor", "ölüyor", "öldü", "şarj olmuyor",
                   "şarj tutmuyor", "menzil", "ne kadar uzağa",
                   "kaybediyor", "dayanmak", "batarya", "motor", "güç", "kış", "saklamak",
                   "bakım", "bakmak", "değiştirmek",
                   "maliyet", "fiyat", "ne kadar", "yeni batarya", "yedek"))),
            _bike_battery,
            ask=_IS_A_BIKE,
            avoid=_NOT_A_BIKE + ("patlak", "patlaklar", "patlamış", "lastik indi", "iç lastik", "lastik tamiri", "yama"),
            bias=2),

    _entry("bike-battery-follow-up",
           (("batarya", "pil", "yeni batarya"),
            ("maliyet", "fiyat", "ne kadar", "menzil", "kilometre", "ne kadar uzağa", "dayanmak", "ne kadar süre")),
            _bike_battery_earlier,
            avoid=_NOT_A_BIKE, bias=3),

    _entry("bike-chain-slip",
           (("zincir", "zincirler", "zincir atlıyor", "zincir kayması", "sürekli atlayan zincir",
             "zincir fırladı", "zincir koptu", "zincir kırık", "atlama",
             "atlar", "zıplama"),
            _bike(("atlıyor", "sürekli", "kayma", "zıplama", "vites", "vitesler", "çıktı", "koptu",
                   "kırık", "neden", "tamir", "değiştir", "nasıl", "zincir"))),
            "Yük altında atlayan bir zincir genellikle aşınmıştır ve arkadaki ruble de aynı şekilde aşınmış olabilir: "
            "Bir zincir ölçer ile kontrol ettiğinizde 11 vites için %0.5 (eskilerde %0.75) uzama görülüyorsa "
            "hemen değiştirin. Diğer bir neden ise tek bir sert halkadır; bu durumda pedal çevirdikçe her turda "
            "bir sarsıntı hissedersiniz - halkayı yanlara doğru esneterek açmayı deneyin. Ruble aşınmadan önce "
            "zinciri değiştirin; aşınmış dişlere takılan yeni zincir, eskisine göre daha kötü atlar.",
            ask=_IS_A_BIKE,
            avoid=_NOT_A_BIKE + ("pas", "paslanmış", "paslı halkalar", "sıkışmış", "donmuş"),
            bias=2),

    _entry("bike-chain-clean",
           (("zincir", "zincirler", "zincir yağı", "yağlayıcı", "gıcırdayan zincir", "gıcırtı",
             "gürültülü zincir", "paslı zincir", "zincir sesi",
             "pas", "paslanmış", "pas temizleme", "paslı halkalar", "sıkışmış zincir"),
            _bike(("temizle", "temizlik", "arındır", "yağla", "yağlamak", "yağ", "gıcırtı",
                   "gürültü", "pas", "paslanma", "temizle", "kurtul", "kuru", "nasıl", "ne sıklıkla",
                   "meli", "malı", "zincir"))),
            "Zinciri bir bezle silin, her halkaya bir damla zincir yağı damlatın, pedalları birkaç kez çevirin "
            "ve dışarıda kalan fazla yağı bezle alın. Kuru havalarda birkaç sürüşte bir, ıslak sürüşlerden sonra "
            "ise her seferinde yapın; gıcırtı zincirin kuru olduğunu, kuru zincir ise viteslerin hızla aşınacağını "
            "gösterir. Genel amaçlı makine yağlarından veya solvent ağırlıklı spreylerden kaçının: Bunlar pisliği "
            "toplar ve siyah bir macun oluşturur.",
            ask=_IS_A_BIKE, avoid=_NOT_A_BIKE, bias=2),

    _entry("bike-gears",
           (("vitesler", "vites", "aktarıcı", "geçiş", "vites değiştirme", "aynakol", "ruble",
             "arka aktarıcı", "indeksleme",
             ),
            _bike(("geçmiyor", "geçmiyor", "atlıyor", "kayıyor", "sürtüyor",
                   "takılıyor",
                   "takıldı", "sıkıştı", "donmuş", "sert", "gıcırdama", "değiştirme",
                   "gürültülü", "ayar", "tamir", "indeks", "nasıl", "vites", "vitesler",
                   "girmiyor", "en düşük", "en yüksek", "en hafif vites",
                   "en ağır vites", "yokuş yukarı", "yokuş", "yokuşlar", "daha kolay"))),
            "Pedal çevirirken vites kablosundaki ayar vidasını (barrel adjuster) her seferinde çeyrek tur çevirin: "
            "Bir yön, vitesin rubleye yavaş çıktığı durumları düzeltir; diğer yön ise vitesin fazla atladığı durumu çözer. "
            "Eğer bu işe yaramazsa kablo uzamış veya sıkışmış olabilir ya da aktarıcının bağlı olduğu kulakçık eğilmiş olabilir. "
            "Bisiklet yan yattığında kulakçığın eğilmesi çok yaygındır; profesyonel bir servis bunu dakikalar içinde düzeltir.",
            ask=_IS_A_BIKE, avoid=_NOT_A_BIKE, bias=2),

    # --- Frenler --------------------------------------------------------
    _entry("bike-brakes-rub",
           (("frenler", "fren", "sürtünen frenler", "sürtünme", "sürtüyor", "ötme", "ötüyor",
             "kazıma", "gıcırdatma", "pabuçlar", "kaliper", "disk sürtünmesi"),
            _bike(("sürt", "sürtünme", "sürtüyor", "ötme", "ötüyor", "kazıma", "kazıma sesi",
                   "gürültü", "gürültülü", "gıcırdatma", "takılma", "sürüklenme", "nasıl", "tamir", "ayar",
                   "fren", "frenler", "ne zaman", "değiştir", "aşınmış", "eskimiş", "yeni", "pabuçlar"))),
            "Önce tekerleğin yuvasına tam oturduğundan ve mandallı sistemin (QR) veya aksın sıkıca kapalı olduğundan "
            "emin olun; çünkü tam oturmamış bir tekerlek sanki frenler sürtüyormuş gibi görünür. Ardından kaliper "
            "vidalarını hafifçe gevşetin, fren kolunu sıkın (böylece pabuçlar janta veya diske merkezlenir) ve "
            "kolu sıkılı tutarken vidaları tekrar sıkın. Disk frenlerde, tekerlek değişiminden sonra sürüklenen bir "
            "pabuç genellikle bir lastik levyesiyle pistonların geri itilmesiyle çözülür.",
            ask=_IS_A_BIKE, avoid=_NOT_A_BIKE, bias=2),

    _entry("bike-brake-cable",
           (("fren kablosu", "fren kabloları", "fren tel", "fren telleri",
             "fren kablosu koptu", "kablo koptu", "tel koptu", "kablo kırık"),
            _bike(("koptu", "kopma", "kırıldı", "kırık", "yıpranmış", "gevşek", "tamir", "değiştir",
                   "ayar", "zor", "zorlayıcı", "kolay", "nasıl", "kablo", "fren", "frenler",
                   "ön", "arka", "arka"))),
            "Tamir edilene kadar bisikleti sürmeyi bırakın: Bir kablo koptuğunda elinizde sadece tek bir fren kalır "
            "ve tek bir fren, özellikle ıslak zeminde tekerleği çok daha kolay kitler. Yeni bir iç kablo oldukça "
            "ucuzdur ve bir servis bunu dakikalar içinde takabilir. Bir Allen anahtarı ve yeni bir iç kablo ile "
            "kendiniz yapmanız da çok zor değildir (yaklaşık 20 dakika sürer); kabloyu kol ve dış kılıftan "
            "geçirip pabuçları janttan birkaç milimetre açıkta olacak şekilde ayarlayın. Sabitleyici civatayı "
            "ayar vidası yarıdayken sıkın, sürmeden önce freni kuvvetlice çekip test edin ve dış kılıfta kıvrılma, "
            "kolda saçaklanma olup olmadığını kontrol edin.",
            ask=_IS_A_BIKE,
            avoid=_NOT_A_BIKE + ("sürt", "sürtünme", "sürtüyor", "ötme", "ötüyor", "ötme sesi",
                                 "gıcırtı", "gıcırdama", "gıcırdatma", "kazıma", "kazıma sesi",
                                 "pabuç", "pabuçlar", "disk", "diskler", "rotor", "sürüklenmek",
                                 "sürüklüyor", "sürüklenme"),
            bias=3),

    # --- Kask --------------------------------------------------------
    _entry("bike-helmet",
           (("kask", "kasklar", "bisiklet kaskı", "yarış kaskı"),
            _bike(("değiştir", "yedek", "ne zaman", "ne sıklıkla", "eski", "düştü", "düşme",
                   "çarptı", "kırıldı", "çatladı", "uyum", "oturuyor", "boyut", "satın al", "yeni",
                   "kask"))),
            "Başınızı yere çarptığınız her darbeden sonra kaskınızı değiştirin, görünür bir çatlak olmasa bile: "
            "Darbeyi emen köpük görevini bir kez yapmış ve özelliğini yitirmiştir. Hiçbir kaza olmadığında bile, "
            "ter ve güneş etkisiyle köpüğün sertleşmesi ve kayışların yıpranması nedeniyle yaklaşık beş yılda bir "
            "değiştirmek önerilir. Kask kafanızda paralel durmalı, kaşlarınızın iki parmak üzerinde olmalı ve "
            "kayış, ağzınızı genişçe açtığınızda aşağı çekildiğini hissedeceğiniz kadar sıkı olmalıdır.",
            ask=_IS_A_BIKE, avoid=_NOT_A_BIKE, bias=2),

    _entry("bike-helmet-wear",
           (("kask", "kasklar", "bisiklet kaskı"),
            _bike(("takmalı mıyım", "ihtiyacım var mı", "değer mi", "takmak", "gerekli mi",
                   "değer mi", "kanun", "yasal", "neden takayım", "zahmete değer mi"))),
            "Takmalısınız: İngiltere'de yetişkinler için yasal zorunluluk olmasa da kask, planlanmamış tek bir "
            "düşüşte morlukla ağır bir kafa travması arasındaki farkı belirler. Kask sizi trafikteki araçlardan "
            "korumaz, bu yüzden kaskınız yokmuş gibi dikkatli sürün: Kavşaklarda şeridinizi koruyun ve asla bir "
            "kamyonun solundan gitmeyin. Kask kafanızda paralel durmalı, kaşlarınızın iki parmak üzerinde olmalı ve "
            "kayış, ağzınızı genişçe açtığınızda gerilmeliyle hissettiğiniz kadar sıkı olmalıdır.",
            ask=_IS_A_BIKE,
            avoid=_NOT_A_BIKE + ("değiştir", "yedek", "eski", "çatlak", "çarptı", "düştü",
                                 "kırıldı", "uyum", "oturuyor", "boyut", "ne zaman"),
            bias=2),

    _entry("bike-carry-a-child",
            (_CARRYING,
             _bike(("çocuk", "çocukların", "çocuğun", "evlat", "çocuklar", "oğlu", "kızı",
                    "yürümeye başlayan", "bebek", "erkek çocuk", "kız çocuk", "yaşında", "taşıyıcı", "römork",
                    "arkada", "bisikletimin arkasında"))),
            "Çocuk taşımak için kullanılan koltuklar sele borusuna değil, kadroya sabitlenir ve genellikle "
            "22 kg'a kadar taşıma kapasitesine sahiptir: Lütfen çocuğun yaşına değil, kilosuna bakarak koltuğun "
            "kapasitesini kontrol edin. Kendi başına oturabildikleri dokuzuncu aydan itibaren genellikle arka "
            "koltuklar tercih edilir: Bu koltukların emniyet kemeri, ayak boşlukları ve kısa mesafelerde bile "
            "kask kullanımı şarttır. Yüksek arkalıklı koltuklar baş desteği sağlar ve bağlantı aparatları "
            "kadro borularına sabitlenir. Karbon kadrolu veya arka süspansiyonlu bisikletlere asla koltuk takmayın "
            "ve bisikleti katlamadan veya park etmeden önce çocuğu indirin. İki çocuk veya dokuz aydan küçük "
            "bebekler için römork daha uygundur: Arkada, alçakta durur, bayrak ve ışıkları bulunur.",
            ask=_IS_A_BIKE,
            avoid=_NOT_A_BIKE + ("çocuk oto koltuğu", "araba", "booster", "isofix", "ön koltuk",
                                 "araba için çocuk koltuğu"),
            bias=3),

    _entry("bike-child-seat",
           (("sele", "koltuk", "sele borusu", "sele yüksekliği", "bisiklet", "bisiklet boyutu", "bisiklet çok büyük",
             "bisiklet çok küçük", "denge tekerleği", "denge bisikleti"),
            _bike(("çocuk", "çocuğun", "evlat", "çocuklar", "oğlu", "kızı", "yürümeye başlayan",
                   "erkek çocuk", "kız çocuk", "yaşında",
                   "binmeyi öğrenmek"))),
            "Çocuğun yaşına değil, iç bacak boyuna göre seçim yapın: Ayakkabılarıyla bir duvarın önünde dursun "
            "ve yerden apış arasına kadar olan mesafeyi ölçün. Sele, çocuk üzerine oturduğunda ve elleri fren "
            "kollarındayken her iki ayağı da yere düz basacak kadar alçalabilmelidir. Bu, yetişkin bisikletlerinde "
            "bacağın pedalda neredeyse düzleşmesi kuralından farklıdır. Selesi yeterince alçalamayan bir bisiklet, "
            "tekerlek boyutu ne olursa olsun çocuk için çok büyüktür.",
            ask=_IS_A_BIKE,
            avoid=_NOT_A_BIKE + _CARRYING + ("nasıl binmeyi öğrenirim", "binmeyi öğrenmek",
                                 "siz nasıl öğrenirsiniz", "binmeyi öğrenmek istiyorum",
                                 "öğreniyorum", "ben öğreniyorum",
                                 "yetişkin binmeyi öğrenmek", "öğretmek", "öğretiyor", "öğretme",
                                 "öğretti", "öğrenmek", "öğrenme", "öğrendi", "denge tekerleksiz",
                                 "binmeyi öğrenmek", "binmeyi öğrenme", "binmeyi öğrenir")
                                 + _A_HURT_PART,
            bias=2),

    _entry("bike-lock",
           (("kilit", "kilitleme", "kilitli", "kilitle", "d-kilit", "u-kilit", "zincir kilit",
             "bisiklet çalındı", "bisikletler çalındı", "çalınan bisiklet", "çalınmış", "çaldı", "onu çaldılar",
             "çalmak", "çalma",
             "hırsızlık", "hırsız", "hırsızlar",
             "kilit kesildi", "kesilmiş kilit", "kesildi", "makaslandı", "avuç taşlama", "kilit kırıldı"),
            _bike(("en iyi yol", "nasıl", "nerede", "güvenli", "garanti", "çalınan", "çaldı", "benimkini çaldılar",
                   "çalınmak", "çalınma ihtimali", "hırsızlık", "hırsız", "hırsızlar", "hangisi", "meli",
                   "kilit",
                   "birisi", "bir kimse", "gitti", "dün gece", "çalındı", "çalındı", "çalınmıştı"))),
            "Kadroyu ve bir tekerleği, yere sabitlenmiş bir nesneye D-kilit ile sabitleyin; ön tekerleği veya "
            "mandallı sistemini kilitli değilse yanınıza alın. Kilidi yerden yüksekte tutun ve bisikleti insanların "
            "geçtiği bir yere park edin; sessiz bir sokak ve bir avuç taşlama makinesi çoğu bisikletin çalınma "
            "yöntemidir. Kadro numarasını kaydedin ve fotoğrafını çekin; bisikleti bulmanıza yardımcı olacak tek "
            "şey budur.",
            ask=_IS_A_BIKE,
            avoid=_NOT_A_BIKE + ("çalındı", "çalındı", "çalınmış oldu", "çalınmış",
                                 "dün gece çalındı", "dün çalındı", "şuradan çalındı",
                                 "birisi çaldı", "birisi aldı", "birisi kaptı",
                                 "hırsızlar aldı", "hırsızlar kaptı", "benimkini kaptılar", "benimkini kaptılar",
                                 "kayboldu", "kayıp", "çalındı", "alındı", "sigorta talebi", "sigortadan almak",
                                 "çalınan olarak bildirmek", "bisikletimi kaydettirmek", "çalındığını bildirmek"),
            bias=2),

    _entry("bike-clicking",
           (("tıkırtı", "tıklama", "tıklar", "gıcırtı", "gıcırdama", "tıkırtı sesi", "vuruntu", "vuruntulu",
             "tik tik", "tık tık", "sarsıntı", "ses", "gürültülü"),
            _bike(("pedal", "pedallar", "pedal çevirirken", "pedala bastığımda", "her pedalda", "yük altında",
                    "iniş vuruşu", "orta göbek", "aynakol", "sele borusu", "sele",
                    "furş", "neden", "ne", "nasıl", "tamir", "durdurmak",
                    "yapıyor", "yapmaya başladı", "birdenbire", "son zamanlarda", "şimdi"))),
            "Sorunu en ucuzdan pahalıya doğru araştırın: Önce aynakol vidalarını, ardından pedal dişlerini "
            "(bir damla gres ve sıkma), sonra sele borusunu ve sele kelepçesini, en son krank vidalarını kontrol edin. "
            "Her pedal çevirişte bir kez gelen ve sadece sert bastığınızda ortaya çıkan tıkırtı genellikle orta "
            "göbekten gelir; sele dışında pedal çevirirken gelen ses ise furş takımından veya gidon boğazı "
            "vidalarından kaynaklanır. Gevşek bir krank veya furş takımı kadroyu aşındırır, bu yüzden sorunu "
            "bu ay içerisinde çözün.",
            ask=_IS_A_BIKE, avoid=_NOT_A_BIKE, bias=2),

    _entry("bike-setup",
           (("sele", "koltuk", "sele borusu", "sele yüksekliği", "gidonlar", "gidon", "erişim",
             "drop gidon", "düz gidon", "riser gidon", "gidon uçları", "aero bar", "gidonlar",
             "boğaz", "bisiklet ayarı", "pozisyon",
             "ellerim uyuşuyor", "eller uyuşmuş", "uyuşuk eller", "parmaklarım uyuşuyor", "ellerim ağrıyor",
             "bileklerim ağrıyor", "sırtım ağrıyor", "bel ağrısı", "boynum ağrıyor", "boyun ağrısı"),
            _bike(("çok alçak", "çok yüksek", "yükseklik", "acıtır", "acıdı", "diz", "dizler", "sırt",
                    "boyun", "bilek", "bilekler", "eller", "uyuşma", "uyuşukluk", "sızı", "sızıların",
                    "ağrı", "ağrılar", "ağrıyor", "acı", "acılı", "rahatsız", "konforlu",
                    "pozisyon", "ayar", "nasıl", "meli", "malı", "doğru",
                    "hibrit bisiklet", "hybrid"))),
            "Sele yüksekliğini ilk olarak ayarlayın: Pedal en alt noktadayken topuğunuz pedalın üzerinde olduğunda "
            "bacağınız tam düz olmalıdır; böylece ayağınızın ön tarafı pedaldayken diziniz hafif kırık kalır. "
            "Çok alçak sele dizin ön kısmını ağrıtır, çok yüksek sele ise kalçayı sarsar ve diz arkasını incitebilir. "
            "Ardından seleyi, diziniz pedal milinin üzerine gelecek şekilde ileri-geri kaydırın. Ellerdeki veya "
            "boyundaki ağrılar gidonun çok uzak olduğunu gösterir. El, ayak veya kasık bölgesindeki uyuşmalar "
            "ise asla görmezden gelinmemesi gereken durumlardır.",
            ask=_IS_A_BIKE, avoid=_NOT_A_BIKE, bias=2),
]

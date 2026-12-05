"""Kendi işini kurmak: serbest çalışma, fiyatlandırma, fatura kesme ve ödeme alma süreçleri.

Bilgi tabanı zaten "serbest çalışan olarak nasıl kayıt olunur" ve "gelir beyannamesi nasıl verilir" 
sorularını yanıtlıyor. Ancak şu adımlar eksikti: ilk ne yapılmalı, ne kadar ücret talep edilmeli, 
ilk müşteri nereden bulunur, faturada neler yer almalı, müşteri ödeme yapmadığında ne yapılır, 
KDV kaydı gerekli mi, işletme hesabı açılmalı mı, şahıs şirketi mi yoksa limited şirket mi kurulmalı 
ve bir sözleşmede neler olmalı.

Girişler "işletme" ve "nasıl" kelimeleriyle değil, sorulan konuya göre (adım, belge, ödeme) 
anahtarlanmıştır; böylece "işimi nasıl fiyatlandırmalıyım", "ne kadar ücret istemeliyim" veya 
"günlük ücretimi nasıl hesaplarım" soruları aynı yanıta ulaşır.

Bunlar genellikle yeni satış yapmaya başlamış kişilerden gelen gündelik sorulardır, bu nedenle 
her yanıt sayısal bilgiler içerir: KDV eşiği, beyanname tarihleri, neyin tek bir sözleşme sayıldığı, 
bir talebin maliyeti. Para ile ilgili dil bilinçli olarak sade tutulmuş ve yıllardır değişmeyen 
rakamlar kullanılmıştır; Merkez Bankası ile değişkenlik gösteren rakamlar ise doğrudan sayı 
vermek yerine formül olarak belirtilmiştir, çünkü güncelliğini yitirmiş bir rakam, kuraldan daha 
zararlıdır.
"""

from .lookup import entry

ANSWERS = ("money", "work")


# İşletmenin kendisini tanımlayan kelimeler, böylece telefon kontratı, kira sözleşmesi veya iş 
# teklifi gibi konular bu satırlara ulaşmaz. Aşağıdaki anahtar kelimeler günlük İngilizce'dir 
# ("ücret", "oran", "sözleşme", "hesap") ve her biri diğer alanlarda daha yaygın kullanılır.
NOT_A_BUSINESS = (
    # Telefon, spor salonu, kira ve abonelikler de birer sözleşmedir
    "telefon", "mobil", "sim", "geniş bant", "internet", "enerji", "gaz", "elektrik",
    "su", "spor salonu", "kira", "ev sahibi", "kira sözleşmesi", "ipotek", "leasing", "sigorta",
    "araç sigortası", "evcil hayvan sigortası", "kombi", "belediye vergisi", "tv lisansı", "lisans ücreti",
    "abonelik", "yayın", "netflix", "spotify", "tren", "otopark", "bilet", "uçuş",
    # İş sözleşmeleri ve iş teklifleri iş dünyasının değil, personel ilişkilerinin konusudur
    "işveren", "çalışan", "personel", "patron", "müdür", "iş arkadaşı", "İK", "İK departmanı", "iş teklifi",
    "iş görüşmesi", "mülakat", "işten çıkarma", "ihbar süresi", "bordro", "vergi kesintisi", "bordro yönetimi",
    "çıraklık", "sıfır saat", "hastalık izni", "tatil ücreti", "doğum izni", "babalık izni",
    # Halihazırda satın alınmış bir şeyin faturası ve tüketici iadeleri
    "iade", "iade etmek", "garan", "garanti", "kusurlu", "mağaza", "süpermarket",
    "çevrimiçi sipariş", "teslimat", "paket", "kurye", "paket servis", "restoran", "otel",
)

# Serbest çalışanlar için "ücret", "oran" ve "fatura" anlamları. Satırın işi, müşteriyi veya 
# parasını belirtmesi gerekir, aksi takdirde başka bir satıra gider: "telefonumu ne kadar şarj etmeliyim" 
# bir batarya sorusudur ve "kombimin oranı nedir" bir günlük ücret sorusu değildir.
BUSINESS_ASK = (
    "iş", "çalışma", "çalışmak", "müşteri", "müşteriler", "serbest çalışan", "freelance",
    "freelancer", "serbest meslek", "şahıs şirketi", "işletme", "ticari", "ticaret", "hizmet", 
    "servis", "iş", "projeler", "proje", "ücret", "oran", "günlük ücret", "saatlik ücret", 
    "fatura", "faturalandırma", "teklif", "teklifler", "bedel", "şarj", "sözleşme", "kontrat", "kdv",
    "şirket", "limited şirket", "limited", "lte", "start up", "girişim", "kendi başıma",
    "kendim için", "tek başıma", "serbest çalışan olarak", "şahıs şirketi olarak",
)

# Yanıtları zaten iyi olan ve kaydırılmaması gereken komşular: işe başlama, çalışanın kendi 
# vergileri, sosyal yardımlar, ustalara dair kötü işçilik ve mağaza şikayetleri.
NOT_THIS = NOT_A_BUSINESS + (
    "evrensel kredi", "sosyal yardım", "çocuk yardımı", "pip", "esa", "öğrenci kredisi", "öğrenci",
    "emeklilik", "emekli", "mezun", "mezun programı", "staj", "iş deneyimi",
    "cv", "özgeçmiş", "mülakat", "çıraklık", "üniversite", "kolej", "sınav", "kurs",
    "inşaat ustası", "tesisatçı", "elektrikçi", "çatı ustası", "boyacı", "usta", "tamirci",
    "doktor", "gp", "hastane", "nhs", "dişçi", "okul", "öğretmen", "kreş", "belediye",
    "eski eşim", "kocam", "karım", "partnerim", "ev arkadaşım", "komşum", "gürültü",
)

# Usta kelimesi engel listesindedir çünkü "tesisatçım dedi ki kombi bitti, ne kadar ücret istemeliyim" 
# sorusu başkasının işiyle ilgilidir. Ancak kişi kendisi ustaysa, kelime satırın kendi konusudur: 
# "tesisatçı olarak kendi işimi kurmak istiyorum", "inşaatçı olarak nasıl şahıs şirketi olurum", 
# "çatı ustası olarak serbest çalışabilir miyim". Bu satırlar eskiden arama boşluğuna düşüyordu 
# ve "kendi başıma" ifadesi müzik teorisi kartıyla eşleşiyordu. Bu yüzden "kendi başına çıkma" 
# ifadeleri burada okunur, ancak ustanın adı geçtiğinde diğer satırlar devreye girer.
TRADES = ("inşaat ustası", "tesisatçı", "elektrikçi", "çatı ustası", "boyacı", "usta", "tamirci",
           "sıvacı", "marangoz", "mobilyacı", "boyacı", "peyzajcı", "çilingir",
           "gaz mühendisi", "ısıtma mühendisi")
_GOING_ALONE = (
    "kendi başıma", "kendim için", "serbest çalışan", "self-employed", "şahıs şirketi", "kendi patronum",
    "tek başıma çıkmak", "solo gitmek", "solo", "freelance", "iş kurmak", "kendi hesabıma çalışmak",
)
# Usta kelimeleri hariç NOT_THIS listesindeki her şey, ustanın kendi konusu olduğu satır için geçerlidir.
NOT_THIS_ELSEWHERE = tuple(word for word in NOT_THIS if word not in TRADES)


def _a_trade_is_their_own(understood):
    """Satırın başkasının usta işiyle ilgili olmadığı sürece True döner."""
    if not isinstance(understood, dict):
        return True
    text = " " + str(understood.get("clean") or understood.get("text") or "").lower() + " "
    if not any(word in text for word in TRADES):
        return True
    return any(word in text for word in _GOING_ALONE)


def _the_start_out_names_no_thing(understood):
    """Satır, neye başladığını söylemediği sürece True döner.

    "Koşmaya nasıl başlarım" bir koşu sorusudur ve "fotoğrafçılığa nasıl başlarım" fotoğrafçılıkla 
    ilgili bir sorudur: her ikisi de bir şey belirtir ve her ikisi de serbest çalışan yanıtını 
    almıştı çünkü satır "başlamak" kelimelerini bir işletme olarak okuyordu. Hiçbir şey belirtmeyen 
    "nasıl başlarım" ise yalın sorudur ("atılacak tek bir sonraki adım").

    Okuyucu bellek hattınkidir, böylece satır ve başlangıç sorusu aynı soru hakkında aynı kelimeleri 
    kullandığında birbirlerini tekrar etmezler.
    """
    from ..memory.repeat import _starting_out_names_a_thing

    if not isinstance(understood, dict):
        return True
    text = " " + str(understood.get("clean") or understood.get("text") or "").lower() + " "
    if not _starting_out_names_a_thing(text):
        return True
    # İşletme kelimelerini söyleyen bir satır hala bu satıra aittir: "kendi başıma başlamak",
    # "freelance başlamak", "işletme kurmak" gibi ifadeler bir şey söylese de hepsi aynı anlama gelir.
    return any(word in text for word in _GOING_ALONE + (
        "işletme", "ticaret", "şirket", "firma", "dükkan", "şahıs şirketi"))


def _the_person_is_the_row(understood):
    """Sadece kendi ticaretini yapan ve nereye başladığını belirtmeyen kişiler için True döner."""
    return _a_trade_is_their_own(understood) and _the_start_out_names_no_thing(understood)


ENTRIES = [
    # "Küçük bir işletmeyi nasıl kurarım" ve "kendi başıma nasıl başlarım" soruları eskiden Cevapsızdı: 
    # kayıt satırları bürokrasiyi yanıtlar, ancak ilk olarak ne yapılması gerektiği yanıtlanmamıştı.
    entry("start-a-business",
           (("iş kurmak", "kendi işimi kurmak", "işletme başlatmak",
             "işletme kurmak", "kendi başıma başlamak", "ticarete başlamak", "kendim için çalışmak",
             "kendi patronum olmak", "tek başıma çıkmak", "küçük bir işletme kurmak", "küçük işletme", 
             "yeni işletme",
             # Yalın "başlamak" bir işletme değildir: "koşmaya nasıl başlarım" gibi soruları elemeli, 
             # ancak belirli kalıpları kabul etmelidir.
             "kendi başıma başlamak", "freelance başlamak", "serbest çalışan olarak başlamak",
             "işletme kurarak başlamak", "kendim için çalışmaya başlamak", "satış yaparak başlamak",
             # Yalın "başlamak" konusu aşağıdaki guard ile ayıklanır.
             "başlamak",
             # Yan işler de aynı ilk adımları izler: "yan bir iş kurmak" gibi sorular.
             "yan iş", "ek gelir", "ek iş", "ekstra gelir", "kendi ürünümü satmak", "bir şeyler satmak",
             "şirket kurmak", "limited şirket kurmak"),
           ("nasıl", "nasıl yaparım", "nereden başlarım", "nelere ihtiyacım var", "ilk adımlar",
             "başlamak", "başlatmak", "kurmak", "yapmalı mıyım", "ihtiyacım var mı", "düşünüyorum",
             "değer mi", "mantıklı mı")),
           "Henüz resmi kayıt yapmadan önce bir şeyler satmaya başlayın: ödeyen tek bir müşteri, size "
           "bir plandan daha fazla şey öğretir ve şahıs şirketi olarak başladığınız gün ticarete "
           "girmiş sayılırsınız. Ardından şu üç şeyi şu sırayla yapın - Gelir İdaresi'ne şahıs şirketi "
           "olarak kayıt olun, iş parasıyla kişisel harcamalarınızı (kira ve alışveriş gibi) karıştırmamak "
           "için ayrı bir banka hesabı açın ve ilk günden itibaren her makbuzu ve faturayı saklayın, "
           "çünkü giderler vergi yükünüzü azaltır. Kayıt olurken başladığınız gerçek tarihi bildirin, "
           "kayıt olduğunuz tarihi değil. Bir isim, bir telefon numarası ve sunduğunuz net bir hizmet "
           "başlamak için yeterlidir: web sitesi ve logo, birileri size ödeme yapmaya başladığında halledilebilir.",
           avoid=NOT_THIS_ELSEWHERE + ("kdv", "limited şirket", "ltd", "kurumsal", "franchise",
                                       "lisans", "ofis", "yer", "plan", "iş planı",
                                       # büyüme ve pazarlama bir sonraki satırdır, ilk adım değildir.
                                       "pazarlama", "reklam", "tanıtım", "büyüteç", "ölçeklendirme",
                                       "daha fazla müşteri", "daha fazla danışan"),
           ask=BUSINESS_ASK + ("nasıl", "nasıl yaparım", "nereden başlarım", "nelere ihtiyacım var",
                               "ilk adımlar", "başlamak", "başlatmak", "kurmak"),
           guard=_the_person_is_the_row,
            bias=1),

    # "İşimi nasıl büyütürüm" ve "küçük işletmemi nasıl pazarlarım" soruları strateji gerektirir.
    entry("grow-your-business",
           (("işimi büyütmek", "işletmeyi büyütmek", "işletmeyi büyütmek", "daha fazla müşteri",
             "daha fazla danışan", "işletmeyi pazarlamak", "pazarlama", "reklam", "tanıtım",
             "daha fazla iş almak", "ölçeklendirmek", "işletmeyi genişletmek", "yeni işler bulmak",
             "sadık müşteri", "referanslar",
             # Ölçeklendirme kelimesi müzik teorisiyle karışabilir, bu yüzden bağlam önemlidir.
             "işletmeyi ölçeklendirmek", "işi ölçeklendirmek", "ölçek arttırmak",
             "şirketi ölçeklendirmek", "şirketi büyütmek", "işletmeyi genişletmek"),
            ("nasıl", "nasıl yaparım", "nereden", "başla", "bul", "daha fazla", "şimdi", "en iyi yol",
             "ne yapmalı", "Nedir", "ne demek", "açıklamak", "anlamı")),
           "En ucuz yeni iş, halihazırda sahip olduğunuz müşteridir: Geçen yıl çalıştığınız herkese "
           "tekrar gidin ve onlara spesifik bir teklif sunun - ayda belli bir saatlik çalışma veya daha "
           "önce sunmadığınız bir hizmet. Eski bir müşteri, bir yabancıdan çok daha kolay 'evet' der. "
           "Ardından memnun olan her müşteriden bir isim referansı ve yazılı bir yorum isteyin ve bu "
           "yorumları insanların gerçekten baktığı yerlere koyun. Dört kanalda seyrek olmak yerine, "
           "tek bir kanalı tutarlı bir şekilde kullanın ve yeni işler alırken fiyatlarınızı %10 artırın. "
           "Personel almayı düşünmeden önce karlılığı artırmaya odaklanın.",
           avoid=NOT_THIS + ("borsa", "hisseler", "kripto", "bitki", "domates", "saç",
                             "tırnak", "bahçe", "çim", "çocuk", "bebek", "sakal",
                             # Beyaz eşyaların kireçlenmesi (scale up) ile karıştırılmamalı.
                             "su ısıtıcı", "kettle", "kireç", "kireç çözücü", "kombi", "duş başlığı",
                             "çamaşır makinesi", "bulaşık makinesi", "kurutma makinesi", "radyatör",
                             "musluk", "su basıncı", "merkezi ısıtma", "kireçlenme",
                             # Tarif ölçeklendirmek yemekle ilgilidir.
                             "tarif", "yemek", "pişirme", "fırın",
                             # Bültenlerden çıkmak bir büyüme stratejisi değildir.
                             "abonelikten çık", "posta listesi", "bülten", "gelen kutusu",
                             "spam", "gereksiz e posta"),
           ask=BUSINESS_ASK + ("nasıl", "nasıl yaparım", "nasıl yap", "nereden", "başla", "bul",
                               "daha fazla", "en iyi yol", "nedir", "ne demek", "anlamı",
                               "açıklamak"),
            bias=1),

    # "İşimi nasıl fiyatlandırmalıyım" sorusu her serbest çalışanın ilk sorduğu sorudur.
    entry("price-your-work",
           (("işimi fiyatlandırmak", "hizmetlerimi fiyatlandırmak", "fiyatlandırma", "ne kadar ücret istemeliyim",
             "ne kadar ücret almalıyım", "ne kadar istemeliyim", "günlük ücret", "saatlik ücret", "ücretlerimi belirlemek",
             "ücretimi belirlemek", "ücretimi nasıl hesaplarım", "zamanımın bedeli", "işimin bedeli", "kendi değerim",
             "kendimi fiyatlandırmak", "ucuza çalışmak", "daha fazla ücret istemek"),
            BUSINESS_ASK),
           "Hesabı piyasanın ne hissettiğinden değil, sizin neye ihtiyacınız olduğundan başlatın: Yıllık "
           "yaşam maliyetlerinizi (aletler, sigorta, yazılım, yol) ve kazanmak istediğiniz net tutarı toplayın, "
           "üzerine vergiler ve boş haftalar için yaklaşık üçte bir ekleyin. Sonra bunu fatura edebileceğiniz "
           "gün sayısına bölün - tam zamanlı çalışıyorsanız yılda yaklaşık 220 gün, yönetici işleri ve müşteri "
           "kovalamaca çoksa daha az. Bu size günlük ücretinizi verir; saatlik ücret için bunu altı veya yediye "
           "bölün. Ardından benzer işi yapan üç kişiyi araştırın ve kendinizi ortaya konumlandırın. Sabit işler "
           "için saatlik değil, sabit fiyat verin ve işe başlamadan önce toplam tutarın üçte birini veya yarısını "
           "kaparo olarak alın.",
           avoid=NOT_THIS + ("ne kadar tutar", "batarya", "kombi", "elektrik",
                             # Gizli ücretler tüketici şikayetidir.
                             "gizli ücret", "gizli masraf", "dosya masrafı", "işlem ücreti", "servis bedeli",
                             "kart ücreti", "ek ücret", "işletim ücreti", "hizmet bedeli", "ekstra ücret",
                             "ödemede ekleme", "kasada ek ücret",
                             # Mevcut müşterilere zam yapmak farklı bir konudur.
                             "fiyatları artırmak", "ücretleri yükseltmek", "zam yapmak", "zam", "ücret artışı",
                             "müşterilere haber vermek", "müşteriye söylemek",
                             "benzin", "mazot", "taksi", "uber", "teslimat", "posta",
                             "telefonu şarj etmek", "bahşiş",
                             # KDV soruları vergi alanına girer.
                             "kdv", "katma değerli vergi"),
           ask=BUSINESS_ASK,
           bias=1),

    # "Freelance çalışmalı mıyım" kararı, birçok kişi için haftalarca süren bir tereddüttür.
    entry("going-freelance",
           (("freelance olmak", "serbest çalışmak", "serbest çalışan olmak", "freelance çalışmak", "serbest meslek",
             "kendi patronum olmak", "kendim için çalışmak", "tek başıma çıkmak", "işten ayrılıp", "serbest çalışmaya başlamak",
             "freelance kariyeri", "serbest çalışmaya giriş"),
            ("meli miyim", "meli misin", "mantıklı mı", "değer mi", "düşünüyorum", "emin değilim", "hazır mıyım",
             "şimdi mi", "tavsiye", "avantaj ve dezavantajlar", "riskler")),
           "Para mevzusunu her şeyden önce test edin: bir yıllık yaşam maliyetinizi hesaplayın, üzerine vergi, "
           "ekipman ve boş haftalar için yaklaşık üçte bir ekleyin ve bunu ödeyebilecek imzalı bir ilk müşteri "
           "bulup bulamadığınıza bakın. En başarılı olanlar genellikle altı aylık tasarruf ve imzalı bir ilk iş "
           "ile başlayanlardı. Şahıs şirketi olarak başlayın - vergi dairesine kayıt ücretsizdir ve Ltd. şirket "
           "kurmak ancak işler oturduğunda mantıklı hale gelir.",
           avoid=NOT_THIS + ("emeklilik", "pension", "sipp", "emekli olmak", "vergi beyannamesi", "gelir vergisi",
                             "kayıt olmak", "kayıt", "fatura", "faturasız", "günlük ücret", "ilk müşteri", "ilk danışan",
                             "faturayı kovalamak", "vergiyi ne zaman öderim"),
           bias=1),

    # "İlk müşteriyi nasıl bulurum" sorusu, reklam planından ziyade tanıdıklarla ilgilidir.
    entry("first-clients",
           (("ilk müşteri", "ilk müşteriler", "ilk danışan", "ilk danışanlar",
             "müşteri bulmak", "müşteri edinmek", "danışan bulmak", "iş bulmak", "iş almak", "daha fazla müşteri",
             "daha fazla iş", "müşteri nereden bulunur", "müşteri kaynakları"),
            ("nasıl", "nasıl yaparım", "nereden", "nereden başlarım", "başla", "başlat", "bulmak", "edinmek")),
           "İlk üç müşteri genellikle sizin işinizi zaten bilen insanlardan gelir: eski bir işveren veya meslektaş, "
           "işletme sahibi bir arkadaş, mahallenizdeki bir esnaf veya zaten üyesi olduğunuz bir grup. Tek bir "
           "hizmeti tek bir cümleyle tanımlayın ve bunu tanıdığınız yirmi kişiye bireysel mesajla anlatın - genel "
           "duyuru yapmayın. İlk işi, karşı tarafın hayır diyemeyeceği kadar düşük bir fiyatla ve küçük bir hacimle "
           "alın; işi hızlı ve mükemmel yapın. Ve her iş bittiğinde, mutlu müşteriye 'Bunu isteyen başka kimi tanırsınız?' "
           "diye sorun. Sizi tavsiye eden iki mutlu müşteri, bu aşamada verebileceğiniz her türlü reklamdan daha etkilidir.",
           avoid=NOT_THIS,
           ask=BUSINESS_ASK + ("nasıl", "nasıl yaparım", "nereden", "nereden başlarım", "başla", "başlat",
                               "ilk", "bulmak", "edinmek"),
           bias=1),

    # "Fatura nasıl yazılır" sorusunun yanıtı, bir mahkemenin görmek isteyeceği asgari listedir.
    entry("invoice-a-client",
           (("fatura", "faturalar", "faturalandırma", "müşteriye fatura kesmek", "fatura göndermek",
             "borçlandırmak", "hesap kesmek"),
            ("yazmak", "yazılış", "nasıl", "ne olmalı", "neler eklenmeli", "şablons", "liste", "ihtiyaç", "göndermek",
             "yapmak", "dahil etmek", "belirtmek", "yer almalı", "bulunmalı")),
           "Basit bir işletme için tek sayfa yeterlidir ve altı satır hemen hemen her şeyi kapsar: siz ve müşterinin "
           "isim ve adresleri, benzersiz bir fatura numarası (0001, 0002 - asla tekrarlanmamalı), tarih, yapılan işin "
           "ayrıntısı ve tarihleri, toplam tutar ve ödeme şartları, ayrıca banka hesap bilgileriniz. Kayıtlıysanız KDV "
           "numaranızı ekleyin ve vade tarihini net olarak belirtin - \"fatura tarihinden itibaren 14 gün içinde ödenmelidir\" "
           "şeklinde. Aynı numara serisini sonsuza kadar kullanın ve faturayı iş bittiği gün gönderin, ay sonunda değil; "
           "iki hafta geç gönderilen fatura, iki hafta geç ödenir. Numara ve müşteri adı içeren bir PDF yeterlidir; "
           "çoğu kişi için standart bir kelime işlemci şablonu uygundur.",
           # Tahsilat takibi farklı bir satırdır.
           avoid=NOT_THIS + ("enerji", "su", "internet", "belediye", "hastane", "nhs",
                             "ödenmemiş", "kovalamak", "takip etmek", "gecikmiş", "ödenmedi", "ödemedi", "ödemiyor",
                             "hatırlatma", "Hatırlatıcı", "bekliyorum", "ödenmedi", "borç", "borçlu",
                             # Saklama süresi muhasebe konusudur.
                             "saklamak", "saklama", "ne kadar süre", "kaç yıl", "arşiv", "imha etmek", "yok etmek"),
           ask=("fatura", "faturalar", "faturalandırma", "müşteriye fatura kesmek", "bill a client",
                "ne olmalı", "neler olmalı", "ne yazılmalı", "// l_inv"),
           bias=1),

    # "Müşteri ödeme yapmadığında ne yapmalıyım" sorusunun yanıtı profesyonel takipler ve hukukla ilgilidir.
    entry("client-not-paying",
           (("müşteri", "müşteriler", "danışan", "danışanlar", "fatura", "faturalar", "ödeme", "ödemeler"),
            ("ödemiyor", "ödemedi", "ödemek istemiyor", "ödemeyi reddediyor", "gecikmiş ödeme", "gecikmeler",
             "vakti geçmiş", "ödenmedi", "hala ödenmedi", "hiç ödemedi", "ödemeyi kovalamak", "tahsilat",
             "borcu var", "kötü borç", "unpaid")),
           "Tahsilatı yazılı olarak ve kademeli şekilde yapın, çünkü belgeler hukuki süreçte kazandırır: vadenin dolduğu "
           "gün faturanın ekli olduğu kısa bir hatırlatma e-postası; bir hafta sonra, bir sonraki adımı belirten daha "
           "kararlı bir mesaj; ondan sonra ise 14 gün süre veren resmi bir ihtarnâme. Ardından online icra veya dava "
           "başvurusu yapın. Ticari borçlar için yasal faiz işletme hakkınız olduğunu ve belirli tutarlar üzerinde "
           "sabit tazminat haklarınız olduğunu bildirin; bunu mektupla söylemek genellikle borçluları harekete geçirir. "
           "İlk ödeme kaçırıldığı gün o müşteri için yeni iş yapmayı durdurun ve bitmiş işi teslim etmeden önce mutlaka "
           "kaporo alın.",
           avoid=NOT_THIS + ("iade", "mağaza", "şirketin borcu", "enerji", "internet",
                             "arkadaş", "aile", "ev sahibi", "kira", "eski sevgili", "borç", "kredi"),
           ask=("müşteri", "müşteriler", "danışan", "danışanlar", "fatura", "faturalar",
                "işletme", "serbest çalışan", "freelancer", "şahıs şirketi", "yüklenici", "işim",
                "tahsilat", "ödeme alma"),
           bias=1),

    # "KDV kaydı yapmalı mıyım" sorusunun yanıtı eşikler ve sorumluluklarla ilgilidir.
    entry("vat-registration",
           (("kdv", "katma değerli vergi", "kdv kaydı", "kdv numarası", "kdv beyannamesi", "kdv eşiği"),
            ("kayıt", "kaydolmak", "kayıt olmak", "kayıt prosedürü", "gerekiyor mu", "ne zaman", "eşik",
             "ne kadar", "zorunlu mu", "yükümlülük", "şarj etmek", "iade almak", "alındı", "geçmek",
             "üstüne çıkmak", "geçti",
             # Fiyatlara KDV eklemek bu satırın konusudur.
             "eklemek", "eklemek üzere", "üzerine eklemek", "dahil etmek", "dahil", "dahil edilmek")),
           "Son on iki aylık toplam satışınız 90.000 Sterlin'i (veya ülkenizdeki yerel eşiği) geçtiğinde veya önümüzdeki "
           "otuz gün içinde geçeceğinizi öngördüğünüzde kayıt olmalısınız. Kayıt olduğunuzda fiyatlarınıza %20 KDV "
           "ekler ve bunu devlete aktarırsınız; ancak işletmeniz için aldığınız ürünlerin KDV'sini de geri alırsınız. "
           "Bu nedenle müşterileriniz de işletmeyse, bu işlem cebinizden ekstra para çıkarmaz. Beyannameler genellikle "
           "üç ayda bir dijital olarak verilir. Satışlarınız 88.000 Sterlin'in altına düşerse kaydı sildirme talebinde "
           "bulunabilirsiniz.",
           # "KDV oranı nedir" sorusu genel finans alanındadır.
           avoid=NOT_THIS + ("araba", "panelvan", "yakıt", "makbuz", "iade", "mağaza", "fiyat",
                             "kdv oranı nedir", "kdv nedir", "ne kadar kdv", "kdv oranı", "vergi oranı",
                             "kdv eklemek", "kdv ekle"),
           ask=("kdv", "katma değerli vergi", "kdv kaydı", "kdv numarası", "kdv beyannamesi", "kdv eşiği"),
           bias=1),

    # "İşletme hesabı açmalı mıyım" sorusunun yanıtı organizasyonla ilgilidir.
    entry("business-bank-account",
           (("işletme banka hesabı", "işletme hesabı", "ayrı banka hesabı",
             "ayrı hesap", "ikinci banka hesabı", "işim için banka hesabı",
             "şahıs şirketi hesabı", "ticari bankacılık", "ayrı ticari hesap"),
            ("ihtiyaç", "gerekiyor mu", "meli miyim", "açmak", "nasıl", "değer mi", "zorunlu mu", "alma",
             "kurmak", "neden")),
           "Şahıs şirketi olarak yasal olarak zorunda değilsiniz, ancak yine de açmalısınız: ayrı bir hesap, her girişi "
           "gelir ve her çıkışı gider olarak görmenizi sağlar, böylece yıl sonunda vergi beyannamesi hazırlarken "
           "bir ayakkabı kutusuyla uğraşmazsınız. Şu an birçok banka 12-18 ay boyunca ücretsiz ticari hesap sunuyor, "
           "bu yüzden birkaç tanesini karşılaştırın; daha sonra aylık ücretleri ve nakit yatırma maliyetlerini kontrol edin. "
           "Bankalar henüz sizi kabul etmiyorsa, geçici olarak ikinci bir kişisel hesap da iş görebilir. Limited şirketlerin "
           "ise kendi hesaplarına sahip olması zorunludur.",
           avoid=NOT_THIS + ("geçiş", "hesap taşıma", "kredili mevduat", "ortak hesap", "birikim",
                             "BES", "çocuk hesabı", "öğrenci hesabı", "temel hesap"),
           ask=("işletme banka hesabı", "işletme hesabı", "ayrı banka hesabı",
                "ayrı hesap", "ikinci banka hesabı", "işim için banka hesabı",
                "şahıs şirketi hesabı", "ticari bankacılık", "işletme", "şahıs şirketi",
                "serbest çalışan", "şirket", "ltd"),
           bias=1),

    # "Limited şirket mi şahıs şirketi mi" kararı, birçok girişimcinin takıldığı noktadır.
    entry("limited-or-sole-trader",
           (("limited şirket", "limited şirketler", "ltd", "kurumsallaşma", "şirketleşme",
             "limited mi şahıs şirketi mi", "şahıs şirketi mi limited mi", "şirket mi şahıs şirketi mi",
             "şahıs şirketi mi yoksa limited mi", "şirket kurmak", "limited şirket kurmak",
             # "Sektöre girmek" ifadesi karar mekanizmasında yer alır.
             "limited şirket kurmak", "ltd kurmak", "limited kurmak", "kendi şirketini kurmak"),
            ("meli miyim", "hangisi", "fark", "değer mi", "daha iyi", "kurmak", "olmak",
             "seçmek", "neden", "zorunlu mu", "ne zaman",
             # "Başlamak" fiili burada kuruluş anlamındadır.
             "başlamak", "başlatmak", "nasıl", "ne", "nedir", "ne demek", "açıklamak")),
           "Şahıs şirketi en basitidir: Siz ve işletme aynı kişisinizdir, gelir beyannamesini kendiniz verirsiniz, "
           "hesaplarınız gizli kalır ancak borçlardan kişisel olarak sorumlusunuzdur. Limited şirket ise ayrı bir "
           "tüzel kişiliktir; kişisel mal varlığınız büyük oranda korunur ancak hesaplarınızı Ticaret Sicili'ne bildirmeniz "
           "gerekir ve herkes görebilir. Kar üzerinden kurumlar vergisi ödersiniz ve maaş/temettü sistemini yönetmek için "
           "bir muhasebeciye ihtiyaç duyursunuz. Genellikle düşük hacimlerle şahıs şirketi olarak başlanır ve kârlar "
           "istikrar kazandığında veya riskli sözleşmeler yapıldığında limited şirkete geçilir.",
           avoid=NOT_THIS + ("şirket arabası", "şirket ismi", "şirketi tasfiye", "kapatmak",
                             "şirketi kapatmak", "şirket emekliliği", "hisseler"),
           ask=("limited şirket", "limited şirketler", "ltd", "kurumsallaşma", "kurumsal", "limited mi şahıs şirketi mi",
                "şahıs şirketi mi limited mi", "şirket mi şahıs şirketi mi",
                "şahıs şirketi mi yoksa limited mi", "şirket kurmak", "limited şirket kurmak",
                "limited şirket kurmak", "ltd kurmak", "limited kurmak",
                "limited şirket", "ltd",
                "işletme", "serbest çalışan", "şahıs şirketi"),
           bias=1),

    # "Müşteri için nasıl sözleşme hazırlarım" sorusu, tek kişilik işletmeler için basit bir rehberdir.
    entry("client-contract",
           (("sözleşme", "sözleşmeler", "anlaşma", "sözleşme yazmak", "basit sözleşme",
             "müşteri anlaşması", "iş şartları", "iş tanımı", "iş teklifi"),
            ("müşteri", "müşteriler", "danışan", "danışanlar", "freelance", "serbest çalışan",
             "işletme", "serbest meslek", "işim", "iş", "yazmak", "ihtiyaç", "basit",
             "nasıl", "ne yazmalı")),
           "Tek kişilik bir işletme için tek sayfa yeterlidir ve altı madde hemen hemen her şeyi kapsar: siz ve müşterinin "
           "kimlik bilgileri, tam olarak neyi ne zamana kadar yapacağınız, ücret ve ödeme tarihleri, nelerin dahil olduğu "
           "ve nelerin ekstra maliyet getireceği, bitmiş işin mülkiyet hakları ve tarafların nasıl ayrılacağı. Kayıtlıysanız "
           "KDV numaranızı ekleyin ve vadeyi net ifadelerle belirtin - \"fatura tarihinden itibaren 14 gün içinde "
           "ödenmelidir\" gibi. Aynı numara serisini kullanın ve faturayı iş biter bitmez gönderin, ay sonunda değil; "
           "geç gönderilen fatura geç ödenir. Numara ve müşteri adının olduğu bir PDF yeterlidir.",
           avoid=NOT_THIS + ("kira", "iş sözleşmesi", "istihdam", "çalışma yeri",
                             "uzlaşma", "gizlilik sözleşmesi", "nda", "kira sözleşmesi", "mobil", "spor salonu", "düğün",
                             "boşanma", "evlilik sözleşmesi"),
           ask=("müşteri", "müşteriler", "danışan", "danışanlar", "freelance", "serbest çalışan",
                "işletme", "serbest meslek", "şahıs şirketi", "yüklenici", "işim",
                "ne olmalı", "neler olmalı", "nasıl yazılır", "sözleşmede ne yer alır", "sözleşme şablonu", "sözleşme maddeleri"),
           bias=1),
]

def _the_water_ask(understood):
    """\"Su ne zaman verilebilir\": su, verilmesi ve kişinin kendi içeceği olmayan bir durumdur.

    Tablo, çocuk tanımlandıktan sonra yiyecek adına yanıt verir, ancak bu satır hiçbir yiyecek
    tanımlamaz - suyun kendisi sorudur - bu nedenle bu satır geri çekilmek yerine kendi kanıtlarını sunar.
    Yetişkinin kendi içeceği başka bir satırın konusudur: \"günde ne kadar su içmeliyim\" sorusunda
    su verilecek kimse belirtilmediği için buradaki kontrollerden geçer.
    """
    text = " " + _text(understood) + " "
    if " su " not in text and not text.endswith(" su "):
        return False
    if any(word in text for word in ("içerim", "içmeliyim", " günde ", "litre", "litrelik",
                                      "bardak", "sekiz bardak", "2 litre")):
        return False
    return any(word in text for word in ("vermek", "vermekte", "sunmak", "ne zaman", "ne kadar",
                                          "ne sıklıkla", "yudum"))


"""Bebek beslenmesi: Ek gıdaya geçiş, ilk yiyecekler ve bebeklerin neler yiyebileceği.

Yanıt yolu bu alanı yönetir. Bu, ebeveynliğin gıda kısmıdır: ilk iki yılda tekrar tekrar ve 
genellikle aceleyle sorulan sorular - neyle başlamalıyım, bu yaşta neler yiyebilirler, bebeğim 
şu şeyi yiyebilir mi, alerjenleri nasıl tanıtmalıyım. Gerçekler standart ek gıda kılavuzlarıdır; 
böylece tek bir gerçek, sorunun her türlü soruluş biçimine yanıt verir: \"bebeğim yoğurt yiyebilir mi\", 
\"7 aylık bir bebek için yoğurt uygun mu\" ve \"bebeğime yoğurt verebilir miyim\" sorularının tamamı 
aynı satıra ulaşır.

Alan üç tablo ile taşınır:

- `STAGES` yaş tablosudur: bir bebeğin ek gıdaya geçişten bir yaşına kadar ne yediği ve ne kadar yediği.
  Tek bir satır \"neler yiyebilir\", \"günde kaç öğün\" ve \"ne kadar\" sorularının hepsine yanıt verir,
  çünkü üçü de aynı aşamadır ve yaş, yanıt oluşturulurken satırdan okunur.
- `FOODS` hüküm tablosudur: insanların sorduğu her yiyecek için bir satır, her biri söyleneceği şekliyle 
  yanıtlara sahiptir - önce hüküm, sonra yaş, sonra önemli olan tek şey gelir. Tabloda olmayan bir 
  yiyeceğe burada yanıt verilmez.
- `NOT_A_MENU` ve `NOT_A_BABY` engelleme listeleridir. Soğuk algınlığı olan bir bebek, beşikteki bebek, 
  oto koltuğu veya bir bebek partisi (baby shower), menüsü olan bir bebek değildir ve bir köpek yavrusu 
  zaten bebek değildir. Buradaki her satır bunlar için geri çekilir, çünkü \"bebeğimin bacaklarında 
  peteşi var\" sorusuna yemek tablosundan yanıt vermek, hiç yanıt vermemekten daha kötüdür.

Bakımın diğer yarısı anahtarlardadır: bir satırın tetiklenmesi için sadece bebek ve soru yeterli değildir, 
bir \"yeme“ kelimesi gerekir. \"Yeni bebeği olan bir komşuya ne verebilirim\" ve \"bebek banyosu için su 
ne kadar derin olmalı\" cümlelerinde bebek ve soru vardır ancak yemekle ilgileri yoktur; onlar 
kendilerine uygun yanıt veren satırlara bırakılır.
"""
import re

from .lookup import entry, not_the_heat_of_an_argument

ANSWERS = ("family-and-parenting", "food-and-drink")

# Beslenen kişi için kullanılan kelimeler. Bir satırın tetiklenmesi için bunlardan birine ihtiyaç vardır.
_BABY = ("bebek", "bebeğin", "bebeklerin", "infant", "yenidoğan", "küçük", "evladı", "emzirilen bebek", 
          "mama ile beslenen bebek", "ek gıda", "sütten kesilen")

# İnsanlar bazen iyelik eklerini yanlış yazar veya çoğullar karıştırılabilir.
# Bunlar temel olarak "bebek" kavramını kapsar.

# Yaş bilgisi, aşama tablosunun indekslendiği yerdir. Hat üzerinde yaş belirtilmeyen 
# "bebeğimi ne kadar beslemeliyim" gibi sorular buraya ulaşmaz ve mevcut yenidoğan yanıtını korur.
AGE = ("aylık", "haftalık", "yenidoğan", "1 yaşında", "bir yaşında", "yaşında", "on sekiz aylık", "18 aylık",
       "iki yaşında", "üç yaşında", "dört yaşında", "beş yaşında", "altı yaşında",
       "yedi yaşında", "sekiz yaşında", "dokuz yaşında", "on yaşında",
       "yürümeye başlayan", "toddler",
       "ay", "aylık", "bebek şu an")

# Konu ya bebek ya da oldukları yaştır.
BABY = _BABY + AGE

# Tek başına "ay" bir yaş değildir. "Aylardır dolapta duran pirinci yiyebilir miyim" sorusuna 
# bebek pirinci yanıtı verilmemelidir. Bu nedenle rakamsız birimler filtreye tabi tutulur.
_UNIT_WITHOUT_FIGURE = ("ay", "aylar")

# Satırı yemekle ilgili yapan kelimeler. "Sahip olmak" ve "vermek" kasıtlı olarak burada değildir; 
# çünkü bunlar hemen her cümlede geçer (\"komşuma ne verebilirim\") ve bunun yerine aşağıda 
# belirli bir yiyeceğin yanında yer alırlar.
EATING = ("yemek", "yiyor", "beslemek", "besleme", "gıdayla", "yiyecek", "yiyecekler", "ek gıda",
           "öğün", "öğünler", "püre", "püreler", "parmak gıda", "kahvaltı", "öğle yemeği", "akşam yemeği",
           "ara öğün", "içmek", "içecek", "süt", "menü")

# Hasta bir bebek, menüsü olan bir bebek değildir: bu satırlar hastalık, reaksiyon veya boğulma ile
# ilgilidir ve güvenlik modülüne veya ateş satırlarına aittir.
# Çocuğun yemek yemeyi reddettiği durumlar için kullanılan kelimeler.
_THE_REFUSAL_WORDS = ("kusmak", "çıkarmak", " püskürtmek")

NOT_A_MENU = (
    "nefes almıyor", "nefes alamıyor", "nefes durdu", "boğulma", "boğuldu", "gevşek", "cansız", 
    "uyanmıyor", "mavi", "solgun",
    "nefes", "solunum", "nefes nefese", "hırıltı", "hırıldamak", "inleme",
    "ateş", "sıcaklık", "döküntü", "peteşi", "kurdeşen", "şişmiş", "şişlik", "kusma",
    "istifra", "hasta", "ishal", "kabız", "kabızlık",
    "kan", "reaksiyon",
    "hasta", "rahatsız", "bitkin", "iştahsız", "yemiyor", "yemeği bıraktı",
    "alerjik reaksiyon", "anafilaksi", "acil", "ambulans", "hastane", "doktor",
    "gp", "aile hekimi", "beslenmeyi reddediyor", "beslenmiyor",
    "kilo kaybı", "kilo almıyor", "ne sıklıkla", "kaç kez",
    "yemek istemiyor", "yemeyi reddediyor", "huysuz", "seçici", "nefret eder", "yemek fırlatıyor", 
    "sadece şunu yer",
    "soğuk algınlığı", "öksürük", "burun tıkanıklığı", "kulak enfeksiyonu", "kolik", "gaz",
    "reflü", "pamukçuk", "egzam", "diş çıkarma", "dişler", "aşı", "aşılama", "calpol", "parasetamol",
    "ibuprofen", "doz", "dozaj", "ilaç", "dil bağı", "konak",
    "banyo", "yıkanma", "yüzme", "havuz", "beşik", "park yatak",
    "puset", "bebek arabası", "oto koltuğu", "mama sandalyesi", "önlük",
    "sterilize", "sterilizatör", "mama", "emzik", "bez", "bezleme", "ıslak mendil", "uyku", "şekerleme",
    "uyuma", "uyuyor", "ağlama", "huzursuz", "rutin", "kreş", "bakıcı",
    "hamile", "gebelik", "bekliyor", "doğum", "doğan", "bebek partisi", "vaftiz",
    "hediye", "komşu", "kardeşim", "kuzenim", "arkadaşım", "yeğenim", "torunum",
    "içmek istemiyor", "içmeyi reddediyor", "şişede", "şişeyle",
    "ne kadar su", "ne kadar meyve suyu",
)

# Süt miktarı, besleme sayısı: Kendi özel satırı olan süt soruları.
_HOW_MUCH_MILK = (
    "kaç besleme", "kaç biberon", "kaç ons", "kaç ml", "günlük besleme", "günlük biberon",
    "süt miktarı", "formül mama ne kadar", "anne sütü ne kadar",
    "nasıl beslemeliyim", "ne kadar vermeliyim", "bebeğime ne kadar vermeliyim",
    "ne kadar süt", "ne kadar anne sütü",
)

# Evcil hayvanlar için benzer engellemeler.
NOT_A_BABY = ("köpek yavrusu", "köpek", "kedi yavrusu", "kedi",
               "veteriner", "hamster", "gine", "tavşan", "kum", "kafes", "hayvan",
               "evcil hayvan", "kuzu", "buzağı", "tay", "civciv", "papağan", "akvaryum")

# Ek gıdaya başlangıç soruları aile tablosundaki ilgili satırda yanıtlanır.
WEANING_ELSEWHERE = ("ek gıda", "ek gıdaya geçiş", "parmak gıda")

# Vücuttaki yumrular sağlık sorusudur, dokuyla ilgili değildir.
A_BODY_LUMP = ("yumru", "şişlik", "deri altında",
               "koltuk altı", "boyun", "kasık", "baş", "meme", "testis",
               "skrotum", "diş eti", "yanak", "bombelenme",
               "sırt", "popo", "karın", "bacak", "uyluk", "omuz", "göğüs", "alın",
               "kol altı", "bez bölgesi", "cilt")

# Aylarla ilgili olmayan ifadeler. Sözleşmeler, abonelikler vb.
NOT_AN_AGE = ("sözleşme", "üyelik", "abonelik", "kira", "kira sözleşmesi", "garanti", 
               "sigorta", "kredi", "taksit", "spor salonu", "telefon sözleşmesi",
               "mobil hat", "geniş bant", "iptal", "ihbar süresi",
               "r harfi olmadan", "r harfi ile", "yılın zamanı")

# Baharatlar kendi satırlarında yanıtlanır.
SPICE_NAMES = ("tarçın", "kimyon", "zerdeçal", "paprika", "muskat", "kişniş", "kakule",
               "safran", "köri", "acı biber", "karabiber", "beyaz biber", "baharat karışımı", 
               "yenibahar", "garam masala", "baharatlar", "otlar", "hafif köri")

# Vücutla ilgili su soruları (dehidrasyon vb.).
NOT_ABOUT_WATER = ("susuzluk", "dehidrasyon", "hidrasyon", "diüretik", "elektrolit")

# İş hayatı soruları.
JOB_WORDS = ("iş", "meslek", "yeni iş", "iş teklifi", "işten ayrılmak", "patron", "işveren", 
              "çalışan", "kariyer", "istifa", "istifa etmek", "ihbar süresi", "mülakat", "maaş")

STAND_DOWN = (NOT_A_MENU + _HOW_MUCH_MILK + NOT_A_BABY + WEANING_ELSEWHERE + NOT_AN_AGE
              + SPICE_NAMES + NOT_ABOUT_WATER + JOB_WORDS)

# Bebek kitapları hazır olma soruları değildir.
BOOK_WORDS = ("kitap", "roman", "resimli kitap", "hikaye", "masal", "okumak",
              "yüksek sesle okumak")

# --- yaş tablosu -------------------------------------------------------------------------
STAGES = (
    {"from": 0, "until": 5,
     "reply": "Yaklaşık altı aya kadar bir bebeğin ihtiyacı olan tek şey süttür; dört aydan önce "
              "katı gıdaya başlamak önerilmez. Eğer bebek daha aç göründüğse, çözüm daha fazla süt vermektir - "
              "erken başlamadan önce lütfen aile hekiminize veya çocuk doktorunuza danışın."},
    {"from": 6, "until": 8,
     "reply": "Bu yaşta süt hâlâ ana besindir, bu nedenle yemeyi bir pratik olarak görün: Günde iki veya "
              "üç kez küçük porsiyonlarda, bebeğin tutabileceği yumuşak gıdalar verin - pişmiş havuç veya "
              "brokoli, kızarmış ekmek şeritleri, muz, sade yoğurt, ezilmiş mercimek. Reaksiyonu kolayca "
              "fark edebilmek için her seferinde sadece tek bir yeni gıda tanıtın ve bunları birkaç gün "
              "ara ile verin."},
    {"from": 9, "until": 11,
     "reply": "Artık sütün yanına günde üç öğün yemek eklenir ve yedikleri önem kazanmaya başlar: "
              "Kendi yemeğinizin küçük parçalara ayrılmış halleri, kemikleri çıkarılmış yumuşak et veya "
              "balık, makarna, fasulye ve mercimek, meyveler, tam yağlı süt ürünleri. İlave tuz veya şeker "
              "eklemeyin ve birinci yaş gününe kadar asla bal vermeyin."},
    {"from": 12, "until": None,
     "reply": "Bir yaştan itibaren ailenin yediği her şeyi yiyebilirler: Üç ana öğün ve iki ara öğün, "
              "günde yaklaşık 350 ila 400 ml tam yağlı inek sütü ve ilave tuzsuz gıdalar. Bal artık güvenle "
              "verilebilir."},
)

# Rakamların yazı ile yazılmış hali.
_NUMBER_WORDS = ("bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz",
                 "on", "on bir", "on iki")

# --- hüküm tablosu ------------------------------------------------------------------
FOODS = (
    {"names": ("yoğurt", "yoğurtlar", "süzme yoğurt", "grek yoğurdu", "kefir", "skyr"),
     "reply": "Evet, sade tam yağlı yoğurt altı aydan itibaren uygundur. Meyveli hazır yoğurtlar yerine "
              "doğal veya süzme yoğurt tercih edin (meyveliler genellikle şeker doludur) - içine meyveyi "
              "kendiniz ezip karıştırın ve yoğurdu içecek olarak değil, öğünle birlikte verin."},
    {"names": ("peynir", "peynirler", "beyaz peynir", "kaşar", "parmesan", "mozarella", "krem peynir",
               "bri", "kamember", "rokfor", "gorgonzola", "keçi peyniri", "feta"),
     "reply": "Evet, altı aydan itibaren küçük miktarlarda verilebilir çünkü peynir tuzludur: Küçük bir çocuk "
              "için günde yaklaşık 25 g yeterlidir. Pastörize peynirleri tercih edin - bri, kamember ve mavi "
              "peynirler çiğ tüketilmemeli, iyice pişirilerek verilmelidir."},
    {"names": ("yumurta", "yumurtalar", "çırpılmış yumurta", "haşlanmış yumurta", "omlet"),
     "reply": "Evet, altı aydan itibaren iyice pişmiş halde verilebilir: Çırpılmış yumurta, çatalla ezilmiş katı "
              "yumurta veya şerit şeklinde kesilmiş omlet. Yumurtaların iyice piştiğinden emin olun; beyazı ve "
              "sarısı tamamen katılaşmış olmalıdır."},
    {"names": ("çilek", "çilekler", "ahududu", "böğürtlen", "yaban mersini", "meyveler", "berry"),
     "reply": "Evet, altı aydan itibaren - onları ikiye veya dörde bölün, çünkü yuvarlak meyveler boğulma tehlikesi "
              "yaratır. Meyveler asidik olduğu için bez bölgesinde kızarıklığa neden olabilir, bu bir alerji "
              "değildir; ağız çevresindeki ve kendiliğinden geçen kızarıklıklar genellikle aynı sebeptendir."},
    {"names": ("yer fıstığı ezmesi", "yer fıstığı", "fıstık", "badem ezmesi", "kuruyemiş", "fındık", "badem", "kaju"),
     "reply": "Evet, hatta erken tanıtmak daha iyidir: Altı aydan itibaren kızarmış ekmek üzerine ince bir tabaka "
              "pürüzsüz fıstık ezmesi veya yulaf lapasına karıştırılmış halde verilebilir. Asla tek başına bir kaşık "
              "dolusu veya bütün kuruyemiş vermeyin - bunlar boğulma riskidir, bu yüzden sadece ezme veya toz halini "
              "kullanın. İyi oldukları bir gün sabah saatlerinde deneyin ve haftalık rutinlerine ekleyin."},
    {"names": ("kuru üzüm", "sultana", "kuru meyve", "kuru kayısı", "erik", "hurma", "kuş üzümü", "yaban mersini"),
     "reply": "Evet, altı aydan itibaren ama mutlaka doğrayın: Bütün bir kuru üzüm küçük bir boğazı tıkayabilir ve "
              "dişlere yapışabilir, bu yüzden her birini ortadan bölün. Atıştırmalık olarak değil, öğünle birlikte "
              "verin ve günde küçük bir avuçla sınırlayın. Kuru meyveler günlük meyve ihtiyacına sayılır, bu yüzden "
              "taze meyve yerine geçmezler - ve asla şeker eklenmiş veya yoğurt kaplı olanları vermeyin."},
    {"names": ("çay", "çaylar", "yeşil çay", "bitki çayı", "papatya çayı", "nane çayı", "meyve çayı", "kahve", 
               "kola", "enerji içeceği", "kafein", "gazlı içecek", "diyet kola"),
     "extra": ("çocuk", "çocuklar", "evlat", "yürümeye başlayan", "genç", "okul", "12", "12 yaş altı", "10", "14",
               "susuz", "dehidratasyon", "hidrasyon"),
     "bias": 3,
     "reply": "Hayır, içecek olarak vermeyin: Çay ve kahve, küçük bir vücudun ihtiyaç duymayacağı kafein içerir ve "
              "çaydaki tanenler demirin emilimini engeller, bu da özellikle ilk iki yılda çok önemlidir. Kola, enerji "
              "içecekleri ve gazlı içecekler aynı zamanda şeker nedeniyle zararlıdır. Bitki çayları da bebekler için "
              "önerilmez. Temel içecekler anne sütü veya mamadır; bir yaştan itibaren ise inek sütü ve yemeklerle "
              "beraber açık kapta sunulan sudur."},
    {"names": ("ciğer", "kuzu ciğeri", "tavuk ciğeri", "böbrek", "paçanga", "pate"),
     "reply": "Ciğer altı aydan itibaren uygundur ancak haftada en fazla bir kez verilmelidir: Vitamin A ve demir açısından "
              "çok zengindir ve fazla vitamin A vücutta birikir. İyice pişirin, ezip mevcut yedikleri bir şeye karıştırın. "
              "Pate tarzı ürünler tuzlu olabilir, bu yüzden bunları birinci yaş sonrasına bırakın ve az miktarda verin."},
    {"names": ("cips", "patates cipsi", "kraker", "puff"),
     "reply": "Hayır, bir yaştan önce vermeyin ve sonrasında da nadiren verin: Cipsler tuzludur ve boğulma riski yaratır. "
              "Tuzlu patates kızartmaları için de aynısı geçerlidir. Tuzsuz sebze çubukları, kızarmış ekmek veya az miktarda "
              "peynir aynı doygunluğu tuzsuz şekilde sağlar."},
    {"names": ("buğday", "soya", "susam", "gluten"),
     "reply": "Evet, altı aydan itibaren ve erken tanıtmak önemlidir: Buğday, soya ve susam ilk yıl verilmesi gereken "
              "üç ana alerjendir. Hepsini tek tek, çocuğun sağlıklı olduğu bir gün sabah saatlerinde tanıtın. "
              "Ekmek, makarna, tahıllar, tofu ve tahin bu gruba girer. Bir gıdayı tanıttıktan sonra, bırakmadan "
              "haftada birkaç kez vermeye devam edin."},
    {"names": ("inek sütü", "tam yağlı süt", "yarım yağlı süt"),
     "reply": "On iki aydan önce içecek olarak vermeyin: Bebekler için çok az demir ve çok fazla tuz/protein içerir. "
              "Altı aydan itibaren yemeklerde veya kahvaltılık gevreklerin içinde kullanabilirsiniz. Bir yaştan itibaren "
              "günde yaklaşık 350 ila 400 ml tam yağlı inek sütü verebilirsiniz."},
    {"names": ("su", "meyve suyu", "şurup", "portakal suyu", "elma suyu", "smoothie", "sütlü içecek"),
     "own_ask": _the_water_ask,
     "extra": ("yürümeye başlayan", "litre", "2 yaş", "3 yaş", "4 yaş",
               "çocuk", "çocuklar", "ben içerim", "içmeli miyim",
               "ne kadar vermeliyim"),
     "reply": "Altı aydan önce vermeyin - süt onların tek ihtiyacıdır ve ekstra su mineral dengesini bozabilir. "
              "Altı aydan itibaren, yemeklerle beraber açık kapta az miktarda su sunun; birkaç yudum yeterlidir. "
              "Meyve suyu veya şuruplara hiçbir yaşta gerek yoktur: Eğer verecekseniz, on iki ayı bekleyin, "
              "bolca seyreltin ve biberon yerine bardakta, öğün sırasında verin."},
    {"names": ("tuz", "tuzlu", "bulyon", "et suyu", "sos", "pastırma", "sucuk", "sosis", "marmite", "soya sosu", 
               "piyaz fasulyesi", "ketçap", "mayonez", "çorba", "tuzlu tereyağı"),
     "reply": "Bir yaşına kadar yemeklerine hiç tuz eklemeyin, sonrasında da çok az ekleyin: Bebeğin böbrekleri tuzu "
              "tolere edemez. Bu durum bulyonları, hazır sosları, sucuk ve salam gibi işlenmiş etleri eler - onların "
              "porsiyonunu ayrı pişirin ve kendi tabağınızı sonra tatlandırın."},
    {"names": ("şeker", "tatlı", "çikolata", "bisküvi", "kek", "jöle", "reçel", "marmelat", "sütlaç", "muhallebi"),
     "reply": "İki yaşına kadar şekere hiç gerek yoktur ve mümkünse bu şekilde kalması en iyisidir, çünkü erken yaşta "
              "şekere alışmak daha sonra tatlı gıdaları tercih etmelerine neden olur. Tatlı ihtiyacı için meyveler, "
              "atıştırmalık için ise peynir veya kızarmış ekmek çok daha sağlıklı seçeneklerdir."},
    {"names": ("üzüm", "çeri domates", "kiraz", "zeytin", "sosis"),
     "reply": "Evet, ama mutlaka kesin: Üzümler, çeri domatesler ve zeytinler boyuna dörde bölünmeli, sosisler ise "
              "boyuna şeritler haline getirilmelidir; çünkü yuvarlak şekiller küçük bir boğazı tıkayabilir. "
              "Üzümler, yürümeye başlayan çocukların en çok boğulduğu gıdadır; mısır patlağı ise dört yaştan önce "
              "verilmemelidir."},
    {"names": ("mısır patlağı", "patlamış mısır", "mısır cipsi"),
     "reply": "Hayır, yaklaşık dört yaşından önce vermeyin: Mısır patlağı hafif, serttir ve küçük soluk borusuna "
              "yerleşmeye çok müsait bir şekildedir; üzümlerden sonra en riskli gıdadır. Mısır cipsleri de hem aynı "
              "şekle sahiptir hem de tuzludur. Cipsleri ise bir yaştan sonra, oturur pozisyonda ve nadiren verin."},
    {"names": ("pirinç patlağı", "mısır patlağı", "yulaf patlağı", "galeta", "kraker", "etimek"),
     "reply": "Evet, altı aydan itibaren verilebilir ve cımbız kavrama becerilerini geliştirir - ancak paketi "
              "okuyun, çünkü bebek reyonundaki en tuzlu şeyler bunlardır. Tuzsuz pirinç patlakları ve sade yulaf "
              "krakerleri tercih edin; etimekler genellikle şeker içerdiği için onları yemek olarak değil, "
              "bisküvi gibi düşünün."},
    {"names": ("salatalık", "domates", "biber", "dolmalık biber", "kırmızı biber", "yeşil biber", "marul", 
               "kereviz", "turp", "yeşil soğan", "pancar", "çiğ havuç", "havuç dilimleri"),
     "reply": "Evet, altı aydan itibaren çiğ veya pişmiş: Parmak uzunluğunda kesilmiş salatalık ve domates, bebeğin "
              "tutabileceği ve çiğneyebileceği en kolay ilk parmak gıdalardır. Kiraz domates ve zeytinleri boyuna lahana "
              "kesip dörde bölün, kereviz saplarının liflerini temizleyip öyle verin."},
    {"names": ("tofu", "soya peyniri", "edamame", "soya fasulyesi", "tempeh"),
     "reply": "Evet, altı aydan itibaren iyice pişmiş halde: Şeritler halinde kesilmiş tofu çiğnemek için yeterince "
              "yumuşaktır ve piştiği sosun tadını alır. Soya içerdiği için yer fıstığı gibi tanıtın - ilk başta "
              "az miktarda verin, iki saat gözlemleyin ve tuzlu marinatlardan kaçının."},
    {"names": ("quorn", "miyoprotein", "etli mantar", "sebze kıyması", "vejetaryen kıyma"),
     "reply": "Evet, altı aydan itibaren iyice pişmiş ve küçük parçalanmış halde: Quorn, soyadan ziyade bir fungal "
              "proteindir ve düşük tuz oranlarıyla bebekler için uygundur. Tam bir gıda değil, protein alternatifi "
              "olduğu için mercimek, fasulye veya az miktarda et gibi demir açısından zengin gıdalarla birlikte verin."},
    {"names": ("sushi", "sashimi", "çiğ balık", "çiğ karides", "füme somon", "füme uskumru", "kürlenmiş balık", "istiridye"),
     "reply": "Sushinin içindeki balık pişmişse uygundur: Pişmiş karidesli, somonlu veya sebzeli roll'lar altı aydan "
              "itibaren iyi bir parmak gıdadır. Parazitler ve kılçıklar nedeniyle çiğ balık ve deniz ürünleri için "
              "beş yaşına kadar bekleyin. Füme somon kürlenmiştir ve tuzludur, bu yüzden nadiren küçük parçalar halinde "
              "verilebilir.",
     "bias": 2},
    {"names": ("balık", "somon", "ton balığı", "morina", "karides", "deniz ürünü", "midye"),
     "reply": "Evet, iyice pişmiş ve tüm kılçıkları temizlenmiş halde - balığı didikleyin ve parmaklarınızla kontrol edin. "
              "Somon gibi yağlı balıklar haftada bir veya iki kez tüketilmelidir. Köpekbalığı, kılıç balığı ve "
              "marlin gibi ağır metaller içeren balıklardan uzak durun; ton balığını haftada en fazla bir küçük konserve "
              "ile sınırlayın."},
    {"names": ("tost", "ekmek", "ingiliz ekmeği", "pita", "galeta", "kraker", "çapati", "nan ekmeği", "dürüm", "bagel", "scone"),
     "reply": "Evet, altı aydan itibaren - tost şeritleri, bebeğin tutabilmesi nedeniyle en kolay ilk gıdalardan biridir. "
              "Beyaz, tam buğday veya karışık ekmekler uygundur; ekmeğin kendisinde zaten tuz bulunduğu için ekstra tuz "
              "eklemeyin."},
     "pronoun": True,
     "extra": ("bir kadeh", "kadeh kaldırmak", "konuşma", "hitabet", "düğün", "cenaze", "birkaç kelime etmek")},
    {"names": ("muz", "muzlar"),
     "reply": "Evet, altı aydan itibaren ve en kolay ilk gıdalardan biridir: Ezerek veya bebeğin tutabileceği parmak "
              "uzunluğunda parçalara bölerek verin. Tatlı ve yumuşak olduğu için, başka hiçbir şeyi kabul etmedikleri "
              "günlerde kurtarıcıdır."},
    {"names": ("avokado", "avokadolar", "guacamole"),
     "reply": "Evet, altı aydan itibaren: Olgun avokadoyu tost şeritleri üzerine ezerek veya kabuğunu tutacak şekilde "
              "dilimleyerek verin. İçindeki yağlar büyüyen bir bebeğin ihtiyaç duyduğu türdedir ve nötr tadı güçlü tatların "
              "yanına yakışır."},
    {"names": ("brokoli", "karnabahar", "kabak", "havuç", "havuçlar", "tatlı patates", "bal kabağı", "yerselbem", 
               "bezelye", "taze fasulye", "ıspanak", "kara lahana", "pırasa", "şalgam", "kuşkonmaz", "plantain", 
               "mantar", "mantarlar", "brüksel lahanası", "karnabahar graten"),
     "reply": "Evet, altı aydan itibaren, parmaklarınızla ezebileceğiniz kadar yumuşak pişmiş halde - bir brokoli çiçekli "
              "veya havuç çubuğu, bebeğin tutabileceği bir sap görevi görür. Reddedilenleri teklif etmeye devam edin: "
              "Bir sebzenin kabul edilmesi on denemeyi bulabilir."},
    {"names": ("patates", "patatesler", "püre"),
     "reply": "Evet, altı aydan itibaren: Az miktarda alışık olduğu süt veya tuzsuz tereyağı ile hazırlanmış patates "
              "püresi veya şeritler halinde yumuşak fırın patates. Haşlama suyuna veya üzerine tuz eklemeyin; "
              "tuzlu ve sert olan cipslerden ve kızartmalardan uzak durun."},
    {"names": ("makarna", "burgu", "penne", "macaroni", "spagetti", "noodle"),
     "reply": "Evet, yaklaşık altı aydan itibaren, nesneleri kavrayabildiklerinde: Burgu veya penne gibi şekiller "
              "spagettiden daha kolay tutulur. Paket üzerindeki süreden bir dakika daha fazla pişirerek yumuşattığınızdan "
              "emin olun. Uzun makarnaları kesin ve soslardaki tuz oranını düşük tutun."},
    {"names": ("pirinç", "kuskus", "kinva", "bulgur"),
     "reply": "Evet, altı aydan itibaren, yumuşak pişmiş - püre halinde veya tutabilecekleri yapışkan toplar şeklinde. "
              "Haşlama suyuna tuz eklemeyin. Pişmiş pirinç konusunda dikkatli olun: Hızlıca soğutun, bir saat içinde "
              "buzdolabına koyun ve sadece bir kez, her yeri iyice ısınacak şekilde yeniden ısıtın."},
    {"names": ("hummus", "humus", "nohut"),
     "reply": "Evet, altı aydan itibaren: Tost şeritlerinin üzerine incece sürün veya pita ekmeğine banmalarını sağlayın; "
              "bu bir porsiyon protein sayılır. Hazır humuslar tuzlu olabilir, bu yüzden ev yapımı olanlar daha sağlıklıdır."},
    {"names": ("mercimek", "dhal", "fasulye", "kırmızı fasulye", "nohut", "baklagiller"),
     "reply": "Evet, altı aydan itibaren: Kırmızı mercimek, kaşıkla veya ekmekle yiyebilecekleri yoğun bir püre haline "
              "gelir; ezilmiş fasulyeler de aynı şekilde soslara eklenebilir. Baklagiller iyi bir demir kaynağıdır ve "
              "biraz limon veya domates demirin emilimini artırır."},
    {"names": ("mango", "kavun", "karpuz", "şeftali", "armut", "erik", "nektarin",
               "yaban mersini", "ahududu", "kivi", "kiwiler", "ananas", "hindistan cevizi",
               "rendelenmiş hindistan cevizi", "çilek", "böğürtlen", "kirazlar",
               "kayısı", "papaya", "incir", "portakal", "satsuma",
               "mandalina", "klementin"),
     "reply": "Evet, altı aydan itibaren: Tutabilecekleri şeritler veya dilimler halinde yumuşak ve olgun meyveler. "
              "Kabuklu dilimler kemirmek için bir sap oluşturur. Yuvarlak meyveleri mutlaka kesin - meyveleri ikiye, "
              "üzümleri boyuna - ve onlar yerken yanlarından ayrılmayın."},
    {"names": ("tavuk", "dana", "et", "kuzu", "kıyma", "etler"),
     "reply": "Evet, altı aydan itibaren: Tutabilecekleri yumuşak pişmiş et şeritleri veya sosa karıştırılmış kıyma; "
              "bunlar, altı aylık bir bebeğin hızla tükettiği demirin en iyi kaynağıdır. İyi pişmiş tavuk şeridi veya "
              "kuzu pirzolası kemiği, kıkırdaklar ve küçük kemikler temizlendikten sonra kemirmek için idealdir."},
    {"names": ("yulaf lapası", "yulaf", "tahıllı gevrek", "bebek pirinci"),
     "extra": ("şişe", "biberon", "şişede", "biberonla", "mama ile besleme"),
     "reply": "Evet, altı aydan itibaren ve alışılmış sütleriyle hazırlanmış sade yulaf lapaları, şeker veya tuz "
              "eklenmiş bebek tahılları kadar besleyicidir. Bebek pirinci neredeyse tamamen nişastadır, bu yüzden "
              "besleyici değeri düşük olmasına rağmen çocuğu tok tutar."},
)

_FIRST_FOODS = (
    "Kaşıkla beslemektense, bebeğin kendi tutabileceği yumuşak gıdalarla başlayın: Pişmiş havuç veya brokoli, "
    "kızarmış ekmek şeritleri, olgun armut, muz, avokado veya bir kaşık sade yoğurt. Reaksiyonu kolayca fark "
    "edebilmek için tek seferde tek bir yiyecek tanıtın ve arada birkaç gün bırakın. Çok aç olmadıkları bir saate "
    " denk getirerek önce sütlerini verin. Başlangıçta birkaç kaşık veya birkaç çubuk yeterlidir; dokuzuncu ayda "
    "yarım avuç içi, bir yaşında ise yaklaşık bir avuç içi kadar yemek yeterli olur. Doktorunuz aksini belirtmedikçe "
    "ideal başlangıç zamanı altı aydır.")

_WHAT_TO_FEED = ("ne verebilirim", "ne vermeliyim", "ne versem", "ne yemek", "hangi yiyecekler", 
                  "ne kadar", "kaç tane", "ne sıklıkla", "ne zaman", "uygun mu", "verebilir miyim", 
                  "besleyebilir miyim", "başlayabilir miyim", "yiyebilir mi", "nereye başlamalıyım")


def _text(understood):
    """Satırı küçük harfler, rakamlar ve tüm karakterlerle birlikte döner."""
    words = understood.get("words") if isinstance(understood, dict) else None
    if isinstance(words, (list, tuple)) and words:
        return " ".join(str(word) for word in words).lower()
    return str((understood or {}).get("clean") or "").lower()


_AGE_FIGURE = re.compile(r"\b(\d{1,2})\s*-?\s*(ay|aylar|afta|hafta|yil|yillar|yas)\b")


def _age_in_the_chat(memory, understood):
    """Konuşmanın bir veya iki tur önce verdiği yaş bilgisini döner."""
    words = {str(word).lower() for word in (understood.get("words") or ())}
    if not words & set(_THE_CHILD):
        return None
    turns = memory.get("turns") if isinstance(memory, dict) else None
    if not isinstance(turns, list):
        return None
    said_now = str(understood.get("clean") or "").strip().lower()
    for turn in reversed(turns):
        if not isinstance(turn, dict):
            continue
        text = str(turn.get("user") or "").strip().lower()
        if not text or text == said_now:
            continue
        numbers = [{"value": int(match.group(1)), "unit": match.group(2)}
                   for match in _AGE_FIGURE.finditer(text)]
        age = _age_in_months({"clean": text, "words": text.split(), "numbers": numbers})
        if age is not None:
            return age
    return None


def _age_in_months(understood):
    """Satırdaki yaşı ay cinsinden döner."""
    for number in understood.get("numbers") or ():
        if not isinstance(number, dict):
            continue
        value = number.get("value")
        if not isinstance(value, int) or value < 0:
            continue
        unit = str(number.get("unit") or "").lower()
        if unit.startswith("ay"):
            return value
        if unit.startswith("yil") or unit.startswith("yaş"):
            return 12 * value
        if unit.startswith("hafta"):
            return 0
    said = _text(understood)
    if re.search(r"\bbebek (bir|1)\b", said) or re.search(r"\b(bir|1) yasinda\b", said):
        return 12
    for words in _NUMBER_WORDS:
        if re.search(r"\b%s\s+ay\b" % words, said):
            return _NUMBER_WORDS_AT[words]
        if re.search(r"\b%s\s+yasinda\b" % words, said):
            return 12 * _NUMBER_WORDS_AT[words]
    if any(re.search(r"\b%s\b" % word, said) for word in _OLDER_CHILD_WORD):
        bare = re.search(r"\b(?:%s)\s+(?:is\s+|are\s+|aged\s+|at\s+|of\s+)?(\d{1,2})\b"
                         r"(?!\s*(?:month|months|mth|mths|week|weeks|wk|wks|day|days|stone|"
                         r"kilos|kilo|kg|lbs|pounds)\b)"
                         % "|".join(_OLDER_CHILD_WORD), said)
        if bare and 2 <= int(bare.group(1)) <= 19:
            return 12 * int(bare.group(1))
    if re.search(r"\b(toddler|toddlers)\b", said):
        return 12
    if re.search(r"\b(yenidogan|yenidoganlar)\b", said):
        return 0
    return None


_NUMBER_WORDS_AT = {word: index + 1 for index, word in enumerate(_NUMBER_WORDS)}


def _stage(understood):
    """Yaşa göre ilgili aşamanın yanıtını döner."""
    age = _age_in_months(understood)
    if age is None:
        return None
    for stage in STAGES:
        until = stage["until"]
        if age >= stage["from"] and (until is None or age <= until):
            return stage["reply"]
    return None


_MILK_WORDS = ("süt", "anne sütü", "sağılmış süt", "sağılma")
_MILK_HOW_MUCH = ("ne kadar", "kaç adet", "ne sıklıkla", "süt miktarı", "anne sütü miktarı",
                  "kaç ons", "kaç ml",
                  "hangi süt", "ne tür süt", "en iyi süt", "doğru süt")
_NOT_A_BABY_MILK = ("yürümeye başlayan", "2 yaş", "iki yaş", "3 yaş", "üç yaş",
                    "4 yaş", "dört yaş", "5 yaş", "beş yaş", "çocuk", "çocuklar", 
                    "Ben içerim", "ben içmeliyim", "benim", "yetişkin", "pompa",
                    "sağmak", "tarif", "latte", "cappuccino", "protein", "kalsiyum")

_A_DRINK = ("içmek", "içer", "içiyor", "sahip olmak", "ihtiyaç", "almak")
_A_COUNT = ("kaç ons", "kaç ml", "onslar", "mililitreler")
_THE_CHILD = ("o", "onu", "ona")

_MILK_UNDER_SIX = (
    "Altı aydan önce tek besin süttür, bu yüzden sabit bir miktar yoktur: 24 saatte 8 ila 12 "
    "kez, bebek talep ettikçe gündüz ve gece beslenmelidir. Günde altı veya daha fazla ıslak bez "
    "ve beslenme sonrası sakinleşen bir bebek, yeterli süt aldığını gösterir; tartı sonucu "
    "miktarlardan daha net bilgi verir. Şişeye asla başka bir şey eklemeyin - tahıllar olmaz, "
    "çok sıcak olmadığı sürece su verilmez.")
_MILK_SIX_TO_TWELVE = (
    "Altı ile on iki ay arasındakiler için günde dört veya beş besleme şeklinde toplam 500 ila "
    "600 ml anne sütü veya formül mama uygundur. Yemekler sütün yerine değil, yanına eklenir: "
    "Birinci yaşa kadar süt ana içecek olmaya devam eder ve ıslak bez sayısı yeterliliği göstermeye devam eder.")
_MILK_OVER_ONE = (
    "Bir yaştan itibaren, biberon yerine bardakta günde yaklaşık 350 ila 400 ml tam yağlı inek sütü "
    "verilmelidir: Bu miktar, yemeklerin önünü kapatmadan gerekli kalsiyumu sağlar; 500 ml üzeri "
    "tüketim gıdalardaki demir emilimini azaltabilir.")

_WATER_UNDER_SIX = (
    "Altı ay altındakilere hiç su verilmez: Süt yeterlidir ve ekstra su küçük bir vücuttaki tuz dengesini "
    "bozabilir. Altı aydan itibaren, yemeklerle birlikte açık kapta az miktarda su sunun - birkaç yudum "
    "yeterlidir, bebek ihtiyacı olanı kendisi alacaktır. Bir yaştan itibaren, her öğünde ve istedikleri "
    "zaman su verilmelidir; işte o zaman günde yaklaşık bir litrelik bir ölçü anlam kazanır.")
_WATER_OVER_ONE = (
    "Her öğünde ve istedikleri zaman su verin: Günde yaklaşık bir litre, yürümeye başlayan çocuklar "
    "için standarttır ve içtikleri süt de buna dahildir. Bardağı ulaşabilecekleri bir yerde bırakın "
    "ve rahatça doldurun. Altı ay altına hiç verilmemesinin sebebi mineral dengesini bozmasıydı, "
    "doktorunuz söylemedikçe bu döneme geri dönmeyin.")
_WATER_NO_AGE = (
    "Suyu her öğünde ve istek üzerine verin: Günlük yaklaşık bir litre, okul çağına kadar olançocuklar "
    "için uygun bir rakamdır. Suya erişimi kolay olsun. Ancak altı ay altındaki bebeklere, doktora "
    "danışmadan su vermekten kaçının.")

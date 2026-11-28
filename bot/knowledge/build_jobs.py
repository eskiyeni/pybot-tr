"""Bir şeyin kurulması: ne kadar sürdüğü ve nelere ihtiyaç duyulduğu hakkında bilgi sağlar.

Yanıtlar şeridi bu alanı yönetir. Bir kulübe, oyun evi veya demonte gardırop kurmadan önce 
genelde iki soru sorulur - ne kadar sürer ve nelere ihtiyacımız var - ve bot daha önce 
bu sorulara yanıt vermiyordu: bir kulübe sipariş edildiğinde "kurmak ne kadar sürer" ve 
"hangi aletlere ihtiyacımız olacak" soruları arama engellerine takılıyordu, oysa bir 
tamiratın kendi süresi ("bulaşık makinesini tamir etmek ne kadar sürer") ve bir rafın 
kendi bağlantı elemanları vardır.

Neden kendi alanına sahip: Kurulum işlemi bir arıza veya bir şeye boya atmak değildir. 
Bakım, tamirat ve kullanım ömrü satırlarının hepsi aynı isimleri (kulübe, veranda, çit paneli) 
aynı soruyla ("ne kadar") eşleştirir, bu yüzden rakamlardan oluşan bir tablo onların arasında 
olsaydı yanlış soruya yanıt verirdi. Burada konu kurulumdur ve soru hangi yarının ödeneceğini 
belirler; böylece bir tablo bir kulübeye, bisiklet deposuna, gazebo'ya ve şifonyere yanıt verir 
ve yeni bir iş, yeni bir satır yerine tek bir veri satırıdır.
"""
from .lookup import entry as _entry

ANSWERS = ("home-and-diy",)

# Her iş üç cümle taşır: ne kadar sürdüğü, neye ihtiyaç duyduğu ve o işte ters gidebilecek şeyler. 
# Üçüncü cümle, yanıtı okumaya değer kılan kısımdır - teraziye alınmamış bir kulübe, kare olmayan 
# bir çerçeveye göre kesilmiş cam - ve her iki durumda da aynıdır.
_BUILD_JOBS = (
    # Dar kapsamlı isimler önce gelir: "bisiklet kulübesi", "kulübe" kelimesini kapsar ve eşleşen 
    # ilk demet, kişinin aldığı rakamlardır.
    (("bisiklet kulübesi", "bisiklet deposu", "bisiklet saklama alanı"),
     "İki kişi için bir veya iki saat sürer; zemin hazırlığı işin tamamıdır.",
     "Duvar delme uçlu bir matkap, bir anahtar, bir su terazisi ve bir mezura; duvar bağlantı "
     "aparatları içinden çıkar ancak yer ankrajı çıkmaz.",
     "Kurulmasının yanı sıra yere sabitlenmelidir, aksi takdirde ilk sert rüzgar çatısını ve "
     "iskeletini alıp götürür."),
    (("yaz evi", "bahçe evi", "kütük ev"),
     "İki kişi: kütük stilindekiler için iki gün sürer; zemin ve çatı için birer gün ayrılmalıdır.",
     "Matkap ve tornavida, su terazisi, merdiven, klemensler, testere ve plastik tokmak; pencereler "
     "ve çatı keçesi içinden çıkar.",
     "Zemini birkaç milimetre toleransla düzleyin ve kapıları takmadan önce ahşabın oturması için "
     "bir hafta bekleyin, aksi takdirde ikinci ayda kapılar sıkışmaya başlar."),
    (("gazebo", "gazebolar", "açılır kapanır gazebo"),
     "Açılır kapanır modeller için iki kişiyle yirmi dakika; ahşap olanlar ise bir gün sürer.",
     "Açılır kapanır olanlar için kendi iskeleti ve kazıkları dışında bir şeye gerek yoktur; "
     "ahşap olanlar matkap, su terazisi ve plastik tokmak ister.",
     "Havasız bir günde bile her bacağı sabitleyin ve gergi halatlarını ekleyin, çünkü açılır "
     "kapanır bir gazebo aslında çatılı bir uçurtmadır."),
    (("tırmanma parkuru", "tırmanma çerçeveleri", "salıncak seti", "salıncak", "ahşap salıncak"),
     "İki kişi için bir gün sürer ve direk deliklerini kazmak işin yarısıdır.",
     "Direk deliği kazıcı, su terazisi, matkap ve tornavida, mezura, testere ve lokma takımı.",
     "Direkleri betona sabitleyin ve beton donmadan önce terazisini kontrol edin, ardından iki "
     "haftalık kullanım sonrası her vidayı tekrar sıkın."),
    (("yükseltilmiş yatak", "yükseltilmiş bahçe yatağı"),
     "İki kişi için bir öğleden sonra sürer; içini doldurmak kurmaktan daha uzun sürer.",
     "Testere, matkap ve tornavida, su terazisi, mezura ve astar için zımba tabancası.",
     "Ahşap emprenye edilmişse içini membran ile kaplayın ve suyun akması için tahtaların "
     "altında bir boşluk bırakın."),
    (("kulübe", "depo", "bahçe kulübesi"),
     "İki kişi: 8x6'ya kadar bir kulübe için bir gün sürer; zemini hazırlamak ise başlı başına bir gündür.",
     "Ahşap ve duvar delme uçlu matkap, mezura, su terazisi, merdiven, plastik tokmak, keçe için "
     "maket bıçağı ve tornavida; vidalar içinden çıkar ancak zemin çıkmaz.",
     "Önce plakalar veya ahşap çerçeve üzerine zemini düz ve teraziye getirin, çünkü her panel "
     "ona göre hizalanır - ayrıca duvarlar kapanmadan önce çıplak ahşabı boyayın veya koruyucu sürün."),
    (("oyun evi", "çocuk evi", "oyuncak ev"),
     "İki kişi: iki ila üç saat sürer; birbirine geçmeli plastik olanlar daha kısa sürer.",
     "Tornavida, plastik tokmak, su terazisi ve mezura; ahşap olanlar vidalarıyla gelir ancak "
     "nadiren zeminle gelir.",
     "Kapının hizalanması ve duvarların köşelerde birleşmesi için düz bir zemine, parke bir alana "
     "veya ahşap çerçeveye kurun."),
    (("sera", "cam sera"),
     "İki kişi: Alüminyum 6x8 bir sera için bir hafta sonu sürer ve bunun bir günü zemini düzeltmekle geçer.",
     "Duvar delme uçlu matkap, su terazisi, merdiven, mezura, klemensler ve silikon; cam klipsleri "
     "ve camlar çerçeveyle birlikte gelir.",
     "Camlar tam oturacak şekilde kesildiği için zemin birkaç milimetre hassasiyetle kare ve düz "
     "olmalıdır, aksi takdirde camlar girmez."),
    (("çit paneli", "çit panelleri", "lambri çit"),
     "Direkler dikildikten sonra iki kişi için panel başına yaklaşık bir saat sürer; direklerin "
     "oturması için bir gün beklenmelidir.",
     "Direk kazma küreği, su terazisi, matkap ve tornavida, testere ve ip hattı; bir panel hafiftir "
     "ancak rüzgarda yelken etkisi yaratır, bu yüzden her türlü rüzgarda bu iki kişilik bir iştir.",
     "Panelleri direklere sabitleyin, tersini yapmayın ve beton donana kadar uç direkleri destekleyin."),
    (("veranda", "deck", "deck tahtaları", "yükseltilmiş veranda"),
     "3x3 metrelik bir veranda tek kişi için iki veya üç hafta sonu sürer ve iskeleti işin çoğudur.",
     "Testere, matkap ve tornavida, ip hattı, su terazisi, gönye, klemensler ve paslanmaz vidalar.",
     "Tahtaları döşemeden önce iskeleti düzleyin ve kirişleri 400 mm ara ile yerleştirin; suyun "
     "akması için tahtalar arasında yaklaşık 5 mm boşluk bırakın."),
    (("gardırop", "dolaplar", "demonte", "demontele", "şifonyer", "yatak iskeleti", "kitaplık", "büfe"),
     "İki kişi: iki ila dört saat sürer; kapılar ve çekmeceler işin yarısıdır.",
     "Pozidriv tornavida, plastik tokmak, mezura ve kutudan çıkan Allen anahtarı; düşük torklu "
     "şarjlı bir vidalama bileklerinizi kurtarır.",
     "Halının veya düzleştirilmiş bir kutunun üzerinde yan yatırarak kurun ve bir metreden uzun "
     "her şeyi duvara sabitleyin, çünkü çekmecesi açık bir şifonyer devrilebilir."),
    (("mutfak ünitesi", "mutfak dolapları", "alt dolaplar", "üst dolaplar", "mutfak kabinleri",
       "mutfak kurmak", "mutfak montajı", "mutfak kurulumu"),
     "Beş ünitelik bir sıra, daha önce yaptıysanız bir gün, ilk kez yapıyorsanız iki veya üç gün sürer; "
     "tezgah ise başlı başına bir gündür.",
     "Su terazisi, klemensler, matkap ve tornavida, dekupaj testere, mezura ve takozlar.",
     "İlk üniteyi tamamen düz ve duvara kare olacak şekilde yerleştirip sonrakini ona sabitleyerek ilerleyin: "
     "ondan sonrası onu takip eder, yani başında harcanan on dakika tüm sırayı kurtarır."),
    (("trambolin", "trambolinler"),
     "İki kişi: bir veya iki saat sürer ve yayların takılması işin çoğudur.",
     "Genelde kutuda bulunan iki anahtar, eldivenler ve içinden çıkan yay çekme aparatı.",
     "Kılavuza uygun tavan yüksekliğinde, düz çimene kurun, ilk zıplamadan önce ağı takın ve "
     "bacakları sabitleyin."),
)

# "Ne kadar sürer" sorusu süreyle ilgilidir, ancak bir şey hakkında sorulduğunda genellikle 
# kullanım ömrü kastedilir: bu satırlar yaşam süresi tablosu tarafından filtrelenir.
_A_TIME_ASK = ("ne kadar sürer", "kaç saat", "kaç gün", "ne kadar zaman", "kurulum süresi", 
               "kaç kişi", "bizden kaç kişi", "saatler sürer", "günler sürer", "bir hafta sonu", 
               "bir öğleden sonra", "bir günde", "kurmak ne kadar sürer", "inşa etmek ne kadar sürer", 
               "monte etmek ne kadar sürer")
_A_TOOLS_ASK = ("hangi aletler", "ne tür aletler", "alet", "aletler", "takım çantası", "toolkit",
                "ekipman", "nelere ihtiyacım var", "nalere ihtiyacımız olacak", "neler lazım", 
                "başka ne lazım", "alışveriş listesi", "ne satın almalıyım", "hangi parçalar")

# Bir işin yanında söylendiğinde, o işin kurulumuyla ilgili olmadığı anlamına gelen kelimeler: 
# kullanım ömrü, maliyet, satın alma, bakım, boyama veya bitki yetiştirme.
_NOT_A_BUILD = ("ömrü", "ölçüsü", "ömür", "ömrü boyunca", "maliyeti", "maliyet", "fiyat", "fiyatlar",
                "ucuz", "daha ucuz", "satın almak", "satın alıyorum", "aldım", "hangisini", "en iyisi", 
                "değer mi", "karşılaştırmak", "işlemek", "işleme", "boyamak", "boyama", "vernik", 
                "verniklemek", "emprenye", "koruyucu", "çürük", "çürüme", "onarmak", "onarımı", 
                "tamir", "tamirat", "bozuk", "patlak", "sızıntı", "küf", "rutubet", "beton",
                "dolgu", "harç", "plaka", "domates", "salatalık", "biber", "bitki", "bitkiler", 
                "tohum", "ekmek", "yetiştirmek", "ekin", "hasat", "kaldırmak", "sökmek", 
                "bertaraf etmek", "moloz", "hurda")


def _a_build_job(memory, reading):
    """Söz konusu işin ne kadar sürdüğünü veya nelere ihtiyaç duyulduğunu belirler."""
    line = (reading.get("clean") or reading.get("text") or "").lower()
    words = set(reading.get("words") or ())
    job = None
    for names, time, tools, caveat in _BUILD_JOBS:
        if any(name in words or name in line for name in names):
            job = (time, tools, caveat)
            break
    if job is None:
        return None
    time, tools, caveat = job
    wants_time = any(ask in line for ask in _A_TIME_ASK)
    wants_tools = any(ask in line for ask in _A_TOOLS_ASK)
    chosen, spare = (tools, time) if wants_tools and not wants_time else (time, tools)
    
    last = str((memory or {}).get("last_answer") or "").lower()
    if last and _opens_with(chosen).lower() in last:
        if _opens_with(spare).lower() in last:
            return None
        chosen = spare
    return "%s %s" % (chosen, caveat)


def _opens_with(sentence):
    """Kart cümlesinin ilk yan cümleciği; tekrardan kaçınmak için kullanılır."""
    return sentence.split(",")[0].split(" - ")[0].strip()


def _a_job_being_put_up(understood):
    """Bir şeyin kurulmasıyla ilgili olan satırlar için True döner."""
    text = " ".join(str(one) for one in ((understood or {}).get("words") or ())).lower()
    if not text:
        text = str((understood or {}).get("clean") or understood.get("text") or "").lower()
    if any(stop in text for stop in _NOT_A_BUILD):
        return False
    if not any(ask in text for ask in _A_TIME_ASK + _A_TOOLS_ASK):
        return False
    return any(name in text for names, _t, _l, _c in _BUILD_JOBS for name in names)


ENTRIES = [
    _entry("a-job-being-put-up",
           (tuple(name for names, _time, _tools, _caveat in _BUILD_JOBS for name in names),
            _A_TIME_ASK + _A_TOOLS_ASK),
           _a_build_job,
           guard=_a_job_being_put_up,
           bias=2),
]

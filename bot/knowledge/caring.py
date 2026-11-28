"""Birine bakmak: bakımdan uzaklaşıp dinlenme fırsatları ve yaşamın son evresindeki bakım süreçleri.

Bu alanı yanıtlar şeridi yönetir. Anne, baba, eş veya bir komşusuna bakan birçok kişi, mevcut 
yardımları ancak yıllar sonra öğrenir. Yardım ile ilgili sorular genellikle azdır: mola bakımı, 
hospis (terminal dönem bakım merkezi) ve palyatif bakımın gerçekte ne olduğu. Her girdi, kelime 
seçimlerinden ziyade sorulan konuya göre anahtarlanmıştır; böylece "palyatif bakım nedir", 
"bir hospis merkezine nasıl yönlendirilirim" ve "bakımdan bir mola verebilir miyim" sorularının her biri 
kendi satırına ulaşır.

Parasal haklar ve değerlendirmelerle ilgili iki satır daha önce başka dosyalarda yer alıyordu fakat 
oralarda karşılık bulamadıkları için buraya taşındılar. Bakıcı ödeneği ve bakıcı değerlendirmesi 
şimdi buradadır; Katılım Yardımı (Attendance Allowance) ise halen money.py'da yer almaktadır.

Neden kendi alanına sahip: Para satırları yardımları bir rakam olarak sunar, sağlık satırları ise bir 
belirtiyle ilgilenir. Buradakiler ise ne bir rakam ne de bir belirtidir; bunlar bir bakıcının bir 
başka adına talep edebileceği haklar ve hizmetlerdir. Satırlar her zaman bakılan kişiyi içerir 
("babam", "annem"), bu yüzden money.py ve health.py'daki konu satırları bu yanıtlar lehine geri çekilir.
"""
import re

from .lookup import entry

# Bu satırların vardığı konular: Sosyal yardımlar paradır, hospislere sağlık, "annem" ise ailedir.
ANSWERS = ("money", "health", "family-and-parenting")

# Bir şeyin ne olduğunu veya ona nasıl ulaşılacağını sorma şekilleri.
_ASKING = ("nasıl", "nedir", "ne", "kim", "hangisi", "yapabilir miyim", "eder miyim", "yapabilir miyim",
            "olur mu", "mı", "mi", "mı l", "mi l", "şöyle mi", "ne kadar", "kaç", "talep", "başvurmak",
            "hak kazanmak", "uygun muyum", "eligible", "entitled", "değer mi", "açıklamak", "anlamı",
            "anlamı nedir", "hakkında", "söyleyebilir misiniz", "ne kadar sürer", "ödeme", "ödenir",
            "başlatmak", "almak", "edinmek", "edinmek üzere")

# Meslek sorularını ayırt etmek için: "Bir hospiste çalışmak istiyorum" veya "hospis hemşiresi ne yapar" 
# kariyer sorularıdır, gönüllülük ise bir tekliftir.
_NOT_THE_JOB = ("iş", "işler", "çalışmak", "kariyer", "gönüllü", "gönüllü olmak", "maaş", "mülakat",
                "hemşire ne yapar", "hemşireler ne yapar", "eğitim", "okumak", "okumak için")

# "Bakmak" fiili bu dosyanın konusudur, ancak bir hayvana bakmak değil: Evcil hayvan dosyaları bunları 
# yanıtlar. Hayvanlar listenin içinde yer alır, ancak "anneme bakıyorum ve bir köpeğim var" gibi satırlarda 
# insan önceliklidir, bu yüzden sadece hayvanın tek konu olduğu durumlar elenir.
_A_KEPT_ANIMAL = (r"(?:köpekler?|yavrular?| kediler?|kedicikler|tavşanlar?|guinea pig|hamsterlar?|"
                  r"balıklar?|japon balığı|akvaryum balıkları)")
# "Köpeğime bakıyorum", "iki kedimize bakıyoruz" - hayvanın nesne olduğu durumlar.
_AN_ANIMAL_CARED_FOR = re.compile(
    r"\b(?:bakmak|bakıyorum|bakıyoruz|ilgilenmek|ilgileniyoruz|bakımı)\s+"
    r"(?:benim|bizim|şuradaki|bir|iki|üç|yaşlı|hasta|küçük|bebek|yeni|büyük)?\s*(?:\w+\s+){0,1}?" + _A_KEPT_ANIMAL + r"\b")
# "Köpeğim beni çok yoruyor" - hayvanın özne olduğu durumlar.
_AN_ANIMAL_WEARS_ME_OUT = re.compile(
    r"\b(?:benim|bizim|şuradaki)\s+(?:\w+\s+){0,1}?" + _A_KEPT_ANIMAL +
    r"\s+(?:yoruyor|yorar|yıpratıyor|bitiriyor|tüketiyor|alıyor)\b")


def _an_animal_is_the_one_cared_for(reading):
    """Bakım yapılan kişi bir hayvansa False döner."""
    said = " ".join(str((reading or {}).get(key) or "") for key in ("clean", "text", "plain"))
    said = " " + re.sub(r"[^a-z0-9' ]+", " ", said.lower()) + " "
    if _AN_ANIMAL_CARED_FOR.search(said) or _AN_ANIMAL_WEARS_ME_OUT.search(said):
        return False
    return True


# Bakıcının taşıdığı duygusal ve fiziksel yük. Hem `carer-burnout`'un anahtarının ikinci yarısı 
# hem de satırın sorusudur.
_THE_LOAD = ("baş etmek", "başa çıkmak", "üstesinden gelmek", "yapamıyorum", "dayanamıyorum",
              "devam etmek", "nasıl dayanırım", "nasıl devam ederim", "tükenmiş", "bitmiş",
              "çok yorgun", "perişan", "yormak", "beni yoruyor", "bitiriyor", "tüketmiş",
              "tükenmişlik", " tükenmişlik sendromu", "ezilmiş", "zorlanıyorum", "zorlanmak",
              "kendime zamanım yok", "kendi hayatım kalmadı", "her şey benim üzerimde",
              "hiç mola yok", "dinlenemiyorum", "hiç yardım yok", "yardım edin",
              # "Nanama bakmak çok yorucu" gibi sessiz çığlıklar.
              "yorucu", "çok yorucu", "yıpratıcı", "yıpratıyor", "zor bir iş", "zor",
              "çok zor", "perişan haldeyim", "yıkıldım", "bitkin", "beni tüketiyor",
              "yardım aranıyor", "bakıcı desteği", "kendime bakmak",
              "canım çıktı", "yetişemiyorum", "ne kadar daha dayanırım")

# Bakıcı ve bakılan kişi, satırda nasıl adlandırıldıkları.
_THE_CARER = ("bakıcı", "bakıcılar", "bakıcı tükenmişliği", "bakıcı stresi", "ücretsiz bakıcı",
               "tam zamanlı bakıcı", "ben bir bakıcıyım", "bakıcı olmak", "bakmak", "bakımını üstlenmek",
               "birine bakmak", "bakımıyla ilgilenmek")


ENTRIES = [
    entry("respite-care", (("mola bakımı", "mola bakımı hizmeti", "bakım arası",
                            "bakımdan kısa süreli uzaklaşma", "bakım molası"), _ASKING),
           "Mola bakımı, bakım veren kişinin dinlenmesi için sunulan bir hizmettir ve çeşitli şekillerde "
           "olabilir: haftada birkaç saat bir gündüz bakım merkezinde vakit geçirmek, siz dışarı çıkarken "
           "birinin hastayla ilgilenmesi veya sizin tatil yapabilmeniz için hastanın kısa süreliğine bir "
           "bakım evinde kalması. Çaresiz kalmadan önce bunu organize edin, çünkü kaliteli yerlerin "
           "bekleme listeleri uzundur. Belediye, bir bakıcı değerlendirmesi sonrası bunu organize edebilir; "
           "hospisler ve vakıflar genellikle ücretsiz gündüz hizmetleri sunar. Ayrıca aile hekiminiz veya "
           "hemşireniz yereldeki seçenekleri belediye web sitesinden daha iyi bilir.",
           ask=_ASKING, avoid=_NOT_THE_JOB,
           explain=True, bias=1),
    entry("hospice", (("hospis", "hospis merkezi", "terminal dönem bakımı"), _ASKING),
           "Bir hospis merkezi, ağrı ve belirtileri kontrol altına almak ve bakım veren kişiye destek "
           "olmak içindir; burası sadece ölmek için gidilen bir yer değildir. Sundukları hizmetlerin çoğu "
           "gündüz bakımı, evde destek ve kısa süreli konaklamalardır; insanlar genellikle sona yakın "
           "aylar kala buraya yönlendirilir, çünkü ağrıları erkenden kontrol altına almak krizi önler. "
           "Bu hizmetler genellikle ücretsizdir (vakıf ve devlet destekli) ve aile hekimi veya hemşire "
           "yönlendirmesi gerekir. Direkt hospisle iletişime geçip neler sunabildiklerini de sorabilirsiniz.",
           ask=_ASKING, avoid=_NOT_THE_JOB + ("hospis nasıl çalışır",),
           explain=True, bias=1),
    entry("palliative-care", (("palyatif bakım", "palyatif", "yaşam sonu bakımı",
                               "palyatif bakım ekibi"), _ASKING),
           "Palyatif bakım, tedavi edilemeyen durumlarda semptomları kontrol eden ve hastanın konforunu artıran "
           "bir bakımdır ve bu sırf ölüm yaklaşmış olduğu anlamına gelmez; hastalıkla birlikte yıllarca "
           "devam edebilir. Ağrı, nefes darlığı, mide bulantısı, uyku sorunları ve psikolojik stresle ilgilenir; "
           "evde, hospiste, hastanede veya bakım evinde uygulanabilir. Aile hekiminiz veya uzman hemşireniz "
           "sizi yönlendirebilir. Bunu erken talep etmek, son ayların huzurlu geçmesini sağlamanın en iyi yoludur.",
           ask=_ASKING, avoid=_NOT_THE_JOB,
           explain=True, bias=1),
    # Dosyanın temel sorusu: nasıl dayanırım.
    entry("carer-burnout",
           (_THE_CARER, _THE_LOAD),
           "İlk olarak belediyeden bir 'bakıcı değerlendirmesi' talep edin: bu hizmet ücretsizdir, sizin "
           "ihtiyaçlarınıza odaklanır (bakılan kişiye değil) ve haftada birkaç saat dinlenebilmeniz için "
           "destek sağlayabilir. Ardından aile hekiminize bakıcı olduğunuzu bildirin; bu durum tıbbi kayıtlarınıza "
           "işlenir ve size yönelik sağlık hizmetlerini etkiler. Yerel destek gruplarına veya bakıcı derneklerine "
           "başvurun, çünkü onlar yerel hibeleri ve imkanları web sitelerinden daha iyi bilirler. İş yerinizde "
           "esnek çalışma saatleri veya ücretsiz bakıcı izni talep edin. Molanızı ihtiyaç duymadan önce "
           "planlayın: haftada birkaç saatlik önceden ayarlanmış bir ara, tükenmişlik ile başa çıkmak arasındaki "
           "farktır ve bunu yapmak başarısızlık değil, bir gerekliliktir.",
           ask=_THE_LOAD,
           guard=_an_animal_is_the_one_cared_for,
           avoid=_NOT_THE_JOB + (
                                 "bakıcı ödeneği", "bakıcı yardımı", "yardım", "yardımlar", "pip",
                                 "sosyal yardım", "evrensel kredi", "otobüs kartı", "ücretsiz geçiş",
                                 "mavi kart", "motability", "para",
                                 "ödeme", "ödemeler", "talep", "başvurmak", "hak kazanmak",
                                 "değerlendirme", "kaç saat", "ne kadar ödeme"),
           bias=1, report=True),
]

# ---- Bakılan kişinin ailesi tarafından bakılması durumu ---------
_LOOKED_AFTER_ME = ("bana bakıyor", "benimle ilgileniyor", "bakımımı üstlendi", "bana bakar",
                     "bakımım", "bana bakılıyor", "benim bakımımla ilgileniyor")
_MY_FAMILY_CARER = (" oğlum", "oğulları", "kızım", "kızları", "kocam", "karım", "partnerim",
                     "annem", "annem", "babam", "babam", "kız kardeşim", "erkek kardeşim", "torunum",
                     "yeğenim", "aile", "arkadaşım", "komşum", "bakıcım", "bakıcılar")
_NOT_THIS_ROW = _NOT_THE_JOB + ("ödene", "ödenek", "kredi", "yardım", "yardımlar",
                                 "talep", "başvuru", "hak kazanma", "başvurdum",
                                 "cope", "baş etmek", "dayanamıyorum", "tükenmiş", "bitmiş",
                                 "yoruldum", "yorucu", "yetersiz", "mola",
                                 "değerlendirme", "bir ara", "yardım nasıl alınır")

ENTRIES += [
    entry("my-family-cares-for-me", (_LOOKED_AFTER_ME, _MY_FAMILY_CARER),
           "Haftalık 35 saat veya daha fazla bakım alanlar için iki önemli adım vardır. Öncelikle, size "
           "bakan kişi sizin adınıza 'Bakıcı Ödeneği' başvurusu yapabilir; bu hem maddi destek sağlar hem "
           "de emeklilik primlerinin yatırılmasına yardımcı olur. İkinci olarak, siz de durumunuza göre "
           "Engellilik Yardımı (PIP) veya yaşlıysanız Katılım Yardımı (Attendance Allowance) gibi ödenekler "
           "talebinde bulunabilirsiniz; bunlar gelir düzeyine bakmaksızın verilebilir. Son olarak belediyeden "
           "bakıcı değerlendirmesi isteyin; bu sayede size bakan kişinin nefes alabilmesi için profesyonel "
           "destek sağlanabilir.",
           avoid=_NOT_THIS_ROW, bias=1),
]

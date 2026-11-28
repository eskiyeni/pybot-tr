"""Karşılayamayacağınız bir şeye hayır demek: fiyata değil, davete odaklanın.

Yanıt yolu (answers lane) bu alanı yönetir. Buradaki her şey veridir: satırlar anlamlarına göredir
(kişinin sahip olduğundan daha fazla maliyetli olan bir davet) ve mantıklı bir arkadaşın
vereceği şekilde ifade edilmiştir; paranın veya etkinliğin nasıl adlandırıldığıyla ilgili değildir.

Bu satırların neden `money` veya `family` alanlarında değil de burada olduğu şudur: o iki alan zaten
`gift-budget` konusuna sahiptir, ki bu konu `friend` (arkadaş) ile `afford` (karşılamak) kavramlarını,
bir hediyenin ne kadar tutması gerektiğini yanıtladığı için yan yana getirir. Dolayısıyla,
"bunu karşılayamam" diyen ve bir arkadaştan bahseden herhangi bir cümle fiyat hakkında bir soru olarak
algılanır ve alınan yanıt genellikle "Gizli Noel Baba veya bir meslektaş için yaklaşık 10 ila 15 sterlin
yeterlidir" şeklinde bir rakam olur - ki bu, az önce gelemeyeceğini söylemiş birine verilen yanıttır.
`family` altındaki `friend-cant-afford-wedding` doğru karttır ve sadece düğünleri yanıtlar. Bu satır ise
konunun diğer yarısını tek bir yerde toplar; böylece tatiller, bekarlığa vedalar, doğum günü yemekleri ve
ortak seyahatlerin tamamı aynı cevaba ulaşır. Fiyat satırları kendi ifadelerini korurken, düğün konusu
zaten bunu iyi açıklayan `friend-cant-afford-wedding` kısmında kalır.
"""
import re

from .lookup import entry

# Bu alanın yanıtladığı konular, bot/understanding/topics.py'daki id'ler olarak verilmiştir.
ANSWERS = ("friends-and-relationships", "money", "family-and-parenting")

# Paranın orada olmadığı durumlar, insanların yazdığı şekilleriyle belirlenmiştir: kesme işaretleri değişebilir,
# "afford" kelimesinden sonra gelen zamirler farklılık gösterebilir. Bunlar, cümleyi bir fiyat sorusundan ziyade
# bir reddedişe dönüştüren kelimelerdir.
_NO_MONEY = (
    "karşılayamam", "gücüm yetmiyor", "param yetmiyor", "ödeyemem", "karşılayamadım",
    "gidemem", "katılamam", "gelemiyorum", "çok pahalı", "fazla pahalı",
    "benim için çok pahalı", "bizim için çok pahalı", "bu çok pahalı",
    "pahalı şeyler", "lüks şeyler", "bütçemi aşar", "para sıkıntısı var", "bütçem dar",
    "elim dar", "parası yok", "param yok", "gücüm yetmez", "çarşıya uymuyor",
)

# Paranın ne için olduğu: bir davet ve kabul etmenin maliyeti. Kira, araba, fatura ve hediye
# kasıtlı olarak hariç tutulmuştur - her birinin kendi yanıtı vardır.
_THE_OCCASION = (
    "tatil", "tatiller", "seyahat", "seyahatler", "gezi", "geziler", "hafta sonu kaçamağı", "uzun hafta sonu", "şehir gezisi",
    "bekarlığa veda", "erkek erkeğe", "kız kıza",
    "doğum günü yemeği", "kutlama yemeği", "doğum günü içkileri", "doğum günü kutlaması", "doğum günü partisi",
    "yemek", "akşam yemeği", "gece eğlencesi", "parti", "partiler", "nedime", "sağdıç", "vasi",
    "gelmek", "gitmek", "eşlik etmek", "orada olmak", "payıma düşen", "yarısı", "ortak pay",
    "biletim", "bilet", "beni davet etti", "beni çağırdı", "davet ediyor", "davetiye", "davet",
)

# Cümlenin kimin hakkında olduğu. Bir davet bir kişi belirtir veya gelmekle ilgilidir; bir fatura
# faturayla ilgilidir ve "bu yıl tatile çıkacak param yok" ifadesi daha ucuzu bulmaya yönelik bir sorudur,
# bu nedenle bu satırın yanıt verebilmesi için cümlede kişinin (veya davetli olunan tarafın) geçmesi gerekir.
_A_PERSON_OR_AN_INVITATION = re.compile(
    r"\b(?:arkadaş|dost|kanka|ahbap|anne|valide|baba|peder|kız kardeş|erkek kardeş|kardeş|"
    r"kuzen|iş arkadaşı|meslektaş|aile|o|onlar|"
    r"davet|davetiye|Çağıran|Soran|sordu|istedi|"
    r"gelmek|gitmek|eşlik etmek|orada olmak|payıma düşen|yarısı)\b", re.IGNORECASE)

# Planlama yapan veya ne kadar tutacağını soran bir cümle farklı bir sorudur ve
# `gift-budget`, `wedding-budget` veya seyahat satırlarına aittir.
_PLANNING = re.compile(
    r"\b(?:planlama|konuk listesi|misafir listesi|ne kadar tutar|kaç para olur|bütçe|bütçe planı|"
    r"en ucuz|ucuz|biriktirmek|kenara atmak|kendi düğünüm|bizim düğünümüz|evleniyoruz|"
    r"tatil karşılamak|gezi karşılamak|düğünü karşılamak)\b", re.IGNORECASE)


def _an_invitation_is_what_they_cannot_afford(understood):
    """Olmayan paranın, birinin onları istediği bir şey için olup olmadığını belirler.

    True, bu satırın yanıt verebileceği anlamına gelir. İçinde "karşılayamam" (ve benzerleri) olmayan bir
    cümleye dokunulmaz, böylece paradan bahsetmeyen diğer tüm cümleler mevcut satırlarını korur.
    Bir tane içeren cümle ise kişinin adını veya daveti belirtmeli ve planlama ya da fiyatlandırma
    hakkında bir cümle olmamalıdır.
    """
    reading = understood or {}
    words = " ".join(str(one) for one in (reading.get("words") or ()))
    text = str(reading.get("clean") or reading.get("text") or "") or words
    if not _A_PERSON_OR_AN_INVITATION.search(text):
        return False
    return not _PLANNING.search(text)


ENTRIES = [
    entry("an-invitation-you-cannot-afford",
          (_NO_MONEY, _THE_OCCASION),
          "Erken söyleyin, sizi çağıran kişiye karşı dürüst olun ve konuyu karşı tarafa değil paraya getirin: "
          "'Orada olmayı çok isterdim ama bu yıl bütçem buna el vermiyor.' Yapabileceğiniz kısmı teklif edin - "
          "sadece yemek, tek bir gece veya daha mütevazı bir hediye gibi - eğer belli bir rakam varsa onu belirtin. "
          "Bahane uydurmayın ve durumu son haftaya bırakmayın: nezaketle söylenen dürüst bir 'hayır', "
          "gücünüzün yetmediği bir 'evet'ten çok daha kolay karşılanır.",
          bias=2,
          guard=_an_invitation_is_what_they_cannot_afford,
          # Hediye bir fiyata, fatura ise bir son ödeme tarihine sahiptir: her ikisi de aynı sözcüklerle
          # sorulur ("bunu karşılayamam") ancak hiçbiri bir yere davet edilen biri değildir.
          avoid=("düğün", "düğünler", "gelin", "damat", "nedime", "sağdıç",
                 "vasi",
                 "hediye", "armağan", "çekiliş hediyesi", "Noel", "Yılbaşı",
                 "kira", "ipotek", "fatura", "faturalar", "enerji", "elektrik", "gaz", "emlak vergisi",
                 "sigorta", "araba", "panelvan", "benzin", "yakıt", "çocuk bakımı", "kreş",
                 "okul gezisi", "üniforma", "yemek", "yiyecek", "alışveriş", "diş", "dişçi", "gözlük")),
]

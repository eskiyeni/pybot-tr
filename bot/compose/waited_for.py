"""A date somebody else holds: when the thing they are waiting on will be done.

"i ordered a new bed" / "how long do i have to wait", "the engineer is coming tuesday" / "will it
be fixed by friday", "i want a winter coat" / "will it still be on sale next week" all got the
search shrug ("A quick search online will get you a solid answer, and I can help you make sense of
what you find"), which names neither the thing nor the place. None of these is a fact about the
world that the bot could learn: they are the shop's date, the repairer's date, the offer's end
date. So the reply says what is knowable about that kind of wait - what decides it, what the desk
will ask for, what the paperwork has on it - and then names the one who settles the rest.

It only stands in for a hedge (`pool is UNKNOWN`) and only where the thread says what is being
waited on, so a line with its own answer never reaches it.
"""
import re

from ..memory import holds as earlier

# The ask itself: how long a wait is, and whether a date holds. Kept to shapes a person types
# with no subject of their own, because a line that names its subject has an answer elsewhere.
A_WAIT_ASK = re.compile(
    # A time word and an arrival word close together: "when should it get here", "how long until
    # it arrives", "when will it turn up", "how soon will it be ready".
    r"\b(?:when|whenabouts|how\s+long|how\s+soon|what\s+day|by\s+when)\b[^?.!]{0,30}?"
    r"\b(?:get(?:s|ting)?\s+here|arriv\w*|turn(?:s|ing)?\s+up|show(?:s|ing)?\s+up|"
    r"come(?:s|ing)?(?:\s+round)?|be\s+(?:here|done|ready|fixed|back|sorted|delivered|"
    r"repaired|installed|finished|in\s+stock|on\s+sale)|have\s+\w+|hear(?:d)?(?:\s+back)?|"
    r"let\s+(?:me|us)\s+know|get\s+back\s+to\s+(?:me|us)|tell\s+(?:me|us)|"
    r"waiting?)\b"
    # "will it be fixed by friday", "will it be ready by then", "will it come before the weekend",
    # "will it still be on sale next week": the date is on the front of the question, so the shape
    # is the promise word and a day rather than a time word.
    r"|\bwill\s+(?:it|that|this|they)\s+(?:still\s+)?(?:have\s+\w+|"
    r"be\s+(?:fixed|done|ready|back|delivered|here|sorted|repaired|finished|installed|"
    r"on\s+sale|in\s+stock|available|open)|come|arrive|turn\s+up|show\s+up|get\s+here)\b"
    r"[^?.!]{0,30}?\b(?:by|before|in\s+time|next|this\s+(?:week|month|weekend)|then|friday|"
    r"monday|tuesday|wednesday|thursday|saturday|sunday|tomorrow|the\s+weekend)\b"
    r"|\bwill\s+(?:they|it)\s+still\s+have\s+(?:it|them|any|one)\b"
    r"|\bis\s+it\s+worth\s+waiting\b"
    r"|\b(?:is|has)\s+there\s+(?:a|any)\s+(?:date|day|delivery\s+date|deadline)\b"
    r"|\bany\s+(?:date|word\s+(?:yet|on\s+when)|news\s+(?:yet|on\s+when))\b"
    r"|\b(?:any|no)\s+idea\s+(?:of\s+)?(?:when|how\s+long|what\s+day)\b"
    r"|\bdate\s+(?:yet|in\s+sight|at\s+all)\b"
    r"|\bshould\s+(?:i|we)\s+wait\b")
# A wait that says how much time is being weighed: "should i wait two weeks for the sales".
A_WAIT_LENGTH = re.compile(r"\b(?:wait|hold off|hold on)\b|\bfor\s+(?:the\s+)?(?:sales?|payday|"
                           r"christmas|black\s+friday|january|next\s+(?:week|month))\b")

# What is being waited on, read from the thread. The kind decides who holds the date, and each
# kind is keyed on words a person uses for it, not on one phrasing.
ORDER_WORDS = re.compile(
    r"\b(?:ordered|order|ordering|parcel|package|delivery|deliver|delivered|dispatch|"
    r"dispatched|courier|tracking|arriving|on\s+its\s+way|coming\s+(?:on|by|next|tomorrow)|"
    r"bought|purchased|refund|returns?|sent\s+(?:it\s+)?back)\b")
REPAIR_WORDS = re.compile(
    r"\b(?:broken|broke|not\s+working|stopped\s+working|repair|repairing|fixed|fixing|"
    r"engineer|technician|repairman|plumber|electrician|boiler|fuse|spare\s+part|part\s+order|"
    r"quote|callout|call\s+out|warranty|leak\w*|drip\w*|flood\w*|fault\w*|cracked|"
    r"smashed|packed\s+up|on\s+the\s+blink|won'?t\s+(?:start|work|drain|spin|heat|turn\s+on)|"
    r"stopped\s+(?:working|turning|spinning|heating))\b")
BOOKING_WORDS = re.compile(
    r"\b(?:booked|booking|appointment|mot|service\s+slot|viewing|quote\s+visit|haircut|"
    r"reservation|table\s+booked|van\s+hire|court|lesson)\b")
REPLY_WORDS = re.compile(
    r"\b(?:cv|application|applied|applying|interview|recruiter|agency|hiring|hear\s+back|"
    r"heard\s+back|reply|replied|emailed|phoned|rang|rang\s+them|left\s+a\s+message|"
    r"waiting\s+to\s+hear|offer\s+letter|references?|landlord|letting|estate\s+agent|"
    r"boss|manager|council|DWP|benefits?)\b")
OFFER_WORDS = re.compile(
    r"\b(?:sale|sales|discount|reduced|offer|deal|in\s+stock|out\s+of\s+stock|cheaper|"
    r"price|prices|bargain|coat|jacket|sofa|tv|laptop|phone|bike|pram|furniture|present|"
    r"gift|looking\s+at|thinking\s+of\s+buying|want\s+to\s+buy|going\s+to\s+buy)\b")

# The things a wait is never about, because the answer belongs to a doctor, a vet or a person in
# grief. The forecast band owns those, and it reads the thread better than this could.
NOT_OURS = re.compile(
    r"\b(?:hospital|doctor|gp|nurse|surgery|clinic|a&e|ambulance|diagnos\w*|cancer|tumour|"
    r"tumor|chemo|operation|surgery|infection|pregnan\w*|baby|babies|miscarriage|funeral|"
    r"died|dead|death|dying|grief|bereave\w*|vet|vets|the\s+dog|the\s+cat|my\s+dog|my\s+cat)\b")

THE_ASK = ("how long do i have to wait", "how long will it be", "how long does it take",
           "will it be ready by then", "when will it be done")

# Nothing in the thread says what is being waited on, so the knowable part is the shape every one
# of these waits has: there is a paper or a page with a reference on it, a date on that paper that
# moves, and one short chase that asks for a day rather than "soon". That is a first step, not a
# pointer - the question at the end is what turns it into this person's own wait.
NOTHING_HELD = (
    "Böyle bir tarih neredeyse her zaman bir yerde yazılıdır — bir onay, bir sipariş sayfası, bir "
    "mektup, bir e-posta — ve ilk bakılacak yer orasıdır: bir referans, sana verdikleri tarih ve ne "
    "vaat ettiklerini taşır. Sonra kısa bir takip, referansı belirtip \"yakında\" yerine bir gün "
    "istemek onu ilerletir. Ne zaman haber bekliyorsun?",
    "Hangi tarih olursa olsun üç şey çözer: referansı olan kâğıdı ya da sayfayı bul, gerçekte neyi "
    "vaat ettiğini oku ve sana verene yazılı bir gün isteyin. Yazılı bir tarih, sarkarsa onları "
    "bağlayabileceğin şeydir. Bu hangi bekleme, söyle, seninle parçalayayım.",
)

WAITING_FOR_AN_ORDER = (
    "Ne zaman geleceğini söylemek mağazanın, ona göre plan yapmana yardım etmek benim işim. Sana "
    "verdikleri tarih onay e-postasında ya da sipariş sayfasında ve gönderdiklerinde değişir; en "
    "hızlı çözüm, sipariş numarasıyla onlara mesaj atıp tarihin hâlâ geçerli olup olmadığını ve "
    "sarkarsa ne olacağını sormak.",
    "Teslim tarihleri benim değil mağazanın — ve genelde onay e-postasındadır, kargoya verilince "
    "bir takip bağlantısı da taşır. Sipariş numarasıyla ara ya da mesaj at ve günü yazılı teyit "
    "etmelerini iste; kayarsa işaret edebileceğin bir şey olur.",
    "O tarihi mağaza tutar ve takip bağlantısı sana en yakın şeydir: genelde bugün ne olduğunu ve "
    "ne zaman teslim etmeyi beklediklerini söyler. Sipariş numarasıyla onlardan bir zaman aralığı "
    "değil bir gün iste — sabahını ona göre planlayabileceğin bir gün.",
)

WAITING_FOR_A_REPAIR = (
    "O zamana kadar biter mi kararı tamircinin, benim değil — sabitleyebileceğin şey belirleyen "
    "kısım: parça ellerinde mi ve bir gün değil bir zaman dilimi verebilirler mi. İş referansıyla "
    "ara ve ikisini de sor, parça geç gelirse fiyata ne olacağını da sor.",
    "O tarih işi yapanındır ve genelde belirleyen bir parça ya da ikinci bir ziyarettir. Doğrudan "
    "sor: parça geldi mi, iş randevuya alındı mı ve neyin sarkıtacağını — sonra ona göre plan mı "
    "yapacaksın takip mi edeceksin bilirsin.",
    "Buradan kimse sana günü vaat edemez, bir tamirci edebilir: parçayı ve ajandayı bilir. Ondan "
    "tarihi yazılı iste ve parça geç gelirse ne olacağını sor, teklifi el altında tut — sarkan bir "
    "tamir, teklifin yeniden fiyatlandığı andır.",
)

WAITING_FOR_A_REPLY = (
    "Sana ne zaman dönecekleri onların kararı ve senin yapabileceğin evet demeyi kolaylaştırmak: "
    "başvurduğun tarihi belirten kısa bir takip ve ne zaman karar vermeyi beklediklerini sormak. "
    "Kendi ilanlarında ya da mektuplarında bir tarih varsa onları bağlayacağın tarih odur.",
    "Kimse sana cevaplarını vaat edemez ve takibin kibar hâli onu ilerleten şeydir: bir kez ara ya "
    "da e-posta at, neyi ne zaman gönderdiğini söyle ve cevap değil bir tarih iste. Olağan istek "
    "bir hafta ile on gün; ondan sonra ikinci bir not makuldür.",
    "Onu verecek olan onlar, ben değil — ve karar verdiler mi diye sormak yerine zaman "
    "çizelgelerinin ne olduğunu sormaya değer. Başvuru tarihin ve referansla bir takip yeter; "
    "herhangi bir yerde bir karar tarihi yazılıysa alıntılanacak olan odur.",
)

WAITING_FOR_A_BOOKING = (
    "O tarihi mekân tutar ve kendi rezervasyonu onun kaydıdır: onay mesajındaki ya da e-postadaki "
    "saat onların uyacağıdır. Rezervasyon adıyla ara ve zaman diliminin gerçekte ne kadar sürdüğünü "
    "sor — randevu saati genelde başlangıcıdır, tamamı değil.",
    "Ne kadar süreceğini söylemek onların işi ve o gün ne bulduklarına göre değişir. Onayda "
    "başlangıç saati olur; ara ve ne kadar zaman ayırman gerektiğini ve bir şey getirmen gerekip "
    "gerekmediğini sor, sabah tahmin etmezsin.",
)

WAITING_FOR_AN_OFFER = (
    "Gelecek hafta hâlâ indirimde olup olmayacağı mağazanın kararı — dışarıdan kimse bir indirimin "
    "ne zaman bittiğini bilmez ve tarih genelde sayfada fiyatın ya da ufak yazının altındadır. "
    "İstediğin bir şeyse o günden önce sor: bir mağaza çoğu zaman bir fiyatı bir gün tutabilir ya "
    "da bittiği günü söyler.",
    "İndirim tarihleri mağazanın ve sayfa genelde ne zaman bittiğini söyler — fiyatın altında bir "
    "bitiş tarihi ara, yoksa şubeyi ara. Stok için de kimse söz veremez: popüler bir beden indirim "
    "bitmeden tükenir, o yüzden sormaya değer şey indirimin sürüp sürmeyeceği değil, bir tane "
    "ayırıp ayırmayacakları.",
    "Bunun cevabı mağazanın: fiyat sayfası normalde bitiş tarihini taşır, şubeyi bir aramak "
    "gerisini netleştirir — bedeninde stokta mı ve bir tane ayırırlar mı. Bedeninde bulamadığın bir "
    "indirim indirim değildir.",
)

WAITING_A_DECISION = (
    "Beklemek burada gerçek bir seçim ve dengi de kolay söylenir: indirimler belirli tarihlerde "
    "gelir ve fiyatlar gerçekten düşer, ama istediğin şey önce tükenebilir ve şu an ihtiyacın olan "
    "bir şeyde beklemek, indirimin tasarrufundan fazlaya mal olur. Mağazanın sayfası indirimin "
    "bittiği tarihi taşır; yalnızca senin cevaplayabileceğin, beklemenin sana neye değdiği.",
    "Bu senin kararın ve parçaları bilinebilir: indirimler genelde ne zaman gelir, şey bir "
    "indirimin sonunda stokta olma ihtimali var mı ve bu arada onsuz kalman sana neye mal olur. Bu "
    "hafta ihtiyacın olan bir şeyse bekleme çoktan kaybetmiştir; bir ödülse bir ay ucuzdur. "
    "Mağazanın kendi sayfası tarihi söyler ve tartmanı ben yardım edebilirim.",
)


def asks_for_a_date(clean, repaired=None):
    """True when the line asks how long a wait is, or whether a date holds."""
    for line in (clean, repaired):
        if line and A_WAIT_ASK.search(line):
            return True
    return False


def _the_thread(clean, memory):
    """What the person has said lately, this line included, as one lowercase string.

    Only the person's turns: the bot's last answer is written in its own words, and "a guaranteed
    service such as next-day delivery" about a late sofa put a repairer in a thread about a shop.
    """
    said = [str(clean or "")]
    said.extend(earlier.lines(memory)[-4:])
    return " ".join(said).lower()


def _the_kind(clean, thread):
    """'order' | 'repair' | 'booking' | 'offer' | 'decision' | None for what is being waited on.

    The line itself wins: "should i wait for the sales" is a decision however the thread reads.
    A repair outranks an order, because the thing that is broken is the thing the date is about.
    """
    if re.search(r"\b(?:should\s+(?:i|we)\s+wait|is\s+it\s+worth\s+waiting|wait\s+(?:for|till|"
                 r"until)\s+the\s+(?:sales?|payday|christmas|black\s+friday))\b", clean or ""):
        return "decision"
    for kind, words in (("repair", REPAIR_WORDS), ("order", ORDER_WORDS),
                        ("booking", BOOKING_WORDS), ("reply", REPLY_WORDS),
                        ("offer", OFFER_WORDS)):
        if words.search(thread):
            return kind
    return None


def for_the_ask(clean, repaired, memory):
    """The pool of lines for this wait, or None when the thread names nothing to wait for.

    None is the answer for most lines: a wait about a body, a death, a pet or a safety thread is
    somebody else's to settle and is read by the bands above this one.
    """
    if not asks_for_a_date(clean, repaired):
        return None
    thread = _the_thread(clean, memory)
    if NOT_OURS.search(thread):
        return None
    kind = _the_kind(clean, thread)
    if kind == "decision":
        return WAITING_A_DECISION
    if kind == "repair":
        return WAITING_FOR_A_REPAIR
    if kind == "order":
        return WAITING_FOR_AN_ORDER
    if kind == "booking":
        return WAITING_FOR_A_BOOKING
    if kind == "reply":
        return WAITING_FOR_A_REPLY
    if kind == "offer":
        return WAITING_FOR_AN_OFFER
    return NOTHING_HELD


POOLS = (WAITING_FOR_AN_ORDER, WAITING_FOR_A_REPAIR, WAITING_FOR_A_BOOKING,
         WAITING_FOR_A_REPLY, WAITING_FOR_AN_OFFER, WAITING_A_DECISION, NOTHING_HELD)

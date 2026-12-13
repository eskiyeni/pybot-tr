"""A thing of theirs with a date on it is the holder's to answer, not a search.

"Will my parcel come before friday" and "is my library book due back" name a record the person
owns and a date only the holder can see. The fallback used to send them to a search, and the
place pools could read the parcel as "my account" and answer about a bank balance, or read the
library card as a venue and answer about opening hours. Both are the wrong subject.

So this module answers only a line that names one of those records and asks about its state or
date, and it says the two things a friend can: I cannot see it from here, and this is where it
lives. Everything else, including "how do i return my order" (a procedure) and "my order of the
words" (not a record at all), passes.
"""
import re

PRIORITY = -500  # above the fallback, below every module that knows the subject itself

# The possessive phrase. Two words may sit between "my" and the noun ("my asos parcel"), and the
# noun has to end there so "my ordering" and "my orders of the day" are not records.
_RECORD = re.compile(
    r"\b(?:my|our)\s+(?:[a-z']+\s+){0,2}"
    r"(?P<thing>parcels?|orders?|deliver(?:y|ies)|tracking|couriers?|dispatch|"
    r"library\s+cards?|library\s+books?|library\s+loans?)\b", re.I)
# "my order of the words", "my delivery of the speech": the words after the noun say which thing
# it is, not the record the person is asking about.
_QUALIFIED = re.compile(r"\s+(?:of|that|which)\b", re.I)
_ASK = re.compile(
    r"^\s*(?:so|and|but|ok|okay|also|hi|hello|morning|quick one)?\s*,?\s*"
    r"(?:will|is|are|was|were|has|have|did|does|do|can|could|when|where|what|how|any)\b", re.I)
# The same record with the state after it is the same ask: "my library book is late", "my order
# was meant to arrive yesterday", "my parcel hasnt moved in three days". The question mark is not
# what makes it theirs; the record and its state are.
_STATE_AFTER = re.compile(
    r"\b(?:(?:still|never|now|already)\s+)?"
    r"(?:is|are|was|were|has|have|had|did|does|do)(?:n't|nt)?\s+"
    r"(?:not\s+|yet\s+)?(?:[a-z]+\s+){0,2}"
    r"(?:late|overdue|due|back|out|renewed|expired|dispatched|delivered|arrived|arriving|"
    r"coming|come|came|delayed|lost|missing|stuck|held|waiting|ready|moved|on\s+its\s+way|"
    r"turned\s+up|shown\s+up|meant\s+to\s+(?:arrive|come)|"
    r"supposed\s+to\s+(?:arrive|come)|expected)\b", re.I)
# A procedure or a judgement is not the record's state, and the answer above it is not this one.
_NOT_THE_STATE = re.compile(
    r"\b(?:how\s+(?:do|can|could|should)\s+i|how\s+to|should\s+i|do\s+i\s+need|"
    r"return|refund|cancel|change|complain|worth|warranty|guarantee|recycle)\b", re.I)

# A delivery ask has to be about where it has got to, not a request to go and fetch it:
# "can you pick up my parcel from the shop" is a thing to do, and the tracker line is an answer
# to a different question.
_DELIVERY_STATE = re.compile(
    r"\b(?:arrive|arrives|arrived|arriving|come|comes|coming|came|get\s+here|be\s+here|"
    r"turn\s+up|turned\s+up|show\s+up|shown\s+up|delivered|delivery|dispatch|dispatched|"
    r"tracking|track|check|overdue|"
    r"late|delayed|lost|missing|stuck|held|waiting|ready|moved|on\s+its\s+way|expired|"
    r"where|when|before|by|due|today|tomorrow|tonight|this\s+week|next\s+week|"
    r"mon(?:day)?|tues(?:day)?|wed(?:nesday)?|thurs(?:day)?|fri(?:day)?|sat(?:urday)?|"
    r"sun(?:day)?)\b", re.I)

_LIBRARY_CARD = ("library card", "library cards")
_LIBRARY_LOAN = ("library book", "library books", "library loan", "library loans")
_DELIVERY = ("parcel", "parcels", "order", "orders", "delivery", "deliveries", "tracking",
             "courier", "couriers", "dispatch")


def _the_record(clean):
    """The person's own record the line names, or None."""
    for match in _RECORD.finditer(clean):
        if not _QUALIFIED.match(clean, match.end()):
            return " ".join(match.group("thing").lower().split())
    return None


LIBRARY_CARD_LINES = (
    "Kütüphane hesabında son kullanma tarihi var: kart numarası ve şifreyle gir ya da şubeyi ara, "
    "kartı bir dakikada yenilerler — üzerinde borç yoksa genelde ücretsiz.",
    "O, görebildiğim bir yerde değil kütüphanede. Kart numarası hesabına sokar, ne zaman bittiğini "
    "gösterir; gişe de yerinde yeniler.",
)
LIBRARY_LOAN_LINES = (
    "Kütüphane hesabında iade tarihi var: ödünç alınanları ve yenilemeleri görmek için kart "
    "numarası ve şifreyle gir, gişe ya da kartın üzerindeki numara da bir dakikada yapar.",
    "O burada değil kütüphane hesabında. Kart numarası neyin dışarıda olduğunu, ne zaman iade "
    "edileceğini ve kaç yenileme kaldığını gösterir; şube telefonla yeniler.",
)
LIBRARY_LATE_LINES = (
    "Off, gecikenler derttir. Önce kütüphane hesabından yenile: ayırtılmamışsa kart numarası ve "
    "şifre yapar ve saati durdurur. Zaten gecikmişse geri götür, gişe ne kadar borç olduğunu söyler "
    "— cezayı buradan göremem.",
    "Geciken kitap olur. Yenileme, kart numarası ve şifreyle girilen hesaptadır, kitap "
    "ayırtılmamışsa. Geciktikten sonra tutar gişededir ve kitabı geri alabilirler; ikisini de "
    "buradan göremem.",
)
_LATE = re.compile(r"\b(?:late|overdue)\b", re.I)
# A past state with no auxiliary: "my order never turned up", "my parcel never came".
_BARE_STATE = re.compile(
    r"\b(?:never|not)\s+(?:arrived|came|come|turned\s+up|shown\s+up|moved)\b", re.I)
_LOST = re.compile(r"\b(?:lost|stolen)\b", re.I)
LIBRARY_LOST_LINES = (
    "Kütüphaneye mümkün olduğunca çabuk söyle: gişe ya da sitelerindeki numara kartı iptal edebilir "
    "ya da kitabı kayıp olarak işaretleyebilir ve yerine ne ödeneceğini söyler. Ücreti buradan "
    "göremem.",
    "Bu kütüphanenin halledeceği bir şey, görebileceğim değil: ara ya da kart numaranla gişeye "
    "uğra, iptal ederler ya da kitabı kayıp işaretler ve ne kadar borç olduğunu söylerler.",
)
DELIVERY_LINES = (
    "Onay e-postasındaki kargo takip bağlantısı ya da mağazanın uygulaması son taramayı gösterir ve "
    "bir iki gündür kımıldamadıysa kovalayacak olan mağazadır — dosyayı kuryeyle onlar açar, sen "
    "değil. Takibi buradan göremem.",
    "Sipariş e-postasındaki takip bağlantısı kargonun nerede olduğunu ve hangi gün geleceğini "
    "gösterir; o gün geçtiyse kuryeyi mağaza kovalar; bu taraftan ona bir pencere yok.",
)
# A parcel that is late or stuck is a trouble as well as a record: lead with the sympathy a
# friend gives, then the tracking and the shop, rather than a cold "I can't see it" first.
DELIVERY_TROUBLE_LINES = (
    "Bu bir dert. Sipariş e-postasındaki takip bağlantısında son tarama ve olması gereken gün var; "
    "o gün geçtiyse ya da bir iki gündür kımıldamadıysa kuryeyi mağaza kovalar — dosyayı onlar "
    "açar, sen değil.",
    "Üzgünüm — bu sinir bozucu. Sipariş e-postasındaki takip nereye kadar geldiğini gösterir; vaat "
    "edilen gün geçince mağaza kuryeyi kovalayabilir ya da iade edip yenisini gönderebilir, o "
    "yüzden kuryeye değil onlara sor.",
)
DELIVERY_AGAIN_LINES = (
    "Yine mi? Bu bir dert. Sipariş e-postasındaki takipte son tarama var; bir iki gündür "
    "kımıldamadıysa kuryeyi kovalayacak olan mağazadır ve iade edip yenileyebilirler.",
    "Yine olmaz — üzgünüm. Önce sipariş e-postasındaki takibi kontrol et, sonra mağazadan kuryeyi "
    "kovalamasını iste: dosyayı onlar açar, iade edip yenileyebilirler; kurye bunu senin için "
    "yapamaz.",
)
_TROUBLE = re.compile(r"\b(?:late|delayed|lost|missing|stuck|held|still|never|overdue)\b|"
                      r"\bhas(?:n't|nt)\b|\bnot\s+moved\b|\b(?:meant|supposed)\s+to\b", re.I)
_AGAIN = re.compile(r"\bagain\b", re.I)


def respond(text, memory):
    clean = " ".join(str(text or "").lower().split())
    if not clean or not (_ASK.search(clean) or _STATE_AFTER.search(clean)
                         or _BARE_STATE.search(clean)):
        return None
    record = _the_record(clean)
    if record is None:
        return None
    if _NOT_THE_STATE.search(clean):
        return None
    if record in _LIBRARY_CARD or record in _LIBRARY_LOAN:
        if _LOST.search(clean):
            return _pick(LIBRARY_LOST_LINES, memory)
    if record in _LIBRARY_CARD:
        return _pick(LIBRARY_CARD_LINES, memory)
    if record in _LIBRARY_LOAN:
        if _LATE.search(clean):
            return _pick(LIBRARY_LATE_LINES, memory)
        return _pick(LIBRARY_LOAN_LINES, memory)
    if record in _DELIVERY:
        # A state ask about a delivery is the tracker's: "will it come before friday", "where is
        # my parcel", "has my order arrived". A request to fetch or post it is not this answer.
        if not _DELIVERY_STATE.search(clean):
            return None
        if _TROUBLE.search(clean):
            if _AGAIN.search(clean):
                return _pick(DELIVERY_AGAIN_LINES, memory)
            return _pick(DELIVERY_TROUBLE_LINES, memory)
        return _pick(DELIVERY_LINES, memory)
    return None


def _pick(lines, memory):
    """Two wordings, so a second record ask does not repeat the first reply word for word."""
    try:
        last = str((memory.get("turns") or [{}])[-1].get("bot") or "")
    except (AttributeError, IndexError, TypeError):
        last = ""
    for line in lines:
        if line != last:
            return line
    return lines[0]

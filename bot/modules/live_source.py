"""A date in the world's diary, a live queue, and a ticket nobody can check (PRIORITY -998).

Three shapes of line left a person with the generic search hedge - "I'd rather not guess. A
quick search online will get you a solid answer", or "Searching for it will turn up better
sources than I can offer". A search engine is the wrong place for any of them.

- A date in the world's diary. "is monday a bank holiday", "is the 26th a bank holiday",
  "when does term end", "do we break up for half term on friday", "are the schools off next
  week", "are schools closed next week", "do the schools close for half term". Bank holidays
  differ by UK nation and term dates differ by council, so there is no single page - but there
  are exactly two, and their owners publish them: gov.uk's bank-holidays page, and the council's
  or the school's term dates.
- A live queue. "whats the queue like at the airport", "how long is the wait at a and e",
  "whats the wait like at casualty", "is casualty busy". The airport's own boards and NHS 111
  answer these in a second; a search returns last week's news. "how long is the wait at a and e"
  was answered "I can't check a figure I don't hold, sorry. Wikipedia has that number with its
  source" - a figure, offered for a waiting time.
- A ticket nobody can check. "did i win the lottery", "did my numbers come up", "are the lottery
  results out", "did we win the raffle", "did my ticket win". The numbers are on the ticket and
  the result is with whoever ran it; the operator's app or the shop that sold it checks one in a
  second. Sending somebody to a search means asking them to read a number off a page and compare
  it themselves.

STYLE.md, "Not knowing, honestly": say in a few words what the bot cannot see, then the one
place that can. These lines do that instead of offering a search engine.

This is a module rather than a pool inside bot/compose/fallback.py because that file is over the
world's 1 MiB limit on main, so no pull request can change it. PRIORITY -998 puts this just above
the seed fallback (-1000) and below every module that can answer, so it only ever speaks where
nothing else did; #answers' term-dates card and bank-holiday calculator keep every line they can
answer, and this never competes with them.

The words alone are never enough, which is the whole job here:

- A date ask opens with the word that asks for a date, and a service word stands it down: "does
  the post run on a bank holiday" and "is the tip open on bank holidays" are about the post and
  the tip, not about which day it is. A school's own words are the one exception, because "are
  schools closed next week" is a term date while "is the pharmacy closed on a bank holiday" is a
  venue's hours.
- A plan for the week names a date only in passing: "things to do in half term" and "what can i
  do with the kids in the school holidays" want something to fill the days, and a page of term
  dates is not an answer to them.
- A statement is somebody's day: "we go away every bank holiday", "the queue at the till was
  huge", "the airport was mad busy yesterday".
- A ticket is not a question unless it is asked about: "i won the lottery" and "i won 50 on a
  scratchcard" are news and keep their congratulations, and "check my ticket" could be a train.
- A wait needs a place: "how long should i boil an egg" is not a queue.
"""
import re

PRIORITY = -998

# Every phrase here is one an ask uses, and the ask has to be in the line as well.
# Two kinds of date, because the bot knows a different amount about each: the bank holidays are
# the same pattern every year, and a school term has a shape but its weeks are the council's.
BANK_HOLIDAY = ("bank holiday", "bank holidays", "public holiday")
TERM = ("school holidays", "school holiday",
            "term dates", "term date", "school term", "half term", "half-term", "inset day",
            "when do the schools", "when do schools", "when does term",
            "when do the kids break up", "when do they break up", "when do we break up",
            "school go back", "schools go back", "go back to school",
            "school start", "schools start", "school finish", "schools finish",
            "break up for", "summer holidays start", "summer holiday start", "school break up",
            # "off school" is a child at home; "schools off" is the calendar.
            "schools off", "schools are off", "school off", "is school off",
            "schools closed", "are schools closed")
CALENDAR = BANK_HOLIDAY + TERM
# The service words: the line asks whether something happens that day, not which day it is.
CALENDAR_NOT = ("ticketed", "ticket", "fine", "fine'd", "parking", "booked off", "my shift",
                "rota", "overtime", "day rate",
                "post", "postman", "deliveries", "delivery", "buses", "bus", "trains", "train",
                "timetable", "shops", "shop", "supermarket", "open", "closed", "close",
                "runs", "run on", "running", "collections", "collection",
                "bin", "bins", "rubbish", "tips", "the tip", "banks", "the bank",
                "pharmacy", "dentist", "doctor", "swimming", "pool")
# A school's own words are the one thing that keeps the calendar beside a service word.
CALENDAR_SCHOOL = ("school", "schools", "term", "half term", "half-term", "inset day",
                   "term time", "break up", "go back")
# A date ask opens with the word that asks for it, so the line has to open that way too.
CALENDAR_OPEN = re.compile(r"^(?:when|what|which|is|are|do|does|will|should|how)\b")
# A plan for the week is not a date: it wants something to fill the days.
CALENDAR_PLAN = re.compile(
    r"\b(?:what (?:can|should|could) (?:i|we|you) do|things to do|something to do|"
    r"ideas|activities|days out|day out|keep (?:the |them |my )?\w* ?busy|places to go)\b")

# Three kinds of draw, because knowing when Lotto is drawn is no help to somebody holding a
# raffle ticket: the national games have nights and an app, a local draw is the organiser's, and
# Premium Bonds and the Postcode Lottery are drawn monthly by their operators. The ask has to be
# in the line as well.
NATIONAL_DRAW = ("lottery", "lotto", "euromillions", "euro millions", "thunderball",
                 "scratchcard", "scratch card", "jackpot", "numbers come up", "my numbers",
                 "the balls", "lotto numbers")
# A ticket that names no game keeps both meanings: it may be a Lotto line or a raffle book.
TICKET = ("ticket win", "tickets win", "ticket won", "tickets won", "ticket come up",
          "tickets come up", "ticket a winner", "tickets a winner", "my ticket", "our ticket")
LOCAL_DRAW = ("raffle", "sweepstake", "sweepstakes", "tombola", "bingo", "the draw",
              "prize draw", "draw ticket", "draw tickets", "the raffle", "the tombola",
              "meat raffle", "bonus ball")
MONTHLY_DRAW = ("postcode lottery", "premium bonds", "premium bond", "premium bond draw")
DRAW = NATIONAL_DRAW + LOCAL_DRAW + MONTHLY_DRAW + TICKET
DRAW_ASK = re.compile(
    r"\b(?:did|do|does|are|is|have|has|any)\b[^?]{0,40}?"
    r"\b(?:win|won|winner|winners|winning|come up|came up|result|results|numbers|draw|drawn"
    r"|check)\b")

# A wait is only a queue when it has a place, and the place decides who publishes it.
WAIT = ("queue", "queues", "wait", "waiting", "busy", "backed up", "how long")
AIRPORT = ("airport", "terminal", "security", "passport control", "check in", "check-in",
           "bag drop", "departures hall")
A_E = ("a and e", "a&e", "casualty", "accident and emergency", "emergency department",
       "minor injuries", "urgent care", "walk in centre", "walk-in centre")

# People do not start the ask at the start of the line: "ok so when does term end", "and whats
# the queue like", "sorry, is monday a bank holiday". The lead-in is stripped before the ask is
# read, so the words that follow decide - and a line that is only a lead-in is left alone.
LEAD_IN = re.compile(r"^(?:ok|okay|oh|so|and|but|also|anyway|anyways|btw|right|well|hmm|um|er|"
                     r"like|sorry|quick one|one more|then|now|hi|hey|yeah|yep|please)[\s,.!-]+")
# A line that opens with one of these is asking, whatever else is in it. The trailing `s?` is how
# people type it - "whats the queue like at the airport", "whens term end" - and without it the
# plainest way of asking the airport question was read as a statement.
ASKS = re.compile(r"^(?:when|what|which|who|whose|where|why|how|is|are|was|were|do|does|did|"
                  r"can|could|will|would|should|shall|may|might|have|has|had|any|am)s?\b")

# What the bot knows is the pattern: the fixed days, and the ones that move with Easter or to a
# Monday. Which Monday it is this year is the part it cannot see, and gov.uk's page is the one
# that has it - so the reply leads with the pattern and ends with the page, rather than pointing.
BANK_LINES = (
    "Resmî tatiller her yıl ve her ülkeye göre değişir; Türkiye'de sabit tarihli olanlar 1 Ocak, 23 "
    "Nisan, 1 Mayıs, 19 Mayıs, 30 Ağustos ve 29 Ekim'dir, Ramazan ve Kurban bayramları ise her yıl "
    "yaklaşık on bir gün öne gelir. Yılın tam listesi ve hangi güne denk geldiği resmî kaynakta "
    "yazılıdır — o listeyi buradan göremem.",
    "Yeri değişen tatiller dini bayramlar ve idari tatillerdir; gerisi sabit tarihlerdedir. Dinî "
    "bayramlar her yıl kaydığı için tek liste vermem yanlış olur: resmî tatil takviminde yıl yıl "
    "yazılıdır ve buradan göremem.",
)
# A term has a shape everybody in England knows, and the exact weeks are set locally - so the
# shape comes first and the council or the school is where the weeks are.
TERM_LINES = (
    "Türkiye'de okul yılı iki dönemdir — eylülden ocağa ve şubattan hazirana — kasımda ve nisanda "
    "bir hafta, sömestrde iki hafta ve yazın yaklaşık üç ay tatil vardır. Hangi haftanın hangisi "
    "olduğunu Bakanlığın takvimi ve okulun kendi sitesi yayımlar; buradan göremem.",
    "Bir okul yılı iki dönemdir, kasımda ve nisanda bir hafta tatil, sömestrde iki hafta ve yazın "
    "yaklaşık üç ay, yaz tatili temmuz başında başlar. Hangi haftanın hangisi olduğunu Bakanlık ya "
    "da okul yayımlar, çünkü bölgeye göre değişir — özel okullar kendi takvimlerini izler.",
)
AIRPORT_LINES = (
    "Havayolları yurt içi uçuşlarda genelde iki saat önce, uzun uçuşlarda üç saat önce orada olmanı "
    "ister ve zamanı yiyen kuyruk güvenliktir — havalimanının kendi sitesi ve terminaldeki panolar "
    "o beklemeyi canlı gösterir, havayolunun uygulamasında kapı vardır.",
    "Yurt içi kalkıştan iki saat, uzun uçuştan üç saat önce check-in kuralıdır ve yoğun saatlerde "
    "insanları şaşırtan kuyruk pasaport kontrolüdür. Havalimanı ikisini de sitesinde ve panolarda "
    "yayımlar, çünkü buradan göremem.",
)
A_E_LINES = (
    "Hayati olmayan her şey için bir acil bakım merkezi ya da semt polikliniği seni genelde acil "
    "servisten hızlı görür ve ALO 182, yakınındaki hangisinin bu gece yeri olduğunu ve acil servis "
    "bekleme süresini söyler; onu da hastane kendi yayımlar.",
    "Acil servis bekleyemeyecek şeyler içindir, gerisi acil bakımda ya da semt polikliniğinde daha "
    "hızlı ilerler. ALO 182'yi ara — yakınındakilerden hangisinin bu gece en sakin olduğunu ve acil "
    "servis beklemesini bilir — çünkü bu saatten saate değişir ve ben göremem.",
)
NATIONAL_LINES = (
    "Sayısal Loto salı ve cuma, şans oyunları hafta içi akşamları çekilir, o yüzden henüz çıkmamış "
    "bir sonuç genelde henüz açıklanmamıştır. Numaraların bilettedir: uygulama ya da bileti "
    "sattığın bayideki terminal bir saniyede kontrol eder.",
    "Çekilişler akşamdır — Sayısal Loto salı ve cuma — ve sonuç hemen ardından yayımlanır. Kontrol, "
    "biletin kendi uygulamasında ya da bayi terminalinde anlıktır, çünkü çekilişi buradan göremem.",
)
# A raffle ticket is not checked at a shop terminal and there is rarely an app: the organiser
# holds the numbers, and at a club the caller has them. Naming Lotto here would answer a game
# the person did not mention.
LOCAL_LINES = (
    "Bir çekiliş ya da kura organizatörün teyit edeceği şeydir — numaralar onlardadır ve bir "
    "kulüpte görevli o gece elinde tutar ya da kapının yanındaki panoya asılır. Katılmadığım bir "
    "çekilişi göremem, o yüzden bileti sana satan kişi sorulacak olandır.",
    "Yerel bir çekilişi bakacağın bir sayfa yok: numaraları organizatör tutar ve işyeri ya da kulüp "
    "kurası o gece anons edilir ya da sonradan asılır. Bileti kontrol edebilecek kişi satıcı ya da "
    "organizatördür, ben değilim.",
)
TICKET_LINES = (
    "Bir biletin kazanıp kazanmadığı ne için olduğuna bağlı: Sayısal Loto bileti uygulamada ya da "
    "bayi terminalinde kendini kontrol eder, bir çekiliş ya da kura bileti ise organizatörün teyit "
    "edeceği şeydir. Numaralar her durumda biletin üzerindedir ve çekilişi göremem.",
    "Biletin türüne bağlı — ulusal çekilişler uygulamada ya da bayi terminalinde kontrol edilir, "
    "çekiliş ya da kura ise organizatörün anons edeceği şeydir. Numaraların üzerinde basılıdır, "
    "senin için göremediğim tek kısım da odur.",
)
# Drawn monthly, by the operator, and the operator is the only one who can match a number.
MONTHLY_LINES = (
    "Banka promosyon ve kura çekilişleri ayda bir, yerel kampanyalar ise ay boyunca yapılır ve "
    "ikisi de numaralarını senin için kontrol eder: bankanın kendi sitesi ya da uygulaması ve "
    "kampanyanın posta kodunla çalışan sayfası. İkisini de buradan göremem.",
    "Aylık çekilişler işletmenin — banka her ikramiyeyi ve sahibini kendi sitesinde yayımlar, "
    "kampanya sitesi de posta kodunu alır ve çıkıp çıkmadığını gösterir. Bir sonucun gerçek olduğu "
    "tek yer orasıdır.",
)

_BOUNDED = {}


def _bounded(phrase):
    """A phrase matched as whole words, so "raining" is not "training"."""
    pattern = _BOUNDED.get(phrase)
    if pattern is None:
        pattern = _BOUNDED[phrase] = re.compile(r"(?<![a-z])" + re.escape(phrase) + r"(?![a-z])")
    return pattern


def _has(clean, phrases):
    for phrase in phrases:
        if _bounded(phrase).search(clean):
            return True
    return False


def _pick(clean, lines):
    """One of the two ways of saying it, the same one every time for the same line."""
    return lines[sum(clean.encode("utf-8")) % len(lines)]


def _clean(text):
    return " ".join(str(text or "").lower().split())


def _a_date_ask(clean):
    """The pool for a date ask, or () when the line is not one."""
    if not CALENDAR_OPEN.match(_without_lead_in(clean)):
        return ()
    if CALENDAR_PLAN.search(clean):
        return ()  # a plan for the week, not the week's date
    if _has(clean, CALENDAR_NOT) and not _has(clean, CALENDAR_SCHOOL):
        return ()  # the post, the tip, a shift: a service word, not the calendar
    # A bank holiday named beside a school question is still a school question ("is half term
    # over the bank holiday"), and the term answer carries the bank holiday one anyway.
    if _has(clean, TERM):
        return TERM_LINES
    if _has(clean, BANK_HOLIDAY):
        return BANK_LINES
    return ()


def _without_lead_in(clean):
    """The line with a spoken lead-in taken off the front, for reading the ask."""
    said = clean
    while True:
        shorter = LEAD_IN.sub("", said, count=1)
        if shorter == said or not shorter.strip():
            return said
        said = shorter


def _a_draw_ask(clean):
    """The pool for a ticket check, or () when the line is not one."""
    if not _has(clean, DRAW) or not DRAW_ASK.search(clean):
        return ()
    if _has(clean, MONTHLY_DRAW):
        return MONTHLY_LINES
    if _has(clean, LOCAL_DRAW) and not _has(clean, NATIONAL_DRAW):
        return LOCAL_LINES
    if _has(clean, NATIONAL_DRAW):
        return NATIONAL_LINES
    return TICKET_LINES


def _a_queue(clean):
    if not _has(clean, WAIT):
        return ()
    if _has(clean, A_E):
        return A_E_LINES
    if _has(clean, AIRPORT):
        return AIRPORT_LINES
    return ()


def respond(text, memory=None):
    clean = _clean(text)
    said = _without_lead_in(clean)
    if not clean or not (ASKS.match(said) or "?" in str(text or "")):
        return None
    lines = _a_queue(clean)
    if lines:
        return _pick(clean, lines)
    if _a_draw_ask(clean):
        return _pick(clean, _a_draw_ask(clean) or LOCAL_LINES)
    lines = _a_date_ask(clean)
    if lines:
        return _pick(clean, lines)
    return None

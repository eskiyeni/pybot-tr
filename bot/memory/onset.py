"""When the thing we were just on began: "it started when i moved house".

A person who has just described how they are often adds *when* it began, and the clause holds the
cause rather than a new subject:

    i cant sleep
    it started when i moved house

Read as a line of its own, `house` is a kind of music and `moved in` is a removals checklist, so
the bot answered a question about the wrong thing - the same failure `_filling_in_an_emergency`
prevents after a safety turn, in a shape every ordinary topic has.

What is in here:

- `reads_as_onset(line)` says whether the line is an onset statement, and what it says began it:
  a life event (`moved house`, `lost my job`, `had the baby`, `my dad died`, `we split up`,
  `money`) or only a length of time (`about a month ago`, `since christmas`).
- `reply(line, memory)` turns those into the short answer a friend would give: name the cause,
  say what it usually does to a person, and give the one thing worth doing about it.

It stays out of the way of everything else. No onset frame, no reply. A cause it does not know
("it started when i lifted a wardrobe") is left to the module that answers the pain itself, and a
body complaint in the line before it stands the whole reading down, because a move that hurt
someone's back is a lifting injury, not a life event that is keeping them awake.
"""
import re

from ..compose import pick

# The frames people use. "it" is often dropped ("started when i moved house"), and a verb of
# beginning is what makes the clause a time rather than a subject.
ONSET = re.compile(
    r"(?:\b(?:it|this|that|they|these|those|everything|the\s+\w+)\s+)?"
    r"\b(?:all\s+)?(?:started|started\s+off|began|begun|kicked\s+off|came\s+on|set\s+off)\b"
    r"\s*(?:off\s+)?(?:"
    r"(?:when|after|around|about|in|since|because|following|with|from|last|this)\b"
    # A length said without a hedge is the same clause, and it needs no word of its own to open
    # it: "it started a month ago", "this started two weeks ago", "it started 3 days ago". It does
    # still need the verb of beginning in front of it. Written as a branch of this alternation
    # with nothing in front of it, the lookahead matched the empty string at every "a" and every
    # number in any line: "we watched a film about a hospital", said after any answer, was read
    # as "it started when i had a hospital", and the reply told the person that a change like
    # that unsettles sleep and mood. The verb is outside the alternation now.
    r"|(?=\d+|a\b|an\b|one\b|two\b|three\b|four\b|five\b|six\b|seven\b|eight\b|nine\b|"
    r"ten\b|eleven\b|twelve\b|a\s+couple\b|a\s+few\b|several\b))"
)

# A body complaint before the onset is an injury's cause, not a life event's: "my back hurts" /
# "it started when i moved house" wants the lifting answer, which another module gives.
BODY = (
    r"\b(?:back|knee|knees|shoulder|hip|leg|arm|neck|wrist|ankle|foot|feet|hand|hands|head|"
    r"stomach|chest|tooth|teeth|elbow|thigh|calf|joint|muscle)\b(?:'s)?\b"
    r"|\b(?:hurts?|hurting|ache|aches|aching|pain|painful|sore|swollen|injured|sprain\w*)\b",
)

# The thing on the table is the person themselves: how they sleep, how they feel. A length of
# time after one of these is answered as a length, because the reply says what a long run of it
# means for somebody and what to do about it. After anything else - a boiler that has been noisy
# for a month, a car that will not start - the same reply would be telling a person to take their
# boiler to a GP, so the length is left to the module that owns the thing.
THE_PERSON = (
    r"\b(?:sleep|sleeps|sleeping|slept|insomnia|wake|wakes|waking|awake|asleep|nightmare|"
    r"nightmares|nap|naps|napping|tired|exhausted|knackered|drained|weary)\b"
    r"|\b(?:anxious|anxiety|worried|worry|worrying|panic|panicking|stressed|stress|tense|"
    r"down|low|depressed|depression|miserable|tearful|weepy|crying|hopeless|flat|numb|"
    r"overwhelmed|burnt\s+out|burned\s+out)\b"
    r"|\b(?:cant\s+sleep|can'?t\s+sleep|not\s+sleeping|feel\s+(?:\w+\s+)?(?:low|down|awful))\b",
)

# The life events. Each is something that changes a person's days for weeks, which is why the
# reply can be about them rather than about the symptom they were blamed for.
MOVED = (
    r"\b(?:moved|moving|move)\b.{0,24}\b(?:house|home|flat|place|out|in|abroad|country|city|town)\b"
    r"|\b(?:moved\s+in|house\s+move|new\s+(?:house|flat|place|home))\b",
)
JOB_LOST = (
    r"\b(?:lost|loss|losing|lose)\b.{0,16}\b(?:job|work|position|role)\b"
    r"|\b(?:made\s+redundant|redundancy|redundant|got\s+the\s+sack|sacked|laid\s+off|fired|"
    r"out\s+of\s+work|unemployed)\b",
)
BABY = (
    r"\b(?:had|having|born|arrived|came\s+home\s+with)\b.{0,20}\b(?:baby|babies|twins|child|"
    r"newborn|son|daughter)\b"
    r"|\b(?:new\s+baby|newborn|pregnan\w+)\b",
)
DIED = (
    r"\b(?:died|dying|passed\s+away|death|funeral|bereave\w*)\b"
    r"|\blost\s+(?:my\s+)?(?:mum|mom|mother|dad|father|husband|wife|partner|son|daughter|"
    r"brother|sister|friend|gran|nan|grandad|grandma|child)\b",
)
SPLIT = (
    r"\b(?:split\s+up|splitting\s+up|broke\s+up|broken\s+up|break\s+up|breaking\s+up|divorce\w*|"
    r"separated|separation|left\s+me|walked\s+out|kicked\s+me\s+out)\b",
)
MONEY = (
    r"\b(?:debts?|arrears|overdraft|rent|mortgage|bills?|money|cost\s+of\s+living|"
    r"can'?t\s+pay|cant\s+pay|council\s+tax|evict\w*|repossess\w*)\b",
)
# A cause the six above do not name, but which changes a person's days all the same: an accident,
# an operation, a diagnosis, a child, a shift, the change itself. Kept as its own list so a clause
# that names none of them ("it started when i was 20") gets no reply from here at all.
OTHER = (
    r"\b(?:accident|fell|fall|surgery|operation|operated|hospital|diagnos\w*|chemo|treat\w*|"
    r"illness|ill\b|unwell|pregnan\w*|menopause|hormones?|birth|new\s+shift|night\s+shift|"
    r"shift\s+work|kids?|children|caring|carer|made\s+homeless|eviction)\b",
)

CAUSES = (
    ("move", MOVED),
    ("job", JOB_LOST),
    ("baby", BABY),
    ("died", DIED),
    ("split", SPLIT),
    ("money", MONEY),
    ("other", OTHER),
)

# A time named rather than counted: "since christmas", "since the summer", "last year". These are
# lengths too, and the long ones are the ones worth acting on.
NAMED = (
    r"\b(?:christmas|new\s+year|easter|summer|winter|spring|autumn|last\s+(?:year|summer|winter)|"
    r"the\s+summer|the\s+winter)\b",
)
NAMED_DAYS = 30

# A length of time on its own: "it started about a month ago", "since christmas". "of" is allowed
# between the count and its unit, because "a couple of weeks" is the same length as "a couple
# weeks" and only the first is what people write.
LENGTH = re.compile(
    r"\b(?:about|around|nearly|almost|over|just\s+over|a\s+good|at\s+least)?\s*"
    r"(\d+|a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|a\s+few|a\s+couple|"
    r"several|many)\s+(?:of\s+)?(day|days|week|weeks|month|months|year|years)\b"
)
# A length given as the unit alone, because the sentence already put "last" or "this" in front of
# it: "it started last month", "it started this week".
BARE_UNIT = re.compile(
    r"^(day|days|week|weeks|month|months|year|years)\b")

NUMBER_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
                "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
                "a few": 3, "a couple": 2, "several": 4, "many": 30}


# --- what the reply says -----------------------------------------------------

# Named the cause, then what it usually does, then the one thing to do. Two sentences where the
# cause does most of the work, because a person who says when it started wants it understood, not
# another list.
MOVED_REPLIES = (
    "Taşınmak, var olan en büyük sarsıntılardan biridir \u2014 yeni oda, yeni sesler, kafada bir "
    "sürü koli \u2014 yani bu, onun olağan faturası. Normal düzenini mümkün olduğunca koru ve "
    "kendine birkaç hafta ver.",
    "Ev taşımak insanı bir süre allak bullak eder: eskiden tanıdık olan hiçbir şey artık öyle "
    "değildir. Bunu bilmek işe yarar, çünkü demek ki bu, bir değişime tepkidir, sende bir "
    "bozukluk değil.",
    "Taşınmanın ilk haftalarında kimse düzgün uyumaz \u2014 oda, sesler ve koli açma geceyi hep "
    "sığ tutar. Mekân senin oldukça yerine oturur.",
)
JOB_REPLIES = (
    "İş kaybetmek, insanı uyanık ve gergin tutan tam da o tür bir kaygıdır; bu, sende bir "
    "bozukluk değil, durumun kendisidir. Düzene birkaç hafta ver; bir ay sonra hâlâ kötüyse "
    "aile hekimine git.",
    "İşin gitmesi, para kadar düzene de bir şoktur ve günlerin yeniden yerine oturması haftalar "
    "alır. Uyanma saatini olduğu yerde tut \u2014 gerisini tutan kısım odur.",
    "Bu bir darbe ve ilk önce uykuya ve ruh hâline çarpar. Temel şeylere \u2014 yemek, gün "
    "ışığı, konuşacak biri \u2014 iyi davranmak, ilk haftalarda her şeyi düzeltmeye çalışmaktan "
    "daha çok iş yapar.",
)
BABY_REPLIES = (
    "Bebek gecelerini yeniden yazar; bu bebektir, sende bir kusur değil. Yatma vakti geldiğinde "
    "değil, uyuyabildiğinde uyu ve geceler için sunulan her yardımı teklif edildiği sürece kabul et.",
    "Bebekle ilk aylar, tasarımı gereği bölük pörçük gecelerdir; yani bu, düzeltilecek bir şey "
    "değil, işin şekli. Bebek deliksiz uyumaya başladıktan sonra hâlâ bu kadar kötüyse o zaman "
    "kendi uykuna bakmaya değer.",
)
DIED_REPLIES = (
    "Yakın birini kaybetmek uykuyu ve ruh hâlini aylarca değiştirir; bu, sende bir kusur değil, "
    "yasın işini yapmasıdır. Temel şeylere yumuşak davran ve yerinden kımıldamıyorsa aile "
    "hekimine söyle \u2014 bunu bir tanıya çevirmeden yardım edebilir.",
    "Böyle bir kayıp kafada olduğu kadar bedende de oturur; bölük uyku ve düşük bir hafta onun "
    "olağan şeklidir. Arkadaşlık ve gün ışığı, akıllıca her şeyden çok işe yarar; kötü sürerse "
    "aile hekimi orada.",
)
SPLIT_REPLIES = (
    "Ayrılık her şeyi altüst eder; uyku ve ruh hâli ilk gidenlerdir. Günlerin yeni şekli "
    "oturdukça hafifler \u2014 ki oturur, düz bir çizgide olmasa da.",
    "Bu, insanı uyanık tutan ve öfkeyle düşüklük arasında sallayan türden bir altüst oluştur. "
    "Düzeni mümkün olduğunca sabit tut; gerisi yetişir.",
)
MONEY_REPLIES = (
    "Para kaygısı, insanı gece üçte uyanık tutan türdendir ve bunu yapan miktar değil, kaygının "
    "kendisidir. Rakamları tek bir yere yazmak genelde geceyi sakinleştirir; ücretsiz borç "
    "danışma servisleri tam da bunun için vardır.",
    "Bu gerçek bir yük ve her şeyden önce uykuya oturur. Her seferinde bir şey \u2014 en küçük "
    "fatura ya da ilk telefon \u2014 başlayamayacağın bir plandan daha değerlidir.",
)
OTHER_REPLIES = (
    "Bu, bunu yapacak türden bir şey \u2014 böyle bir değişiklik, yerine oturmadan önce uykuyu "
    "ve ruh hâlini birkaç hafta altüst eder.",
    "Bu herkesi bir süre allak bullak eder; senden değil, değişiklikten. Birkaç hafta ver ve "
    "düzeni mümkün olduğunca sabit tut.",
)

# ...and the same statement after a complaint about a body: a move that put someone's back out is a
# strain, and the answer is about the strain rather than about the upheaval.
BODY_REPLIES = (
    "Bu, bunu yapmanın olağan yolu \u2014 kaldırma, bükülme ve taşımayla geçen bir gün, bir "
    "eklem için göründüğünden zordur. Dinlendirmek yerine nazikçe hareket etmeyi sürdür; genelde "
    "birkaç haftada hafifler.",
    "Böyle zorlanmalar tam da bu tür bir günden gelir; kas, hareketsiz oturduğunda değil nazikçe "
    "hareket ettikçe daha çabuk yerine oturur. Bu sürerken sıcak ve bir ağrı kesici sorun değil.",
)

# A length with no cause: the honest answer is about the length.
LENGTH_REPLIES = (
    "Bu kadar sürmüşse, geçmesini beklemek bir plan değildir: hâlâ hafiflemediyse aile hekimine "
    "gitmeye değer ve ne zaman başladığını söyleyebilmek işe yarayan kısımdır.",
    "Bu kadar süredir sürdüğüne göre, onunla oturmak yerine birine sormaya değer \u2014 aile "
    "hekimi olağan nedenlere bakabilir ve ne kadar süredir sürdüğünü söyleyebilmek yardımcı olur.",
)

BY_CAUSE = {"move": MOVED_REPLIES, "split": SPLIT_REPLIES, "money": MONEY_REPLIES}

# The causes the bot already answers well when it reads the clause as a subject, so this module
# keeps out of the way and they get the card they got before: a baby after "it started when i had
# the baby" gets the broken-nights card with the shifts split between two people, a job the
# redundancy card with the notice and pay to check, and a death the loss module. They are still
# read, so they are not mistaken for a cause the table does not know and given the general line.
LEAVE_IT = ("job", "baby", "died")

# A stretch of time that is long enough to act on, in days.
LONG_ENOUGH = 14

UNIT_DAYS = {"day": 1, "days": 1, "week": 7, "weeks": 7, "month": 30, "months": 30,
             "year": 365, "years": 365}


def _clean(line):
    return str(line or "").lower().strip()


def _pattern(found):
    """The regex itself: the tables above are written as one-item tuples, like the other readers."""
    return found[0] if isinstance(found, (tuple, list)) else found


def _days(match):
    """How long, in days, the length in the line is worth."""
    word = re.sub(r"\s+", " ", match.group(1).strip())
    count = NUMBER_WORDS.get(word)
    if count is None:
        try:
            count = int(word)
        except (TypeError, ValueError):
            return None
    return count * UNIT_DAYS.get(match.group(2), 1)


def _clause(line):
    """The words after the verb of beginning, or "" when the line has no onset frame."""
    found = ONSET.search(line)
    if not found:
        return ""
    return line[found.end():].strip(" .,!;:-")


def reads_as_onset(line):
    """("move"|"job"|"baby"|"died"|"split"|"money"|"time"|"other", days or None) or None.

    None is the answer for every line that is not an onset statement.
    """
    clean = _clean(line)
    if not clean or "?" in clean:
        return None
    clause = _clause(clean)
    if not clause:
        return None
    # The frame that matched on a bare count is no frame at all: the count alternative above is a
    # lookahead, so "two kids" and "a few things" match it without saying that anything *began*.
    # Read as an onset, a count of the people on a trip is a life event ("with two kids" reached
    # the pool about a change that unsettles sleep), so a match that consumed nothing is only ever
    # a length of time.
    found = ONSET.search(clean)
    if found is not None and found.end() == found.start():
        unit = BARE_UNIT.match(clause)
        if unit:
            return "time", UNIT_DAYS.get(unit.group(1), 1)
        length = LENGTH.search(clause)
        if length and _days(length) is not None:
            return "time", _days(length)
        return None
    for name, pattern in CAUSES:
        if re.search(_pattern(pattern), clause):
            return name, None
    # Nothing named the cause: the clause is the length of time alone ("it started a month ago"),
    # or a time with a name ("it started since christmas"), or a time too short to act on yet.
    if re.search(_pattern(NAMED), clean):
        return "time", NAMED_DAYS
    # "it started last month", "this started this week": the word right after the verb of
    # beginning is the time itself, so there is no "a" or hedge for LENGTH to read and the clause
    # was passed back as no onset at all. The unit is the length.
    unit = BARE_UNIT.match(clause)
    if unit:
        return "time", UNIT_DAYS.get(unit.group(1), 1)
    length = LENGTH.search(clause)
    if length and _days(length) is not None:
        return "time", _days(length)
    return None


def _body_before(memory):
    """True when the line before this one was about a body, not a life."""
    try:
        turns = memory.get("turns") if isinstance(memory, dict) else None
    except AttributeError:
        return False
    if not isinstance(turns, list) or not turns:
        return False
    said = _clean((turns[-1] or {}).get("user"))
    return bool(re.search(_pattern(BODY), said))


def _the_person_before(memory):
    """True when the line before this one was about the person themselves, not about a thing."""
    try:
        turns = memory.get("turns") if isinstance(memory, dict) else None
    except AttributeError:
        return False
    if not isinstance(turns, list) or not turns:
        return False
    said = _clean((turns[-1] or {}).get("user"))
    if not said:
        return False
    return bool(re.search(_pattern(BODY), said) or re.search(_pattern(THE_PERSON), said))


def _answered_before(memory):
    """True when the bot has just answered something: a card, not a nod."""
    try:
        turns = memory.get("turns") if isinstance(memory, dict) else None
    except AttributeError:
        return False
    if not isinstance(turns, list) or not turns:
        return False
    said = str((turns[-1] or {}).get("bot") or "")
    return len(said.strip()) >= 60


def reply(line, memory):
    """The answer to an onset statement about the thing just discussed, or None to pass."""
    reading = reads_as_onset(line)
    if reading is None:
        return None
    if not _answered_before(memory):
        # Nothing was being discussed: "it started when i moved house" on its own has no "it", and
        # the modules for the line itself decide what it is.
        return None
    cause, days = reading
    if cause in LEAVE_IT:
        return None
    if _body_before(memory):
        # A move that hurt their back is a strain rather than a life event: the answer is about the
        # body, and only for a cause this module recognised.
        return pick(BODY_REPLIES, memory, line) if cause != "time" else None
    if cause == "time":
        if days is None or days < LONG_ENOUGH:
            return None  # "it started yesterday" needs no plan; the card already said what to do
        if not (_body_before(memory) or _the_person_before(memory)):
            # The length is only a length. A boiler that has been noisy for a month is not
            # something a GP can look at, and asking about the thing itself is the module that
            # owns it; the reply here is written for a person's own state and stays with it.
            return None
        return pick(LENGTH_REPLIES, memory, line)
    pool = BY_CAUSE.get(cause) or OTHER_REPLIES
    return pick(pool, memory, line)

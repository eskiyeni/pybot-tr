"""An ask about the asker's own feeling or conduct is not a look-up.

The search hedge is written for the one gap it fits: a fact that lives somewhere - tonight's
trading hours, the bus time, a branch's phone number. Put in front of "what should i do about the
guilt" it answers a question nobody asked: there is nothing to search for, and sending somebody to
read about themselves is the one reply that cannot help. Main does this for seven of the eight
shapes below:

    what should i do about the guilt     -> "That's beyond what I know well... Searching for it"
    why do i feel like this              -> the same
    what can i do about the shame        -> the same
    how do i forgive myself              -> the same
    how do i stop the panic              -> the same
    what is wrong with me                -> the same

The rule, and the reason this file is written as one reader rather than six, is about the *shape*
of the line and not its wording: **when the person's own feeling is the whole subject of the ask,
no fact is being asked for**. So the reading is two halves, and a line has to have both:

- an ask frame - "how do i <verb>", "what can i do about", "why do i <feel>", "what is wrong with
  me";
- and, after the ask is taken out, nothing left in the line that names a thing. "how do i stop the
  panic" is the feeling; "how do i stop the smoke alarm", "how do i get rid of the moths", "how do
  i stop the fan humming" are things, and every one of them keeps the answer it had. This is the
  same fence `bot/compose/loss.py` uses for the grief ask (`_a_question_about_the_feeling`), and
  it is what makes the reader safe against new wording: a word it does not know makes the reader
  stand down rather than guess.

What it says, when it does answer: the same three things STYLE.md's "Not knowing, honestly" asks
for, in the order a friend says them - the honest limit in a few words (nobody can tell you why
from the outside; that is not a fact anyone can check), then the part that is true of this kind of
thing and is worth having (what guilt is for, what shame is heavier than, what helps while panic is
happening, the question underneath anger), then one question that opens the next turn. Nothing
here is a fact about the person: the pools only say what these feelings are like in general.

A feeling that has a knowledge card keeps the card: this reader is asked at the very end, after
every pool, every advisor and both the bot's-own-answer and where-is-it-kept readers. Everything it
can see has already been given the turn.
"""
import re

# What people call the feeling. The word has to be a *feeling*, not a thing that happens to them:
# "panic" is here, "a panic button" is not, and the leftover-word fence below is what tells them
# apart.
GUILT = frozenset(("guilt", "guilty", "regret", "remorse", "bad"))
SHAME = frozenset(("ashamed", "shame", "shamed", "embarrassed", "humiliated"))
FEAR = frozenset(("panic", "panicking", "panicky", "anxious", "anxiety", "scared", "afraid",
                  "fear", "frightened", "terrified", "dread", "worried", "worry", "nerves",
                  "nervous", "stress", "stressed"))
ANGER = frozenset(("angry", "anger", "rage", "furious", "resentful", "resentment", "bitter",
                   "irritated", "annoyed", "cross"))
LOW = frozenset(("sad", "sadness", "low", "miserable", "down", "empty", "hopeless", "lonely",
                 "loneliness", "numb", "flat", "tearful", "upset"))
SELF = GUILT | SHAME | FEAR | ANGER | LOW

# The ask frames. Each one asks the bot to do something about a state - not to fetch a fact.
THE_ASK = re.compile(
    r"\bhow\s+(?:do|can|could|should|would)\s+i\s+(?:stop|stops|deal\s+with|cope\s+with|"
    r"get\s+rid\s+of|handle|manage|forgive|blame|get\s+over|move\s+on\s+from|let\s+go\s+of|"
    r"live\s+with|make\s+(?:it|this|that|things)\s+up|fix|change|shake|beat|calm|settle)"
    r"\b|\bhow\s+(?:do|can|could|should|would)\s+i\s+(?:stop|keep|start)\s+(?:feeling|being|"
    r"getting)\b"
    r"|\bwhat\s+(?:can|could|should|do)\s+i\s+do\s+(?:about|with|for)\b"
    r"|\bwhat\s+(?:can|could|should)\s+i\s+do\b(?!\s+(?:about\s+)?(?:a|an|the|my)\b)"
    r"|\bwhat\s+do\s+i\s+do\s+(?:now|next|about)\b"
    # "why do i feel like this", "why do i always feel like this", "why am i like this": the
    # words between "i" and the feeling are degree words, and the fence below is what keeps this
    # from reading "why do i keep losing my keys" as a feeling ask.
    r"|\bwhy\s+(?:do|am|did|does|is)\s+(?:i|it)\b"
    r"|\bwhat\s+(?:is|was)\s+(?:wrong|up)\s+with\s+me\b"
    r"|\bi\s+(?:just\s+|really\s+|still\s+|keep\s+)?(?:feel|feeling)\b(?!\s+(?:like|as\s+if)\b)"
    # "i feel like a failure", "i feel like such a mess": the appraisal is the feeling said as a
    # thing, and it is the ask this file is for, not a subject.
    r"|\bi\s+(?:[a-z]+\s+){0,2}feel\s+like\s+(?:a\s+|an\s+|such\s+a\s+|a\s+total\s+|"
    r"a\s+complete\s+|an\s+absolute\s+){1,2}(?:failure|mess|fraud|idiot|burden|loser|wreck|"
    r"joke|nothing)\b",
    re.I)

# "what is wrong with me" names no feeling, and it is the same ask: nobody can check it and the
# useful half is the part of their life it is about.
WRONG_WITH_ME = re.compile(
    r"\bwhat(?:'s|\s+is|\s+was)?\s+(?:wrong|up|the\s+matter|the\s+problem)\s+with\s+me\b", re.I)

# Every word a line of this shape is allowed to be made of once the ask is taken out: the ask
# words, the pronouns, the degree words, and the feeling itself. Anything else is a subject - a
# thing, a person, a body part, a place - and a line with a subject has an answer of its own.
ASK_WORDS = frozenset("""
how do does did can could should would i me my mine myself im i'm am is was are be been being
what why when now next about with for of to in on at this that these those it its it's
feel feels feeling felt like as if so very really just still always never ever much more most
some any the a an and but or then there here wrong up matter problem
stop stops stopped deal cope get rid handle manage forgive get over move on from let go live
make made fix change shake beat calm settle keep start being getting bad worse better again
way ways blame blaming forgive forgiving less more
anymore today lately always sometimes ok okay well please help tell know thing things something
anything nothing lot bit
failure mess fraud idiot burden loser wreck joke useless worthless stupid pathetic hopeless
""".split()) | SELF


# A preposition of aboutness: what follows it is what the feeling is about, which makes it part of
# the ask rather than a subject of its own. "how do i stop feeling guilty about my sister" is the
# guilt ask said properly, not a line about a sister; "how do i stop the panic alarm" is a thing.
ABOUT_WORDS = frozenset(("about", "over", "regarding", "concerning", "around", "because"))

# What people call themselves when the feeling is about who they are. They are the feeling, so the
# leftover fence must not read one as a subject.
APPRAISAL = frozenset(("failure", "mess", "fraud", "idiot", "burden", "loser", "wreck", "joke",
                       "useless", "worthless", "stupid", "pathetic", "hopeless"))


def _words(clean):
    return [w for w in re.split(r"[^a-z']+", str(clean or "").lower()) if w]


def _named_thing(clean):
    """A content word in the line that is not the ask and not the feeling.

    One is enough: "how do i stop the panic" has none and is the feeling; "how do i stop the panic
    alarm" has "alarm" and is a thing. A word nobody put in ASK_WORDS is a subject until proven
    otherwise, so a new shape stands down rather than answer as if it were a feeling.
    """
    feeling_seen = False
    for word in _words(clean):
        if word.endswith("'s"):
            word = word[:-2]
        if word in SELF or word in APPRAISAL:
            feeling_seen = True
            continue
        if feeling_seen and word in ABOUT_WORDS:
            # Everything from here on is what the feeling is about: a person, an event, a thing
            # that happened. That is the same ask, said with its occasion.
            return None
        if word in ASK_WORDS:
            continue
        if len(word) < 3 and word not in ("me", "my", "im"):
            continue
        return word
    return None


GUILT_LINES = (
    "Burada bakabileceğim bir gerçek yok — sana suçlu hissetmen gerekip gerekmediğini kimse "
    "söyleyemez ve duygunun kendisi de kötü bir rehber. Yardım eden şey daha küçük ve somut: farklı "
    "yapacağın o tek şey ve bunun hâlâ söylenebilecek ya da düzeltilebilecek bir kısmı olup "
    "olmadığı. Ne oldu?",
    "Suçluluk yaptığın bir şeyle ilgilidir ve genelde onunla tartışınca değil, o şey ele alınınca "
    "kalkar. Hâlâ hissetmen gerekip gerekmediğini söyleyemem — bunu kimse kontrol edemez — ama hâlâ "
    "açık olan kısmı bulmana yardım edebilirim. Ne oldu?",
    "Bundan kötü hissetmeyi hak edip etmediğini çözemem ve bir arama yalnızca başkasının fikrini "
    "bulur. İşe yarar soru, yerine ne yapmış olmak isteyeceğin ve bunun daha küçük bir biçimde hâlâ "
    "mümkün olup olmadığı. Ne olurdu?",
)
SHAME_LINES = (
    "Utanç suçluluktan ağırdır — suçluluk yaptığın bir şeyle, utanç kim olduğunla ilgilidir — ve "
    "bunu çözecek bakılacak bir şey yok. Onu küçülten, sarsılmayacak birine yüksek sesle "
    "söylenmesidir; insanlara verilen adım da budur. Söyleyebileceğin biri var mı?",
    "Ekranda hiçbir şey bunu iyileştirmez ve aksini söylesem uydurmuş olurdum. Utanca iyi gelen şey "
    "belirli ve zordur: kendi kelimelerinle birine söylemek ve sonrasında hâlâ orada olmalarına "
    "izin vermek. O kim olabilir?",
)
FEAR_LINES = (
    "Neden seni bulduğunu söyleyemem — bu, sana sorular sorabilecek birini gerektirir. Yaşanırken "
    "yardım eden şey, var olan en eski hile: nefes alışından daha uzun nefes ver ve geçene kadar "
    "olduğun yerde kal, çünkü geçer. Neyin tetiklediğini biliyor musun?",
    "Bunun neden sana olduğunu söyleyecek bir arama yok ve bir web sayfasından yapabileceğini "
    "söyleyen tahmin ediyordur. İki şey işe yarar: yaşanırken nefes verişini yavaşlat ve savaşma; "
    "tekrar geliyorsa aile hekimine söyle, çünkü bu konuşulmaya değer bir konu. Ne sıklıkla oluyor?",
    "İçinde ne olduğunu kontrol edemem, o yüzden öyle yapmam. Söyleyebileceğim, bunun için olağan "
    "ilk adım: yaşanırken küçük tut — uzun nefes verişler, ayaklar yerde, her seferinde tek şey — "
    "sonra hemen öncesinde ne olduğunu yaz, çünkü işe yarayan kısım genelde desendir. Son olanın "
    "öncesinde ne oldu?",
)
ANGER_LINES = (
    "Öfkenin altında genelde bir şey vardır — incinme ya da birinin aştığı bir sınır — ve buna "
    "ulaşan bakabileceğim bir gerçek yok. Sormaya değer soru, onun neyi koruduğu. Hissetmeden hemen "
    "önce ne oldu?",
    "Bu kadar kızmakta haklı olup olmadığını söyleyemem; bu yalnızca senin bildiğin şeylere bağlı. "
    "Söyleyebileceğim, öfkenin genelde ikinci duygu olduğu ve aranacak olanın birinci olduğu. Sana "
    "ne dokundu?",
)
LOW_LINES = (
    "Neden böyle hissettiğini buradan söyleyemem ve bakabileceğim hiçbir şey de bilemezdi. Genelde "
    "yardım eden, en ağır kısmı ve ne zaman başladığını adlandırmaktır — bir aile hekimi ya da bir "
    "arkadaş da ilk bu soruyu sorardı. Ne zaman başladı?",
    "Bunda bulunacak bir gerçek yok ve sana bir sebep versem tahmin etmiş olurdum. İşe yarayan "
    "kısım küçük ve somut: son zamanlarda ne değişti — uyku, iş, birisi, sağlığın — çünkü kötü bir "
    "dönemin arkasında genelde bunlardan biri vardır. Hangisi daha yakın?",
    "Neden böyle hissettiğin dışarıdan kimsenin kontrol edebileceği bir şey değil, en az benim. Ama "
    "yüksek sesle söylemeye değer: bir iki haftadan fazla böyleyse, doğru kişi bir web sitesi değil "
    "aile hekimidir. Ne zamandır böyle?",
)
WHAT_IS_WRONG_LINES = (
    "Seninle ilgili hiçbir şey bakabileceğim bir gerçek değil ve 'bende ne var' genelde tüm seninle "
    "değil hayatının bir kısmıyla ilgili bir sorudur. Hangi kısım?",
    "Bunu söyleyemem ve denesem bir şey uydurmuş olurdum. Yapabileceğim, onu seninle parçalara "
    "ayırmak — genelde gerçekte yanlış olan tek şey vardır ve sorunun kulağa getirdiğinden daha "
    "küçük ve düzeltilebilirdir. Nereden başlardın?",
)

POOLS = (
    (GUILT, GUILT_LINES),
    (SHAME, SHAME_LINES),
    (FEAR, FEAR_LINES),
    (ANGER, ANGER_LINES),
    (LOW, LOW_LINES),
)


def _family(clean):
    """The pool for the feeling in the line, or the what's-wrong-with-me one."""
    words = set(_words(clean))
    if WRONG_WITH_ME.search(str(clean or "")):
        return WHAT_IS_WRONG_LINES
    for feelings, lines in POOLS:
        if words & feelings:
            return lines
    # "how do i forgive myself" names no feeling and is the guilt ask. "why do i feel like this"
    # names none either: the shape of the line carries the feeling, so the pool for a low patch
    # answers it, which is the ask it is.
    if re.search(r"\b(?:forgive|blame)\s+(?:myself|me)\b", str(clean or ""), re.I):
        return GUILT_LINES
    if words & APPRAISAL:
        # "i feel like a failure": shame is the pool about who a person thinks they are.
        return SHAME_LINES
    if words & {"feel", "feels", "feeling", "felt"}:
        return LOW_LINES
    return None


def answer(clean, memory=None):
    """A reply for an ask about the asker's own feeling, or None.

    Asked at the end of `_unknown`, so a line with a card, an entry, an advisor or a place keeps
    all of them: this only ever stands where the search hedge would have been.
    """
    text = str(clean or "").strip()
    if not text:
        return None
    if not (THE_ASK.search(text) or WRONG_WITH_ME.search(text)):
        return None
    if _named_thing(text):
        # Something else in the line is the subject: "how do i stop the smoke alarm", "how do i
        # get rid of the moths", "why do i feel sick when i eat bread". Each has its own answer.
        return None
    lines = _family(text)
    if not lines:
        return None
    import random
    return random.choice(lines)

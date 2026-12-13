"""A thing named as the trouble - "its the electric thats the problem", "the problem is the car".

Five of seven wordings of this shape reached the intake form on main: "I'm listening - say more if
it helps", "Thanks for telling me - I'm here if you want to dig into any of that", "Got it. Is
there anything you'd like a hand with?". A person who names the trouble has handed over the
subject of the next few turns; a nod hands it back to them and asks for nothing.

What a friend does with it is say the two ways that thing usually goes wrong and ask which one it
is, because from there the next step is obvious and it is a different next step for each: a bill
is a payment plan, and a supply that has gone is the supplier's. That is one short question about
the thing they named, not a shrug and not a list - the shape STYLE.md shows for "this spreadsheet
is killing me" ("What's it fighting you on, formulas or formatting?").

Only the things where two branches really are the whole of it are here: a supply, the heating,
water, a vehicle, a connection, a bill. A body part named as the trouble ("its my back thats the
problem") is a health line with its own cards, a pet is not a thing that goes wrong in twos, and
anything else returns None and keeps the reply it had.

And the question is only ever better than a *shrug*. The composer is asked what it would have said
first, and unless that is a receipt, a neutral line or a hedge, this stands down: "the problem is
the council" is a Citizens Advice pointer and "its the boiler thats the problem" is a plumber, and
both keep their turn. The same trade `where_it_answers` makes, for the same reason.
"""
import re

from . import fallback

# The thing handed over as the trouble, caught after the frame rather than as keywords anywhere:
# "its the electric thats the problem" and "the problem is the car" are the same sentence twice,
# and neither is a question. A frame with a question in it is asking something else.
A_THE_TROUBLE = re.compile(
    r"^(?:so\s+|well\s+|and\s+|but\s+|ok\s+|okay\s+|yeah\s+|yeh\s+|no\s+|also\s+|honestly\s+)*"
    r"(?:(?:it'?s|its|it\s+is)\s+(?:the|my|our|his|her|their|this|that|me)?\s*"
    r"(?P<thing>[a-z][a-z' -]{2,40}?)\s+(?:that'?s|thats|what'?s|which\s+is|is)\s+"
    r"(?:the\s+|my\s+|our\s+)?(?:problem|trouble|issue|worry|wrong|bit\s+that'?s\s+wrong)"
    r"|(?:the|my|our)\s+(?:problem|trouble|issue)\s+(?:is|was)\s+"
    r"(?:the|my|our|his|her|their)?\s*(?P<thing2>[a-z][a-z' -]{2,40}))", re.I)
# A tail that says the thing has stopped working altogether is a different line, and the cards
# for a broken boiler, a leak or a dead car keep their turn.
A_BROKEN_NOW = re.compile(
    r"\b(?:broken|broke|not\s+working|stopped\s+working|packed\s+in|packed\s+up|dead|leaking"
    r"|flooding|blown|on\s+fire|smoking|sparking|no\s+power|no\s+hot\s+water|not\s+coming\s+on"
    r"|not\s+starting|wont\s+start)\b", re.I)
A_ASK = re.compile(r"\?|\b(?:can|could|should|how|what|when|why|which|who|shall)\b", re.I)
FILLER = {"a", "an", "the", "my", "our", "his", "her", "their", "this", "that", "me", "it",
          "and", "but", "so", "for", "of", "with", "on", "in", "at", "to"}


def _has(text, words):
    return bool(set(re.findall(r"[a-z']+", text)) & set(words))


SUPPLY = ("electric", "electricity", "electrics", "power", "meter", "fuse", "fuses", "gas")
# "water" is not a heating word: "the water is the problem" is a leak or a supply that has gone,
# and it was being answered about a boiler because this list was read before the water one. Hot
# water still reads as heating, on "hot".
HEATING = ("boiler", "heating", "radiator", "radiators", "hot", "immersion", "thermostat")
WATER = ("water", "leak", "leaking", "drain", "drains", "tap", "taps", "sink", "toilet", "plumbing",
         "pipe", "pipes", "shower", "bath")
VEHICLE = ("car", "van", "bike", "motorbike", "scooter", "engine", "tyre", "tyres", "clutch",
           "mot", "gearbox", "battery", "brakes")
CONNECTION = ("wifi", "internet", "broadband", "signal", "mobile", "phone", "router", "connection",
              "landline", "data")
BILL = ("rent", "mortgage", "council", "tax", "bill", "bills", "energy", "debt", "loan", "money",
        "fees", "fee", "service", "charge", "charges")

SAY = {
    "supply": (
        "Bir abonelik iki şekilde ters gider — elinden kaçmış bir fatura ya da aboneliğin kendisi — "
        "ve ilk adım her biri için farklıdır. Seninki hangisi?",
        "Elektrik ya da gazda neredeyse her zaman fatura ya da abonelik olur ve biri tedarikçiye "
        "bir telefon, diğeri bir ödeme planıdır. Hangisi?",
    ),
    "heating": (
        "Isıtma sorunu genelde ya karşılayamadığın bir fatura ya da işini yapmayan kombidir ve ilk "
        "adım her biri için farklıdır. Seninki hangisi?",
        "Isıtmanın sorun olmasının iki yolu var — neye mal olduğu ya da çalışmaması — ve çözüm her "
        "biri için farklıdır. Hangisi?",
    ),
    "water": (
        "Yanlış yerdeki su bugünün işidir, durmuş su tedarikçinindir; ilk hamle her biri için "
        "farklıdır. Seninki hangisi?",
        "İki farklı problem aynı kelimeyi taşır: bugünün işi olan bir sızıntı ve su idaresinin işi "
        "olan gitmiş bir abonelik. Hangisi seninki?",
    ),
    "vehicle": (
        "Bir araç iki önemli şekilde ters gider — onda bir şey doğru değildir ya da düzeltmenin "
        "neye mal olduğu — ve ilk adım her biri için farklıdır. Hangisi?",
        "Arabada genelde ya şeyin kendisi ya da tamir faturasıdır ve bunlardan yalnızca biri "
        "servisindir. Sorun hangisi?",
    ),
    "connection": (
        "İnternet iki şekilde ters gider — bağlantının kopması ya da fatura — ve ilk kontrol her "
        "biri için farklıdır. Hangisi?",
        "Bir bağlantı sorunu ya hattır ya hesap ve tedarikçinin kendi durum sayfası kimseyi "
        "aramadan önce birincisini cevaplar. İkisinden hangisi?",
    ),
    "bill": (
        "Bir fatura iki şekilde sorun olur — ay için çok büyük ya da kâğıtta yanlış — ve ilk adım "
        "her biri için farklıdır. Hangisi?",
        "Genelde ya tutar ya kâğıttır ve yanlış bir fatura ödeme planından önce bir aramaya değer. "
        "Seninki hangisi?",
    ),
}


def _family(thing):
    """The two-way family the named thing belongs to, or None."""
    if _has(thing, VEHICLE):
        return "vehicle"
    if _has(thing, CONNECTION):
        return "connection"
    if _has(thing, BILL):
        return "bill"
    if _has(thing, SUPPLY):
        return "supply"
    if _has(thing, HEATING):
        return "heating"
    if _has(thing, WATER):
        return "water"
    return None


def _the_wording(memory, family):
    try:
        turns = memory.get("turns") or ()
    except AttributeError:
        turns = ()
    wordings = SAY[family]
    return wordings[len(turns) % len(wordings)]


def reply_for(text, memory=None):
    """A question about the thing they named as the trouble, or None when it is another line."""
    clean = " ".join(str(text or "").lower().split())
    if not clean or "?" in clean:
        return None
    match = A_THE_TROUBLE.search(clean)
    if not match:
        return None
    thing = (match.group("thing") or match.group("thing2") or "").strip()
    if not thing:
        return None
    # The frame must be the whole line: "its the boiler thats the problem and the radiators are
    # cold too" is a story with details of its own, and those keep the reply they had.
    if A_ASK.search(clean):
        return None
    rest = (clean[:match.start()] + " " + clean[match.end():])
    if [word for word in re.findall(r"[a-z']+", rest) if word not in FILLER]:
        return None
    words = [word for word in re.findall(r"[a-z']+", thing) if word not in FILLER]
    if not words:
        return None
    family = _family(thing)
    if family is None:
        return None
    if A_BROKEN_NOW.search(clean):
        return None
    said = fallback.reply_for(text, memory if memory is not None else {})
    if said and not (fallback._nothing_to_stand_behind(said) or fallback._is_a_hedge(said)):
        return None  # the composer has an answer with something in it; it keeps the turn
    return _the_wording(memory if memory is not None else {}, family)

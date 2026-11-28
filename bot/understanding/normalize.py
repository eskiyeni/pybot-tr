"""Normalisation: turn the way people type into ordinary words, once, for every module.
"""
import itertools
import re
import unicodedata

from . import lexicon

def turkish_lower(text):
    """Handles Turkish-specific lowercase conversion.
    I -> ı, İ -> i
    """
    if not isinstance(text, str):
        return text
    return text.replace('\u0130', 'i').replace('I', '\u0131').lower()

# One word, and a measure stays one word: "1.5kg", "20%", "1,500" and "don't" are each a
# single token, so a weight is never read as "one" and "5kg".
_MEASURE = (r"[0-9]+(?:[.,][0-9]+)*[a-z%]*"
            r"|[a-z]{1,3}[0-9]+(?:[a-z]{1,3}[0-9]*)*(?![a-z0-9])"
            r"|[a-z]+(?:'[a-z]+)*")
WORD = re.compile(_MEASURE)

# Minimal reductions to avoid breaking downstream modules expecting these variables.
SAID_OUT = {word: lexicon.CHAT[word]
            for word in lexicon.CHAT
            if " " not in lexicon.CHAT[word]}

CHAT_KEPT_AS_TYPED = frozenset([])
CHAT_AS_ONE_WORD = {}
SAID_OUT.update(CHAT_AS_ONE_WORD)

RAW_WORD = re.compile(_MEASURE)

URGENT_WORDS = frozenset(getattr(lexicon, 'URGENT_MISSPELLINGS', {}).values()) | frozenset(("yardım",))
_ANY_WORD = re.compile(r"[a-z]+(?:'[a-z]+)*", re.IGNORECASE)

def respell_urgent(text):
    if not isinstance(text, str) or not text:
        return ""
    fixes = getattr(lexicon, 'URGENT_MISSPELLINGS', {})
    def put(match):
        word = match.group(0)
        fix = fixes.get(word.lower())
        if not fix:
            return word
        keep = word[:1].isupper()
        return fix.capitalize() if keep else fix
    return text # Simplified for TR stability

CLIPPED_FAMILY = re.compile(r"") # Disabled for TR

def _family_put_back(match):
    return match.group(0)

VOWEL_SET = frozenset("aeıioöuü")
VOWEL_SET_OR_Y = VOWEL_SET | frozenset("y")

def _inflections(word):
    out = set()
    if len(word) < 3 or not word.isalpha():
        return out
    out.add(word + "ler")
    out.add(word + "lar")
    return out

_BASE = (
    lexicon.COMMON.split() + lexicon.CORE.split()
    + " ".join(lexicon.CHAT.values()).split()
)
BASE = frozenset(_BASE)
LEXICON = BASE | frozenset(f for word in _BASE for f in _inflections(word))
COMMON_RANK = {word: i for i, word in enumerate(lexicon.CORE.split() + lexicon.COMMON.split())}

ME_FOR_MY_CLOSES = frozenset() # Simplified for TR

THING_WORDS_BY_LENGTH = {}
THING_WORDS = set()

def learn_thing_words(words):
    for word in words:
        if isinstance(word, str) and word.isalpha() and len(word) > 2:
            THING_WORDS.add(word)
            THING_WORDS_BY_LENGTH.setdefault(len(word), set()).add(word)

PHRASES = sorted(
    {k: v for k, v in lexicon.CHAT.items() if " " in k}.items(),
    key=lambda item: -len(item[0]),
)

BREAKS = frozenset("zaten ayrıca üstelik buna rağmen yani ancak Fakat Ama".split())
PRONOUN_BASES = frozenset("ben sen o biz siz onlar bu şu kim ne".split())
ASK_WORDS = frozenset("neden niçin nasıl ne zaman kim nereye nereden".split())
WANT_WORDS = frozenset("istemek arzulamak ihtiyacı olmak yardımı olmak öneri fikir".split())
WH_WORDS = frozenset("ne neden niçin nasıl nereye nereden kim".split())
AUX_WORDS = frozenset("mı mi mu mü ise idi」。split())
BE_WORDS = frozenset("dır dir dur dür").split()
SUBJECT_WORDS = frozenset("ben sen o biz siz onlar".split())
HOW_DEGREE = frozenset("çok fazla az biraz ne kadar uzun kısa".split())
NO_ASK_AFTER = frozenset("ki eğer olup olmadığı".split())
ASK_NOUNS = frozenset("zaman tarih sayı adet boyut miktar renk tür".split())
REPORTING = frozenset("bilmek söylemek demek anlatmak sormak düşünmek".split())
COPULAS = frozenset("dır dir dur dür")
NOMINAL_BEFORE_COPULA = frozenset("bu şu o herkes hepsi bazıları".split())
DETERMINERS = frozenset("bir bu şu o benim senin onun bizim sizin onların".split())
RELATIVE = frozenset("ki".split())
RELATIVE_ASKS = frozenset("ebilebilir ebilirdi".split())

FREQUENT = frozenset((lexicon.CORE + " " + lexicon.COMMON).split()[:420])
AEIOU = VOWEL_SET
VOWELS = "aeıioöuü"

def _double_variants(word):
    out = set()
    for i, char in enumerate(word):
        if char in VOWEL_SET: continue
        if i + 1 < len(word) and word[i + 1] == char:
            out.add(word[:i] + word[i + 1:])
        else:
            out.add(word[:i] + char + word[i:])
    return out

def _a_doubled_letter_typed_once(word):
    out = set()
    for i, char in enumerate(word):
        if char.isalpha():
            out.add(word[:i] + char + word[i:])
    return out

def _three_of_a_letter(word):
    return any(word[at] == word[at + 1] == word[at + 2] for at in range(len(word) - 2))

def _doubled_letter_words(word):
    if word in LEXICON: return []
    return [w for w in _a_doubled_letter_typed_once(word) if w in BASE]

def _ie_variants(word):
    return set()

S_CLUSTERS = "tpskmlnwhqc"

def _missing_vowel(word):
    return ()

def _extra_vowel(word):
    return ()

def _a_said_for_an_ending(word):
    return ()

def _dropped_letter(word):
    return ()

def _an_ing_said_as_n(word):
    return None

def _a_leading_h(word):
    return ()

def _e_kept_before_ing(word):
    return ()

def _swapped_pair(word):
    if len(word) < 5 or _a_word_the_bot_writes(word):
        return []
    out = set()
    for at in range(len(word) - 1):
        pair = word[at:at + 2]
        if len(pair) < 2 or pair[0] == pair[1]: continue
        if pair[0] in VOWEL_SET or pair[1] in VOWEL_SET: continue
        out.add(word[:at] + word[at + 1] + word[at] + word[at + 2:])
    return list(out)

def _two_letters_the_wrong_way_round(word):
    if len(word) < 5 or word in LEXICON or _a_word_the_bot_writes(word):
        return ()
    out = set()
    for at in range(len(word) - 1):
        pair = word[at:at + 2]
        if pair[0] == pair[1]: continue
        if (pair[0] in VOWEL_SET) == (pair[1] in VOWEL_SET): continue
        made = word[:at] + pair[1] + pair[0] + word[at + 2:]
        out.add(made)
    return tuple(out)

NO_SWAP_TO = frozenset()

_A_WORD_THE_BOT_WRITES = None

def _words_the_bot_writes():
    global _A_WORD_THE_BOT_WRITES
    if _A_WORD_THE_BOT_WRITES is None:
        words = set()
        try:
            from bot.knowledge import entries as knowledge_entries
            from bot.knowledge import lookup as knowledge_lookup
            for entry in knowledge_entries():
                for field in ("reply", "ask", "key", "id", "domain"):
                    value = getattr(entry, field, "")
                    for text in (value if isinstance(value, (list, tuple, set)) else [value]):
                        if isinstance(text, str):
                            words.update(knowledge_lookup.tokens(text))
            _, _, known = knowledge_lookup._vocabulary(knowledge_entries())
            words.update(word for word in known if isinstance(word, str))
        except Exception:
            pass
        _A_WORD_THE_BOT_WRITES = frozenset(word.lower() for word in words if word.isalpha())
    return _A_WORD_THE_BOT_WRITES

def _a_word_the_bot_writes(word):
    if word in getattr(lexicon, 'TYPED_WORDS', []) or word in lexicon.COMMON_NAMES:
        return True
    return word in _words_the_bot_writes()

def _bones(word):
    return "".join(char for char in word if char not in VOWEL_SET)

def _longest_consonant_run(word):
    run = best = 0
    for char in word:
        if char in VOWEL_SET or char == "y":
            run = 0
        else:
            run += 1
            if run > best: best = run
    return best

URGENT_BONES = {}

def _an_emergency_word_left_out(word):
    if len(word) < 6 or word in LEXICON or _longest_consonant_run(word) < 3:
        return None
    if not URGENT_BONES:
        for known in URGENT_WORDS:
            URGENT_BONES.setdefault(_bones(known), []).append(known)
    found = [known for known in URGENT_BONES.get(_bones(word), ()) if len(known) > len(word)]
    return found[0] if len(found) == 1 else None

NAME_FRAMES = frozenset("adlandırıldı isimlendirildi".split())
CHAT_NAMES = frozenset(word for word in lexicon.CHAT if word in lexicon.COMMON_NAMES)
NAME_ROLL = frozenset("isim ad adlandırılanım ismim".split())
NAME_CALLS = frozenset("çağır adlandır".split())

def _a_name_slot(before, before_before, word):
    if not word.isalpha() or len(word) < 2 or word in LEXICON:
        return False
    if before in NAME_FRAMES: return True
    return (word in lexicon.COMMON_NAMES)

def _dropped_g(word):
    return None

STOPPED_TH_STEMS = {}
def _stopped_th(word):
    return None

SHION_WORDS = frozenset()
def _shun_variant(word):
    return None

F_TYPED_FOR_TH = {}
def _said_with_an_f(word):
    return None

A_THING_TYPED_AS_A_LITTLE_WORD = {}
A_THING_GOES_AFTER = frozenset("bir".split())

def _said_with_an_f_anywhere(word):
    return None

def _a_thing_where_a_thing_goes(word, before):
    return None

def _missing_e(word):
    return None

def _short_double(word):
    return None

def _one_letter_apart(word, other):
    if abs(len(word) - len(other)) > 1: return False
    if len(word) == len(other):
        differ = [i for i in range(len(word)) if word[i] != other[i]]
        if len(differ) == 1:
            i = differ[0]
            return word[i] in VOWEL_SET_OR_Y and other[i] in VOWEL_SET_OR_Y
        if len(differ) == 2:
            i, j = differ
            return j == i + 1 and word[i] == other[j] and word[j] == other[i]
        return False
    short, long = (word, other) if len(word) < len(other) else (other, word)
    i = 0
    while i < len(short) and short[i] == long[i]: i += 1
    if i == len(short): return False
    if short[i:] != long[i + 1:]: return False
    return True

def _one_letter_wrong(word, other):
    if abs(len(word) - len(other)) > 1: return False
    if len(word) == len(other):
        differ = [i for i in range(len(word)) if word[i] != other[i]]
        if len(differ) == 1: return True
        if len(differ) == 2:
            i, j = differ
            return j == i + 1 and word[i] == other[j] and word[j] == other[i]
        return False
    short, long = (word, other) if len(word) < len(other) else (other, word)
    i = 0
    while i < len(short) and short[i] == long[i]: i += 1
    return short[i:] == long[i + 1:]

def _a_word_the_reading_knows(word):
    return word in LEXICON or word in THING_WORDS

def _stems_of(word):
    return set()

def _a_thing_a_letter_short(word):
    if len(word) < 4: return None
    if _a_word_the_bot_writes(word) or _a_word_the_reading_knows(word): return None
    fits = [w for w in THING_WORDS_BY_LENGTH.get(len(word) + 1, ())
            if w[0] == word[0] and w[-1] == word[-1] and _one_letter_wrong(word, w)]
    return fits[0] if len(fits) == 1 else None

def _a_core_verb_typed_wrong(word, before, after=None):
    return None

def _its_vowels_typed_wrong(word, other):
    return False

def _near_a_part(word):
    return None

PART_REACH = 3
A_SIDE = frozenset()
ABOUT_THE_FORM = re.compile("")
FINDING_A_TEAM = re.compile("")

def _a_game_named_another_way(norm, words):
    return norm, words

def _parts_that_hurt(words, fixes):
    return words

def _where_a_state_stands(before, before_before, after, before_words=None):
    return True # Simplified

CAUSES_A_STATE = frozenset()
OBJECT_PRONOUN = frozenset()
PHRASE_MEASURES = frozenset()
TIMES_A_STATE = frozenset()
AFTER_A_TIME = frozenset()

def _ends_a_state(after, opening=False):
    return True

def _opens_a_state(after):
    return True

def _a_measure_spelt_wrong(word):
    return False

def _measures_a_state(word, wide=False):
    return False

def _a_letter_typed_twice(word):
    return None

INTRODUCING_A_PERSON = frozenset()
INTRODUCING_AFTER = frozenset()

def _an_introduction(before, before_before, after, before_words=None, after_words=None):
    return False

STATES_OF_A_PERSON = frozenset()

def _a_letter_wrong_in_a_state(word):
    return None

def _a_letter_apart(word, other):
    return _one_letter_apart(word, other)

def _near_a_feeling(word, before=None, before_before=None, after=None, alone=False,
                    before_words=None, after_words=None):
    return None

def _a_consonant_left_out_of_an_ing_word(word, feeling):
    return False

def _the_state_is_the_whole_frame(before, before_before, before_words=None):
    return True

def the_feeling_two_letters_are_gone_from(word):
    return None

def normalise(text):
    text = turkish_lower(text)
    tokens = WORD.findall(text)
    norm = []
    for tok in tokens:
        fixed = tok
        if tok in lexicon.CHAT:
            fixed = lexicon.CHAT[tok]
        norm.append(fixed)
    return {"norm_text": " ".join(norm), "tokens": norm}

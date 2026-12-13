"""A question about today's weather that is really a decision: what decides it, then the figure.

`is it too hot to run` is not a forecast - the bot cannot see today's sky and never will - but it
is not unanswerable either: what is too hot is the same in every case, and that part is worth
saying before naming the place that has the number. The search hedge, which was the reply, says
nothing about heat at all. A laundry pool was written beside it and cut, because on today's main
every washing line is answered by a card before this is reached and the pool could never fire.

It only stands in for the hedge: it is consulted where nothing else claimed the line, and it says
nothing at all unless the line names an activity the day is being weighed against.
"""
import re

# The activity, and the weather word being weighed against it. Kept to the things people actually
# say, and to a line that names no other subject: "is it too hot to run" is a question about today,
# "is it too hot to bake a cake in this oven" is not.
A_DAY_WEIGHED = re.compile(
    r"\b(?:too|warm enough|mild enough|dry enough|cold enough|good enough)\s+"
    r"(?:hot|cold|wet|windy|warm|cool|dry|muggy|humid)?\s*(?:to|for)\s+"
    r"(?:go\s+)?(?:run|running|walk|walking|cycle|cycling|jog|jogging|hike|hiking|"
    r"play|playing|gardening|garden|barbecue|bbq|swim|swimming|paint|painting|"
    r"the\s+dog|a\s+run|a\s+walk|the\s+wash)\b", re.I)
# A question about the day, with no subject but the day: "is it too hot out", "will it be too cold
# later", "is it warm enough out there".
A_DAY_ASKED = re.compile(
    r"\b(?:is|will|would|should)\s+it\s+(?:be\s+)?(?:too\s+|warm\s+enough|dry\s+enough|"
    r"cold\s+enough|nice\s+enough\s+)?(?:hot|cold|wet|windy|warm|muggy|cool|dry)\b"
    r"(?:\s+(?:out|outside|today|tomorrow|later|this\s+\w+))?\s*\??\s*$", re.I)

TOO_HOT = (
    "Neyin çok sıcak olduğu kişiye göre değişir, ama insanları yanıltan şey rakam değil bunaltıcı "
    "havadır: yirmili yaşların ortasının üstünde esintisizse erken git ya da kısa tut ve canın "
    "istemese bile su al. Bir hava uygulamasında bugünkü rakam ve nem var — ne zaman gitmeyi "
    "düşünüyordun?",
    "Sıcak, sıcaklık kadar havaya da göre değerlendirilir: durgun, nemli ve güneşte olmak, aynı "
    "rakamın esintili hâlinden çok daha zordur. Yakınsa ya da yaklaşık 25'in üstündeyse cevap "
    "erken, kısa ve su. Uygulamada bugünün rakamı olur — senin için sabah mı, akşam mı?",
)

TOO_COLD = (
    "Soğuk, yanlış anlaşılması daha kolay olanıdır: soğuk bir günü kötü yapan rüzgâr ve "
    "ıslaklıktır, kuru ve durgun bir ayaz hareket etmeye başlayınca iyi yürüyüş havasıdır. İki ince "
    "kat ve kulakların için bir şey, tek kalın monttan iyidir. Uygulamada bugünün hissedilen "
    "sıcaklığı olur — ne kadar dışarıdasın?",
    "Soğuk bir günü belirleyen rakam değil rüzgârdır: aynı 3 derece durgun bir sokakta iyi, bir "
    "tepede acıdır. Isındığında açabileceğin katlar ve öyle görünmese bile eldiven. Bir hava "
    "uygulamasında bugün için hissedilen sıcaklık var.",
)

# The weather word decides which of the two the day is being weighed on. Cold is its own answer
# because "what is too hot is personal" is no reply to somebody asking about a frost.
A_COLD_DAY = re.compile(r"\b(?:cold|freezing|chilly|frost\w*|ice|icy|snow\w*|wind\w*|gale\w*|blowing)\b", re.I)

POOLS = (TOO_HOT, TOO_COLD)


def for_the_ask(clean, repaired=None):
    """The pool of lines for a day weighed against an activity, or None."""
    for line in (clean, repaired):
        said = str(line or "")
        if not said:
            continue
        if A_DAY_WEIGHED.search(said) or A_DAY_ASKED.search(said.strip()):
            return TOO_COLD if A_COLD_DAY.search(said) else TOO_HOT
    return None

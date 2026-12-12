"""Somebody else's habit, said out loud, with nothing else in the line.

This is the fallback's fallback. The repository's floor is three lines that fit any message
("Got it. Is there anything you'd like a hand with?"), and on main a person who has just
described the thing that wears them down is asked whether there is anything they would like a
hand with - which is the one thing the line has just told you.

    my brother keeps asking me for money        the neutral nod
    my son keeps leaving his shoes in the hall  the neutral nod
    my mate never invites me to anything        the neutral nod
    my boss keeps moving the goalposts          the neutral nod
    my partner keeps criticising me             the neutral nod

The composer already has a pool for this shape (`GRIEVANCE` in `bot/compose/fallback.py`), and it
reaches the lines whose verb is in its list - borrows, cancels, criticises, rings. What it misses
are the two commonest ways a person says it: *imposition* ("asks me for money", "asks me to
babysit", "uses my toothbrush", "leaves her dishes in the sink") and *neglect* ("never invites me",
"never thanks me"). Both are the same complaint - the other person keeps doing something and the
speaker is the one paying for it - so they are read here, and the reply is the only help a
fallback can honestly give for them: not a fact about the world, but the words to raise it.

The reply says the one thing that is true of every one of these lines, because it is the thing
people get wrong: say it once, about the pattern rather than the last time, and ask for the one
change you want by name. STYLE.md's "Not knowing, honestly" is the shape - the bot cannot see the
brother or the hall, so it does not pretend to know what happened; it hands over the sentence.

Two rules keep it away from everybody else's turns:

- `bot/modules/greeting.py` only asks this when the reply it already has is one of the pools that
  means nothing was answered (`fallback._is_a_hedge`, or one of the three NEUTRAL lines), so a
  line any entry or module answered never reaches here and cannot change;
- reading is narrow on purpose. There has to be a person in the line ("my son", "the boss"), the
  line has to say it *keeps* happening, and one of the shapes below has to be in it. Everything
  else - a body, an illness, a harm, a child's sleep, a pet, a good thing - stands down and keeps
  the reply it had, because those want a different answer and other modules know them.

Not every line this file can read is one it gets the turn on, and that is the gate doing its job:
`my childminder keeps cancelling` is read as an arrangement they keep breaking, but the reply it
already has is the composer's "Ugh, those are fiddly. How long has it been like that?", which is
neither a hedge nor a nod, so it keeps its turn. When a line here is measured, measure what the
bot says, not what `answer_for` returns.
"""
import re

from . import pick

# The people a person can raise something with. Named the way people type them, and a spouse or
# a flatmate is here because "my husband keeps leaving the lights on" is the same complaint as
# "my flatmate keeps eating my food".
PEOPLE = (
    "mum", "mom", "mother", "dad", "father", "parent", "parents", "sister", "brother",
    "partner", "husband", "wife", "boyfriend", "girlfriend", "fiance", "fiancee", "flatmate",
    "housemate", "roommate", "landlord", "landlady", "boss", "manager", "colleague", "coworker",
    "co-worker", "teammate", "team mate", "workmate", "neighbour", "neighbor", "son", "daughter",
    "kid", "child", "children", "friend", "mate", "nan", "nana", "gran", "granny", "grandma",
    "grandad", "grandpa", "aunt", "uncle", "cousin", "ex", "stepson", "stepdaughter", "stepdad",
    "stepmum", "mother-in-law", "father-in-law", "brother-in-law", "sister-in-law",
    "daughter-in-law", "son-in-law", "in-laws", "household", "family",
    # Somebody paid to turn up has a habit too, and a cancelled childminder is the same complaint
    # as a mate who bails. These are the ones people name in a line like this.
    "childminder", "babysitter", "nanny", "carer", "cleaner", "hairdresser", "tutor",
    # The same complaint is said of a houseful more often than of one person: "the kids keep
    # leaving their toys everywhere" is how people type it. These have no separate singular here
    # because the plural is the whole point of them.
    "twin", "grandkid", "boy", "girl", "lad", "relative", "sibling", "stepkid",
)
PEOPLE_SET = frozenset(PEOPLE)
# A plural is the same person, and it is the commoner way to say it. `s` covers kids, mates,
# friends, brothers and twins; `es` covers bosses, exes and in-laws.
A_PERSON = re.compile(r"\b(?:my|our|the)\s+(?:[a-z-]+\s+){0,2}?(?:" + "|".join(PEOPLE) + r")(?:s|es)?\b")
# "somebody", "someone", "people" name the other party without naming them, and they are used for
# exactly this: "someone keeps parking in my space". A vague "they" is not enough - "they keep
# cancelling my trains" is the railway, and there is nothing to raise with a timetable.
SOMEONE = re.compile(r"\b(?:someone|somebody|people|everyone|everybody)\b")

# It happens again, said any of the ways people say it.
RECURS = re.compile(
    r"\b(?:keeps?|kept|always|never|constantly|continually|forever|again and again|"
    r"every (?:single |blessed )?(?:day|night|morning|week|weekend|time|month)|"
    r"all the time|time after time|over and over|wont stop|won'?t stop|doesnt stop|"
    r"doesn'?t stop|never stops)\b")

# What one person does *to* the other: the verb takes "me" or "us" as its object, with at most
# one small word between them ("asks me", "asks me for money", "picks on me", "complains about
# me"). This is the imposition reading, and it is a shape rather than a list of complaints, so
# "asks me to babysit", "invites me", "tells me how to drive" and "criticises me" are one
# reading. The object has to come straight after the verb: "keeps asking to read to me" is a
# child asking to do something for the speaker, which is not an imposition, and a wider window
# around the verb caught it.
DONE_TO_ME = re.compile(
    r"\b(?:ask|asks|asked|asking|tell|tells|told|telling|invite|invites|invited|inviting|"
    r"thank|thanks|thanked|thanking|owe|owes|owed|blame|blames|blamed|criticis\w*|criticiz\w*|"
    r"interrupt|interrupts|interrupted|interrupting|nag|nags|nagged|nagging|moan|moans|moaned|"
    r"complain|complains|complained|ring|rings|ringing|rang|call|calls|calling|called|text|"
    r"texts|texted|texting|message|messages|messaged|messaging|phone|phones|phoned|phoning|"
    r"lecture|lectures|lectured|lecturing|mock|mocks|mocked|belittle|belittles|belittled|"
    r"ignore|ignores|ignored|ignoring|talk|talks|talked|talking|shout|shouts|shouted|shouting|"
    r"yell|yells|yelled|yelling|complain|moan|pick|picks|picked|picking)\b"
    r"(?:\s+[a-z]+)?\s+(?:me|us)\b")
# The ask that wants something: "asks me for money", "asks me to babysit". Split out from
# DONE_TO_ME because the words for it are about deciding a line, not about a row.
ASK_FOR = re.compile(r"\b(?:ask|asks|asked|asking)\s+(?:me|us)\s+(?:for|to)\b")
# The verb that says the not-asking: "never invites me", "never asks me along", "leaves me out".
NOT_ASKED = re.compile(
    r"\b(?:never|doesn'?t|doesnt|don'?t|dont|won'?t|wont|not)\b[^.?!]{0,26}?\b(?:"
    r"invit\w*|includ\w*|asks? me|ask me|asked me|picks? me|picks? up|leaves? me out|"
    r"left me out)\b")
# The same shape about being taken for granted: "never thanks me", "never notices", "doesn't
# listen". A wish to be appreciated is a different thing to say from a wish to be included.
UNSEEN = re.compile(
    r"\b(?:never|doesn'?t|doesnt|don'?t|dont|won'?t|wont|not)\b[^.?!]{0,26}?\b(?:"
    r"thank\w*|notic\w*|appreciat\w*|listen\w*|consider\w*|repl\w*|respond\w*|"
    r"visits?|visit me|talks? to me|talked to me)\b")
# "never helps" is the household-work complaint, and the answer for it is a named job rather than
# a word about being included.
NOT_HELPED = re.compile(
    r"\b(?:never|doesn'?t|doesnt|don'?t|dont|won'?t|wont)\b[^.?!]{0,26}?\b(?:helps?|helping|"
    r"pulls? (?:his|her|their) weight|does (?:his|her|their) share)\b")
# The speaker's own things in the way, which is the taking reading: "uses my toothbrush",
# "borrows my clothes", "takes my parking space".
MY_THING = re.compile(
    r"\b(?:borrow|borrows|borrowed|borrowing|take|takes|took|taking|use|uses|used|using|"
    r"nick|nicks|nicked|nicking|eat|eats|ate|eating|drink|drinks|drank|drinking|spend|spends|"
    r"spent|spending|wear|wears|wearing|wore|hide|hides|hid|hoard|hoards|fill|fills|filled|"
    r"move|moves|moved|break|breaks|broke|break|throw|throws|threw|smash|smashes)\b"
    r"[^.?!]{0,20}?\b(?:my|our)\b")
# A shared room the mess lands in. "leaves her toys everywhere" is the same complaint as "leaves
# his shoes in the hall", and neither has a verb that takes "me".
MESS = re.compile(
    r"\b(?:everywhere|all over|all over the place|lying around|left around|in the way|"
    r"in (?:my|our) way|in the (?:hall|hallway|kitchen|sink|living room|lounge|bathroom|bath|"
    r"bedroom|fridge|bin|garden|yard|car|sofa|cupboard|garage|utility|passage|porch)|"
    r"on the (?:floor|table|sofa|bed|counter|stairs|side)|up the stairs|on the stairs|"
    r"out the front|outside the front|in the passage)\b")
# How the speaker says it gets to them. Somebody who says "it drives me mad" has already told
# the bot it is a complaint, whatever the verb was.
STRAIN = (
    "drives me mad", "drives me nuts", "drives me crazy", "drives me insane",
    "drives me up the wall", "does my head in", "does my nut in", "gets to me", "getting to me",
    "winds me up", "wound me up", "it annoys me", "annoys me", "annoying me", "sick of",
    "fed up", "cant stand", "can't stand", "wearing me down", "wears me down", "worn me out",
    "wears me out", "boils my blood", "grates on me", "had enough of", "draining me",
)
# The person is being told off rather than asked for something: "criticises me", "comments on my
# weight", "puts me down", "picks on me". Said once, plainly, is the answer.
CRITICISED = re.compile(
    r"\b(?:criticis\w*|criticiz\w*|comment\w*|picks? on|picked on|picking on|puts? me down|"
    r"putting me down|makes? fun of|made fun of|moan\w*|complain\w* about|lectur\w*|"
    r"tells? me how|tells? me what|remind\w* me|nag\w*|judge\w*|belittl\w*|mocks?|mocked|"
    r"rubs? it in)\b")
CRITICISED_MY = re.compile(
    r"\b(?:my|our)\s+(?:[a-z]+\s+){0,2}?(?:weight|looks?|cooking|house|parenting|driving|job|"
    r"money|hair|clothes|lifestyle|accent|english|kids?|children|body|figure|age)\b"
    # "criticising how i look" names what the comment is about without a possessive, and it
    # reached the neutral nod while "criticising my cooking" was answered.
    r"|\b(?:how|the way)\s+(?:i|we)\s+(?:look|dress|speak|talk|walk|eat|spend|parent|drive)\b")
# An arrangement the other person keeps pulling out of: a childminder who cancels, a mate who
# bails, a driver who drops out. Nothing is being taken from the speaker and nothing is said
# about them, so none of the shapes above reads it and it reached the neutral nod.
BAILS = re.compile(
    r"\b(?:cancel\w*|cancell\w*|bails?|bailed|bailing|pulls? out|pulled out|pulling out|"
    r"drops? out|dropped out|dropping out|lets? me down|let me down|letting me down|"
    r"messes? me about|messing me about|mess(?:es)? me around|messing me around|"
    r"not turn(?:ing)? up|doesn'?t turn up|didn'?t turn up|"
    r"stands? me up|stood me up|no[- ]?shows?|no[- ]?showed|changes? (?:the|our) plans?)\b")
# The same reading said as a no: "she never cancels", "he never lets me down" is good news.
KEEPS_THE_ARRANGEMENT = re.compile(
    r"\b(?:never|doesn'?t|doesnt|don'?t|dont|won'?t|wont)\b[^.?!]{0,20}?\b(?:cancel\w*|"
    r"cancell\w*|bails?|lets? me down|stands? me up|no[- ]?shows?|late|brings? (?:it|that) up)\b")
# The affirmative of that: a keeps/always habit said about inclusion or thanks, which is good
# news rather than an imposition. ASK_FOR is excepted so "my brother keeps asking me for a lift"
# and "my son keeps asking me to play" keep the ask reading they have.
ALWAYS_DOES_IT = re.compile(
    r"\b(?:keeps?|kept|always|constantly|continually|every\s+(?:single\s+)?(?:day|week|time))\b"
    r"[^.?!]{0,26}?\b(?:invit\w*|includ\w*|thank\w*|say\w*\s+thank\w*|"
    r"ask(?:s|ing)? me (?:over|round|out|along|to)\b"
    r"|asks? after me\b)")
# Which of the two good habits it is: being thanked, or being included.
THANKED = re.compile(r"\bthank\w*|\bthank you\b|\bsays?\s+(?:a\s+)?thank")
# The courtesy itself, whatever its frequency: "thanks me every time", "invites me over every
# sunday". Said with the frequency after the verb it missed ALWAYS_DOES_IT, which wants the
# frequency first, and fell through to the criticism pool - a child who always says thank you was
# told to answer flatly and warmly, "I'm not changing it".
COURTESY = re.compile(r"\b(?:thank\w*|invit\w*|includ\w*|asks? me (?:over|round|out|along))\b")
# A courtesy that is denied, or that comes with something wrong, is not good news: it is the
# neglect, the bail or the complaint pool, and those are read below.
COURTESY_DENIED = re.compile(
    r"\b(?:never|not|doesn'?t|doesnt|don'?t|dont|won'?t|wont|hardly|rarely|only when)\b")
# A thank-you, or any courtesy, with no meaning behind it: "but never means it", "doesn't really
# mean it". The rest of the line does not get a look, because no other reading of it is right.
NOT_SINCERE = re.compile(
    r"\b(?:never|doesn'?t|doesnt|didn'?t|didnt|don'?t|dont|won'?t|wont|not)\s+"
    r"(?:really\s+|ever\s+|actually\s+|truly\s+)?mean(?:s|t)?\s+(?:it|a word of it)\b")
# An ask that is really an invitation: "keeps asking me to dinner" is the same good news as
# "keeps inviting me round", while "keeps asking me to babysit" is still the ask pool. The
# difference is whether the thing asked is shared with the person asking.
A_SHARED_OCCASION = re.compile(
    r"\bask(?:s|ing)? me (?:to |round for |over for )?(?:dinner|lunch|supper|tea|a meal|a drink|"
    r"drinks|a party|a barbecue|a bbq|a picnic|a night out|a wedding|a do)\b")
# Time is the thing they keep getting wrong, and "turning up late" names it without saying
# "me": "my mate keeps turning up late", "the driver is always late".
ARRIVES_LATE = re.compile(
    r"\b(?:turns? up late|turning up late|shows? up late|showing up late|arriv\w* late|"
    r"arrives? late|always late|never on time|keeps? me waiting|every time we meet| timekeeping)\b")
# A subject they will not leave alone: "goes on about her ex", "keeps bringing it up".
GOING_ON = re.compile(
    r"\b(?:goes? on about|going on about|goes? on and on|going on and on|keeps? on about|"
    r"bangs? on about|"
    r"harks? on about|keeps? bringing (?:it|that) up|brings? (?:it|that) up|"
    r"wont drop it|won'?t drop it|never drops it)\b")
# A habit of a mailbox rather than of a person: "keeps replying all", "copies in the whole team".
EMAIL_HABIT = re.compile(
    r"\b(?:reply(?:ing|ies)? all|replies all|cc'?s? (?:everyone|the whole|us all)|"
    r"copies? (?:in )?(?:everyone|the whole team|the lot)|forwarding everything|"
    r"forwards everything)\b")
# Work is its own answer, because the thing you can point at there is a written record rather
# than a feeling, and the person has a lever the rest of the pools do not mention.
WORK_PEOPLE = frozenset(("boss", "manager", "colleague", "coworker", "co-worker", "teammate",
                         "team mate", "workmate"))
WORK_WORDS = ("goalpost", "goal", "goals", "deadline", "rota", "shift", "1:1",
              "one to one", "one-to-one",
              "meeting", "brief", "priority", "priorities", "workload", "target", "overtime",
              "annual leave", "holiday", "pay rise", "promotion", "review", "appraisal",
              "micromanage", "micromanaging", "email", "inbox", "projects?")
# A body, an illness, a harm or a child's care is a different answer, and other modules have it.
NOT_THIS = frozenset((
    "fall", "falls", "falling", "fell", "fallen", "cough", "coughs", "coughing", "cold", "flu",
    "sick", "ill", "unwell", "pain", "pains", "hurt", "hurts", "hurting", "ache", "aches",
    "dizzy", "faint", "fainting", "forget", "forgets", "forgetting", "forgot", "memory",
    "confused", "dementia", "alzheimers", "alzheimer's", "hospital", "doctor", "gp", "nurse",
    "tablets", "medication", "medicine", "chemo", "cancer", "stroke", "operation", "surgery",
    "bleed", "bleeding", "blood", "bruise", "bruises", "lump", "rash", "fever", "vomit",
    "vomiting", "hospital", "hit", "hits", "hitting", "punch", "punches", "kick", "kicks",
    "slap", "slaps", "grabbed", "grabs", "touched", "touches", "touching", "threaten",
    "threatens", "threatened", "abuse", "abusive", "bullies", "bullying", "bullied",
    "drunk", "drinks", "smokes", "smoking", "suicide", "suicidal", "self harm", "kill",
    "starving", "anorexic", "depressed", "depression", "anxious", "anxiety", "panic",
    # A course of care being missed is not an arrangement to renegotiate: somebody cancelling
    # their therapy or their appointments needs the health answer, not a line about notice.
    "therapy", "therapist", "counselling", "counseling", "appointment", "appointments",
))
# A child's night, a pet, or something the person is pleased about is not a grumble.
NOT_A_GRUMBLE = frozenset((
    "waking", "wakes", "woke", "sleep", "sleeps", "sleeping", "crying", "cries", "cried",
    "nappy", "nappies", "feeding", "feeds", "tantrum", "tantrums", "teething", "barking",
    "barks", "howling", "scratching", "litter", "bites", "biting", "chewing", "jumping up",
    "soiling", "weeing", "pooing",
))
# A child going on about something is enthusiasm, not a grievance: "my son keeps going on and on
# about minecraft" is not a subject to be closed. A child is still read for the asks, the mess and
# the things taken.
CHILD_PEOPLE = frozenset(("son", "daughter", "kid", "child", "children", "stepson",
                          "stepdaughter", "teenager", "teenagers", "toddler", "baby"))
GOOD_WORDS = frozenset((
    "nicely", "kindly", "sweet", "lovely", "proud", "funny", "jokes", "joking", "hilarious",
    "thoughtful", "supportive", "helpful", "amazing", "brilliant", "wonderful", "affectionate",
    "cuddly", "cuddles",
))


ASKED = (
    "Sınırını anında değil bir sonraki istekten önce belirle ve tek cümle yap: neyi yapabildiğin ve "
    "neyi yapamadığın. 'Cumartesi yapabilirim, ama her cumartesi değil' insanın plan yapabileceği "
    "bir şeydir ve bir gerekçe borçlu değilsin.",
    "Bir kez, sakince söyle ve kişiyle değil konuyla ilgili yap: 'Önce bana sormanı tercih ederim.' "
    "Net tek bir cümle imanın işe yaramadığı yere oturur ve susmaktan daha naziktir.",
    "Onlarla çalışabilecekleri bir cevap ver: neyi yapabildiğin ve neyi yapamadığın. 'Okula "
    "bırakmada yardım edebilirim, ama bir daha borç veremem' insanın plan yapabileceği bir "
    "cümledir.",
)
TAKEN = (
    "Onu bir satır değil bir kural yap, bir kez söyle ve bir daha sorduklarında sıcaklıkla "
    "tekrarla: 'tabii, pazar gününe kadar gelirse.' Üzerinde anlaştıkları bir kural, geçen seferden "
    "yakınmaktan daha kolay tutulur.",
    "Bir sonraki seferden sonra değil önce sor: 'cevap evet olacak olsa bile önce bana "
    "sorulacağında anlaşabilir miyiz?' Zaten soracaklarsa hiçbir şeye mal olmaz.",
    "Gerçekten önemsediğin iki üç şeyi ulaşamayacakları yerde tut, gerisini bırak. Sonra tek cümle "
    "— 'benim bir şeyim olursa, sadece sor' — her seferin listesine gerek kalmadan hepsini kapsar.",
)
MESSY = (
    "Her şey için genel bir düzenlilik istemek yerine o şeye bir yer ver: 'ayakkabılar kapının "
    "yanındaki dolapta durur.' Adı konmuş bir yer insanın yapabileceği bir şeydir; 'arkandan topla' "
    "değildir.",
    "Karakter değişikliği yerine tek bir işi, sakin bir anda, bir kez iste — 'bulaşıklar yatmadan "
    "makineye girebilir mi?' Adı konan tek iş, yapılan tek iştir.",
    "Onlardan yakınma olarak değil ev kuralı olarak söyle: 'bu evde botlar kapıda çıkar.' Bir "
    "kural, yapmadıkları seferlerin listesinden daha kolay duyulur.",
)
LEFT_OUT = (
    "Suçlama değil dilek olarak, bir kez, açıkça söyle: 'bir dahaki sefere, kısa süre önce olsa da, "
    "sorulmak isterdim.' İnsanlar çoğu zaman birini dışarıda bıraktıklarını bilmez ve bir cümle "
    "genelde yeter.",
    "Nedeni yerine bir sonrakini iste: 'bir sonrakine gelebilir miyim?' Düz bir evet ya da hayır "
    "sana herhangi bir imadan fazlasını söyler ve onların evet demesi kolaydır.",
    "Bir kez yüksek sesle söylemeye değer — 'artık sorulmadığımı fark ettim ve bu beni gerçekten "
    "etkiliyor' — sonra cevaplamalarına izin ver. Ne olursa olsun işe yarayan kısım cevaptır.",
)
TAKEN_FOR_GRANTED = (
    "Yapmadıkları şey yerine fark edilmesini istediğini söyle: 'alışverişi yaptığımda bir teşekkür "
    "çok iş görür.' İnsanlar çoğu zaman hangi kısmın takdir edilmesini istediğini bilmez ve adı "
    "konan şey yapılabilir bir şeydir.",
    "Bir kez, açıkça ve puan tutmadan iste: 'iyi olduğunda söylesen çok yardım ederdi.' Sonra "
    "geldiğinde fark et, çünkü istediğin teşekkür, onların vermeyi öğrendiği teşekkürdür.",
    "Etkisini bir kez söylemeye değer: 'buralarda çok şey yapıyorum ve fark edilmiyor, beni yoran "
    "da bu.' 'Bana hiç teşekkür etmiyorsun'dan daha kolay duyulur.",
)
CRITICISED_LINES = (
    "Bir kez, tek bir şey hakkında, o anda söyle: 'lütfen bunu yorumlama — işe yaramıyor.' Gerekçe "
    "göstermek zorunda değilsin ve hoşuna gitmemesi yeterli bir sebeptir.",
    "Şeyi ve etkisini tek cümlede adlandır — 'bunu söylediğinde sana bir şey anlatma isteğim "
    "kaçıyor' — ve orada bırak. Bu bir tartışma değil, bir ifadedir.",
    "İlk seferinde düz ve sıcak bir şekilde cevapla, sonra her seferinde aynı kısa cevabı ver: "
    "'duydum ve değiştirmiyorum.' Bunu bitiren daha iyi bir tartışma değil, tekrardır.",
)
WORK_LINES = (
    "Yazılı al ve neyin değiştiğini sor: 'teyit için, artık salı, değil mi — ne değişti?' Yazılı "
    "bir zincir, bir sonra kaydığında işaret edebileceğin şeydir ve tek bir e-postaya mal olur.",
    "Neden kaydığını değil, neyin değiştiğini ve neyin çıktığını sor: 'bu yeni öncelikse, ne "
    "çıkıyor?' Bu, seçimi gerçekten yapabilecek kişiye verir.",
    "Bir kez, bir toplantının sonunda, sade açık sözlerle gündeme getir: 'plan haftada iki kez "
    "değişince gerisine ayıracak zamanım kalmıyor.' Seni neyin yorduğunu söyle, sinir bozucu "
    "olduğunu değil.",
)
CREDIT_LINES = (
    "Ne yaptığını, tek cümlede, konunun açıldığı odada söyle: 'arkasındaki analizi ben yaptım.' "
    "İtibar net bir sahiplenmeden gelir; birinin fark etmesini sessizce ummak ise onu onlarda "
    "bırakandır.",
    "Tamamı yerine adlandırılmasını istediğin kısmı iste: 'yazı kimin ne yaptığını söyleyebilir "
    "mi?' Küçük, makul bir ricadır ve itibar kapma kavgasından çok daha kolay evet denir.",
    "Ne yaptığının ve ne zaman yaptığının kısa bir notunu tut — kimseye göndermek için değil, "
    "önemli olduğu bir sonraki sefer açıkça söyleyebilmek için. Sonra bir kez, sıcaklıkla ve yük "
    "olmadan söyle: 'o benimdi ve bunun bilinmesini isterim.'",
)
# The affirmative of KEEPS_THE_ARRANGEMENT: a habit that is good news. "my friend keeps inviting
# me round", "my mum always thanks me", "my sister keeps inviting me to things". The inclusion and
# appreciation verbs are in DONE_TO_ME, so with RECURS on them the line landed in the criticism or
# the answer-flatly pool - advice on how to shut somebody down, handed to a person who was being
# looked after. Nothing is wrong here, so the reply names the habit back and gives the one thing
# worth doing with it: saying it out loud, once.
#
# Being thanked and being included are two different good habits and one set of words cannot serve
# both - "you always think to ask me" is the wrong thing to say to somebody who says thank you -
# so the pool is picked from the verb in the line.
GOOD_HABIT_APPRECIATED = (
    "Bu insanların sandığından daha nadir ve bir kez yüksek sesle söylemeye değer: 'hep teşekkür "
    "ettiğini fark ettim ve bu fark yaratıyor.' İnsanlar yakınma versiyonunu iyi versiyonundan çok "
    "daha sık duyar.",
    "Sadece tadını çıkarmak yerine yüzüne söylemeye değer: 'hep fark ediyorsun ve bunu takdir "
    "ediyorum.' Dile getirilmeyen bir teşekkür genelde durur, çünkü kimse yerine ulaştığını "
    "anlayamaz.",
    "Aynı sade şekilde, o anda karşılık ver: 'hep söylemeyi düşünmene değer veriyorum.' Gereken tek "
    "şey bir cümle.",
)
GOOD_HABIT_INCLUDED = (
    "Bu, alıcı tarafında olmak için güzel bir alışkanlık ve yüzüne söylemeye değer: 'hep bana "
    "sormayı düşündüğünü fark ettim.' İnsanlar bir alışkanlığın iyi versiyonunu nadiren duyar ve "
    "genelde hiç söylenmez.",
    "Evet de ve bir kez nedenini söyle: 'beni hep dahil etmeyi düşünmeni seviyorum.' Sürekli soran "
    "kişi genelde yerine ulaştığının söylenmediği kişidir.",
    "Tadını çıkar ve sadece fark ettiğin bir şey olarak bırakmak yerine o anda söyle — 'fark ettim "
    "ve memnun oldum.' Hiçbir şeye mal olmaz ve genelde insanların beklediğinden iyi oturur.",
)
GOOD_HABIT = GOOD_HABIT_APPRECIATED + GOOD_HABIT_INCLUDED
# A courtesy that carries no meaning: "my sister thanks me but never means it", "he thanks me
# but doesn't mean it". The words are there and the thing behind them is not, so the words to say
# about a comment on how you look are the wrong answer - and so is calling it a good habit, which
# is what the affirmative reading would do with the same verb. The reply weighs what they do
# against what they say, and asks for the doing instead of the words.
WORDS_NOT_MEANT = (
    "Yaptıklarını söyledikleriyle tart, çünkü kimsenin kastetmediği bir teşekkür verilebilecek en "
    "ucuz şeydir. İçinde sözlere uyan başka bir şey yoksa bir süre kendini zorlamayı bırak ve neyi "
    "fark ettiklerini gör.",
    "Düz versiyonu bir kez, hararetsiz söyle: 'alışkanlıktan söyleyeceğine hiç söylememeni tercih "
    "ederim.' Her iki cevap da sana sözlerin söylediğinden fazlasını söyler.",
    "Sözler yerine şeyi iste: 'bunun için bana teşekkür etmenden çok yardım etsen daha anlamlı "
    "olurdu.' O şeyi yapmayacak biri, sözlerin ne kadar değerli olduğunu sana söylemiş olur.",
)

RAISE = (
    "Bir kez, sakin bir anda, bugün değil genel gidişat hakkında söyle: 'bu sürekli oluyor ve beni "
    "etkilemeye başladı — çözebilir miyiz?' Yaptıkları şeyi ve istediğin tek değişikliği adlandır; "
    "her seferin listesi onu kavgaya çevirir.",
    "Onuncu seferde değil erken gündeme getir ve gerçekten istediğin tek değişikliği iste. 'Önce "
    "bana sormanı tercih ederim' insanın harekete geçebileceği bir şeydir; 'kes şunu' değil.",
    "Onlara bir kez, sıcaklıkla ve sade bir cümle söylemeye değer. İnsanlar bir rica üzerine "
    "hareket edebilir — 'botlar kapının yanında dursun diye anlaşabilir miyiz?' — bir iç çekme "
    "üzerine değil.",
)
BAILING = (
    "Bir kez açıkça söyle ve son sefer yerine gidişatı adlandır: 'üç kez iptal ettin ve beni zor "
    "durumda bırakıyor — bir hafta önceden haber vermede anlaşabilir miyiz?' Sonra bir daha olursa "
    "ne yapacağını söyle ve onu yap.",
    "Bir sonraki seferden önce bir yedek plan kur, böylece bedeli sana değil onlara düşsün: çocuk "
    "bakımı için bir yedek, araba sürebilecek başka biri, onların gelmesini gerektirmeyen bir plan. "
    "İptal etmek onlara bir şeye mal olana kadar hiçbir şey değişmez.",
    "Nedenini bir kez sormak adil: 'şu an bunu zorlaştıran bir şey mi var?' İkinizin de "
    "çalışabileceği bir sebep varsa neyin yardım edeceğini söyle; yoksa düzenin artık sana "
    "uymadığını söylemeye değer.",
)
LATE_LINES = (
    "Saati yüksek sesle kararlaştır, sonra sarkarsa ne olacağını söyle: 'yediye kadar gelmezsen "
    "sensiz başlarım.' Gerçekten uyguladığın bir sonuç alışkanlığı değiştirir; o gece sinirlenmek "
    "değiştirmez.",
    "Bir kez, alay olmadan, en sakin sesinle söyle: 'geç kaldığında ben bekliyorum demektir ve "
    "ikimizin de kastettiği bir saat belirlemeyi tercih ederim.' Sonra sessizce bekleyen kişi "
    "olmayı bırak.",
    "Dakiklik yerine bir mesaj iste, çünkü sana pahalıya patlayan beklemektir: 'on dakikadan fazla "
    "gecikeceksen bana yaz.' Buna evet demek kolaydır ve gerçekte istediğin şeyi elde edersin.",
)
SUBJECT_AGAIN = (
    "Konuşmadan ne istediklerini sor: 'bunu açtığında söylememi istediğin bir şey mi var?' Aynı "
    "zemini tekrar tekrar geçen biri genelde henüz almadığı bir cevabın peşindedir ve bunu "
    "adlandırmak konuyu değiştirmekten hızlı bitirir.",
    "Sınırın nerede olduğunu bir kez, sıcak bir sesle söyle: 'o konuda söyleyeceğim her şeyi "
    "söyledim — bu akşam başka bir şey konuşmayı tercih ederim.' Sonra yavaşça ikinizin de "
    "hoşlandığı bir şeye yönlendir.",
)


# --- the second turn -------------------------------------------------------------
# Once the bot has offered the words, the person often answers with how the saying went, that it
# is every day, or with a doubt about their own reaction. Those follow-ups name the person only
# as "he", "she" or "they", and on main they got the placeholder again ("I'm listening - say more
# if it helps") or their own words back ("Got it - it's every single day"). The thread is open in
# the last bot line, so the person does not have to be named a second time.
AFTER_A_SAYING = (
    "went quiet", "didnt say anything", "didn't say anything", "said nothing", "got annoyed",
    "got defensive", "got funny", "got upset", "shrugged", "laughed it off", "laughed",
    "said sorry", "said they were sorry", "agreed", "promised", "said ok", "said okay",
    "didnt listen", "didn't listen", "ignored it", "did it again", "kept doing it",
    "went mad", "kicked off", "stormed off", "hung up", "walked off", "denied it",
)
THE_SAYING = (
    "i said", "i told", "i asked", "ive said", "i've said", "ive told", "i've told",
    "i explained", "i mentioned", "i brought it up", "i tried", "i texted", "i wrote",
)
ALWAYS_COUNT = (
    "every single day", "every single time", "every day", "every time", "all the time",
    "constantly", "again and again", "over and over", "non stop", "non-stop", "daily",
    "every week", "every night", "without fail", "for years", "so often",
)
SELF_DOUBT = (
    "am i overreacting", "am i being too sensitive", "am i being sensitive",
    "am i over thinking", "am i overthinking", "am i being unreasonable", "is it me",
    "should i just give up", "should i give up", "am i mad", "am i wrong to",
    "is that normal", "am i being daft", "am i being silly", "too sensitive",
)
# The other way round: a complaint about the person themselves, handed over as what somebody
# says about them ("my partner says I'm never really there"). The line to shut a criticism down
# is the wrong answer here - they are the one being criticised - so this shape gets its own
# words: hear the grain of truth, ask for one example, say what you would like instead.
ABOUT_ME = (
    "Hepiniz hakkında tartışmak yerine zaman ve yer içeren bir örnek iste — 'en son ne zamandı?' "
    "Gerçek bir örnek sana neyi değiştireceğini söyler; bir hüküm söylemez.",
    "Doğruluk payını al ve yerine ne istediğini söyle: 'akşam yemeğinde telefonumla oyalandığımda "
    "haklısın — bırakacağım.' Bu savunmadan hızlı bitirir ve tamamına katılmak anlamına gelmez.",
    "Haklı olup olmadıklarını değil daha fazla ne istediklerini sor: 'senin için iyi bir akşam "
    "nasıl olurdu?' Bu cevabı olan bir sorudur; bir hüküm değil.",
    "Cevaplamadan önce tekrarla, böylece ikiniz de ne söylendiğini bilirsiniz: 'yani gerçekten "
    "orada olmadığımı hissediyorsun — öyle mi?' Bunların epey bir kısmı tek bir kötü haftayla "
    "ilgili çıkar.",
    "Tamamına imza atmadan dinle: 'bunun bir kısmı oturuyor, bir kısmı oturmuyor — en çok önemli "
    "olan kısmı konuşabilir miyiz?' Sonra o tek şeyi yap.",
)
SAID_IT_POOL = (
    "Söyledin işte, zor yarısı bu. Bir dahaki sefere aynı cümleyi aynı kelimelerle tekrar söyle — "
    "birebir geri gelen bir cümle onu ruh hâli değil kural yapan şeydir; tartışacak bir şey veren "
    "ise açıklamadır.",
    "İlk sefer genelde tartışılan olur, o yüzden bir kez daha aynı şekilde söyle ve bırak. O anda "
    "hiçbir şey değişmez; değişen, artık ne söyleyeceğini bilmeleridir.",
    "Buna sessiz bir cevap normaldir ve henüz cevap değildir. Sınırı koyduğun gibi tut — 'bunu "
    "yapamam' — ve bir sonraki sefer için kapıyı açık bırak: 'cumartesi için tekrar sor, evet "
    "derim'.",
)
EVERY_TIME_POOL = (
    "Öyleyse kötü bir hafta değil bir gidişat ve onu öyle adlandırmaya değer: 'bu neredeyse her gün "
    "oluyor' ile 'yine yaptın' farklı oturur. Onun en küçük versiyonunu iste — bir şey, bir yer — "
    "çünkü bütün bir listeyi reddetmek kolaydır, tek şeyi değil.",
    "Her olduğunda aynı kısa cümleyi söyle, başka bir şey söyleme. Sana tekrarlı gelir çünkü "
    "söyleyen sensin; bu konuda sıkıcı olmak tam da onu kalıcı yapan şeydir.",
)
DOUBT_POOL = (
    "Bu senin hassasiyetin değil: her gün olan küçük bir şey, bir kez olan küçük bir şeyden "
    "farklıdır. Tekrardan yorulmak buna dürüst tepkidir ve bunu ayrı bir cümle olarak söylemeye "
    "değer.",
    "Çok şey istemiyorsun — aynı küçük şeyi iki kez istiyorsun — o yüzden bir karar vermeden önce "
    "bir kez netçe denemeye değer. Açıkça söyledikten sonra hiçbir şey değişmiyorsa bu seninle "
    "değil onlarla ilgili bir bilgidir.",
    "Bir şey küçük olup her gün geldiğinde yine de seni yorabilir. Aynı durumdaki bir arkadaşına "
    "söyleyeceğin tek cümleyi söyle ve onda kendi tarafını tut.",
)
# A short line that names the person only as "she" or "they" after the bot has given the words
# ("she never asks if its ok") still got the neutral nod, though the thread is plainly the same
# one. The advice does not need the shape again: it is the holding of the line that is left.
HOLD_THE_LINE = (
    "Cümle aynı kalıyor ve bir kez daha aynı şekilde söylemeye değer: neyi yapabildiğin ve neyi "
    "yapamadığın. Gerekçeyi iki kez vermek zorunda değilsin.",
    "Öyleyse hâlâ tek sade cümle, sıcaklıkla ve bir kez: 'bunu yapamam.' Ondan sonra cevap hayır ve "
    "bir daha açıklama gerektirmez.",
    "İma etmek yerine bir kez açıkça adlandırmaya değer: 'bu çok oluyor ve değişmesini istiyorum.' "
    "Sonra sıradaki hamleyi onlara bırak, yeri orası.",
)
MY_POOLS = (ASKED, TAKEN, MESSY, LEFT_OUT, TAKEN_FOR_GRANTED, CRITICISED_LINES, WORK_LINES,
            BAILING, LATE_LINES, SUBJECT_AGAIN, RAISE, ABOUT_ME, GOOD_HABIT, WORDS_NOT_MEANT)
THREAD_TURNS = 3


def _in_my_pools(line):
    """True when a bot line is one of this file's own, so the thread is still open."""
    said = " ".join(str(line or "").split())
    if not said:
        return False
    return any(said.startswith(reply[:30]) for pool in MY_POOLS for reply in pool)


def _thread_open(memory):
    """True when the bot's last line in this conversation came out of one of these pools."""
    turns = memory.get("turns") if isinstance(memory, dict) else None
    if not isinstance(turns, list) or not turns:
        return False
    for turn in reversed(turns[-THREAD_TURNS:]):
        if not isinstance(turn, dict):
            continue
        line = str(turn.get("bot") or "")
        if not line:
            continue
        return _in_my_pools(line)
    return False


def holds_the_thread(memory):
    """True when the bot's last line was one of this file's, so a short reply is still this line.

    The receipt the composer gives a second turn ("Got it - it's every single time") is the
    person's own sentence handed back, which is the same class of placeholder as the nod: it puts
    nothing on the table. `bot/modules/greeting.py` asks this before replacing one, so a receipt
    in any other kind of thread keeps the turn.
    """
    return _thread_open(memory)


def _follow_up(clean, memory):
    """The second turn of the same complaint, or None when it is not one."""
    if not _thread_open(memory):
        return None
    words = clean.split()
    asking_about_itself = re.search(r"\b(?:you|your|the bot|this bot)\b", clean)
    if asking_about_itself:
        return None
    if any(phrase in clean for phrase in SELF_DOUBT):
        return DOUBT_POOL
    if any(phrase in clean for phrase in ALWAYS_COUNT) and len(words) <= 12:
        return EVERY_TIME_POOL
    # "what do i say to him" is a request for the sentence, and the composer already has a reader
    # that offers to draft it. Standing down keeps that answer rather than repeating this file's.
    if re.search(r"\b(?:what|how)\b[^?]{0,30}\b(?:say|tell|word|phrase|put it|bring it up)\b",
                 clean):
        return None
    tried = any(phrase in clean for phrase in THE_SAYING)
    outcome = any(phrase in clean for phrase in AFTER_A_SAYING)
    if (tried or outcome) and len(words) <= 20:
        return SAID_IT_POOL
    # A promise that was not kept is the same talk as a line already said, so it gets the pool for
    # that rather than the holding of a boundary: "she says she'll do it and she doesn't" was
    # answered "hold the line: 'I can't do that'", which is a refusal of a request nobody made.
    if re.search(r"\b(?:says? (?:she|he|they)'?ll|said (?:she|he|they)'?d|promised|"
                 r"says? (?:she|he|they) (?:will|would)|doesn'?t|didn'?t|won'?t)\b", clean) \
            and len(words) <= 20:
        return SAID_IT_POOL
    # Nothing said how it went, but the line still names the person and says nothing else: the
    # thread is the same one, and the reply is the holding of the line rather than the shape.
    if re.search(r"\b(?:he|she|they|him|her|them)\b", clean) and len(words) <= 12 \
            and "?" not in clean:
        return HOLD_THE_LINE
    return None


# The complaint can also be handed over as what they say about you ("my partner says I'm never
# really there") or as work being claimed by somebody else ("my friend always takes the credit").
# Both reached the neutral nod.
SAYS_ABOUT_ME = re.compile(
    r"\b(?:says?|said|tells?|told|thinks?|reckons?|calls?)\s+(?:me\s+|everyone\s+|people\s+)?"
    r"(?:that\s+)?(?:i'?m|im|i am|i never|i always|i dont|i don'?t|i only|i just)\b")
CREDIT = re.compile(r"\b(?:take|takes|took|taking|get|gets|got|getting)\s+(?:all\s+)?"
                    r"(?:the\s+)?credit\b|\b(?:takes|took|getting|gets)\s+the\s+blame\b")

def _the_one(word):
    """The person with a plural taken off, so "my kids" is read as a kid and a boss as a boss.

    The child and work readings are keyed on the noun, and a line that says "the kids keep going
    on about minecraft" is the same child as "my kid keeps going on about it".
    """
    if word in CHILD_PEOPLE or word in WORK_PEOPLE or word in PEOPLE_SET:
        return word
    for cut in (word[:-1], word[:-2]):
        if cut in CHILD_PEOPLE or cut in WORK_PEOPLE or cut in PEOPLE_SET:
            return cut
    return word


def _person_named(clean):
    """The person the line is about, as they were named, or "".

    Kept so the work reading can tell a boss from a brother without matching the line twice.
    """
    match = A_PERSON.search(clean)
    if match:
        return match.group(0)
    return ""


def _shape(clean, person):
    """Which pool answers this line, or None when it is not this file's turn.

    The order matters: work first (a boss is not a brother), then being criticised, then the
    three ways of not being asked, then the thing in the line itself, and the general raising-it
    pool last, so a line that names nothing beyond the pattern still gets the words.
    """
    last = _the_one(person.split()[-1]) if person else ""
    if NOT_SINCERE.search(clean):
        # the words are there and what is behind them is not, so neither the good habit nor the
        # criticism reading fits: "my sister thanks me but never means it" was answered with the
        # words to say about a comment on how you look.
        return WORDS_NOT_MEANT
    if (ALWAYS_DOES_IT.search(clean) and not BAILS.search(clean)
            and (A_SHARED_OCCASION.search(clean) or not ASK_FOR.search(clean))):
        # good news, read first so a boss who always thanks you is not sent to the work pool,
        # and in the words that fit the habit: thanks or inclusion
        return GOOD_HABIT_APPRECIATED if THANKED.search(clean) else GOOD_HABIT_INCLUDED
    if (COURTESY.search(clean) and not COURTESY_DENIED.search(clean)
            and not (BAILS.search(clean) or _strained(clean) or CRITICISED.search(clean)
                     or NOT_ASKED.search(clean) or UNSEEN.search(clean))):
        # A courtesy with nothing wrong in the line is good news, whenever the frequency comes:
        # "my daughter thanks me every time", "my mum invites me over every sunday". Nothing is
        # being taken and nothing is being denied, so the pool names the habit back.
        return GOOD_HABIT_APPRECIATED if THANKED.search(clean) else GOOD_HABIT_INCLUDED
    if last in WORK_PEOPLE and (any(word in clean for word in WORK_WORDS)
                                or DONE_TO_ME.search(clean)):
        return WORK_LINES
    if SAYS_ABOUT_ME.search(clean):
        # the complaint is aimed at the person, not held by them, so the pool says hear it
        return ABOUT_ME
    if (CRITICISED.search(clean) and (DONE_TO_ME.search(clean)
                                      or CRITICISED_MY.search(clean)
                                      or SAYS_ABOUT_ME.search(clean)
                                      or _strained(clean))):
        return CRITICISED_LINES
    if CREDIT.search(clean):
        return CREDIT_LINES
    if NOT_ASKED.search(clean):
        return LEFT_OUT
    if UNSEEN.search(clean):
        return TAKEN_FOR_GRANTED
    if ASK_FOR.search(clean):
        return ASKED
    if MESS.search(clean) and re.search(r"\b(?:leaves?|left|leaving|drops?|dropped|"
                                        r"dumping|dumps|put|puts|putting)\b", clean):
        return MESSY
    if MY_THING.search(clean):
        return TAKEN
    if NOT_HELPED.search(clean):
        return RAISE
    if BAILS.search(clean) and not KEEPS_THE_ARRANGEMENT.search(clean):
        return BAILING
    if ARRIVES_LATE.search(clean) and not KEEPS_THE_ARRANGEMENT.search(clean):
        return LATE_LINES
    if (GOING_ON.search(clean) and last not in CHILD_PEOPLE
            and not KEEPS_THE_ARRANGEMENT.search(clean)):
        return SUBJECT_AGAIN
    # A mailbox habit is a work complaint: a neighbour does not reply-all to anything.
    if EMAIL_HABIT.search(clean) and last in WORK_PEOPLE:
        return RAISE
    if DONE_TO_ME.search(clean):
        return CRITICISED_LINES
    if _strained(clean):
        return RAISE
    return None


def _said_at_work(clean, person):
    """True when a line about the boss or a colleague names a thing that changes at work."""
    last = _the_one(person.split()[-1]) if person else ""
    return last in WORK_PEOPLE and any(word in clean for word in WORK_WORDS)


def _strained(clean):
    return any(phrase in clean for phrase in STRAIN)


def answer_for(text, memory):
    """The words to raise it with somebody, or None when this is not that shape.

    Asked by `bot/modules/greeting.py` only where the composer's reply is a placeholder, so a
    None here keeps the reply the person would have had.
    """
    clean = " ".join(str(text or "").lower().split())
    if not clean or len(clean.split()) > 30:
        return None
    memory = memory if isinstance(memory, dict) else {}
    words = set(re.findall(r"[a-z']+", clean))
    if words & NOT_THIS:
        return None
    follow = _follow_up(clean, memory)
    if follow:
        return pick(list(follow), memory, clean)
    # Something that recurs is what this file answers - with one exception, a courtesy nobody
    # means: "my sister thanks me but doesn't mean it" can be said of one evening, and the words
    # to say about it are the same ones.
    if not RECURS.search(clean) and not NOT_SINCERE.search(clean):
        return None
    someone = SOMEONE.search(clean)
    person = _person_named(clean) or (someone.group(0) if someone else "")
    if not person:
        return None
    if words & NOT_A_GRUMBLE or words & GOOD_WORDS:
        return None
    # A question is somebody else's turn unless it asks for the words, which is this file's job:
    # "what do i say to my brother who keeps asking me for money" wants the sentence to say.
    if clean.endswith("?") and not re.search(r"\b(?:what|how)\b[^?]{0,24}\b(?:say|tell|word|"
                                              r"phrase|put it|raise it)\b", clean):
        return None
    if not (DONE_TO_ME.search(clean) or MY_THING.search(clean) or MESS.search(clean)
            or NOT_ASKED.search(clean) or UNSEEN.search(clean) or NOT_HELPED.search(clean)
            or CRITICISED_MY.search(clean) or SAYS_ABOUT_ME.search(clean)
            or CREDIT.search(clean) or _strained(clean) or NOT_SINCERE.search(clean)
            or BAILS.search(clean) or ARRIVES_LATE.search(clean) or GOING_ON.search(clean)
            or EMAIL_HABIT.search(clean) or COURTESY.search(clean)
            or _said_at_work(clean, person) or ALWAYS_DOES_IT.search(clean)):
        return None
    pool = _shape(clean, person)
    if not pool:
        return None
    return pick(list(pool), memory or {}, clean)

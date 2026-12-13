"""Nothing in the store knows the line: say the one thing that is true about what it names.

A plain account of something with nothing on the end of it - "the tap has been running all
morning", "i think theyre underpaying me", "my shift starts at half 5 in the morning", "my
vision is gone when i stand up" - is not a question, so no pool answers it, and it reached the
intake form: "Got it. Is there anything you'd like a hand with?". That reply offers help with a
task nobody mentioned and could have come before any message at all.

What a friend does with a line like that is say the one thing they know about it: that water
where it should not be is a today job and the stopcock comes first, that a short payslip is
usually one of three things, that a half-five start is decided the night before. So the family
of thing the line names decides the reply - water in the house, pay, an early shift, a body, a
child under a year, a visit that is booked - and each pool says the part that is true whatever
the details are, with no number of theirs invented and no promise about how it ends.

Only ever a reply where nothing answered. The caller runs this last, before the intake form,
so a pool with something of its own has already had its turn.

There is no general body family here on purpose. "my dad is having chest pain" and "my head is
bleeding badly" are statements about a body too, and no line this pool could write is right for
them; the health and urgent pools read those, and a wrong reply there is worse than the intake
form. The one body shape here is standing up and the vision going, where the usual cause is
ordinary and the safe advice is the same for everybody.
"""
import re

# A statement, not a question. A question about the same thing has an answer to give and is
# somebody else's reading; a "?" or a wh-word at the front means the person is asking.
A_QUESTION_OPENER = re.compile(
    r"^\s*(?:what|when|where|which|who|why|how|can|could|should|would|will|is|are|was|were|do|"
    r"does|did|have|has|am)\b", re.I)

# A question can also sit in the middle of a line: "my baby is 6 months old can she have water"
# is an ask with a fact in front of it, and the thing it asks about has an answer somewhere else.
A_QUESTION_ANYWHERE = re.compile(
    r"\b(?:can|could|should|would|shall|is it|are they|is that|does it|do i|did i|too young|"
    r"too old|allowed|normal)\b", re.I)

# The thing that is running, leaking or dripping. Water where it should not be has a first move
# that is the same in every house, so this is the one family where the reply is a step.
WATER_THINGS = frozenset("""
    tap taps faucet faucets pipe pipes cistern toilet sink bath shower boiler radiator
    radiators stopcock valve overflow drain drains damp
""".split())
A_WATER_TROUBLE = re.compile(
    r"\b(?:running|runs|leak|leaks|leaked|leaking|drip|drips|dripped|dripping|overflow\w*|"
    r"flood\w*|burst|wont stop|won't stop|not stopping|wet|puddle|soaked|on all day|"
    r"left on|left running|been on|on since|still on)\b", re.I)

# Short pay. The gap on a payslip is nearly always one of three things, and the payslip is what
# anybody asks for first. Somebody else owing the person money - a tenant, a customer, a friend
# who said they would pay - is not this: the payslip is the wrong thing to look at there.
A_PAY_OWN = re.compile(
    r"\b(?:payslip|payslips|wages|salary|overtime|hourly|underpaid|underpay|underpaying|"
    r"my pay|short(?:er)? this month|short again|paid short)\b", re.I)
A_PAY_SOMEBODY_ELSE = re.compile(
    r"\b(?:rent|tenant|tenants|landlord|customer|customers|client|clients|invoice|invoices|"
    r"refund|bill|bills|mate|friend|brother|sister|mum|dad|he|she|they|owes?|owed)\b", re.I)
A_SHORT_PAY = re.compile(
    r"\b(?:underpay\w*|underpaid|short|less than|miss(?:ed|ing)?|wrong|not paid|didn'?t pay|"
    r"didnt pay|short-?changed|cheated|deduct\w*)\b", re.I)

# An early start. What decides an early start is the night before, and the catch-up at the
# weekend is what makes the next week worse.
A_SHIFT = re.compile(r"\b(?:shift|shifts|rota|alarm)\b", re.I)
# The hour is what makes it an early start: "my shift was fine today" and "my alarm did not go
# off" are about a shift and an alarm and neither is about getting up before it is light.
AN_EARLY_HOUR = re.compile(
    r"(?:\bhalf\s+[3-7]\b|\b[3-7](?::\d\d)?\s*(?:am|a\.m\.)|\bup at (?:[3-7]|half)|"
    r"\bstart(?:s|ing)? (?:at |by )?[3-7]\b|\bearly start\b|\bearly shift\b|"
    r"\bbefore (?:6|7|eight|seven|six)\b|\bdark\b)", re.I)

# Standing up and the vision going is the one shape in this pool where waiting is worse than
# saying the ordinary thing, because it is the most common cause and it is easy to guard
# against. Nothing here diagnoses: it names the usual cause and the two ways to be safe.
POSTURAL = frozenset("""
    vision eyes sight black blacks blacked dizzy dizziness faint faints fainting lightheaded
    light-headed headrush head-rush stars ears ringing
""".split())
A_STANDING = re.compile(r"\b(?:stand|stands|standing|stood|get up|gets up|getting up|got up)\b",
                        re.I)

# A child too young for the question to have an answer that stays true: what is coming next is
# the useful thing, and it is the same list for everybody.
A_BABY = re.compile(
    r"\b(?:(?:little|small|baby|newborn)\s+(?:one|boy|girl|laddie|lad|fella)|baby|babies|"
    r"newborn|infant|toddler)\b", re.I)
AN_AGE_UNDER_A_YEAR = re.compile(
    r"\b(?:\d{1,2}\s*(?:months?|weeks?|month|week)|\d{1,2}\s*(?:mo|wk)s?\b|"
    r"months? old|weeks? old|a few months|six months|seven months|eight months|"
    r"nine months|ten months|eleven months)\b", re.I)

WATER_IN_THE_HOUSE = (
    "Olmaması gereken yerde su bugünün işi. Önce ana vanayı kapat — mutfak tezgâhının altında ya da "
    "borunun eve girdiği yerde — ve kapanmayan bir musluk genelde contasıdır, kuruşluk şeydir.",
    "Her şeyden önce suyu ana vanadan kapat, sonra bak: durmayan bir musluk neredeyse her zaman "
    "contadır ve suyu kesince bir sızıntı acil olmaktan çıkar.",
)

SHORT_PAY = (
    "Kimseye bir şey söylemeden önce maaş bordrosunu çıkar. Fark neredeyse her zaman iki kez "
    "düşülen bir mola, sayılmayan bir saat ya da kimsenin haber vermeden değiştirdiği bir vergi "
    "kodudur.",
    "Bordroyu kendi saatlerinle karşılaştır, sonra elinde rakamla gündeme getir: genelde ödenmemiş "
    "bir saat, almadığın bir molanın düşülmesi ya da yanlış vergi kodu.",
)

# The reply never names an hour: the pool is the same line for a five, a half five and a six, and
# "a half-five start" told somebody who said five about a number they never said.
EARLY_START = (
    "Erken başlangıç bir gece önce kararlaştırılır: çanta kapının yanında, kıyafetler hazır ve "
    "hafta sonu telafi etmek yerine erken ışıklar kapalı — ertesi sabahı kötüleştiren şey geç "
    "yatmaktır.",
    "Erken başlangıçla baş edenler sonradan telafi etmek yerine erken yatarlar. Mümkünse izin "
    "günlerinde de aynı yatış saati: ertesi haftayı zorlaştıran şey geç yatmaktır.",
)

A_STANDING_UP = (
    "Ayağa kalkarken görüşün gitmesi genelde tansiyonun bir an düşmesidir. İki aşamada kalk — "
    "kenara otur, sonra kalk — ve devam ederse ya da bayılır gibi olursan baktır.",
    "Bu, ayağa kalkınca olan olağan tansiyon düşmesidir. Kalkarken iki aşama, sabah ilk iş kahve "
    "yerine su ve bugün yine olursa baktır.",
)

UNDER_A_YEAR = (
    "Bir yaşın altında sıradaki şey, öncekine alışmadan gelir — oturmak, sonra pütürlü yiyecek, "
    "sonra tutunup kalkmak. Hangi aşamada olurlarsa olsunlar bir ay içinde geçecek.",
    "O yaş çoğunlukla küçük kilometre taşlarından oluşur: oturma, sonra pütürlü yiyecek, sonra "
    "tutunup kalkma. Kimsenin rahat etmesinden hızlı değişir, o yüzden tuhaf bir şey uzun sürmez.",
)

# A baby and a struggle named in the same line is not a line about milestones: a bottle fight is
# about the feed, and the milestones would be an answer to a question nobody asked. Paced feeding
# is the first thing anybody is told about a feed that is a fight, and it is the same advice in
# every house, so it can be said without knowing the baby.
A_FEED = re.compile(r"\b(?:bottle|bottles|breast|breastfeed\w*|formula|feeding|feeds|feed|milk)\b",
                    re.I)
A_FEED_FIGHT = re.compile(
    r"\b(?:fights|fighting|refuses|refusing|refused|wont|won't|keeps?|screams?|screaming|"
    r"cries|howling|colic|colicky|reflux|sick|posset\w*|not taking|turns away)\b", re.I)
A_FEED_FIGHT_REPLY = (
    "Kavga gibi geçen bir besleme genelde hız, gaz ya da emzik yüzündendir: dik oturt, süt emzikte "
    "kalsın diye biberonu düz tut, içeri akıtma, ve yarıda durup gazını çıkar. Bundan sonra hâlâ "
    "direniyorsa sorulacak kişi sağlık ocağı hemşiresidir.",
    "Her şeyden önce tempolu beslemeyi dene — dik, biberon düz, ortada gaz çıkarma molası — ve "
    "emziği kontrol et: çok hızlı akış bebeği yutturup iter. Sürerse bir sağlık ocağı hemşiresi bir "
    "beslemeyi izleyebilir.",
)


# A visit that is booked. "the boiler man is coming tuesday", "the plumber comes thursday",
# "the midwife is due on friday", "somebody is coming to look at the damp tomorrow": the person
# is telling you when somebody is turning up, and none of the families above names it. On main the
# first of those reached the intake form ("I'm listening - say more if it helps"), and the others
# went to a who-to-ask line ("A plumber or electrician will spot it in minutes") - which is a
# reply to somebody who has not rung one yet. The reading is narrow on purpose: a trade or a
# professional, a coming verb in the present or future, and a day. "did the plumber come" is a
# question with its own reader (bot/compose/their_day.py), "the plumber came tuesday" is a past
# visit, and "we got the keys on friday" names nobody who is coming.
VISITORS = frozenset("""
somebody someone man bloke bloke lady guy fella chap
boiler man boiler bloke plumber electrician gas man gas engineer engineer heating engineer
builder joiner carpenter decorator painer painter plasterer tiler roofer glazier locksmith
chimney sweep pest control drain man drain bloke surveyor cleaner window cleaner gardener
meter reader delivery man delivery driver courier van man removal man removals man fitter
technician repair man washing machine man dishwasher man oven man tv man sky man
broadband man bt man openreach man virgin man internet man
nurse district nurse community nurse health visitor midwife physio physiotherapist occupational
therapist carer support worker social worker housing officer housing association landlord
letting agent agent estate agent vet vet nurse groom farrier
council the council council inspector environmental health housing housing officer
scaffolder scaffolder scaffolder mechanic mot man aa man rac man
""".split())
A_COMING_VISIT = re.compile(
    r"\b(?:is|are|am|will be|going to be|should be|due|booked|scheduled|expected)\b"
    r"[^.!?]{0,24}?\b(?:coming|come|due|arriving|booked|booked in|scheduled|expected|turning up|"
    r"coming round|coming over|coming out|coming to|visiting|seeing)\b"
    r"|\b(?:comes|come|arrives|visits)\b", re.I)
# The day the visit is on, which is the part the reply takes. A day is what makes the line a
# booking; "the plumber is coming" alone is not this family.
A_VISIT_DAY = re.compile(
    r"\b(today|tonight|tomorrow|this morning|this afternoon|this evening|"
    r"(?:mon|tues|wednes|thurs|fri|satur|sun)day|monday|tuesday|wednesday|thursday|friday|"
    r"saturday|sunday|next week|in the morning|in the afternoon|in the evening|first thing)\b",
    re.I)
# Who is coming decides what is worth asking, and the first version had one pool for all of
# them: "the district nurse is due thursday" was asked "Are they coming to look at it, or to do
# the job?" - a question about a washing machine. Three families, because there are three things
# a visit can be about: the person's own care, a thing in the house to be seen to, and the place
# itself (its council, its landlord, its meter).
A_CARE_VISITOR = frozenset("""
nurse nurses district community health visitor midwife midwives physio physiotherapist
occupational therapist ot carer carers care worker support worker social worker gp doctor
consultant specialist matron paramedic phlebotomist chiropodist podiatrist dentist hygienist
audiologist optician speech therapist slt
""".split())
A_TRADE_VISITOR = frozenset("""
boiler plumber plumbing electrician gas engineer heating engineer engineer builder joiner
carpenter decorator painter plasterer tiler roofer glazier locksmith sweep pest control drain
cleaner gardener fitter technician repair man washing machine dishwasher oven tv sky man
broadband bt openreach virgin internet man chimney scaffolder mechanic mot man aa man rac man
van man removal man removals surveyor vet farrier groom
""".split())
A_VISIT_CARE = (
    "{Day} then. Is it the usual check, or has something changed since the last one?",
    "Right - {Day}. Do you know what they are coming for, or is it a general check?",
    "Ajandada olması iyi. O sırada yanında biri olacak mı?",
    "{Day} it is. Worth writing down the two or three things you want to ask while you think "
    "of them.",
)
A_VISIT_TRADE = (
    "Right - {day} then. Are they coming to look at it, or to do the job?",
    "{Day} it is. Is it the same one as last time, or somebody new?",
    "Güzel, ajandada. Onlar için evde bulunman mı gerekiyor, yoksa kendileri girebilir mi?",
    "So {day} is the visit. Have they said how long they will be, or is it a wait in all "
    "morning?",
    "{Day} then. Is there anything you need to have ready for them before they get there?",
)
A_VISIT_PLACE = (
    "{Day} then. Do you need to be in for them, or can they get in?",
    "Right - {Day}. Have they said what they want to see, or is it just a look round?",
    "{Day} it is. Worth having whatever paperwork they asked about to hand.",
    "Güzel. İlk kez mi dışarı çıkıyorlar, yoksa kimi alacağını biliyor musun?",
)


# "the plumber came tuesday" and "they came round last week" are a visit that has happened, which
# is a story to hear rather than a plan to help with.
A_PAST_VISIT = re.compile(
    r"\b(?:came|came round|came over|turned up|showed up|been round|was here|were here|"
    r"visited|did come)\b", re.I)


# Who is coming has to be somebody who does house calls. `VISITORS` is written as phrases -
# "boiler man", "meter reader", "tv man" - so reading it as a bag of single words let the thing
# in the phrase stand for the visitor: "the tv is coming back from repair monday" and "the new
# series is coming out friday" were both read as a visit. A word from this list is the person in
# the phrase, and a line with none of them is a thing coming, not somebody calling.
A_PERSON_IN_THE_VISIT = frozenset("""
somebody someone man bloke lady guy fella chap woman girl boy
plumber electrician engineer builder joiner carpenter decorator painter plasterer tiler roofer
glazier locksmith sweep cleaner gardener surveyor fitter technician mechanic
visitor therapist assessor inspector
nurse midwife physio physiotherapist carer worker officer landlord agent vet groom farrier
council mechanic dentist hygienist optician consultant specialist matron paramedic
phlebotomist chiropodist podiatrist driver reader
""".split())
# Coming back, out or up is a thing returning or being released, not somebody turning up: "the
# results are coming back friday", "the new series is coming out friday", "the kids are coming
# back sunday". A contractor finishing a job next week says "coming back" too, but the person
# guard above already keeps that one, and a line this reader drops keeps the answer it had.
A_COMING_THAT_IS_NOT_A_VISIT = re.compile(
    r"\b(?:coming|come|comes|coming\s+round|coming\s+over)\s+(?:back|out|up|off|through)\b"
    r"|\b(?:back|out|up)\s+from\b", re.I)


def _a_visit(text):
    """True when the line says somebody is turning up on a day."""
    if not _has(text, VISITORS):
        return False
    if not _has(text, A_PERSON_IN_THE_VISIT):
        return False
    if not A_VISIT_DAY.search(text):
        return False
    if A_PAST_VISIT.search(text):
        return False
    if A_COMING_THAT_IS_NOT_A_VISIT.search(text):
        return False
    return bool(A_COMING_VISIT.search(text))


def _the_visit_family(text):
    """The pool for who is coming: a person's care, a thing in the house, or the place itself."""
    if _has(text, A_CARE_VISITOR):
        return A_VISIT_CARE
    if _has(text, A_TRADE_VISITOR):
        return A_VISIT_TRADE
    return A_VISIT_PLACE


def _has(text, words):
    return bool(set(re.findall(r"[a-z']+", text)) & set(words))

# A change of medicine said plainly - "my meds have changed", "im on new tablets for my blood
# pressure", "my doctor changed my medication" - has nothing on the end of it, so no pool answers
# it and it reached the intake form: "Got it. Is there anything you'd like a hand with?" and "I'm
# listening - say more if it helps" both offer help with a task nobody mentioned. What is true for
# every one of them is the same two things: a changed dose or a new tablet takes a week or two
# before anybody can tell, and the pharmacist is the person who can say what to expect and what to
# do about a missed one. Nothing here reads the condition or the drug, so nothing can be said about
# either - that is the doctor's, and the falls, doses and symptom cards have their own turns.
A_MEDS = re.compile(
    r"\b(?:meds|medication|medications|medicine|medicines|tablets?|pills?|capsules?|dose|doses"
    r"|dosage|prescription|inhaler|inhalers|insulin|antidepressants?|antibiotics?|painkillers?"
    r"|statins?|steroids?|hormones?|patch|patches|injections?)\b", re.I)
# The change is what makes it a line worth answering: "my tablets are the blue ones" is a fact
# about a packet, and "my meds have changed" is the person telling you where they are with it.
A_MEDS_CHANGE = re.compile(
    r"\b(?:changed|change|changes|changing|new|started|starting|start|switched|switch|moved"
    r"|put me on|now on|instead of|upped|increased|lowered|reduced|stopped|come off|came off"
    r"|different|put on|been put|gone up|gone down|went up|went down"
    r"|twice a day|once a day|three times a day"
    # The change said as a swap or a step rather than an edit: "the chemist swapped my tablets",
    # "my dose was halved" and "im on a higher dose now" all reached the intake form, and the
    # medicine still has to be the person's own for any of them to count.
    r"|swapped|swap|halved|halve|doubled|higher|lower|stronger|weaker)\b", re.I)
# The medicine has to be the person's own. Somebody else's tablets are a question about them
# ("my mum keeps forgetting hers"), and a dose that has already gone wrong is the dose cards' -
# "too many", "double dose", "took 6" and an overdose are read before this and are left alone.
A_MEDS_MINE = re.compile(
    r"^(?:so |and |but |ok |okay |well |anyway |yeah |yeh |also )*"
    r"(?:my\s+(?:\w+\s+)?(?:meds|medications?|medicines?|tablets?|pills?|dose|dosage|prescription"
    r"|inhaler|insulin|antidepressants?|antibiotics?|painkillers?|statins?|steroids?|hormones?"
    r"|patch|patches|injections?)"
    r"|i(?:'?m| am)\s+(?:now\s+)?(?:on|taking)|ive|i(?:'?ve)?\s+been\s+(?:put\s+)?on"
    r"|i\s+(?:started|start|switched|changed|stopped|come off|came off)"
    r"|i\s+take\b|i(?:'?ve|\s+have|\s+got)\s+(?:some\s+)?(?:new\s+|different\s+|another\s+)?(?:meds"
    r"|medication|medicines?|tablets?|pills?|capsules?|inhaler|insulin)(?:\s+to\s+take)?"
    r"|(?:the|my)\s+(?:doctor|gp|consultant|nurse|psychiatrist)\s+(?:has\s+)?"
    r"(?:changed|put me on|switched|started me|gave me)"
    r"|i(?:'?m| am)\s+\w+\s+and\s+my\s+\w+\s+(?:have|has|was|were|is)\s+\w+ed"
    # The change said without naming who did it: "they switched my blood pressure tablets" was
    # filed back as a shrug, and nobody means a stranger - it is the surgery, the hospital or the
    # chemist, and the medicine still has to be named as theirs for the line to be this reading.
    r"|(?:they|he|she|the\s+(?:doctor|gp|consultant|nurse|psychiatrist|chemist|pharmacist"
    r"|hospital|surgery))\s+(?:have\s+|has\s+)?(?:changed|switched|swapped|put me on|started me on"
    r"|given me|gave me|moved me))", re.I)
# A symptom in the same line is a body question whatever else is in it - "my inhaler isnt working
# as well and im wheezing" is the breathing card's - so those lines keep their own turn.
A_MEDS_SYMPTOM = re.compile(
    r"\b(?:wheez\w*|breath\w*|chest|bleed\w*|rash|swollen|swelling|pain|hurts?|hurting"
    r"|dizzy|faint\w*|sick|vomit\w*|temperature|fever|numb|collapse\w*|seizure|fit"
    r"|too many|double|twice the|overdose|took \d|swallow\w*)\b", re.I)
A_MEDS_CHANGE_REPLY = (
    "Değişen bir doz ya da yeni bir ilaç, ne yaptığını anlayabilmen için genelde bir iki hafta "
    "ister, o yüzden eczacıya bir soru sormaya değer: ne beklemelisin ve bir dozu kaçırınca ne "
    "yapmalısın. Zamanlama konusunda sokaktaki herkesten çok bilirler.",
    "Değerlendirmeden önce bir iki hafta ver — çoğu ilacın oturması o kadar sürer — ve bu arada "
    "seni rahatsız eden bir şeyi bir sonraki randevuyu beklemek yerine eczacıya sor. Kaçırılan doz "
    "da onların soru türüdür.",
)

# A subject on its own and nothing else. People type "cv", "pension", "car insurance",
# "sourdough starter" at a chatbot the way they type it into a search box: the subject is the
# whole message. Nothing in the store claims a line with no verb on it, so it reached the
# intake form ("Got it. Is there anything you'd like a hand with?", "Thanks for telling me - I'm
# here if you want to dig into any of that"), which answers a person who arrived with a subject
# by saying nothing about it. 24 of 29 bare subjects in a probe got a placeholder.
#
# What a friend does with "mortgage" is ask which end of it, and the two or three ends are the
# same for everybody: what you can borrow, which deal, what the paperwork means. So each family
# below is a question about the sub-asks people actually arrive with, not a claim about the
# world - nothing here says what a mortgage costs or what a CV should contain, which is the
# knowledge base's business. A subject the bot has no such question for keeps the floor.
A_SUBJECT_FAMILY = (
    # A subject on its own is an arrival, not a question, and a question back on its own is not an
    # answer. Each line here leads with the one thing that is true of the subject for everybody -
    # what it turns on, where the paperwork lives - then says where to look, then asks which end
    # of it they are on. No figures and no rules: those belong to the knowledge base.
    # `life insurance` is out of this one: it sat beside the mortgage words and got "a remortgage
    # turns on the rate you can get now", which is a lender's question about a rate. Life cover
    # is the amount, the term and what it pays out, so it reads with the insurance family below.
    (re.compile(r"\b(?:mortgages?|remortgag\w*|re-?mortgag\w*)\b"), (
        "Yeniden finansman, şu an alabildiğin oranın mevcut oranına karşılığına ve üstüne ücretine "
        "bağlı. Bankanın kendi rakamlarıyla bir aracının teklifini yan yana koymak gerek. Bu borç "
        "tarafı mı, anlaşma seçmek mi, yoksa bankadan gelen bir mektup mu?",
        "İpotek evrakı teklife, koşullara ve erken ödeme cezasına dayanır ve gönderdikleri pakette "
        "her biri yazılıdır. Neyi netleştirmeye çalışıyorsun — tutarı mı, anlaşmayı mı, yoksa sana "
        "gönderilen bir şeyi mi?",
    )),
    (re.compile(r"\b(?:pensions?|state pension|workplace pension|company pension|personal "
                r"pension|annuit\w+)\b"), (
        "Emeklilik devlet emekliliği, işyeri birikimi ve izini kaybetmiş olabileceğin bir birikim "
        "olarak ayrılır ve her birinin bakılacak kendi yeri var: devlet tahmini sosyal güvenlik "
        "kaydından gelir ve işyeri birikimi her yıl bir ekstre gönderir. Hangisi seninki?",
        "Bir emeklilik sorusu genelde içinde ne kadar olduğu, ne zaman çekilebileceği ya da neye "
        "yatırıldığıyla ilgilidir ve ekstre birincisini cevaplar. Bu şu an ödeme yaptığın mı, "
        "çekmek üzere olduğun mu, yoksa bulmaya çalıştığın mı?",
    )),
    (re.compile(r"\b(?:council tax|energy bills?|electric(?:ity)? bills?|gas bills?|water "
                r"bills?|utility bills?|bills?)\b"), (
        "Bir fatura hesaplandığı okumaya, bulunduğun tarifeye ve hak ettiğin indirime dayanır ve "
        "tedarikçinin hesap sayfası adresin için üçünü de gösterir. Yanlış görünen tutar mı, yoksa "
        "bu ay taşıyamayacağın kadar mı?",
        "Elektrik, su ve emlak vergisinin her birinin kendi hesap sayfası ve kendi indirim düzeni "
        "var ve rakamın arkasındaki okuma faturada basılıdır. Hangi fatura?",
    )),
    # The two-word forms come before the bare "tax": the engine takes the first alternative
    # that matches at a position, so "tax code" would otherwise leave "code" behind and fall
    # through, and a bare "code" is a text message or a door, not a tax code.
    # A P45 and a P60 are tax documents, not pots: a P45 is the code to hand to the next job and
    # a P60 is the year's summary. They used to sit in the pension family and got "a pension
    # question is usually about how much is in it", which is a pot they are not.
    (re.compile(r"\b(?:tax returns?|tax codes?|tax rebates?|tax refunds?|self[- ]assessment|"
                r"p45s?|p60s?|tax|taxes|hmrc)\b"), (
        "Vergi kodları, beyannameler ve iadeler hep kendi kaydından hesaplanır ve vergi dairesinin "
        "kişisel vergi hesabı senin adına tuttuklarını gösterir. Borçlu olduğun mu, talep "
        "edebileceğin bir şey mi, yoksa formun kendisi mi?",
        "Bir vergi sorusu genelde ne kadar borçlu olduğun, neyi geri alabileceğin ya da formun "
        "kendisiyle ilgilidir ve arkasındaki kayıt senin görebileceğindir. Bu ilk beyanname mi, "
        "yoksa daha önce yaptığın ve bir şeyin değiştiği bir tane mi?",
    )),
    (re.compile(r"\b(?:life insurance|life cover|term insurance|car insurance|home insurance|"
                r"contents insurance|travel insurance|insurance|insurances)\b"), (
        "Bir sigorta sorusu neyin kapsandığına, muafiyete ve onlara neyi bildirmen gerektiğine "
        "dayanır ve üçü de sana gönderdikleri poliçe metnindedir. Neyi kapsadığı mı, neye mal "
        "olduğu mu, yoksa ortasında olduğun bir hasar mı?",
        "Teminat, muafiyet ve hariç tutulanlar bir sigorta sorusunu belirleyen üç şeydir ve sana "
        "gönderilen metin üçünü de adlandırır. Bu bir teklif mi, bir hasar mı, yoksa beyan etmen "
        "gerekip gerekmediğinden emin olmadığın bir şey mi?",
    )),
    (re.compile(r"\b(?:cv|cvs|curriculum vitae|cover letters?|resume|job applications?)\b"), (
        "Bir CV yaklaşık bir dakikada okunur, o yüzden son iş, onda ne yaptığın ve bir satır sonucu "
        "işin çoğunu yapar. Neyi koyacağın mı, neyi çıkaracağın mı, yoksa tek bir ilana göre "
        "şekillendirmek mi?",
        "Çoğu iş için bir sayfa ve son yıllar yeter ve ilan hangi işini önce istediğini söyler. Bu "
        "sıfırdan bir tane başlatmak mı, yoksa elindekini yeniden düzenlemek mi?",
    )),
    # Only the words that mean self-assembly. A "wardrobe" or "bookcase" on its own is a piece of
    # furniture somebody may be moving, selling or measuring, and "is it what should be in the
    # box" is a confident guess about that - the flat pack is the subject this family can ask
    # about, so the line has to say flat pack or the shop that sells them.
    (re.compile(r"\b(?:flat[- ]?pack\w*|flatpack\w*|ikea|self[- ]assembly|assembl(?:y|ing)|"
                r"billy bookcase)\b"), (
        "Demonte mobilya kâğıdın verdiği sırayla birleşir ve parçalar harflidir, o yüzden kutuda "
        "eksik bir parça genelde henüz gelmediğin bir harftir. Hangisi — parçalar mı, talimatlar "
        "mı, yoksa duvara düz asmak mı?",
        "Demonte mobilyada kâğıt otoritedir: parçalar harflidir ve bağlantı elemanları üzerinde "
        "sayı yazan bir torbadadır. Kutuda ne olması gerektiği mi, sıra mı, yoksa tutmayan bir adım "
        "mı?",
    )),
    (re.compile(r"\b(?:woodworm|wood worm|damp|fence|fencing|guttering|boiler service|"
                r"loft insulation)\b"), (
        "Rutubet, ahşap kurdu ve akan bir oluk genelde yukarısında bir sebebi olan tek bir iştir ve "
        "bir usta bir ziyarette hangisi olduğunu söyler. Ne olduğu mu, kendin nasıl tedavi edeceğin "
        "mi, yoksa kimi çağıracağın mı?",
        "Sebep genelde belirtiden daha yukarıdadır — bir oluk, bir çatı kenarı, köprülenmiş bir "
        "rutubet yalıtımı — o yüzden önce dışarıdan bir fotoğraf çekmeye değer. Kendin yapmak "
        "istediğin bir iş mi, yoksa doğru ekipmanı olan biri için mi?",
    )),
    # The words here are the ones that can only be about a culture or a ferment. "bread" and
    # "stock" are not: a loaf is a recipe the knowledge base has, and a stock can be soup, a
    # shop's stock or livestock, so a question about what is feeding it would be a guess.
    (re.compile(r"\b(?:sourdough|yoghurt|yogurt|kefir|kombucha|kimchi|ferment\w*|"
                r"starter culture)\b"), (
        "Bir maya canlıdır, o yüzden görünüşü ve kokusu sana saatten fazlasını söyler. Bu sıfırdan "
        "bir tane başlatmak mı, yoksa çalışmayı bırakmış bir tane mi?",
        "Bir maya un, su ve zamandır ve kavanozda yaptığı şey bütün rapordur. Bu ilk birkaç gün mü, "
        "yoksa pişirme tarafı mı?",
    )),
    # A bare `formula` is a guess: it is a baby's or a spreadsheet's. It takes a feeding word
    # with it before this family can say "with a baby it is usually readiness that decides it".
    (re.compile(r"\b(?:weaning|potty training|sleep training|teething|nappies|"
                r"(?:baby|infant|first|stage\s+\d|ready[- ]made|powdered)\s+formula|"
                r"formula\s+(?:milk|feed|feeds|feeding))"
                r"(?:\s+(?:advice|help))?\b"), (
        "Bir bebekte zamanlamayı genelde hazır olma belirler ve işaretler bir şey yapılması "
        "gerekmeden önce görünür. Bu ne zaman başlanacağı mı, yoksa başladıktan sonra ne yapılacağı "
        "mı?",
        "Bunların çoğu takvime değil çocuğun zaten ne yaptığına dayanır. Emin olmadığın zamanlama "
        "mı, yoksa zaten işe yaramayan bir şey mi?",
    )),
    # A warning light is its own subject: the handbook names the light and a garage reads the
    # code, while an MOT is a date and a price. One pool cannot fit both, so it gets its own.
    (re.compile(r"\b(?:warning light|warning lights|engine light|light on the dash)\b"), (
        "Kılavuzda gösterge panelindeki her ışık için bir sayfa var ve hangilerinin hemen dur "
        "anlamına geldiğini söyler, bir servis de arkasındaki kodu dakikalar içinde okur. Hangi "
        "ışık ve araba hâlâ normal gidiyor mu?",
        "O paneldeki her ışığın senin modelin için tek bir anlamı vardır, kılavuzda basılıdır ve "
        "arkasındaki kod servisin takarak okuduğu şeydir. Sürekli mi yanıyor, yoksa ara sıra mı?",
    )),
    (re.compile(r"\b(?:mot|mots|car service|bike chains?|brakes?|clutch)\b"), (
        "Muayene güvenlik kontrolüdür ve bakım düzenli tutumdur, servisin föyü her birinin senin "
        "araban için neyi kapsadığını listeler. Tarih mi, fiyat mı, yoksa evde yapmak mı?",
        "Servisin kendi föyü bir kontrolün ya da tamirin neyi kapsadığını ve ne aldığını söyler, "
        "kılavuz da üreticinin her birini ne sıklıkla istediğini söyler. Gerekip gerekmediği mi, ne "
        "tutması gerektiği mi, yoksa arabanın ne kadar yolda olmayacağı mı?",
    )),
    # A bare `renewal` or `renewing` is not a family word: it could be a passport, a season
    # ticket, a licence or a car insurance. It says passport only with the thing being renewed
    # beside it, and stands down on the bare word. The two-word forms come first, or
    # "passport renewal" leaves "renewal" behind and stands down anyway.
    (re.compile(r"\b(?:(?:passport|licence|license|visa)\s+renew(?:al|als|ing)?|"
                r"renew(?:al|als|ing)?\s+(?:of\s+)?(?:my\s+|your\s+|the\s+)?"
                r"(?:passport|licence|license|visa)|"
                r"renew(?:ing)?\s+(?:my\s+|your\s+|the\s+)?"
                r"(?:passport|licence|license|visa)|"
                r"passports?|visas?|driving licences?|driving license|licences?|license|"
                r"provisional)\b"), (
        "Yenileme eski belgenden ve kurallara uyan bir fotoğraftan gider, resmî site gerisinde sana "
        "yol gösterir. Bu başvurmak mı, yenilemek mi, yoksa ne kadar sürdüğü mü?",
        "Form her seferinde aynıdır; değişen fotoğraf ve eski belgeyle birlikte göndermen "
        "gerekenlerdir. Form mu, zamanlama mı, yoksa senden ne isteyecekleri mi?",
    )),
    (re.compile(r"\b(?:childcare|nursery|childmind\w*|childminder|wrap[- ]around care|"
                r"after[- ]school club)\b"), (
        "Kreş yerleri aylar önceden ayarlanır ve her biri için denetim raporu kamuya açıktır, o "
        "yüzden ziyaret ve rapor belirler. Ücret mi, yer bulmak mı, yoksa onlarla gerçekte ne "
        "yapacakları mı?",
        "Bir çocuk bakıcısı ve bir kreş aynı denetime tabidir ve rapor son ziyaretin ne bulduğunu "
        "söyler. Yeri seçmek mi, yoksa para tarafı mı?",
    )),
    (re.compile(r"\b(?:first aid|first[- ]aid|a first aid kit|resuscitat\w+|cpr)\b"), (
        "İlk yardım her seferinde aynı birkaç adımdır — tehlike, tepki, solunum, sonra yardım — ve "
        "pratik bir kurstan gelir. Şu an içinde olduğun bir durum mu, yoksa birine hazırlanmak mı?",
        "Adımlar kolay kısmı; onları bir insan üzerinde yapmak kursun verdiği şeydir. Şimdi mi, "
        "yoksa çanta ve kurs mu?",
    )),
)

# The words that can sit around a subject without changing what the line is: "my cv", "any "
# advice on my pension", "help with the mortgage", "car insurance please". A line with anything
# else in it names a verb or a number, so it is an account of something ("we got a mortgage",
# "my mortgage is 400") and belongs to the readings above rather than here.
A_SUBJECT_FILLER = frozenset("""
    a an the my our your his her their its some any this that these those new old first second
    help advice question info information please thanks thank re again about on for of to with
    and or so just quick quickly bit little lot too more most starter
""".split())

# A furniture word can sit beside the flat-pack word without making the line an account:
# "ikea wardrobe", "flat pack desk". On their own they are not this family's subject.
A_SUBJECT_BESIDE = frozenset("""
    wardrobe wardrobes bookcase bookcases desk desks drawer drawers table tables chair chairs
    bed beds shelves shelving unit units kitchen bedroom office
""".split())


def _a_subject_alone(text):
    """The family for a line that is nothing but the name of a subject, else None.

    Every family word is stripped out of the line first, so "ikea wardrobe" and "tax return"
    are two subjects and not a subject with a word left over. What is left has to be filler
    ("my cv", "help with the boiler service") or the line names a verb or a number and belongs
    to the readings above.
    """
    stripped = text
    family = None
    for pattern, lines in A_SUBJECT_FAMILY:
        if not pattern.search(stripped):
            continue
        family = family or lines
        stripped = pattern.sub(" ", stripped)
    if family is None:
        return None
    if [w for w in re.findall(r"[a-z']+", stripped)
            if w not in A_SUBJECT_FILLER and w not in A_SUBJECT_BESIDE]:
        return None
    return family


def _a_statement(clean):
    """The line when it is an account and not a question, else None."""
    text = " ".join(str(clean or "").lower().split())
    if not text or "?" in text or A_QUESTION_OPENER.match(text):
        return None
    if A_QUESTION_ANYWHERE.search(text):
        return None
    # "my meds have changed" is four words and "im on new tablets" is four; a state of the
    # person's own said that short is still a line rather than a fragment, so the length floor
    # only holds for the families that need the detail of a sentence to read.
    if len(text.split()) < 3 and not (A_MEDS.search(text) and A_MEDS_CHANGE.search(text)):
        return None
    return text


def pool(clean, understood=None, memory=None):
    """One thing that is true about what the line names, or None when it names nothing."""
    # A subject and nothing else is read before the three-word floor below, because "cv" and
    # "car insurance" are two words and neither is a statement to be answered - it is a person
    # who has arrived with a subject. Whole-line only: a question mark, a question word or any
    # word that is not filler around the subject leaves it to the readings above.
    whole = " ".join(str(clean or "").lower().split())
    if whole and "?" not in whole and not A_QUESTION_OPENER.match(whole) \
            and not A_QUESTION_ANYWHERE.search(whole):
        family = _a_subject_alone(whole)
        if family:
            return family
    text = _a_statement(clean)
    if text is None:
        return None
    if (A_STANDING.search(text) and _has(text, POSTURAL)) or (
            _has(text, ("vision", "eyes", "sight")) and A_STANDING.search(text)):
        return A_STANDING_UP
    if _has(text, WATER_THINGS) and A_WATER_TROUBLE.search(text):
        return WATER_IN_THE_HOUSE
    if A_PAY_OWN.search(text) and A_SHORT_PAY.search(text) and not A_PAY_SOMEBODY_ELSE.search(text):
        return SHORT_PAY
    if A_BABY.search(text) and A_FEED.search(text) and A_FEED_FIGHT.search(text):
        return A_FEED_FIGHT_REPLY
    if A_BABY.search(text) and AN_AGE_UNDER_A_YEAR.search(text):
        return UNDER_A_YEAR
    if A_SHIFT.search(text) and AN_EARLY_HOUR.search(text):
        return EARLY_START
    if (A_MEDS.search(text) and A_MEDS_CHANGE.search(text) and A_MEDS_MINE.match(text)
            and not A_MEDS_SYMPTOM.search(text)):
        return A_MEDS_CHANGE_REPLY
    if _a_visit(text):
        day = A_VISIT_DAY.search(text)
        word = day.group(1).lower()
        return tuple(line.format(day=word, Day=word[:1].upper() + word[1:])
                     for line in _the_visit_family(text))
    return None

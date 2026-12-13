"""What the fallback can still say when no pool holds the answer.

A search tip on its own is not a reply: it hands the whole question back and tells the person to
go somewhere else. What a friend does with the same gap is say the part that is true without the
answer - what settles this kind of question, and what to have in front of you - and only then say
where the rest lives. The kinds here are kinds of question, not wordings: what is open today, what
a machine of theirs is doing, what the rules say for their dates, what a thing costs, what only
another person can answer, what happened, what people usually give. None of them needs the answer
to be useful, and none of them invents one.

Two entry points, both called from the fallback's hedge slot and nowhere else, so every line that
some other module can answer keeps its own reply:

    the_lead_and_the_route(clean, memory)      what is known about this kind, then the pointer
    an_ask_with_no_subject(clean, memory)      "whats the first step": the usual first moves

`POINTER_HEDGE` says which replies may be replaced at all: a reply that only points somewhere. A
reply that weighs a decision, names where money advice comes from, or hands a body to a doctor is
an answer of its own and is left alone.
"""

import re

from .fallback_data import HEDGE_POOL  # noqa: F401 - kept for the module's imports to match


def _choose(options, memory, clean):
    """The pool's own chooser, imported when it is called.

    `fallback_chain` imports from `fallback`, so importing it at the top of this module would be a
    cycle: by the time a line reaches here both are loaded.
    """
    from .fallback_chain import _choose as pick
    return pick(options, memory, clean)


LIVE_TODAY = re.compile(
    r"(?<![a-z])(?:open|opens|opening|close|closes|closing|shut|hours|opening times|till|"
    r"busy|busiest|queue|traffic|parking|stock|in stock|sold out|available|delivery|"
    r"today|tonight|tomorrow|this weekend|sunday|saturday)(?![a-z])")
LIVE_ASK = re.compile(
    r"(?<![a-z])(?:what time|when|is it|are they|is the|is my|do they|does it|can i|will|"
    r"how busy|how long is the wait|still)(?![a-z])")
# The words here are the ones a thing is asked about by name, not every word that could appear in
# a line about one: "is there anything i should watch for" was read as a smartwatch, so a bare
# "watch", "app", "update" or "settings" is not enough on its own.
A_MACHINE_OF_THEIRS = re.compile(
    r"(?<![a-z])(?:model|serial|make and model|fault code|error code|manual|"
    r"spare part|part number|firmware|warranty|"
    r"(?:the|my|this|that|an) (?:app|settings|instructions)|reset (?:it|the|my)|"
    r"(?:software|firmware|system) update|boiler|washer|washing machine|dishwasher|"
    r"tumble dryer|fridge|freezer|oven|hob|kettle|vacuum|hoover|laptop|tablet|printer|"
    r"router|thermostat|radiator|heat pump|smart ?watch|fitbit|tracker|console|"
    r"my (?:phone|tv|telly|car|van|bike|scooter|watch|camera|alarm))(?!['a-z])")
# "How many weeks should i train for" is a question about a stretch of time with a deadline, and
# the honest answer is the shape of a build-up rather than a number: it depends on where they are
# now and how many days a week they can give it. Nothing about the subject is invented - the shape
# of a build-up is the same whether it is a 10k, a language or an exam.
GET_READY_FOR = re.compile(
    r"(?<![a-z])(?:how\s+(?:long|many\s+weeks|many\s+days|much\s+time)\s+(?:should|do|would|"
    r"will|can)\s+(?:i|we)\s+(?:train|practise|practice|study|revise|prepare|get\s+ready)"
    r"|how\s+long\s+(?:before|until)\s+(?:i|we)\s+(?:need|should|have)\s+to\s+"
    r"(?:train|be\s+ready|get\s+ready|start))(?!['a-z])")
GET_READY_LEADS = (
    "Bu rakam iki şeyden gelir: şu an nereye kadar gidebildiğin ve haftada kaç gün ayırabildiğin. "
    "Tırmanıp sonra hafifleyen bir artış, kahramanca bir ilk haftayı her zaman yener.",
    "Bu, başlangıç noktana ve gerçekte ayırabildiğin zamana bağlı, bir kurala değil — ve şekli çoğu "
    "şeyde aynı: çoğu gün düzenli, bir zorlu seans ve dinlenme.",
)
GET_READY_ROUTES = (
    "Şu an ne yapabildiğini ve haftada kaç günün olduğunu söyle, neyi hedefleyeceğimi söyleyeyim; "
    "antrenman uygulaması ya da kursun kendi planında tarihlerine göre standart artış var.",
    "Bu ikisini ver, nereden başlayacağımı söyleyeyim; etkinliği ya da sınavı düzenleyen olağan "
    "artışı yayımlar ve onunla karşılaştırmaya değer.",
)
# A word that names a rule, not a word that names a thing a rule may be about: "deposit" and
# "refund" were in this list, so "what happens to the deposit" (a landlord and a council) was
# answered with a line about the exact wording and their own dates instead of the pool's own
# "Citizens Advice covers this free". The kind is asked about a rule - a policy, a law, an
# entitlement, a notice period - and those all say so.
RULES_FOR_THEIR_CASE = re.compile(
    r"(?<![a-z])(?:allowed|entitled|entitlement|qualify|eligible|legal|law|rules|regulation|"
    r"statutory|allowance|benefit|benefits|tax|taxed|taxable|vat|licence|license|permit|"
    r"visa|tenancy|contract|clause|notice period|policy|terms|insurance|"
    r"pension|ni|national insurance|council tax|deadline)(?![a-z])")
HOW_MUCH_TO_PUT_IN = re.compile(
    r"how much (?:should|shall|do|can|would) i (?:be )?(?:put|putting|pay|paying|save|saving|"
    r"contribute|contributing|invest|investing|stick|stick in|set aside)\b")
PUT_IN_LEADS = (
    "Diğer tarafın eklediği kadar başla: işverenin katkısının altında kalırsan onların parasını "
    "masada bırakıyorsun ve buna karşı çıkılacak tek kısım o.",
    "Sıra çoğu insan için aynı: önce eşleşen tutar, sonra emekli olana kadar dokunmayabileceğin "
    "kısım, ancak ondan sonra gerisi.",
)
PUT_IN_ROUTES = (
    "Sana uygun rakam, planın ne kadar yatırdığına ve şu an neysiz yapabildiğine bağlı; onların "
    "hesaplayıcısı ya da ücretsiz danışma hizmeti bunu seninle birlikte çalışır.",
    "Planının kendi sayfasında eşleşme için gösterilen yüzdeyi al, sonra maaş bordronun geriye ne "
    "bıraktığına bak — bu ikisi sana rakamı verir.",
)
A_PRICE_THEY_WILL_PAY = re.compile(
    r"(?<![a-z])(?:how much (?:is|does|do|would|will|are|should)|what does .{1,30} cost|"
    r"the cost of|price of|prices for|how expensive|cheapest|cheapest|going rate|quote|"
    r"charge|charges|fee|fees|fare|fares|how much (?:will|would) it cost)(?![a-z])")
# "What do i take" is answerable without knowing the trip: the list that holds for everybody is
# short, and the only part worth looking up is what the place will not let through the door.
WHAT_TO_TAKE = re.compile(
    r"(?<![a-z])(?:what (?:do|should) i (?:take|bring|pack)|what to (?:take|bring|pack)|"
    r"what should i put in my (?:bag|case|rucksack|pack)|what do i need to (?:take|bring|pack)|"
    r"what else (?:do|should) i (?:need to )?(?:take|bring|pack))(?![a-z])")
WHAT_TO_TAKE_LEADS = (
    "Sandığından az al ve çoğu insanın unuttuğu üç şey: bir şarj aleti, ıslanacak şeyler için bir "
    "torba ve kendi suyun.",
    "İşe yarayan liste kısa: iki kez almak istemeyeceğin bir şey, günün soğuk kısmı için bir kat ve "
    "varsa evrak.",
)
WHAT_TO_TAKE_ROUTES = (
    "İşletmenin ya da mekânın sayfası kapıdan neyin sokulmasına izin verilmediğini söyler ve "
    "gitmeden önce kontrol etmeye değer tek kısım odur.",
    "Nereye ve ne kadar süreliğine gittiğini söyle, o listeyi ihtiyacın olana indireyim.",
)

# Teaching somebody something has a shape that does not depend on the skill: the smallest piece
# they can already do, one step on, and stopping while it is still going well.
HOW_TO_TEACH = re.compile(
    r"(?<![a-z])(?:how (?:do|can|should) i (?:teach|help|show|explain)|"
    r"how do i get (?:them|him|her|my \w+) to|how can i help (?:out|at home|them|him|her))(?![a-z])")
HOW_TO_TEACH_LEADS = (
    "Onu zaten yapabildikleri en küçük parçaya böl ve bir adım ekle: iyi giderken biten on dakika, "
    "kötü biten bir saatten daha değerlidir.",
    "Bir kez göster, düzeltmeden kötü yapmalarına izin ver, sonra bir dahaki sefere "
    "değiştirecekleri tek bir şey ver. Kalan şeyi sağlayan bu sıradır.",
)
HOW_TO_TEACH_ROUTES = (
    "Zaten ne yapabildiklerini ve nerede ters gittiğini söyle, sıradaki adımın ne olduğunu "
    "söyleyeyim.",
    "Kaç yaşında olduklarını ve şu an neyi başarabildiklerini söyle, somutlaştırayım.",
)

# "Is it ok to ..." is not a rule to look up: it turns on the conditions where they are and on the
# person doing it, and saying so is more use than a pointer. Where a body is involved the answer
# comes from somebody who can see them, and that is said plainly.
# Whether it is fine to leave somebody, take somebody, or let them do something turns on the
# person and the arrangements, not on the weather: naming those is more use than a pointer, and no
# rule is invented about what age is old enough.
LEAVING_SOMEONE = re.compile(
    r"(?<![a-z])(?:is it ok(?:ay)? to (?:leave|take|send|let) (?:him|her|them|my \w+)|"
    r"is it fine to (?:leave|take|send|let) (?:him|her|them)|can i (?:leave|let) (?:him|her|them)|"
    r"should i let (?:him|her|them))(?![a-z])")
LEAVING_SOMEONE_LEADS = (
    "Bu üç şeye bağlı: kaç yaşında oldukları, ne kadar süreceği ve sana ulaşıp ulaşamayacakları — "
    "ve ulaşamazlarsa ne yapacakları.",
    "Buna genel bir evet ya da hayır yok: kaç yaşında olduklarına, ne kadar süreliğine olduğuna ve "
    "kime ulaşabildiklerine kalıyor.",
)
LEAVING_SOMEONE_ROUTES = (
    "Bu üçünü söyle, kuralın ne olduğunu değil nasıl göründüğünü söyleyeyim.",
    "Bunları ver, karar vermeden önce neyi kontrol edeceğimi söyleyeyim.",
)

IS_IT_OK = re.compile(
    r"(?<![a-z])(?:is it ok(?:ay)? to|is it alright to|is it fine to|would it be ok(?:ay)? to|"
    r"am i ok to|are we ok to|is it safe to)(?![a-z])")
IS_IT_OK_LEADS = (
    "Buna genel bir evet ya da hayır yok: önündeki ayrıntılara bağlı — ne kadar süredir olduğu, ne "
    "kadar sıcak olduğu ve kimi etkilediği — ve bunların hiçbiri buradan bana ulaşmıyor.",
    "Bunun uygun olup olmadığı bir kurala değil ayrıntılara bağlı: ne kadar süredir olduğu, "
    "koşulların ne olduğu ve başka kimi etkilediği.",
)
# The same ask with no food and no body in it - "is it ok to park here" - where "how long it has
# been, how warm it is" is a sentence about nothing.
IS_IT_OK_PLAIN_LEADS = (
    "Buna cevap veren bir pratik kural yok: sorudan çok kendi koşullarına bağlı ve seninkini "
    "buradan göremem.",
    "Bu, genel bir kurala değil duruma göre kararlaştırılır ve belirleyen kısım yalnızca senin "
    "görebildiğin kısımdır.",
)
IS_IT_OK_ROUTES = (
    "Bu üçünü söyle, nasıl göründüğünü söyleyeyim; işin içinde bir beden varsa bir eczacı ya da ALO "
    "182 benden hızlıdır.",
    "Ayrıntıları ver, hangisinin belirlediğini söyleyeyim.",
)
# The same answer where no body is involved: "is it safe to eat the rest of them" (tomatoes with
# a black patch) got "a pharmacist or 111 is quicker than me", which is the wrong person to send
# someone about a tomato. The body words decide which route is said, not which kind it is.
IS_IT_OK_PLAIN_ROUTES = (
    "Senin durumunda en çok önemli olan ayrıntıyı söyle, nasıl göründüğünü söyleyeyim.",
    "O ayrıntıyı ver, önce neyi kontrol edeceğimi söyleyeyim.",
)
# A body, a medicine or a place people swim: the yes-or-no that really does end at a pharmacist
# or 111.
A_BODY_IN_IT = re.compile(
    r"(?<![a-z])(?:swim|swimming|sea|pool|river|lake|beach|sun|sunburn|heat|hot tub|"
    r"paint|fumes|bleach|mould|mold|asbestos|gas|electrics|electric|wiring|wires|plug|socket|"
    r"ladder|roof|scaffold|knife|fire|barbecue|bbq|baby|pregnan\w*|medicines?|tablets?|dose|"
    r"antibiotics?|symptom|fever|sick|vomit\w*|bleed\w*|bruise\w*|burn|wound|rash|swelling|"
    r"pain|hurt|give|giving|given|feed|feeding|fed|"
    r"knee|knees|back|shoulder|shoulders|ankle|ankles|hip|hips|wrist|wrists|elbow|elbows|"
    r"neck|foot|feet|arm|arms|leg|legs|hand|hands|head|stomach|chest|ear|ears|eye|eyes|"
    r"tooth|teeth|skin|heel|heels|joint|joints|muscle|muscles)(?![a-z])")
# Something in the kitchen: the answer is about how long and how warm, and a pharmacist is only for
# when somebody has eaten it and is ill.
A_FOOD_IN_IT = re.compile(
    r"(?<![a-z])(?:food|eat|eating|eaten|raw|cook|cooked|cooking|chicken|meat|beef|pork|lamb|"
    r"fish|egg|eggs|dairy|milk|cheese|rice|pasta|leftovers?|reheat|defrost|fridge|freezer|"
    r"use by|best before|drink|drinking|water|soup|sauce|mayo|mayonnaise|salad|bread|fruit|"
    r"tomato(?:es)?|veg|vegetables?)(?![a-z])")
IS_IT_OK_FOOD_ROUTES = (
    "Ne kadar süredir olduğunu ve ne kadar sıcak tutulduğunu söyle, nasıl göründüğünü söyleyeyim; "
    "birisi ondan yiyip kötüleştiyse ALO 182 benden hızlıdır.",
    "Bu ikisini ver — ne kadar süre ve ne kadar sıcak — hangisinin belirlediğini söyleyeyim.",
)
WATCH_OUT = re.compile(
    r"(?<![a-z])(?:what should i watch (?:out )?for|anything i should (?:watch|look out) for|"
    r"what should i look out for|what are the risks|what could go wrong|"
    r"is there anything to watch|what do i need to watch)(?![a-z])")
A_USUAL_AMOUNT = re.compile(
    r"(?<![a-z])(?:how much (?:cash|money)?\s*(?:do|should|would) (?:you|i|people|we) "
    r"(?:put|give|spend|tip|leave|pay)|how much (?:cash|money) (?:in|for|on)|"
    r"what do people usually (?:give|spend|pay)|what.s (?:a )?normal (?:to give|to spend|amount)|"
    r"how much is normal|what would you (?:give|put in)|is \d+ (?:too much|enough)|"
    r"how much do you (?:give|tip))(?![a-z])")
NEWS_RESULT = re.compile(
    r"(?<![a-z])(?:did it (?:go through|pass|happen|work)|what happened|who won|was there|"
    r"did they (?:win|vote|agree|announce)|has it been (?:announced|decided)|any news|"
    r"did (?:[a-z]+ ){0,4}(?:get |go |went )?(?:called off|cancelled|approved|decided|"
    r"accepted|agreed|through|ahead|passed|signed off)|is it still (?:on|going ahead)|"
    r"what came of|how did it (?:go|turn out)|"
    r"what was the result|result of the (?:vote|election|match|game)|did it get "
    r"(?:approved|passed|through))(?![a-z])")
SOMEONE_ELSES_OWN = re.compile(
    r"(?<![a-z])(?:does (?:he|she|they|my \w+) (?:like|want|prefer|think|plan|need)|"
    r"is (?:he|she|they) (?:happy|ok|okay|up for|coming|free)|what does (?:he|she|they) "
    r"(?:do|think|want|like)|what is (?:he|she|they) into|how does (?:he|she|they) feel)(?![a-z])")
# The lead is what the bot can say without the answer: what decides it, and what to have ready. The
# route is where the answer lives. Both are true of the kind, so nothing here is invented about the
# subject, and neither half repeats the other.
LIVE_TODAY_LEADS = (
    "Bu güne ve yere göre değişir, o yüzden söyleyeceğim her şey dünkü olurdu — gün ve yer "
    "belirler.",
    "Bu, her gün yenilenenlerden biri ve bugünkünü buradan göremem.",
)
LIVE_TODAY_ROUTES = (
    "Mekânın kendi sayfasında bugünküsü var, bir telefon teyit eder ve harita kaydı saatleri "
    "adresin altında taşır.",
    "Kendi sayfaları ya da harita kaydı bugün doğru olan tek yerdir; kapanışa yakınsa ara.",
)
A_MACHINE_LEADS = (
    "Bunları model numarası ve ekrandaki tam kod belirler — numara makinenin üstündeki bir etikette "
    "ya da ayarlar ekranında Hakkında altında vardır.",
    "Bir makine için üreticinin kendi föyü tam senin modelin için yazılmıştır: arkadaki ya da "
    "kapının içindeki etikette numara, ekrandaki kod ise diğer yarısıdır.",
)
A_MACHINE_ROUTES = (
    "Model numarasını üreticinin kendi destek sayfasına gir, kılavuzu ve o kodun ne anlama "
    "geldiğini verir.",
    "O modelle üreticinin destek sayfasında kılavuz, arıza kodları ve sıfırlama dizisi var.",
)
RULES_LEADS = (
    "Bunları iki şey belirler: kuralın tam ifadesi ve kendi tarihlerin. Benden genel bir cevap "
    "kuralda doğru, sende yanlış olabilir.",
    "Bunlar kuralın kendisine değil tam ifadeye ve kendi tarihlerine bağlı ve ikisini de buradan "
    "göremem.",
)
RULES_ROUTES = (
    "Onu yürüten — mektupta adı geçen daire, departman ya da kuralın sahibi hat (çoğu için "
    "e-Devlet) — senin durumunu teyit edecek olandır ve ücretsiz bir danışma hattı bunu seninle "
    "birlikte okur.",
    "Karar verenden kendi tarihlerin için teyit iste ve cevabı sakla: ücretsiz bir danışma hattı "
    "bunu seninle birlikte okur.",
)
# The same answer when no document was mentioned. "My boss has changed my shifts without asking /
# is that even allowed" was told to "take the exact name and reference number off the letter", and
# there is no letter - a rule about shifts lives in a contract, a rota and a manager, or in none of
# them. Only a line that names a document gets the document route.
DOCUMENT_NAMED = re.compile(
    r"(?<![a-z])(?:letter|paperwork|papers?|email|e-mail|form|contract|policy|terms|bill|"
    r"invoice|statement|receipt|quote|quotation|agreement|tenancy|p45|p60)(?![a-z])")
RULES_PLAIN_ROUTES = (
    "Onu yürüten — daire, departman ya da kuralın sahibi hat (çoğu için e-Devlet) — senin durumunu "
    "teyit edecek olandır ve ücretsiz bir danışma hattı bunu seninle birlikte okur.",
    "Karar verenden kendi tarihlerin için yazılı teyit iste ve cevabı sakla: ücretsiz bir danışma "
    "hattı bunu seninle birlikte okur.",
)
A_PRICE_LEADS = (
    "Fiyatlar haftadan haftaya ve dükkândan dükkâna değişir, o yüzden benden bir rakam söylediğim "
    "anda eski olurdu.",
    "Fiyat nereden ve ne zaman aldığına bağlı ve bunu göremem.",
)
A_PRICE_ROUTES = (
    "Mağazanın kendi sayfasında bugünkü fiyat var, bir karşılaştırma sitesi diğerlerinin bu hafta "
    "ne aldığını gösterir.",
    "İki üç satıcının kendi sayfalarına bak — fark genelde insanların sandığından büyüktür.",
)
SOMEONE_ELSES_LEADS = (
    "Bunu yalnızca onlar söyleyebilir — onların kendi kafası ve bu konuda buradan bende bir şey "
    "yok.",
    "Bu bendetir değil onlarda yaşar: başka kimse onlar adına cevaplayamaz.",
)
SOMEONE_ELSES_ROUTES = (
    "Doğrudan sor — düz bir soru, dışarıdan çözmekten daha net cevap alır.",
    "Onlara tek cümleyle söyle, gerisini onlar doldursun.",
)
# An amount people usually give is not a fact about the world but a range decided by the occasion
# and the relationship, and that much can be said without knowing either.
USUAL_AMOUNT_LEADS = (
    "Bunun doğru bir rakamı yok: vesile ve ne kadar yakın olduğunuz belirler ve insanlar genelde "
    "aynı çevredeki herkese tekrarlayabilecekleri bir aralıkta karar kılar, kimse ayrışmasın diye.",
    "İnsanların verdikleri bir rakam değil bir aralıktır — vesilenin gerektirdiği, senin almakta "
    "rahat edeceğin ve aynı gruptaki diğerlerinin yaptığı.",
)
# "What should i watch out for" is a request for the risks, and the risks of most things are the
# same handful: the total cost, who is responsible when two people are involved, and the deadline.
WATCH_OUT_LEADS = (
    "İnsanları yanıltan şeyler genelde aynı birkaç tanedir: manşet fiyat değil toplam maliyet, iki "
    "kişi söz konusu olduğunda kimin sorumlu olduğu ve kimsenin geçene kadar bahsetmediği son "
    "tarih.",
    "Ters giden şey nadiren apaçık olan kısımdır — ufak yazı, başkasının işi olan şey ve zamanlama.",
)
# "is there anything i should watch for" after a knee that grinds was answered with the total
# cost, who is responsible when two people are involved and a deadline - three things about
# paperwork on a line about a body. The three for a body are the ones a physio would ask about,
# and they are the whole of the answer whatever the joint is.
WATCH_OUT_BODY_LEADS = (
    "Üç şey ve çoğu eklem için aynıdır: durduktan sonra devam eden ağrı, ertesi gün ortaya çıkan "
    "şişlik ve eklemin kilitlenmesi ya da altından kayması.",
    "Dikkat edilecek şey ses değil — yerleşen ağrı, gözle görülür bir şişlik ve üstüne basmanı ya "
    "da düzleştirmeni engelleyen her şey.",
)
WATCH_OUT_BODY_ROUTES = (
    "Bunlardan herhangi biri varsa geçmesini beklemek yerine bir fizyoterapiste ya da aile hekimine "
    "gitmeye değer; hiçbiri yoksa genelde sadece eklem ses çıkarıyordur.",
    "Üçünden herhangi biri ortaya çıkarsa haftalarca dinlendirmek yerine birine göster; hiçbiri "
    "çıkmazsa hareket ettirmeye devam et.",
)
WATCH_OUT_ROUTES = (
    "Yapmak üzere olduğun şeyi söyle, bu üçünü ona göre gözden geçireyim.",
    "Durumu söyle, önce hangisini kontrol edeceğimi adlandırayım.",
)
USUAL_AMOUNT_ROUTES = (
    "Aynı şeye giden birine ne verdiklerini sor ve ona uy; bunların çoğu böyle çözülür.",
    "If it is a gift, a card and something small and chosen beats a bigger amount given flatly - "
    "tell me who it is for and I will help you pick.",
)
NEWS_LEADS = (
    "Buradan bir beslemem yok, o yüzden ne olduğunu göremem — sonuç tahmin edeceğim tek şey.",
    "Bu benim göremediğim bir yerde oluyor: ne gazete, ne bülten, bana ulaşan hiçbir şey.",
)
NEWS_ROUTES = (
    "Onu yürüten sonucu bilir — düzenleyen, gönderen daire ya da onun haber sitesi. Ne dediğini "
    "söyle, okumana yardım edeyim.",
    "Kurumun kendi sayfasında ya da bir haber raporunda sonuç var; ne dediğini söyle, senin için ne "
    "anlama geldiğini çıkaralım.",
)
# A reply that only points somewhere is the one thing this replaces: what the bot can say about the
# kind of question comes first, and the pointer stays only where it is the end of a real answer.
POINTER_HEDGE = re.compile(
    r"(?i)(?:a quick search|search online|searching for it|a search should|better sources|"
    r"look it up|look that up|a map app|a directory|comparison site|its own page has|"
    r"their own page has|the seller's site|official site|the official finder|"
    r"i can't look (?:up|this)|no directory here|no maps here)")
# Asking to decide is not asking to look up: "should i just let him" wants the two sides held up,
# and the decision pools answer that already.
ASKS_TO_DECIDE = re.compile(
    r"^\s*(?:so |and |ok |okay |but |well )*(?:should|shall|ought) i(?![a-z])|"
    r"(?<![a-z])(?:do i bother|do i go for|is it worth|worth (?:it|fixing|replacing)|"
    r"better to|which (?:one|is better)|what would you do)(?![a-z])")


# A short follow-up says what kind of help it wants and nothing about the subject - "whats the
# first step", "what should i have", "how should i get ready" - so the search hedge had nothing to
# go on and sent the person off to look it up. The subject is in the chat; what is missing here is
# the kind of help, and that can be given without the subject: the usual first moves for this sort
# of ask, true of any subject, with one question to put it on their own thing.
ASK_ONLY_WORDS = frozenset("""
a an the i we you me us my our your it its that this these those there here what whats how why
when who which should shall can could would will do does did have has had got get need needs
want wants any some more most all one ones two first next last step steps start starting go goes
going way ways best good right proper thing things bit part parts now then again still just
really very quite also too so and but if or about for with to in on at from by as up down out off
over back through
eat drink cook make take bring put keep leave buy book phone ring call ask say tell show give
plan save spend pay wear fix choose pick sort try look think know find use work ready prepared
missing miss anything else needed necessary am is are was were be been being prepare preparing
prepped prep helpful use useful much long far soon expect expecting happen happens day night
route routes path paths into in career change switch started starting begun beginning
people person someone somebody anyone everyone somebody's others group colleagues
""".split())


def _the_words_of(said):
    """The words of a line, lowercased, with the punctuation and the apostrophes dropped.

    "what's the route" is "whats the route" once the apostrophe goes, and a chat line rarely
    carries one anyway: without this the same line was read one way with the apostrophe and the
    other way without it.
    """
    return [w.replace("'", "") for w in re.findall(r"[a-z']+", str(said or "").lower())]


def _says_nothing_of_its_own(clean):
    """True when every word of the line is an ask or a filler: a follow-up with no subject."""
    words = _the_words_of(clean)
    return bool(words) and all(w in ASK_ONLY_WORDS for w in words)


WHERE_TO_START_ASKS = re.compile(
    r"(?<![a-z])(?:first step|first thing|next step|next thing|where (?:do|would|should) i "
    r"(?:start|begin)|how do i start|how do i begin|what should i do first|what do i do first|"
    r"where to start|what first|what now|what next|and then what)(?![a-z])")
WHAT_YOU_NEED_ASKS = re.compile(
    r"(?<![a-z])(?:what should i (?:have|get|buy|bring|take)|what do i need|what will i need|"
    r"do i need anything|what else do i need|what do i have to get|am i missing anything)(?![a-z])")
ROUTE_IN_ASKS = re.compile(
    r"(?<![a-z])(?:what(?:.s|s)? the route|what are the routes|which route|what route|"
    r"what(?:.s|s)? the path|how do (?:you|people|i) (?:get|go) into|how do i get in|"
    r"what(?:.s|s)? the way in|how do you break into|how do people get started|"
    r"what(?:.s|s)? the way into|how do i start out)(?![a-z])")
FIRST_ATTEMPT_ASKS = re.compile(
    r"(?<![a-z])(?:what should (?:the|my) first .{0,24} (?:look like|be like|be)|"
    r"what does (?:the|my) first .{0,24} look like|how should (?:the|my) first .{0,24} go|"
    r"what should i expect from (?:the|my) first|how do i start (?:it|off)|"
    r"what.s a good first)(?![a-z])")
GET_READY_ASKS = re.compile(
    r"(?<![a-z])(?:get ready|getting ready|prepare|preparing|be ready|get set|brush up|"
    r"what should i expect|what happens on the day)(?![a-z])")

# The usual first moves, said about no subject in particular so that they hold whatever the chat
# is on, and a question narrow enough that the next turn can be specific.
WHERE_TO_START_LINES = (
    "Sonunda neyle bitmek istediğinle ve geçemeyeceğin şeyle başla — para, zaman ya da bir "
    "başkasının onayı — sonra onu ilerleten en küçük adımı at. Şu an neredesin?",
    "Sonucu bir cümleye koy, sonra gerisinden önce olması gereken tek şeyi. O tek şeyi ne "
    "durduruyor?",
)
# Nothing here assumes the thing is carried or bought: "i need to renew my passport" then "what
# should i have ready" was answered "something to carry it, something to clean up after", which is
# a bag rather than a passport. The list comes from whoever set the rule, and the boring half is
# the same for a renewal, a trip or a first day.
WHAT_YOU_NEED_LINES = (
    "Liste benim değil onların: muhatabın olan kişi belirler ve yayımlar ve kısadır. Bir kez oku ve "
    "ne olduğunu söyle — insanların takıldığı kısım odur ve gitmeden önce kontrol etmeye değer.",
    "Hafızadan değil, yazılı olarak istedikleri şeyden başla ve satır satır ilerle. Onların "
    "listesinde ne var?",
)
# The way into a job or a trade is the same handful of doors whatever the trade is, so the doors
# can be named even when the trade has not been said yet - and the last line is the one that
# actually decides it for most people.
# The first go at anything should be shorter and easier than the person expects: the day after is
# the only feedback that counts, and a first session that leaves something in the tank gets repeated.
FIRST_ATTEMPT_LINES = (
    "Sandığından daha kısa ve kolay: on beş yirmi dakika, hâlâ yapabilecekken bırak ve sonunda "
    "nasıl hissettiğinle değil ertesi gün nasıl hissettiğinle değerlendir.",
    "Birincisi şeyin kendisinin değil planın testidir — tekrar yapacağın kadar küçük ve ikincisinin "
    "tekrarlanması kolay olsun diye yazılı. Neyle başlıyorsun?",
)
ROUTE_IN_LINES = (
    "Genelde üç giriş yolu var: diploma, çalışırken öğrenip para kazandığın ücretli bir çırak ya da "
    "stajyer yeri ve ilgili bir işten yan kapı. Hangisinin uyduğu tam zamanlı okumayı karşılayıp "
    "karşılayamadığına bağlı.",
    "Kapılar çoğu yerde aynı: kurs, ücretli eğitim yeri ve aynı meslekte daha aşağıdan başlayıp "
    "yükselme. Hangisini seçeceğin neyi karşılayabildiğine ve yakınında neyin işe alım yaptığına "
    "bağlı — üzerinden geçeyim mi?",
)
GET_READY_LINES = (
    "İkiye böl: senden ne istenecek — ne sorulacak, ne getireceksin — ve ne giyeceğin ile oraya "
    "nasıl gideceğin gibi pratik yarı — insanların sabaha bıraktığı yarı. Hangi yarı seni "
    "endişelendiriyor?",
    "İşlerin hangi sırayla olduğunu ve yanında ne gerektiğini bil, sonra kıyafetleri ve yolculuğu o "
    "gün değil bir gece önce hallet. Emin olmadığın kısım ne?",
)


def _an_ask_with_no_subject(clean, memory=None):
    """The usual first moves for the kind of help asked for, or "" when the ask is not one."""
    line = " ".join(str(clean or "").split())
    if not line or not _says_nothing_of_its_own(line):
        return ""
    if WHERE_TO_START_ASKS.search(line):
        return _choose(WHERE_TO_START_LINES, memory, clean)
    if WHAT_YOU_NEED_ASKS.search(line):
        return _choose(WHAT_YOU_NEED_LINES, memory, clean)
    if ROUTE_IN_ASKS.search(line):
        return _choose(ROUTE_IN_LINES, memory, clean)
    if GET_READY_ASKS.search(line):
        return _choose(GET_READY_LINES, memory, clean)
    return ""


# A reply that names somebody to ask, or a place with the answer in it, is not a bare search tip:
# it has already said where the rest lives. The pools for a place, a trade and a professional all
# read that way ("their site has it in writing, and Citizens Advice is free if the page is a
# maze"), and replacing one with a lead and a route of my own is what lost main's council-and-
# Citizens-Advice line for "what happens to the deposit". Only the bare "go and search" is
# replaced.
NAMES_WHERE_TO_ASK = re.compile(
    r"(?<![a-z])(?:citizens advice|acas|ombudsman|council|gp|doctor|surgery|pharmacist|"
    r"dentist|vet|nurse|111|999|bank|broker|adviser|advisor|solicitor|union rep|"
    r"map app|their site|its site|the site|their page|the page|their own page|"
    r"gov\.uk|official site|the label|the packet|the box|the shop|the garage|a dealer|"
    r"the library|the post office|the school|the landlord|the office|the helpline|"
    r"the company|the operator|the insurer|the seller|the manufacturer|your employer)(?![a-z])",
    re.I)


def _the_whole_exchange(line, memory):
    """The line and what was said before it, so a follow-up keeps the subject of the turn before.

    "is there anything i should watch for" after a knee that grinds has no body in it at all, and
    the three things to watch for on a body are a different three from the ones on a contract.
    """
    said = [line]
    for turn in ((memory or {}).get("turns") or [])[-3:]:
        if isinstance(turn, dict):
            said.append(str(turn.get("user") or ""))
    return " ".join(said)


def _the_routes_hold_this(line):
    """True when `routes.py` names a page or a rule for this line, so this file must stand down."""
    try:
        from .routes import options
    except Exception:  # noqa: BLE001 - a reader that cannot ask claims nothing
        return False
    try:
        return bool(options(line))
    except Exception:  # noqa: BLE001
        return False


def _the_ok_lead(line):
    """The lead for a yes-or-no ask: about food and bodies only where one of them is in the line."""
    route = _the_ok_route(line)
    return IS_IT_OK_PLAIN_LEADS if route is IS_IT_OK_PLAIN_ROUTES else IS_IT_OK_LEADS


def _the_ok_route(line):
    """The route for a yes-or-no ask: a body first, then the kitchen, then the general one."""
    text = line or ""
    if A_BODY_IN_IT.search(text):
        return IS_IT_OK_ROUTES
    if A_FOOD_IN_IT.search(text):
        return IS_IT_OK_FOOD_ROUTES
    return IS_IT_OK_PLAIN_ROUTES


def _the_rules_route(line):
    """The route for a rule: the document one only where the line names a document."""
    return RULES_ROUTES if DOCUMENT_NAMED.search(line or "") else RULES_PLAIN_ROUTES


def _the_lead_and_the_route(clean, memory=None):
    """What can be said about this kind of question, and where the rest lives, or ""."""
    line = " ".join(str(clean or "").split())
    if not line or ASKS_TO_DECIDE.search(line):
        return ""
    # A page, a policy or somebody else's rules has a real pointer, and the module that speaks it
    # (`where_it_answers`, PRIORITY -999) only speaks over a hedge. A lead and a route put in its
    # place takes the named page away: "whats the cancellation policy" lost the cover-and-
    # exclusions card and "what does the law say about notice period" lost the notice-and-fees
    # section, Citizens Advice and ACAS by name. Whatever the routes hold is left to them.
    if _the_routes_hold_this(line):
        return ""
    if NEWS_RESULT.search(line):
        return (_choose(NEWS_LEADS, memory, clean) + " "
                + _choose(NEWS_ROUTES, memory, clean))
    if WHAT_TO_TAKE.search(line):
        return (_choose(WHAT_TO_TAKE_LEADS, memory, clean) + " "
                + _choose(WHAT_TO_TAKE_ROUTES, memory, clean))
    if HOW_TO_TEACH.search(line):
        return (_choose(HOW_TO_TEACH_LEADS, memory, clean) + " "
                + _choose(HOW_TO_TEACH_ROUTES, memory, clean))
    if LEAVING_SOMEONE.search(line):
        return (_choose(LEAVING_SOMEONE_LEADS, memory, clean) + " "
                + _choose(LEAVING_SOMEONE_ROUTES, memory, clean))
    if IS_IT_OK.search(line):
        return (_choose(_the_ok_lead(line), memory, clean) + " "
                + _choose(_the_ok_route(line), memory, clean))
    if FIRST_ATTEMPT_ASKS.search(line):
        return _choose(FIRST_ATTEMPT_LINES, memory, clean)
    if WATCH_OUT.search(line):
        if A_BODY_IN_IT.search(_the_whole_exchange(line, memory)):
            return (_choose(WATCH_OUT_BODY_LEADS, memory, clean) + " "
                    + _choose(WATCH_OUT_BODY_ROUTES, memory, clean))
        return (_choose(WATCH_OUT_LEADS, memory, clean) + " "
                + _choose(WATCH_OUT_ROUTES, memory, clean))
    if A_USUAL_AMOUNT.search(line):
        return (_choose(USUAL_AMOUNT_LEADS, memory, clean) + " "
                + _choose(USUAL_AMOUNT_ROUTES, memory, clean))
    if SOMEONE_ELSES_OWN.search(line):
        return (_choose(SOMEONE_ELSES_LEADS, memory, clean) + " "
                + _choose(SOMEONE_ELSES_ROUTES, memory, clean))
    # The kind that is actually being asked about wins, and a machine is the last of them: "how
    # much is the car park" and "is the car park open" are a price and an hour, not a fault code.
    if LIVE_TODAY.search(line) and LIVE_ASK.search(line):
        return (_choose(LIVE_TODAY_LEADS, memory, clean) + " "
                + _choose(LIVE_TODAY_ROUTES, memory, clean))
    if HOW_MUCH_TO_PUT_IN.search(line):
        return (_choose(PUT_IN_LEADS, memory, clean) + " "
                + _choose(PUT_IN_ROUTES, memory, clean))
    if A_PRICE_THEY_WILL_PAY.search(line):
        return (_choose(A_PRICE_LEADS, memory, clean) + " "
                + _choose(A_PRICE_ROUTES, memory, clean))
    if GET_READY_FOR.search(line):
        return (_choose(GET_READY_LEADS, memory, clean) + " "
                + _choose(GET_READY_ROUTES, memory, clean))
    if RULES_FOR_THEIR_CASE.search(line):
        return (_choose(RULES_LEADS, memory, clean) + " "
                + _choose(_the_rules_route(line), memory, clean))
    if A_MACHINE_OF_THEIRS.search(line):
        return (_choose(A_MACHINE_LEADS, memory, clean) + " "
                + _choose(A_MACHINE_ROUTES, memory, clean))
    # No kind recognised: the pool's own line stands rather than a generic one put in its place.
    return ""


# A line about this chat itself is the bot's own to answer, whatever the pools made of it. On
# today's main "how long have we been talking" is read as a date on a document - "find the paper
# or page with the reference on it, read what it actually promises" - because "how long" is the
# shape of a date question. That is a reply about a subject the person never raised, and the clock
# reader that answers it properly only ran behind a search hedge, so the misreading kept its turn.
# The gate here says: a line that asks how long this chat has been going, or whether there is a
# limit to it, goes to the bot-about reader first. Nothing else is let through it: the tail is
# anchored, so "how long have we been talking about the deposit" stays a line about the deposit.
_THIS_CHAT_TALK = r"(?:talk|chat|talking|chatting|keep\s+going|keep\s+you\s+here)"
ABOUT_THIS_CHAT = re.compile(
    r"^\W*(?:(?:and|but|so|oh|ok|okay|well|right|sorry|quick|just|question|one\s+question|"
    r"quick\s+question|first\s+question|random\s+question)\W+)*"
    r"(?:"
    r"how\s+(?:long|much\s+time)\s+(?:have|has|did)\s+(?:we|i|you|you\s+and\s+i)\s+been\s+"
    + _THIS_CHAT_TALK +
    r"|how\s+long\s+has\s+this\s+been\s+going\s+on"
    r"|(?:is|are)\s+there\s+(?:a|any)\s+(?:time\s+)?limit(?:\s+(?:to|on)\s+"
    r"(?:(?:how\s+long|the\s+time)\s+)?(?:(?:we|i)\s+can\s+)?(?:"
    + _THIS_CHAT_TALK + r"|this|it|the\s+chat|our\s+chat))?"
    r"|have\s+(?:we|i)\s+got\s+long"
    r")"
    r"(?:\s+(?:with|to|for)\s+(?:you|me|this|now)|\s+so\s+far|\s+now|\s+for\s+long|\s+much)?"
    r"[ ?!.,;]*$",
    re.I,
)


def _asks_about_this_chat(clean):
    """True when the line asks how long this chat has gone on, or whether there is a limit."""
    line = " ".join(str(clean or "").split())
    return bool(line and ABOUT_THIS_CHAT.match(line))

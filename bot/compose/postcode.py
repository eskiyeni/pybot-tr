"""A fact that belongs to the person's address, which only a postcode can answer.

The fallback cannot see where the person lives, but every such fact has one official lookup
that needs nothing else: theyworkforyou for the MP, the MSP, the MS and the MLA, the council
for the ward and the polling station, the bill for the supplier, gov.uk for the flood map, the
council tax band and the EPC, Ofcom for the line, the council for the road, the catchment and
the smoke control area, the heritage list for a listed building, the water company for the
hardness, UKradon for the radon chance, and 105 for a power cut. This module reads the ask and
hands back the honest limit plus that lookup; it never guesses a fact.
"""

import re


# A fact that belongs to the place the person lives: who their MP is, which council area they
# are in, where the polling station is, who supplies the water and the gas, when the road is
# being resurfaced, which school's catchment they are in. The bot cannot see a postcode, so it
# cannot answer any of them - but every one has an official lookup that needs nothing else, and
# "put your postcode in there" is the one concrete thing a friend says. They used to reach the
# search hedge ("that's beyond what I know well... searching for it will turn up better
# sources"), which names neither the limit nor the place to look.
#
# Every pattern needs "my"/"our" or an ask shape that is about the person's own address, so
# "who is the mp for leeds" and "which council runs the bins in manchester" keep their own
# answers. It runs only inside the fallback, so a knowledge entry that answers the line keeps
# the turn.
POSTCODE_LOOKUPS = (
    ("representative", re.compile(
        r"\bwho(?:'s|s| is)?\s+(?:my|our)\s+(?:msp|ms|mla|member\s+of\s+the\s+senedd|"
        r"member\s+of\s+the\s+scottish\s+parliament|member\s+of\s+the\s+northern\s+"
        r"ireland\s+assembly)\b"
        r"|\bwhich\s+(?:msp|ms|mla)\s+(?:represents|covers)\s+"
        r"(?:me|my\s+(?:area|constituency|town|city|street)|our\s+(?:area|constituency|"
        r"town|city|street))\b"
        r"|\bwho\s+represents\s+me\s+in\s+the\s+(?:scottish\s+parliament|senedd|"
        r"northern\s+ireland\s+assembly)\b"),
     ("Posta kodunu göremem, o yüzden bölgenin milletvekilini adlandıramam. e-Devlet'teki "
      "milletvekili sorgulama ilin ve ilçen ile milletvekilini verir, ofis e-postasıyla birlikte.",
      "Burada adresini bilen bir şey yok, o yüzden milletvekilini adlandıramam. e-Devlet'te "
      "milletvekili sorgulamaya ilini gir, milletvekilini ve ofisini verir.")),
    ("assembly", re.compile(
        r"\bwho(?:'s|s| is)?\s+(?:my|our)\s+(?:london\s+)?assembly\s+member\b"
        r"|\bwhich\s+(?:london\s+)?assembly\s+member\s+(?:represents|covers)\s+"
        r"(?:me|my\s+(?:area|constituency|town|city|street)|our\s+(?:area|constituency|"
        r"town|city|street))\b"),
     ("Posta kodunu göremem, o yüzden yerel yönetim temsilcini adlandıramam. Büyükşehirlerde "
      "belediye meclisi sitesi ilçene göre üyeyi listeler; il belediyelerinde belediyenin kendi "
      "sayfası ilini kapsar.",
      "Burada adresini bilen bir şey yok, o yüzden temsilciyi adlandıramam. Belediye meclisi sitesi "
      "üyeleri ilçeye göre listeler, e-Devlet de ilini kapsar.")),
    ("water hardness", re.compile(
        r"^(?:(?:and|but|so|then|ok|okay|please)\s+)*(?:is|how)\s+(?:my|our)\s+water\s+"
        r"(?:hard|soft)\b"
        r"|\bwhat(?:'s|s| is)?\s+(?:my|our)\s+water\s+(?:hardness|like)\b"
        r"|\bhow\s+hard\s+is\s+(?:my|our)\s+water\b"),
     ("Suyunu buradan test edemem. Su idaresinin sitesi posta kodunu alır ve şebekenin sertliğini "
      "verir; rakam istersen bir test çubuğu netleştirir.",
      "Burada suyunu test etmiş bir şey yok. Posta kodunu su idaresinin sitesine gir, şebekenin "
      "sertliğini verir, ya da bir test çubuğu rakamı verir.")),
    ("radon", re.compile(
        r"\b(?:what(?:'s|s| is)?|how\s+(?:high|much)(?:\s+is)?)\s+(?:my|our)\s+radon"
        r"(?:\s+(?:level|risk|reading))?\b"
        r"|\bhow\s+much\s+radon\s+(?:is\s+)?(?:in|at)\s+(?:my|our)\s+"
        r"(?:house|home|area|street|property)\b"
        r"|\bis\s+(?:my|our)\s+(?:house|home|area|street|property)\s+(?:in\s+)?(?:a\s+)?"
        r"radon\s+(?:area|zone)\b"
        r"|\bam\s+i\s+in\s+a\s+radon\s+(?:area|zone)\b"),
     ("Adresini göremem, o yüzden radon seviyesini söyleyemem. AFAD'ın radon haritası posta kodunu "
      "alır ve bölgendeki olasılığı verir; içerideki seviyeyi bilmenin tek yolu ev test kitidir.",
      "Burada adresini bilen bir şey yok. Bölgendeki olasılık için posta kodunu radon haritasına "
      "gir, içerideki seviye için ev test kiti kullan.")),
    ("smoke control", re.compile(
        r"\bam\s+i\s+in\s+a\s+smoke\s+control\s+area\b"
        r"|\bis\s+(?:my|our)\s+(?:house|home|area|street|property)\s+in\s+a\s+"
        r"smoke\s+control\s+area\b"
        r"|\bwhat\s+smoke\s+control\s+area\s+am\s+i\s+in\b"),
     ("Adresini göremem, o yüzden söyleyemem. Belediyenin hava kirliliği/duman kontrolü sayfası "
      "bölgeleri listeler ve bir soba ya da açık ateşin duman çıkarıp çıkaramayacağına karar verir; "
      "çevre sağlığı ekibi sokağını teyit eder.",
      "Burada sokağını bilen bir şey yok. Belediyenin duman kontrolü sayfası bölgeleri listeler ve "
      "bir sobanın ya da açık ateşin duman çıkarıp çıkaramayacağını söyler; çevre sağlığı teyit "
      "eder.")),
    ("power cut", re.compile(
        r"\bwho\s+(?:do|should|can)\s+i\s+(?:call|ring|phone|contact)\s+"
        r"(?:about|during|in)\s+a\s+power\s+(?:cut|outage)\b"
        r"|\bwho\s+(?:do|should|can)\s+i\s+(?:call|ring|phone)\s+(?:when|if)\s+"
        r"(?:the\s+)?(?:power|electricity)\s+(?:goes|is)\s+(?:out|off)\b"
        r"|\b(?:who|which\s+number)\s+(?:do\s+i\s+)?(?:call|ring)\s+for\s+a\s+"
        r"power\s+cut\b"
        r"|\bhow\s+(?:do|can|should)\s+i\s+(?:report|log|tell\s+(?:someone|them)\s+about)\s+"
        r"(?:a\s+)?power\s+(?:cut|outage)\b"
        r"|\bwho\s+(?:do|should|can)\s+i\s+(?:tell|report\s+(?:it\s+)?to)\s+"
        r"(?:about\s+)?(?:a\s+)?power\s+(?:cut|outage)\b"),
     ("Adresini göremem, o yüzden elektrik dağıtım şirketini adlandıramam. 186'yı ara — ücretsizdir "
      "ve posta kodunu kapsayan şirkete bağlar — ya da posta kodu haritasını kullan. Bir hat "
      "düşmüşse uzak dur ve 186'yı ara.",
      "Burada posta kodunu bilen bir şey yok. 186'yı ücretsiz ara, bölgendeki dağıtım şirketine "
      "bağlar, ya da posta kodu haritasını kullan; düşmüş bir hat uzak durmayı ve o aramayı "
      "gerektirir.")),
    ("mp", re.compile(
        r"\b(?:who(?:'s|s| is)?|what(?:'s|s| is)?|which)\s+(?:my|our)\s+(?:local\s+)?"
        r"(?:mp|member\s+of\s+parliament|constituency)\b"
        r"|\bwho(?:'s|s| is)?\s+(?:the\s+)?mp\s+for\s+(?:my|our)\s+"
        r"(?:area|constituency|town|city|street|road|ward|postcode|address)\b"
        r"|\b(?:which|what)\s+constituency\s+(?:am\s+i|do\s+i\s+live)\b"
        r"|\b(?:which|what)\s+constituency\s+(?:is|are)\s+(?:my|our)\b"
        r"|\b(?:which|what)\s+mp\s+(?:represents|covers)\s+(?:me|my\s+(?:area|constituency|"
        r"ward|town|city|street)|our\s+(?:area|constituency|ward|town|city|street))\b"
        r"|\bwho\s+represents\s+(?:me|my\s+(?:area|constituency|ward|town|city|street)|"
        r"our\s+(?:area|constituency|ward|town|city|street))\b"),
     ("Posta kodunu buradan göremem. e-Devlet'te milletvekili sorgulamaya gir, milletvekilini ve "
      "seçim çevresini, ofis e-postasıyla birlikte verir.",
      "Burada adresini bilen bir şey yok, o yüzden milletvekilini adlandıramam. e-Devlet "
      "milletvekili sorgulaması ilini alır ve milletvekilini ve il ofisini verir.")),
    ("councillor", re.compile(
        r"\b(?:who(?:'s|s| is)?|which)\s+(?:my|our)\s+(?:local\s+)?councill?or\b"
        r"|\b(?:which|what)\s+ward\s+(?:am|do)\s+i\b"
        r"|\bhow\s+(?:do|can)\s+i\s+(?:find|contact)\s+(?:my|our|the)\s+(?:local\s+)?councill?or\b"
        r"|\b(?:which|what)\s+councill?or\s+(?:represents|covers)\s+(?:me|this|my\s+(?:area|"
        r"ward|street|road|town|city)|our\s+(?:area|ward|street|road|town|city))\b"
        r"|\bwho\s+is\s+the\s+councill?or\s+for\s+(?:my\s+(?:area|ward|street|road|town|"
        r"city)|our\s+(?:area|ward|street|road|town|city)|this\s+(?:area|ward|street|road))\b"),
     ("Hangi mahallede olduğunu göremem. Belediyenin sitesi posta kodunu alır ve "
      "muhtarlarını/meclis üyelerini adlandırır, e-Devlet de tek adımda aynısını yapar.",
      "Burada mahalleni bilen bir şey yok, kusura bakma. Belediyenin kendi sitesi ya da e-Devlet "
      "posta kodunu alır ve ona ait temsilcileri verir.")),
    ("poll card", re.compile(
        r"\bwhere(?:'s|s| is)?\s+(?:my|our)\s+poll(?:ing)?\s+card\b"
        r"|\bmy\s+poll(?:ing)?\s+card\b[^.!?]{0,24}"
        r"\b(?:hasn'?t|hasnt|has\s+not|didn'?t|didnt|never)\b"
        r"|\b(?:i|we)\s+(?:have\s?n'?t|havent|haven'?t|did\s?n'?t|didnt)\s+"
        r"(?:had|got|received)\b[^.!?]{0,24}\bpoll(?:ing)?\s+card\b"
        r"|\bwhen\s+(?:will|does|is)\s+(?:my|our)\s+poll(?:ing)?\s+card\b"),
     ("Seçmen kartı oylamadan birkaç hafta önce postalanır ve onsuz da oy verebilirsin. Gelmediyse "
      "belediyenin seçim işleri kayıtlı olduğunu teyit edebilir ve nereye gideceğini söyler.",
      "Burada postana bakabilecek bir şey yok. Sandıkta kart gerekmiyor, o yüzden kaydını ve sandık "
      "yerini kontrol etmek için belediyenin seçim hattını ara.")),
    ("polling", re.compile(
        r"\bwhere\s+(?:do|can|should|will)\s+i\s+(?:go\s+to\s+)?vote\b"
        r"|\bwhere(?:'s|s| is)?\s+(?:my|our)\s+polling\s+(?:station|place)\b"
        r"|\b(?:which|what)\s+polling\s+(?:station|place)\s+"
        r"(?:is\s+mine|do\s+i\s+(?:use|go\s+to))\b"
        r"|\b(?:which|what)\s+polling\s+district\s+(?:am|do)\s+i\b"
        r"|\b(?:which|what)(?:'s|s| is)?\s+(?:my|our)\s+polling\s+district\b"
        r"|\bhow\s+(?:do|can)\s+i\s+find\s+(?:out\s+)?(?:my|our)\s+polling\s+(?:station|place)\b"
        r"|\bhow\s+(?:do|can)\s+i\s+find\s+(?:out\s+)?where\s+(?:to|i)\s+vote\b"),
     ("Sandık yerini buradan sorgulayamam. Belediyenin seçim sayfası posta kodunu alır ve sandığı "
      "ve saatlerini verir, kapına gelen seçmen kartında da yazar.",
      "Burada adresini bilen bir şey yok. Belediyenin \"nerede oy veririm\" sayfası posta kodunu "
      "alır; gönderdikleri seçmen kartında da sandık yazılıdır.")),
    ("council area", re.compile(
        r"\b(?:which|what)\s+(?:council|local\s+authority)\s+(?:am|do)\s+i\b"
        r"|\b(?:which|what)\s+council\s+area\s+(?:am|do)\s+i\b"
        r"|\bwhich\s+local\s+authority\s+(?:covers|is)\s+(?:my|our|this)\b"
        r"|\b(?:what(?:'s|s| is)?|who(?:'s|s| is))\s+(?:my|our)\s+(?:local\s+)?"
        r"(?:council|local\s+authority)\s*$"
        r"|\bwhich\s+(?:council|local\s+authority)\s+(?:is|does)\s+(?:mine|my|our)\b"),
     ("Hangi belediye sınırında olduğunu buradan söyleyemem. e-Devlet'in \"belediyeni bul\" hizmeti "
      "posta kodunu alır ve belediyeyi telefonu ve web sitesiyle verir.",
      "Burada nerede yaşadığını bilen bir şey yok. e-Devlet'te \"belediyeni bul\" posta kodunu alır "
      "ve adlandırır.")),
    ("water", re.compile(
        r"\bwho\s+(?:is|provides|supplies|are)\s+(?:my|our)\s+(?:water|water\s+company|water\s+supplier)\b"
        r"|\bwho(?:'s|s)\s+(?:my|our)\s+water\b"
        r"|\b(?:which|what)\s+water\s+(?:company|supplier|provider)\s+(?:am|do)\s+i\b"
        r"|\bwhat(?:'s|s| is)?\s+(?:my|our)\s+water\s+(?:supplier|company|provider)\b"
        r"|\b(?:which|what)\s+water\s+(?:company|supplier|provider)\s+"
        r"(?:supplies|serves|covers)\s+(?:my|our)\b"
        # "how do i find out my water supplier" names no who and no which, so nothing read it.
        r"|\bhow\s+(?:do|can)\s+i\s+(?:find|check|know)\s+(?:out\s+)?(?:my|our)\s+"
        r"water\s+(?:supplier|company|provider)\b"),
     ("Posta kodunu göremem, o yüzden su idaresini adlandıramam. Son bir su faturası en üstte adını "
      "yazar; yeni taşındıysan emlakçı ya da önceki sahip bilir.",
      "Burada bakacak bir şey yok, kusura bakma. Su faturasında ya da onlardan gelen herhangi bir "
      "mektupta şirket adı yazılıdır.")),
    ("energy", re.compile(
        r"\bwho\s+(?:is|provides|supplies|are)\s+(?:my|our)\s+(?:energy|gas|electric|electricity)"
        r"(?:\s+(?:supplier|company|provider))?\b"
        r"|\bwho(?:'s|s)\s+(?:my|our)\s+(?:energy|gas|electric|electricity)\b"
        r"|\b(?:which|what)\s+(?:energy|gas|electricity)\s+(?:supplier|company|provider)\s+"
        r"(?:am|do)\s+i\b"
        r"|\bwhat(?:'s|s| is)?\s+(?:my|our)\s+(?:energy|gas|electricity)\s+"
        r"(?:supplier|company|provider)\b"
        r"|\b(?:which|what)\s+(?:energy|gas|electricity)\s+(?:company|supplier|provider)\s+"
        r"(?:supplies|serves|covers)\s+(?:my|our)\b"
        # The finding form, as with water: "how do i find out my energy supplier".
        r"|\bhow\s+(?:do|can)\s+i\s+(?:find|check|know)\s+(?:out\s+)?(?:my|our)\s+"
        r"(?:energy|gas|electricity)\s+(?:supplier|company|provider)\b"),
     ("Sayacını ya da faturalarını göremem. Son bir fatura tedarikçiyi adlandırır, tedarikçinin "
      "uygulaması da; yeni taşındıysan emlakçı ya da önceki oturanın son faturası söyler.",
      "Burada senin bakılacak bir şeyin yok, o yüzden sana kimin hizmet verdiğini söyleyemem. Ad, "
      "son bir faturada ya da tedarikçinin uygulamasındadır.")),
    ("flood risk", re.compile(
        r"\b(?:is|are|does|do|am|will|would)\b[^.!?]{0,50}\bflood(?:ing|s)?\b"
        r"[^.!?]{0,30}\b(?:my|our)\s+(?:house|home|area|street|road|property|postcode|"
        r"address|neighbourhood|neighborhood|garden|flat|village|town|business)\b"
        r"|\b(?:my|our)\s+(?:house|home|area|street|road|property|postcode|address|"
        r"neighbourhood|neighborhood)\b[^.!?]{0,40}\bflood(?:ing|s)?\b"
        r"|\bam\s+i\s+in\s+a\s+flood\s+(?:zone|area|risk)\b"),
     ("Adresini göremem, o yüzden sel haritasını okuyamam. e-Devlet'in sel riski sayfası posta "
      "kodunu alır ve bölge için nehir, deniz ve yüzey suyu riskini, varsa uyarılarla gösterir.",
      "Burada nerede yaşadığını bilen bir şey yok. Posta kodunu e-Devlet'teki sel riski kontrolüne "
      "gir, bölgenin riskini verir; AFAD'ın uyarıları güncel olanı gösterir.")),
    ("broadband", re.compile(
        r"\b(?:what|which)\s+broadband\s+(?:can\s+i\s+get|is\s+available|"
        r"(?:packages?|providers?)\s+(?:are\s+)?available)\b"
        r"|\bbroadband\s+(?:at|on|in)\s+(?:my|our)\s+"
        r"(?:address|street|road|area|house|home|flat)\b"
        r"|\bhow\s+fast\s+is\s+(?:the\s+)?broadband\s+(?:at|on|in)\s+(?:my|our)\b"
        r"|\b(?:is|are)\s+(?:there\s+)?(?:fast\s+|fibre\s+|full\s+fibre\s+)?broadband\s+"
        r"(?:at|on|in)\s+(?:my|our)\b"),
     ("Hattını buradan göremem. BTK'nın altyapı sorgulaması posta kodunu alır ve o adreste mevcut "
      "hızları ve sağlayıcıları gösterir.",
      "Burada adresini bilen bir şey yok. BTK altyapı sorgulaması posta kodunu alır ve oradaki "
      "interneti listeler, sağlayıcının kendi sorgulaması da teyit eder.")),
    ("mobile coverage", re.compile(
        r"\b(?:which|what)\s+(?:mobile\s+)?network\s+(?:has|gives|gets)\s+(?:the\s+)?"
        r"(?:best|good|strongest|better)\s+(?:signal|coverage|reception)\b"
        r"|\b(?:which|what)\s+(?:mobile\s+)?network\s+(?:is|works)\s+best\s+"
        r"(?:where\s+i\s+live|(?:at|in|around|near)\s+(?:my|our|here))\b"
        r"|\b(?:what|which)\s+(?:mobile\s+)?(?:signal|coverage|reception)\s+"
        r"(?:do|can|will)\s+i\s+get\s+(?:at|in|on|around|near)\s+(?:my|our)\b"
        r"|\bcan\s+i\s+get\s+(?:a\s+)?(?:mobile\s+)?(?:signal|coverage|reception)\s+"
        r"(?:at|in|on|around|near)\s+(?:my|our)\b"
        r"|\b(?:is|are)\s+there\s+(?:good\s+|any\s+|decent\s+|strong\s+)?(?:mobile\s+)?"
        r"(?:signal|coverage|reception)\s+(?:at|in|on|around|near)\s+(?:my|our)\b"
        r"|\bhow\s+(?:good|strong)\s+is\s+(?:the\s+)?(?:mobile\s+)?"
        r"(?:signal|coverage|reception)\s+(?:at|in|on|around|near)\s+(?:my|our)\b"),
     ("Sokağını göremem, o yüzden orada hangi şebekenin en iyi olduğunu söyleyemem. BTK'nın kapsama "
      "sorgulaması posta kodunu alır ve şebekeleri içeride ve dışarıda karşılaştırır; her şebekenin "
      "kendi haritası da sinyali için aynısını yapar.",
      "Burada adresini bilen bir şey yok. BTK kapsama sorgulaması posta kodunu alır ve her "
      "şebekenin içeride ve dışarıda verdiği sinyali gösterir, şebekelerin kendi haritaları da "
      "aynısını yapar.")),
    ("bin day", re.compile(
        r"\b(?:when|what\s+day|which\s+day)\s+(?:is|are|will|do|does)\s+(?:my|our)\s+"
        r"(?:bins?|rubbish|recycling|waste|refuse|garden\s+waste)\b[^.!?]{0,24}"
        r"\b(?:collected|collection|emptied|out|due|picked\s+up)\b"
        r"|\b(?:when|what\s+day|which\s+day)\s+(?:do|does|will)\s+"
        r"(?:they|the\s+council|my\s+council)\s+(?:collect|empty|pick\s+up)\s+"
        r"(?:my|our)\s+(?:bins?|rubbish|recycling|waste|refuse)\b"
        r"|\b(?:what|which)\s+(?:is|are)\s+(?:my|our)\s+"
        r"(?:bin|rubbish|recycling|waste|refuse)\s+(?:collection\s+)?(?:day|days|schedule)\b"
        r"|\bwhen(?:'s|s| is)\s+(?:my|our)\s+bin\s+day\b"
        r"|\b(?:what|which)\s+day\s+(?:are|do)\s+(?:my|our)\s+bins?\s+"
        r"(?:go\s+out|get\s+collected|get\s+emptied|get\s+picked\s+up)\b"
        r"|\b(?:what|which)\s+bin\s+day\s+is\s+it\b"
        # The how-to form people type: "how do i find my bin day". The card above reads the
        # day words but not the finding, so the line reached the search hedge.
        r"|\bhow\s+(?:do|can)\s+i\s+(?:find|check|see)\s+(?:out\s+)?(?:my|our)\s+"
        r"(?:bin|rubbish|recycling|waste)\s+(?:day|collection\s+day|schedule)\b"),
     ("Sokağını göremem, o yüzden çöp gününü veremem. Belediyenin çöp sayfası posta kodunu alır ve "
      "adresinin gününü, resmî tatilde varsa değişiklikle gösterir.",
      "Burada adresini bilen bir şey yok. Belediyenin çöp günü sayfası posta kodunu alır ve günü ve "
      "resmî tatil değişikliklerini verir; konteynerin üstünde de genelde bir etiket vardır.")),
    ("epc", re.compile(
        r"\bwhat(?:'s|s| is)?\s+(?:my|our)\s+(?:epc|energy\s+performance\s+certificate)"
        r"(?:\s+(?:rating|score|band))?\b"
        r"|\bwhat\s+epc\s+(?:rating\s+|band\s+)?(?:does|has|is)\s+(?:my|our)\s+"
        r"(?:house|home|flat|property|building)\b"
        r"|\b(?:which|what)\s+epc\s+(?:rating|band)\s+(?:is|does)\s+(?:my|our)\b"
        r"|\b(?:what|which)\s+is\s+the\s+epc\s+(?:rating|band)\s+of\s+(?:my|our)\s+"
        r"(?:house|home|flat|property|building)\b"),
     ("Adresini göremem, o yüzden enerji kimlik belgeni okuyamam. e-Devlet'teki enerji kimlik "
      "belgesi sorgulaması posta kodu ve adresi alır ve sınıfı ve belgeyi gösterir; satıcıda ya da "
      "emlakçıda da olmalı.",
      "Burada adresini bilen bir şey yok. e-Devlet'te enerji kimlik belgesi sorgulaması posta kodu "
      "ve adresi alır ve sınıfı verir, bir kopyası da genelde satıcının ya da emlakçının "
      "dosyasındadır.")),
    ("listed", re.compile(
        r"\bis\s+(?:my|our)\s+(?:house|home|building|flat|property|cottage|pub|shop|church)"
        r"\b[^.!?]{0,30}\b(?:a\s+)?listed\s+building\b"
        r"|\bis\s+(?:my|our)\s+(?:house|home|building|flat|property|cottage|pub|shop|church)"
        r"\b[^.!?]{0,30}\bgrade\s+(?:i|ii|2)\s+listed\b"
        r"|\bam\s+i\s+in\s+a\s+conservation\s+area\b"
        r"|\bis\s+(?:my|our)\s+(?:house|home|building|flat|property|street|road|area)"
        r"\b[^.!?]{0,30}\bin\s+a\s+conservation\s+area\b"),
     ("Adresini göremem, o yüzden koruma altında olup olmadığını söyleyemem. Kültür varlıkları "
      "listesi adresi alır, belediyenin koruma alanı haritası da sokağın korunup korunmadığını "
      "gösterir.",
      "Burada binanı bilen bir şey yok. Kültür varlıkları listesi adrese göre aranır, belediyenin "
      "koruma haritası çevredeki sokakları kapsar.")),
    ("roads", re.compile(
        r"\b(?:is|are|will|when\s+(?:is|are|will))\s+(?:my|our)\s+(?:road|street)\b"
        r"[^.!?]{0,30}\b(?:resurfac\w*|roadworks|closed|closure|dug\s+up|tarmac\w*)\b"
        r"|\b(?:my|our|the)\s+(?:road|street)\b[^.!?]{0,30}"
        r"\b(?:resurfac\w*|roadworks|dug\s+up|tarmac\w*)\b"
        r"|\bwhen\s+(?:is|are|will)\s+(?:my|our)\s+(?:road|street)\s+(?:being\s+)?"
        r"(?:resurfaced|closed|done|fixed)\b"
        # Told, not asked: "theres roadworks at the end of our street", "resurfacing on our
        # street this week". The works word comes before the road, which the patterns above
        # only had the other way round, so the line reached the stock nod.
        r"|\b(?:roadworks|road\s+works|resurfac\w*|dug\s+up|tarmac\w*|closed\s+off)\b"
        r"[^.!?]{0,40}\b(?:my|our|the)\s+(?:road|street)\b"
        # "my road is closed" was read as a small thing done in a day ("Good to hear. What was
        # the best bit?"), which is the wrong way round for a complaint about a closed road.
        r"|(?:^|[.!,;:]|\b(?:and|but|so|now)\b)\s*(?:my|our|the)\s+(?:road|street)\s+"
        r"(?:is|was|will\s+be)\s+(?:closed|shut)\b"),
     ("Sokağını buradan göremem. Belediyenin yol çalışmaları haritası posta kodunu alır ve "
      "planlanan asfaltlama ve kapanışları yol adıyla gösterir.",
      "Burada yolunun programına dair bir şey yok. Belediyenin yol çalışmaları ya da fen işleri "
      "sayfası, posta kodu ya da sokakla arandığında planlananı söyler.")),
    ("clean air zone", re.compile(
        r"\b(?:is|are)\s+(?:my|our)\s+(?:car|van|vehicle|truck|lorry|motorbike|bike)\b"
        r"[^.!?]{0,40}\b(?:ulez|lez|caz|clean\s+air\s+zone|low\s+emission\s+zone)\b"
        r"|\b(?:is|are)\s+(?:my|our)\s+(?:area|street|road|postcode|address|house|home|flat)\s+"
        r"(?:(?:in|inside)\s+)?(?:a|an|the)\s*"
        r"(?:ulez|lez|caz|clean\s+air\s+zone|low\s+emission\s+zone)\b"
        r"|\b(?:do|will)\s+i\s+(?:have\s+to\s+|need\s+to\s+)?(?:pay|get\s+charged|"
        r"be\s+charged)\s+(?:for\s+)?(?:the\s+)?"
        r"(?:ulez|lez|caz|clean\s+air\s+zone|low\s+emission\s+zone)\b"
        r"|\b(?:am|are)\s+(?:i|we)\s+(?:in|inside)\s+(?:a|the)\s+"
        r"(?:ulez|lez|caz|clean\s+air\s+zone|low\s+emission\s+zone)\b"
        r"|\b(?:which|what)\s+(?:ulez|lez|caz|clean\s+air\s+zone|low\s+emission\s+zone)\s+"
        r"(?:am\s+i|is\s+my|are\s+we|do\s+i)\b"),
     ("Arabanı ya da adresini göremem, o yüzden bir ücret uygulanıp uygulanmadığını söyleyemem. "
      "e-Devlet'teki çevre bölgesi/emisyon sorgulaması plakayı ve posta kodunu alır ve ücret ödenip "
      "ödenmeyeceğini söyler; İstanbul'da belediyenin kendi sorgulaması da aynısını yapar.",
      "Burada aracını ya da sokağını bilen bir şey yok. e-Devlet'te emisyon/çevre bölgesi "
      "sorgulaması plakayı ve posta kodunu alır ve ücret ödenip ödenmeyeceğini söyler; belediyenin "
      "kendi sorgulaması şehir merkezini kapsar.")),
    ("council tax band", re.compile(
        r"\bwhat(?:'s|s| is)?\s+(?:my|our)\s+council\s+tax\s+band\b"
        r"|\bwhich\s+council\s+tax\s+band\s+(?:am\s+i|is\s+my|are\s+we|do\s+i)\b"
        r"|\bwhat\s+band\s+(?:is|are)\s+(?:my|our)\s+council\s+tax\b"
        r"|\bhow\s+(?:do|can)\s+i\s+(?:find\s+out|check|look\s+up)\s+(?:my|our)\s+"
        r"council\s+tax\s+band\b"),
     ("Vergi sınıfını buradan sorgulayamam. Tapu ve belediye kayıtları posta kodu ve adresi alır ve "
      "emlak vergisi sınıfını verir; faturanda da yazılıdır.",
      "Burada adresini bilen bir şey yok. e-Devlet'te emlak vergisi sorgulaması posta kodu ve "
      "adresi alır, sınıf da faturada basılıdır.")),
    ("school catchment", re.compile(
        r"\b(?:which|what)\s+school\s+(?:am\s+i|is\s+my\s+(?:child|son|daughter|kid)|will\s+my\s+"
        r"(?:child|son|daughter|kid))\b[^.!?]*\bcatchment\b"
        r"|\b(?:which|what)\s+school\s+catchment\b"
        r"|\b(?:my|our)\s+catchment\s+school\b"
        r"|\bwhat\s+catchment\s+(?:school|area)\b"
        r"|\b(?:which|what)\s+catchment\s+area\b"),
     ("Posta kodunu göremem, o yüzden hangi kayıt bölgesinde olduğunu söyleyemem. Belediyenin okul "
      "kayıt sayfası posta kodunu alır ve bölge okulunu ve son yerleşen mesafeyi gösterir.",
      "Burada adresini bilen bir şey yok. Belediyenin kayıt sitesinde posta kodu sorgulaması ve her "
      "okulun kayıt bölgesi ve son yerleşen mesafe var.")),
    ("school term dates", re.compile(
        r"\b(?:when|what\s+date)\s+(?:does|do|is|are|will)\s+(?:my|our)\s+"
        r"(?:child|son|daughter|kid|children|kids)(?:'s|s')?\s+school\s+"
        r"(?:break\s+up|finish|go\s+back|return|close|be\s+off)\b"
        r"|\b(?:when|what\s+date)\s+(?:does|do|is|are|will)\s+(?:my|our)\s+school\s+"
        r"(?:break\s+up|finish|go\s+back|return|close|be\s+off)\b"
        r"|\b(?:when|what)\s+(?:are|is)\s+(?:my|our)\s+(?:school\s+)?"
        r"(?:term\s+dates|half[\s-]?term|summer\s+holidays|christmas\s+holidays|"
        r"easter\s+holidays|school\s+holidays)\b"
        r"|\b(?:when|what)\s+(?:are|is)\s+the\s+(?:school\s+)?"
        r"(?:term\s+dates|school\s+holidays)\s+for\s+(?:my|our)\b"
        r"|\b(?:when|what\s+date)\s+(?:does|do|is|are|will)\s+(?:my|our)\s+"
        r"(?:child|son|daughter|kid|children|kids)\s+(?:school\s+)?"
        r"(?:break\s+up|finish|go\s+back|return|be\s+off)\s+(?:school\s+)?"
        r"(?:for|from|to)\s+(?:school|summer|christmas|easter|half[\s-]?term)\b"
        r"|\b(?:where|how)\s+(?:can|do)\s+i\s+find\s+(?:my|our)\s+"
        r"(?:\w+(?:'s|s')?\s+){0,3}(?:term\s+dates|school\s+holidays)\b"),
     ("Okulunun takvimini göremem. Belediyenin okul dönem tarihleri sayfası kendi okullarını "
      "kapsar, okulun kendi sitesi ya da bülteni de okuldan okula değişen seminer günlerini verir.",
      "Burada okulunun takvimi yok. Belediye kendi okulları için dönem tarihlerini listeler, okul "
      "idaresi de belediye listesinde olmayan seminer günlerini verir.")),
)


# A how-to about the same noun asks for action, not identity: "how do i switch my energy
# supplier" and "how do i change my water company" want the switching steps, and the line about
# a bill names the wrong thing. "where do i vote" and "who is my mp" are identity asks and keep
# the lookup.
POSTCODE_NOT = re.compile(
    r"\b(?:help\s+me|advice|any\s+tips|switch(?:ing)?|chang(?:e|ing)|compar(?:e|ing)|"
    r"save\s+on|cut\s+(?:down|back|costs|bills|use|my|our|the|your)|reduce)\b")


def a_postcode_lookup(clean):
    """The honest line for a fact that only the person's postcode can answer, or None."""
    if POSTCODE_NOT.search(clean):
        return None
    for _name, pattern, options in POSTCODE_LOOKUPS:
        if pattern.search(clean):
            return options
    return None

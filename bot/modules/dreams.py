"""A dream is a scene, and the line about it is answered as one.

    i dreamt my dad died           ->  not a condolence: a dream about someone dying is common
    i had a dream my house was on
      fire                         ->  not "ugh, that's a lot to carry"
    i dreamed i was drowning       ->  not "then something has to come off the list"
    i keep dreaming my teeth fall
      out                          ->  not the answer for a six year old's milk teeth

Every one of those was answered on main by a reader that took the scene for an event: the loss
composer offered sympathy for a death that had not happened, the teeth entry explained a child's
milk teeth, and the overwhelm reply told a dreamer to shorten their to-do list. The words are the
same either way, so the only thing that separates them is the frame: `dreamt`, `dreamed`, `i had
a dream`, `i keep dreaming`.

The frame is what this module reads, and it reads it the way the sentence is built - the dream
verb has to come *before* the scene it is about. "my dad died and i dreamt about him last night"
is a real death with a dream after it and belongs to `bot/compose/loss.py`; "i dreamt my dad
died" is the dream and belongs here. A line with no first person in the frame ("why do we
dream", "what do dreams mean") is not this module's question either: those are the science and
sleep entries, and they answer them well.

Above the knowledge base (0) and above `loss` (2000) and `grief` (2100), because those two read
the scene as an event and offer sympathy for it, and below the memory store (7000) and the safety
band (9000), whose turns these are not.
"""
import re

from ..memory import dream as _dream

PRIORITY = 3000

# A death in the dream. Read from the scene that follows the frame, not from the whole line.
SOMEONE_DIED = re.compile(
    r"\b(?:died|dying|dead|death|passed (?:away|on)|killed|funeral|buried|gone|"
    r"run over|put (?:him|her|it|them) (?:down|to sleep)|euthanis\w*|euthaniz\w*)\b")
A_FIRE = re.compile(
    r"\b(?:fire|burning|burnt|burned|flames|smoke|flood|flooded|collapsed|crashing down)\b")
# The house broken into is not the house on fire: "i dreamt my house got robbed" was answered with
# "A fire in a dream usually reads as worry about the place", which is a whole different scene.
A_BREAK_IN = re.compile(r"\b(?:robbed|robbery|burglar|burglars|burgled|intruder|break(?:ing)? in|"
                        r"broke in|broken into|house was broken)\b")
# Chased, drowning, falling: the dreams a bad week makes. "late for" and "an exam" were in this
# group and put a stress line about being late for work into the chase pool, which says "being
# chased, drowning or falling" to somebody who was none of those.
CHASED_OR_FALLING = re.compile(
    r"\b(?:drown\w*|falling|fell|chased|chasing|running away|trapped|stuck|suffocat\w*|"
    r"strangled|being held|can(?:no|')?t move|paralys\w*|crash\w*|accident|"
    r"hit by a (?:car|bus|truck|train)|run over)\b")
# A dream of being ill is the one that frightens people most the next morning, because it names a
# disease: it is a fear, and nothing about the body is being said.
ILL_IN_THE_DREAM = re.compile(
    r"\b(?:cancer|tumou?r|stroke|heart attack|dementia|alzheimers|aids|hiv|"
    r"diagnos\w*|ill|dying of|got (?:sick|ill)|terminal)\b")
# The good ones. A flying dream or a dream about somebody loved is not a warning, and the plain
# line reads the warmth out of it.
A_GOOD_ONE = re.compile(
    r"\b(?:fly|flies|flying|flew|float\w*|won|lotto|lottery|holiday|beach|love\w*|kiss\w*|"
    r"my (?:nan|gran|grandma|grandad|mum|dad|dog|cat) (?:was|gave|said|came)|"
    r"laughing|happy|best day|pregnant)\b")
# Dying in your own dream is its own scene, and it is the commonest of the frightening ones.
DIED_MYSELF = re.compile(
    r"\bi\s+(?:was\s+)?(?:died|dead|dying|killed|drowned|buried|hanging|hung|"
    r"overdos\w*|killed myself|hurt myself|took my own life)\b|\bmy own (?:death|funeral)\b"
    r"|\b(?:suicide|overdose)\b")
# Being attacked, or somebody in the house: the dream that follows a day that felt unsafe.
ATTACKED = re.compile(
    r"\b(?:attacking|attacked|attacks me|hurting me|hurt me|beating me|beat me|"
    r"strangling me|stabbed|stabbing|shot|shooting|raped|raping|grabbed me|"
    r"somebody in (?:my|the) (?:house|room)|someone in (?:my|the) (?:house|room)|"
    r"broke into|breaking in|burglar|intruder|following me|chasing me)\b")
TEETH = re.compile(r"\b(?:teeth|tooth|molar|gums)\b")
AN_EX = re.compile(r"\b(?:ex|ex-boyfriend|ex-girlfriend|ex-husband|ex-wife|my ex)\b")
A_BABY = re.compile(r"\b(?:baby|babies|newborn|toddler|pregnant|infant)\b")
# A child or a partner hurt in a dream is the worry dream everybody has, and it is not about
# broken nights: "i dreamt my son got hit by a car" was told that fragmented sleep makes dreams
# vivid, which answers a line about a baby and nothing about the child in this one.
PEOPLE_HURT = re.compile(
    r"\b(?:my (?:son|daughter|boy|girl|child|kid|children|mum|mom|mother|dad|father|"
    r"partner|husband|wife|brother|sister|nan|gran|grandma|grandad|friend|niece|nephew)\b)")

# The scenes people bring most, and what is actually useful to say about each. The first
# sentence names the dream and takes the alarm out of it, the second gives the one thing worth
# knowing, and no reply ends with a question - a dream is told, not asked about.
DEATH_LINES = (
    "Birinin öldüğünü görmek rüyaların en yaygınlarından biridir ve o kişiyle ilgili bir işaret "
    "değildir: genelde aklında olduğunda ya da aranızda bir şey değişirken ortaya çıkar. Bu sabah o "
    "kişi hayatta ve her zamanki gibi, güvenilecek kısım o.",
    "O rüya bir işaret değil, kafanın o kişiyle uğraşmasıdır: ölüm rüyası görenlerin çoğu, kişinin "
    "aklında olduğunu ya da onunla bir şeyin değiştiğini söyler. Rüyadaki hiçbir şey o kişiyle "
    "ilgili bir uyarı değil.",
)
BREAK_IN_LINES = (
    "Rüyada eve girilmesi, evde güvende olma endişesidir, birinin gelmekte olduğu uyarısı değil: "
    "daire, para ya da kapı aklında olduğu haftalarda ortaya çıkar. Kilidi gün ışığında kontrol et "
    "ve orada bırak.",
    "Hırsızlık rüyası, kafanın kendini sıkışmış hissetmekle yaptığı şeydir ve en yaygın rüyalardan "
    "biridir. İçinde olacak bir şey yok — kapı dün gece kilitlediğin aynı kapı.",
    "O rüya hırsızlarla değil güvenle ilgili: korkunun ardından gelen gecelerde sık görülür. "
    "Genelde işe yarayan sıkıcı ve pratik şeydir — zaman ayarlı bir ışık, kapıya bir sürgü — rüyayı "
    "tekrar tekrar düşünmek değil.",
)
FIRE_LINES = (
    "Rüyada yangın genelde ateşle değil o yerle ilgili endişe olarak okunur — bir fatura, bir "
    "tamir, göz kulak olamadığın bir şey. Genelde kendiliğinden solar; aynısı sürekli geri "
    "geliyorsa sabah yaz.",
    "Evin yandığını görmek bir stres rüyasıdır ve arkasındaki şey genelde tehlike değil pratik bir "
    "kaygıdır — para, iş, birini bekleyen bir tamir. Bu yüzden evde yapılması gereken bir şey yok.",
)
CHASE_LINES = (
    "Kovalanmak, boğulmak ya da düşmek standart stres rüyasıdır ve genelde bir şeyin elinde "
    "olmadığı bir dönemin ardından gelir. Daha serin bir oda, daha az alkol ve yatmadan önce "
    "ekrandan yarım saat uzaklaşmak kenarını çoğunlukla alır.",
    "Yoğun bir haftanın uykudaki şekli bu — kontrolden çıkmış, ayağı yerde yok, geç kalmış. Rüya "
    "haftayı izler, tersi değil, o yüzden hafta hafifleyince o da hafifler.",
)
TEETH_LINES = (
    "Dişlerinin döküldüğünü görmek en çok bildirilen rüyalardan biridir ve dişlerinle ilgili "
    "değildir: genelde nasıl göründüğüne dair bir kaygı dönemi ya da kontrol edemediğin bir "
    "değişimle beraber gider. O bitince durur.",
    "O rüya dişlerle değil görülmekle ilgili — en yaygınlardan biri ve biri seni yargılarken ya da "
    "bir değişim gelirken o haftalarda toplanır. Diş hekimine gerek yok.",
)
EX_LINES = (
    "Eski bir sevgiliyi görmek onu geri istediğin anlamına gelmez: kafan yarım kalmış ne varsa onu "
    "çıkarır ve genelde şu anki hayatında oturmamış bir şey varken yüzeye çıkar. Onunla ilgili "
    "olduğundan çok bu haftayla ilgili bir şey söyler.",
    "Rüyada eski bir sevgili genelde bir istek değil yarım kalmış bir iştir — beyin, şu an "
    "çözülmemiş bir şey varken eski bir yüze uzanır. Yapılacak bir şey yok.",
)
BABY_LINES = (
    "Bebeğin zarar gördüğü bir rüyadan uyanmak berbattır ve bölük uykuda çok yaygındır, içinde "
    "uyarı olan bir şey yok. O rüyaları bu kadar canlı ve bu kadar zor silinen yapan, her iki "
    "saatte bir uyanmaktır.",
    "O, herhangi bir tehlikeden değil yorgunluktan gelir: bölük geceler korkutucu rüyaları çok daha "
    "olası yapar. Geceler uzadıkça iyileşir.",
)
GOOD_LINES = (
    "Rüyada hiçbir şey uyarı değildir ve o iyi türden: işler yolundayken uykuda uçmak ve "
    "sevdiklerin ortaya çıkar. Tadını çıkar ve bırak.",
    "Bu, beynin sakladığı türden — uçmak, bir kazanç, sevdiğin birinin ortaya çıkması — ve genelde "
    "hafif geçen bir dönemin ardından gelir. Onunla yapılacak şey sadece yaşamak.",
)
OWN_DEATH_LINES = (
    "Rüyada ölmek ya da yaralanmak korkutucudur ve çok yaygındır, sağlığınla ilgili bir işaret "
    "değildir: genelde hayatta bir şey biterken — bir iş, bir alışkanlık, bir yapma biçimi — gelir, "
    "bedenle ilgili bir şey değil.",
    "Kendi ölümünü görmek bir uyarı değil bir değişim olarak okunur ve gündelik hayatta bir şey "
    "biterken toplanır. Bedenle ilgili her şey rüyanın değil doktorun konusudur.",
)
ATTACK_LINES = (
    "Rüyada saldırıya uğramak gelecek bir şeyin işareti değil: gün içinde güvensiz ya da izlenmiş "
    "hissetmenin geceye dönüştüğü şeydir. Huzursuz uyku daha olası kılar, o yüzden kapıyı kontrol "
    "etmek ve yatmadan önce düzgün gevşemek, ona bir anlam yüklemekten çok daha işe yarar.",
    "Böyle bir rüya gerçek bir tehditten değil, üstüne gelinmiş hissettiğin bir dönemin ardından "
    "gelir — zor bir insan, bir iş, havada kalmış bir tartışma. Hiçbir yanı uyarı değil ve gün "
    "hafifleyince hafifler.",
)
# Somebody being there rather than being hurt: the dream people hold on to.
A_VISIT = re.compile(
    r"\b(?:was|were|is|are)\s+(?:in\s+(?:my|the)\s+room|here|with\s+me|still\s+alive|"
    r"standing\s+(?:there|in))|came\s+to\s+see\s+me|visited\s+me|sat\s+with\s+me|"
    r"spoke\s+to\s+me|said\s+hello|hugged\s+me|holding\s+my\s+hand\b")
VISIT_LINES = (
    "Sevdiğin birinin seninle olduğunu görmek daha nazik olanlardan ve genelde aklında olduğunda "
    "gelir. Ona yüklenecek bir anlam yok ve tadını çıkarmakta yanlış bir şey yok.",
    "O tür rüya iyi olanı: sen uyurken sevdiğin biri, orada ve her zamanki gibi. Aklında olduğunda "
    "ortaya çıkar ve bundan fazlasını ifade etmez.",
)
PEOPLE_HURT_LINES = (
    "Sevdiğin birinin zarar gördüğünü görmek neredeyse herkesin gördüğü endişe rüyasıdır ve bir "
    "önsezi değil: onu kafanda taşıdığın haftalarda ortaya çıkar. Yattığında neredeyse hâlâ orada.",
    "O rüya, endişenin gecedeki şekli, onlara gelen bir şey değil. O gün onlar hakkında aklında ne "
    "olduğunu not etmeye değer, çünkü rüya ondan yapılmıştı.",
)
ILL_LINES = (
    "Hasta olduğunu görmek insanları korkutur çünkü bir hastalık adlandırır ve bedeninle ilgili bir "
    "işaret değildir: böyle rüyalar bir korkunun, sonuç bekleyişinin ya da yakın birinin "
    "hastalığının ardından gelir. Gündelik hayatta gerçekten fark ettiğin her şey rüyanın değil "
    "doktorun sorusudur.",
    "Rüyada hiçbir şey teşhis koymaz. O genelde ailede bir sağlık korkusunun ya da bir test sonucu "
    "bekleyişinin ardından gelir ve endişe geçince solar.",
)
PLAIN_LINES = (
    "Böyle rüyalar genelde beynin günü tasnif etmesidir ve aklında bir şey olan haftalarda en güçlü "
    "gelir. Sabah yazmak, sürekli geri gelenler için olağan hiledir.",
    "Rüyada hiçbir şey uyarı değil — gün dosyalanıyor ve canlı olması genelde çok şey olduğu "
    "anlamına gelir. Yatağın yanında bir kalem ve sabah birkaç satır, sürekli geri gelenlerin "
    "acısını alır.",
)


SETTLED_LINES = (
    "Öyleyse içindeki kimse bundan farklı değil — rüya kafanın temizlenmesi, onlar hakkında bir "
    "mesaj değil. Aynısı sürekli geri geliyorsa bunu aile hekimine söylemeye değer, çünkü genelde "
    "bütün mesele bölük uykudur.",
    "Güzel. Böyle rüyalar endişenin gece işlenmesidir ve endişe geçince hafifler. Kötü uyumak "
    "onları yükseltir, o yüzden onları susturan şey daha düzenli bir gecedir.",
    "O zaman hepsi bu: bir rüya ve içindeki herkes olduğu yerde. Geri gelirse yazmaya değer — "
    "birine görünmesi gereken bir endişe mi yoksa sadece kötü geceler dizisi mi olduğunu sabahlar "
    "gösterir.",
)


def _settled(line, choices):
    """One of the lines, picked by the words so the same dream gets the same answer."""
    return choices[sum(ord(c) for c in line) % len(choices)]


def respond(text, memory):
    """An answer for a dream somebody is telling, or None for every other line."""
    line = " ".join(str(text or "").lower().split())
    scene = _dream.the_scene(line)
    if scene and not _dream.a_dream_is_not_happening(line):
        # A dream that is still going on is not a dream being told: "i dreamt the house was on
        # fire and i woke up and it was still burning" is a fire in the room, and the card that
        # says get out is the right answer. The frame goes with the scene it introduces.
        return None
    if not scene:
        # The follow-up that settles the dream it came after: "hes fine its just a dream",
        # "she was fine, only a dream". The frame is in the turn before, so the dream readers
        # here see nothing, and the loss composer read the denial as a bereavement. A dream chat
        # stays in the dreams thread rather than turning into a condolence on its second turn.
        if _dream.SETTLED_IT.search(line) and _dream.told_in_the_turn_before(memory):
            return _settled(line, SETTLED_LINES)
        return None
    if SOMEONE_DIED.search(line[:line.find(scene)]) or A_FIRE.search(line[:line.find(scene)]):
        # "my dad died and i dreamt about him": the death is in the waking life, so the loss
        # composer owns the line and this module would only be answering the second half.
        return None
    if DIED_MYSELF.search(scene):
        return _settled(line, OWN_DEATH_LINES)
    if ATTACKED.search(scene):
        return _settled(line, ATTACK_LINES)
    if ILL_IN_THE_DREAM.search(scene) and not PEOPLE_HURT.search(scene):
        return _settled(line, ILL_LINES)
    if SOMEONE_DIED.search(scene):
        return _settled(line, DEATH_LINES)
    if TEETH.search(scene):
        return _settled(line, TEETH_LINES)
    if A_FIRE.search(scene):
        return _settled(line, FIRE_LINES)
    if A_BREAK_IN.search(scene):
        return _settled(line, BREAK_IN_LINES)
    if A_BABY.search(scene):
        return _settled(line, BABY_LINES)
    if AN_EX.search(scene):
        return _settled(line, EX_LINES)
    if A_VISIT.search(scene):
        return _settled(line, VISIT_LINES)
    if PEOPLE_HURT.search(scene):
        return _settled(line, PEOPLE_HURT_LINES)
    if CHASED_OR_FALLING.search(scene):
        return _settled(line, CHASE_LINES)
    if A_GOOD_ONE.search(scene):
        return _settled(line, GOOD_LINES)
    return _settled(line, PLAIN_LINES)


def CLAIMS_INSTEAD(text, memory):
    """True on the dream lines another reader claims as it comes, where this module has the answer.

    The death, the fire and the lost tooth are claims: a line with the word "died" in it is met
    with a condolence before anything else is read, which is right for a death and wrong for
    "i dreamt my dad died". Declaring the claim here is what lets the dream answer take that turn.
    """
    try:
        return bool(respond(text, memory))
    except Exception:  # noqa: BLE001 - a module that cannot answer claims nothing
        return False

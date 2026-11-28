"""Randevu öncesi hazırlıklar hakkında bilgi sağlar.

Bu modül, vücutla ilgili genel sorulardan ziyade ziyaret sürecine odaklanır: Örneğin,
"gitmeden önce bir şey yapmam gerekiyor mu?" sorusuna, önceki konuşmada dişçiden bahsedildiyse
dişçi cevabını, kan testinden bahsedildiyse açlık kuralı cevabını verir. Eğer ziyaret türü 
belirlenememişse cevap vermez. Sağlık alanı altında değerlendirildiği için sağlık konulu 
konuşmaların devamında bulunabilir.
"""
import re

from .lookup import entry

ANSWERS = ("health", "food-and-drink")

# Randevu öncesi yapılacaklar sağlıkla ilgili bir sorudur. "Gitmeden önce bir şey yapmam gerekiyor mu?"
# sorusu tek başına hiçbir yere ulaşmadığı için randevu türünü ve hazırlık aşamasını gruplandırıyoruz.
_APPOINTMENT_KINDS = (
    "randevu", "randevular", "dişçi", "diş hekimi", "dental", "hijyenist",
    "doktor", "tabip", "muayene", "muayenehane", "sağlık merkezi", "klinik", "hastane",
    "konsültan", "uzman", "fizyoterapist", "fizyoterapi", "podolog", "optisyen",
    "göz testi", "göz muayenesi", "kontrol", "check-up", "tarama", "film", "röntgen", "x-ray", 
    "ultrason", "mri", "mr", "bt taraması", "bt", "mamografi", "kolonoskopi", "endoskopi", 
    "kan testi", "kan tahlili", "sevk", "poliklinik",
)

_BEFORE_IT = (
    "öncesinde", "önceden", "gitmeden önce", "bir gün önce", "bir gece önce", "gelmeden önce",
    "hazırlanmak", "hazırlık", "hazırlık yapmak", "hazır olmak",
    "yapmam gereken bir şey", "gereken bir şey", "yapmalı mıyım", "yapmam gerekiyor mu",
    "ne yapmalıyım", "ne getirmeliyim", "yanımda ne götürmeliyim", "yanıma ne almalıyım",
    "getirmek", "götürmek", "aç kalmak", "oruç tutmak", "yemek yemeli miyim", "içmeli miyim",
    "yemek öncesi", "aç karnına", "ne kadar erken", "saat kaçta gelmeliyim",
)

# Vazgeçme, sinirlilik ve ağrı satırları kendi başlarına yanıtlanır; ayrıca fatura veya 
# kayıt işlemleri günün hazırlığıyla ilgili değildir.
_NOT_ABOUT_GETTING_READY = (
    "iptal", "iptal etmek", "erteleme", "ertelemek", "başka tarihe almak", "yeniden randevu",
    "gidemedim", "katılamadım", "kaçırdım", "gergin", "heyecanlı", "korkuyorum", "korkmak", 
    "endişeli", "anksiyete", "fobi", "dişçiden nefret ederim", "gitmekten nefret ediyorum",
    "diş ağrısı", "ağrı", "acıyor", "apse", "kırık diş", "çatlak",
    "düşmüş diş", "kanama", "acil", "acil servis", "ivedi", "aynı gün",
    "ne kadar", "maliyet", "ücret", "fiyat", "bedava", "sgk", "kayıt", "kayıt yaptırmak",
    "nasıl bulurum", "hasta kabul ediyor mu", "bekleme listesi",
    "ne kadar sürer", "ne kadar vakit alır", "orada ne kadar kalırım",
    "randevudan sonra", "işlemden sonra", "sonrasında", "orada neler oluyor",
    "sırasında neler olur", "sonuçlar", "tahlil sonuçlarım", "test sonuçları",
    "doktora görünmek", "doktora gitmek", "doktora danışmak", "gitmeli miyim", "görmeye değer mi",
    # Ziyaretçi ve eşya getirme konuları başka satırlar tarafından karşılanır.
    "ziyaretçi", "ziyaret", "ziyaret saatleri", "ona getirmek", "onlara getirmek",
    "hediye getirmek", "çiçek getirmek", "bir şeyler getirmek", "arkadaşıma getirmek",
    "anneme getirmek", "babama getirmek", "görmeye getirmek",
    # Diş tedavilerinin özel yanıtları vardır.
    "diş implanti", "diş çekimi", "kanal tedavisi", "kaplama", "protez", "tel taktırmak",
    "yirmi yaş dişi",
)

_ITS_A_BLOOD_TEST = ("kan testi", "kan tahlili", "kan örneği", "kan verme", "venepunksiyon",
                     "kolesterol testi", "tiroit testi", "hba1c", "glukoz testi")
_ITS_A_SCAN = ("tarama", "film", "röntgen", "ultrason", "mri", "mr", "bt taraması", "bt",
               "mamografi", "kolonoskopi", "endoskopi", "görüntüleme", "radyografer")
_ITS_THE_DENTIST = ("dişçi", "diş hekimi", "dental", "hijyenist", "kontrol", "dolgu")
_ITS_THE_OPTICIAN = ("optisyen", "gözcü", "göz testi", "göz muayenesi", "optometrist")
# "Surgery" hem muayenehane hem operasyon demektir. Operasyon söz konusuysa hastane 
# açlık kuralları geçerlidir.
_ITS_AN_OPERATION = ("ameliyat", "operasyon", "cerrahi", "anestezi", "anestezi altı",
                     "pre-op", "ameliyat öncesi", "ameliyathane")
# Bazı hazırlıklar (tıraş vb.) açlıkla ilgili değildir ve bunlar cerrahi hattı tarafından karşılanır.
_NOT_THE_FASTING = ("tıraş", "tıraş olmak", "tüy alma", "epilasyon", "oje", "oje sürmek", 
                    "makyaj", "deodorant", "takı", "mücevher")
# İlaç kullanımı hakkındaki sorular eczacıya yönlendirilir, ancak ilaç listesini getirmek
# hazırlık kapsamında değerlendirilir.
_MEDICINE_NAMED = ("ilaç", "medikal", "hap", "tablet", "pastil", "inhaler", "insülin", 
                   "kan sulandırıcı", "warfarin", "statin", "antibiyotik", "ağrı kesici")
_A_LIST_TO_CARRY = ("liste", "listeler", "kutular", "paket", "getirmek", "taşımak",
                    "yanımda", "beraberimde", "reçete")


def _a_dose_is_the_question(line):
    """Açlık durumu yerine ilaç dozajıyla ilgili bir soru olup olmadığını belirler.

    Fiil ayrımı yapar: "Ameliyattan önce ilacımı almalı mıyım" bir doz sorusudur;
    "İlaç listemi hastaneye getirmeli miyim" ise çantaya konulacak bir eşya sorusudur.
    """
    if not any(word in line for word in _MEDICINE_NAMED):
        return False
    return not any(word in line for word in _A_LIST_TO_CARRY)


def _the_line_before(memory, reading):
    """Kullanıcının son yazdığı satırı döner.

    Bazı takip soruları ("yemeli miyim?") önceki satıra bağımlıdır. Bu fonksiyon
    hafızadan veya sohbet geçmişinden son kullanıcı girdisini ayıklar.
    """
    if isinstance(reading, dict):
        for key in ("context", "last_user", "earlier_line"):
            said = reading.get(key)
            if isinstance(said, str) and said.strip():
                return " ".join(said.split()).lower()
    try:
        from ..memory import last_user
        said = last_user(memory)
    except Exception:
        said = ""
    if isinstance(said, str) and said.strip():
        return " ".join(said.split()).lower()
    turns = []
    if isinstance(memory, dict):
        turns = memory.get("turns") or memory.get("history") or []
    for turn in reversed(list(turns or ())):
        if isinstance(turn, dict):
            for key in ("user", "said", "text", "clean"):
                said = turn.get(key)
                if isinstance(said, str) and said.strip():
                    return " ".join(said.split()).lower()
    return ""


# Açlık süresi sorgulamaları sağlık.py tarafından karşılanır.
_A_FAST_LENGTH_ASK = re.compile(
    r"\bne kadar süre\b[^.?]*(?:aç|aç kalmak|yemek yemeden|aç karnına)",
    re.IGNORECASE)

# "Kan testi ne kadar sürer" sorusu ziyaretle ilgilidir ve burada yanıtlanır.
_A_TEST_THAT_TAKES = re.compile(
    r"\b(?:test|randevu|muayene)\s+(?:sürer|sürdü|alır|vakit alır)\b", re.IGNORECASE)


def _the_line_wants_a_length(line, reading):
    """Satırın yemek yemeden geçecek süreyle ilgili olup olmadığını belirler.

    Eğer öyleyse, detaylı süre bilgisi içeren health.py satırı devreye girer.
    """
    if str((reading or {}).get("wants") or "").strip().lower() != "time":
        return False
    if _A_TEST_THAT_TAKES.search(line):
        return False
    return bool(_A_FAST_LENGTH_ASK.search(line))


def _before_an_appointment(memory, reading):
    """Hangi randevu türünün söz konusu olduğuna göre uygun yanıtı seçer."""
    line = " ".join(str((reading or {}).get("text") or "").split()).lower()
    leans = (reading or {}).get("leans_on")
    before = ""
    if isinstance(leans, dict) and leans.get("text"):
        before = " ".join(str(leans.get("text") or "").split()).lower()
    if not before or not any(word in line for word in _APPOINTMENT_KINDS):
        earlier = _the_line_before(memory, reading)
        if earlier and earlier not in line:
            before = (before + " " + earlier).strip()
    if before:
        line += " " + before
    if any(word in line for word in _NOT_A_MEDICAL_VISIT) \
            and not any(word in line for word in _STILL_MEDICAL):
        return None
    if any(word in line for word in _ITS_AN_OPERATION) and _a_dose_is_the_question(line):
        return None
    if any(word in line for word in _ITS_AN_OPERATION) \
            and not any(word in line for word in _NOT_THE_FASTING) \
            and not any(word in line for word in ("aile hekimi", "muayenehane", "randevu saati", "telefon numarası")):
        return ("Hazırlıkları hastane belirler ve tahmin yürütmemelisiniz: genellikle anestezi öncesi "
                "altı saat boyunca hiçbir şey yenmemeli ve iki saat önce su dahil tüm sıvılar kesilmelidir. "
                "Kesin saatleri size gönderilen mektuptan veya ameliyat öncesi aramadan öğrenebilirsiniz. "
                "Düzenli kullandığınız ilaçlar hakkında karar vermek yerine ameliyat öncesi görüşmede "
                "sorunuz; çünkü çoğu devam ederken, kan sulandırıcılar birkaç gün önceden kesilebilir. "
                "Genel anestezi sonrası araç kullanamayacağınız veya yalnız dönemeyeceğiniz için "
                "sizi eve götürecek birini ayarlayın.")
    if any(word in line for word in _ITS_A_BLOOD_TEST):
        if _the_line_wants_a_length(line, reading):
            return None
        return ("Yalnızca mektupta belirtilmişse veya randevuyu alan kişi söylediyse aç kalın: çoğu kan testi "
                "için açlığa gerek yoktur ve su içmekte sakınca yoktur. Kolun kolayca erişilebilir olması için "
                "kısa kollu veya bol bir kıyafet giyin ve gelirken ellerinizi sıcak tutun; bu, damarın daha "
                "kolay bulunmasını sağlar. Mektupta aksi belirtilmedikçe ilaçlarınızı almaya devam edin - "
                "tiroit ve tansiyon ilaçları genellikle alınmalıdır; tereddüt ederseniz ilacı atlamak yerine "
                "doktorunuzu arayın.")
    if any(word in line for word in _ITS_A_SCAN):
        return ("Genel bir kural yerine size gelen mektuba uyun çünkü her tetkikte farklılık gösterir: basit "
                "bir röntgen için hazırlık gerekmez, ultrasonda genellikle idrara sıkışık (dolu mesane) olunması "
                "ister, bazı taramalarda birkaç saat açlık istenir, kolonoskopide ise verilen bağırsak temizliği "
                "hazırlığı uygulanır ve belirlenen saatten sonra yemek yenmez. MR için mücevher, anahtar veya "
                "metalli sutyen gibi metalleri evde bırakın; kalp pili, metal implantınız varsa veya hamile olma "
                "olasılığınız varsa mutlaka bildirin. Mektubunuzu yanınıza alın ve anlamadığınız bir nokta olursa "
                "ilgili bölümü arayın.")
    if any(word in line for word in _ITS_THE_DENTIST):
        return ("Kontrol randevuları için herhangi bir hazırlığa gerek yoktur: her zamanki gibi dişlerinizi "
                "fırçalayın ve normal şekilde beslenin. Kullandığınız ilaçların isimlerini yanınıza alın ve "
                "kan sulandırıcı kullanıyorsanız veya kalp kapazı değişimi geçirdiyseniz bunu belirtin, çünkü "
                "tedavi öncesi kontrol etmek isteyebilirler; eğer gergin hissediyorsanız bunu erkenden söyleyin ki "
                "ziyareti ona göre planlayabilsinler. Daha önce gitmediğiniz bir klinikse, kayıt işlemleri "
                "randevudan uzun sürebileceği için birkaç dakika erken gelin.")
    if any(word in line for word in _ITS_THE_OPTICIAN):
        return ("Güncel gözlüklerinizi, varsa reçetenizi ve kullandığınız göz damlalarını yanınıza alın. "
                " Ayrıca fark ettiğiniz belirtileri (uzağı görememe, okuma zorluğu, gece kamaşması gibi) "
                "not edin; neye bakacaklarını bilirlerse test daha hızlı ilerler. Araç kullandığınızı belirtin: "
                "Göz bebeğini büyüten damlalar görüşünüzü birkaç saat bulanıklaştıracağı için yanınızda birinin "
                "olması veya toplu taşıma kullanmanız iyi olabilir.")
    return ("Önce size gelen mektubu veya hatırlatma mesajını okuyun, çünkü orada ne yapmanız gerektiği yazar "
            "ve çoğu randevu için özel bir hazırlık gerekmez. Yine de şunları yapmak faydalıdır: Danışmak istediğiniz "
            "iki üç konuyu önem sırasına göre not edin ve kullandığınız ilaçların listesini veya kutularını yanınıza "
                "alın. Gitmediğiniz bir yerse on dakika erken gelin ve gelemezseniz mutlaka haber verin; boş kalan "
                "kontenjanın tekrar dolması bazen uzun sürebilir.")


# Takip soruları: "Perşembe günü taramam var" ardından "Yemek yemeli miyim?" şeklinde geldiğinde.
_PREPARING_SUBJECT = (
    "yemek", "yiyorum", "içmek", "içiyorum", "beslenme", "su", "aç kalmak", "oruç", "aç karnına",
    "getirmek", "götürmek", "hazırlanmak", "hazırlık",
    "yapmam gereken", "lazım olan",
)
_PREPARING_ASK = (
    "öncesinde", "önceden", "gitmeden önce", "bir gün önce", "geceden", "gelmeden önce",
    "yapmalı mıyım", "zorunda mıyım", "edebilir miyim", "izin var mı", "ne yapmalıyım",
    "ne yaparım", "ne lazım", "saat kaçta", "ne kadar erken", "herhangi bir şey var mı",
)


# Banka veya iş kurumu randevuları tıbbi değildir ve ilaç listesi/açlık kuralı gerektirmez.
_NOT_A_MEDICAL_VISIT = (
    "banka", "kredi birliği", "iş kurumu", "iş merkezi", "sosyal yardım", "belediye",
    "avukat", "hukuk", "mülakat", "veteriner", "tamirhane", "muayene", "kuaför", "berber",
    "emlakçı", "ev sahibi", "pasaport", "göçmenlik", "okul",
    "üniversite", "mortgage", "vergi dairesi", "maliye", "sigorta",
)
_STILL_MEDICAL = ("dişçi", "dental", "doktor", "hekim", "hastane", "klinik", "hemşire", "muayene",
                   "sağlık", "fizyo", "optisyen", "tarama", "kan", "tıbbi", "uzman",
                   "ebe", "eczane", "acil", "sgk")


def _follows_an_appointment(understood):
    """Bu satırın, bir önceki satırda adı geçen randevuyla ilgili bir soru olup olmadığını belirler."""
    if not isinstance(understood, dict):
        return False
    leans = understood.get("leans_on")
    if not isinstance(leans, dict):
        return False
    before = " ".join(str(leans.get(part) or "") for part in ("text", "subject", "topic"))
    before = " ".join(before.split()).lower()
    if not before:
        return False
    if any(word in before for word in _NOT_A_MEDICAL_VISIT) \
            and not any(word in before for word in _STILL_MEDICAL):
        return False
    return any(word in before for word in _APPOINTMENT_KINDS)


ENTRIES = [entry(
    "before-an-appointment",
    (_APPOINTMENT_KINDS, _BEFORE_IT),
    _before_an_appointment,
    ask=_APPOINTMENT_KINDS,
    avoid=_NOT_ABOUT_GETTING_READY)]

ENTRIES.append(entry(
    "before-an-appointment-follow-up",
    (_PREPARING_SUBJECT, _PREPARING_ASK),
    _before_an_appointment,
    guard=_follows_an_appointment,
    avoid=_NOT_ABOUT_GETTING_READY))

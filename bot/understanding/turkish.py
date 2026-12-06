"""Türkçe girdiyi anlamanın İngilizce okumasına çeviren köprü.

Anlama motorunun geri kalanı (`kinds.py`, `topics.py`, `references.py`, `lookup.py` ve
6.383 `entry()` kaydı) İngilizce sözcüklerle çalışır. Bu modül, Türkçe bir satırı o motorun
anladığı kanonik İngilizce sözcüklere çevirir; böylece Türkçe sorular mevcut bilgi tabanına
ulaşır. `normalize.py` bu köprüyü `normalise()` girmeden önce çağırır.

Tasarım iki katmanlıdır:

1. **Kalıplar** (`_RULES`, `_PARTIAL`): Sık söylenen tam cümleler doğrudan İngilizce
   karşılıklarına çevrilir ("nasılsın" -> "how are you", "başım ağrıyor" -> "my head hurts").
   Türkçe fiil çekimi İngilizce sözcük eşlemesiyle kurulamadığı için asıl işi bu katman yapar.
2. **Sözcük eşlemesi** (`TO_ENGLISH`): Kalıba uymayan satırlarda içerik sözcükleri tek tek
   çevrilir. Türkçe ekler (`-ler/-lar`, `-de/-da`, `-den/-dan`, iyelik, fiil çekimi) burada
   soyma ile atılır; ünlü uyumlu kaynaştırma harfleri de geri konur ("karnım" -> "karın").

Türkçe küçük harfe çevirme `I -> ı`, `İ -> i` kuralına uyar; ancak bu modül arama için
aksanları da düşürür (`ş -> s`, `ı -> i`), çünkü İngilizce tablolar düz harflerle yazılmıştır
ve kullanıcılar Türkçe karakter yazamadıklarında da aynı satırı anlatır.

Bu dosya yalnızca Türkçe girdiyi *anlamaya* yarar; konuşma ve bilgi tabanının yanıt metinleri
İP-06, İP-07, İP-09 ve İP-10'da Türkçeleştirilir.
"""

import re

from . import lexicon

# ---------------------------------------------------------------------------
# Türkçe harfler ve katlama
# ---------------------------------------------------------------------------

# Türkçede büyük/küçük harf eşleşmesi dile özgüdür: I -> ı ve İ -> i. Python'un `str.lower()`
# "İ" için "i" + birleşik nokta üretir; bu yüzden eşleme tablosu önce uygulanır.
_FOLD = str.maketrans({
    "I": "i", "İ": "i", "ı": "i",
    "Ç": "c", "ç": "c", "Ğ": "g", "ğ": "g",
    "Ö": "o", "ö": "o", "Ş": "s", "ş": "s",
    "Ü": "u", "ü": "u",
})

TURKISH_LETTERS = frozenset("çğıöşüÇĞİÖŞÜ")

VOWELS = frozenset("aeiou")
CONSONANTS = frozenset("bcdfghjklmnprstvyz")


def fold(text):
    """Türkçe satırı, İngilizce tabloların anahtarladığı düz küçük harflere indirger.

    "Başım ağrıyor" -> "basim agriyor". İngilizce satırlar bu işlemden değişmeden geçer.
    """
    return str(text or "").translate(_FOLD).lower()


def lower(text):
    """Türkçe küçük harfe çevirme: I -> ı, İ -> i (aksanlar korunur)."""
    return str(text or "").replace("I", "ı").replace("İ", "i").lower()


def has_turkish_letters(text):
    return any(char in TURKISH_LETTERS for char in str(text or ""))


# ---------------------------------------------------------------------------
# Türkçe ek soyma
# ---------------------------------------------------------------------------

# Ekler katlanmış (düz harfli) biçimde yazılmıştır; ünlü uyumlu çiftler tek tek sayılır.
_SUFFIXES = tuple(sorted({
    # çoğul + iyelik + hâl zincirleri
    "larimizdan", "lerimizden", "larimiz", "lerimiz", "larimiza", "lerimize",
    "larimizi", "lerimizi", "larindan", "lerinden", "larinda", "lerinde",
    "lardan", "lerden", "larin", "lerin", "lara", "lere", "lari", "leri",
    "lar", "ler",
    # bulunma / ayrılma / yönelme
    "ndan", "nden", "ntan", "nten", "nda", "nde", "dan", "den", "tan", "ten",
    "da", "de", "ta", "te",
    # tamlayan
    "nin", "nun", "in", "un", "im", "um",
    # iyelik
    "miz", "muz", "niz", "nuz", "si", "su", "i", "u", "e", "a", "m", "n",
    # koşaç / soru
    "dir", "dur", "tir", "tur", "mi", "mu",
    # fiil çekimi
    "iyor", "uyor", "yor", "di", "du", "ti", "tu", "mis", "mus",
    "mek", "mak", "acak", "ecek", "arak", "erek", "ken",
    # yapım ekleri
    "lik", "luk", "li", "lu", "siz", "suz", "ki", "ca", "ce",
}, key=len, reverse=True))

# Ünsüz yumuşaması: ek alınca k -> ğ, p -> b, t -> d olur ("ekmek" -> "ekmeği").
_SOFTENED = {"g": "k", "b": "p", "d": "t"}


def _last_vowel(word):
    for char in reversed(word):
        if char in VOWELS:
            return char
    return ""


def _a_vowel_put_back(word):
    """Ünlü düşmesiyle kısalmış gövdeye ünlüyü geri koyar ("karn" -> "karın")."""
    if len(word) < 3 or word[-1] not in CONSONANTS or word[-2] not in CONSONANTS:
        return ""
    vowel = "u" if _last_vowel(word) in ("o", "u") else "i"
    return word[:-1] + vowel + word[-1]


def _a_softened_back(word):
    """Ünsüz yumuşamasını geri alır ("ekmeg" -> "ekmek", "kitab" -> "kitap")."""
    if word and word[-1] in _SOFTENED:
        return word[:-1] + _SOFTENED[word[-1]]
    return ""


def stems(word):
    """Bir Türkçe sözcüğün sözlükte aranabilecek gövdeleri, en uzundan kısaya.

    Ek soyma yinelemeli yapılır ("kitaplarımızdan" -> "kitaplarımız" -> "kitap"), her adımda
    ünlü düşmesi ve ünsüz yumuşaması geri alınır. Girdi önce katlanır, böylece hem "sütü" hem
    "sutu" aynı gövdeyi verir.
    """
    word = fold(word)
    seen = set()
    found = []

    def walk(current, depth):
        if not current or current in seen:
            return
        seen.add(current)
        found.append(current)
        for variant in (_a_vowel_put_back(current), _a_softened_back(current)):
            if variant and variant not in seen:
                seen.add(variant)
                found.append(variant)
        if depth == 0 or len(current) <= 2:
            return
        for suffix in _SUFFIXES:
            if current.endswith(suffix) and len(current) - len(suffix) >= 2:
                walk(current[:-len(suffix)], depth - 1)

    walk(word, 3)
    # En uzun gövde önce denenir: az ek soymak, yanlış sözcüğe varmaktan iyidir
    # ("sutu" -> "sut" (milk), "su" (water) değil).
    return sorted(found, key=len, reverse=True)


# ---------------------------------------------------------------------------
# Türkçe -> İngilizce sözcükler
# ---------------------------------------------------------------------------
#
# Anahtarlar katlanmış (düz harfli, küçük) yazılmıştır: "şeker" -> "seker". Değerler,
# bilgi tabanının anahtar sözcüklerinde geçen sade İngilizce sözcüklerdir.

TO_ENGLISH = {
    # --- kişi zamirleri ve işaret sözcükleri ---
    "ben": "i", "sen": "you", "biz": "we", "siz": "you", "onlar": "they",
    "benim": "my", "senin": "your", "onun": "its", "bizim": "our", "sizin": "your",
    "onlarin": "their", "bana": "me", "sana": "you", "ona": "it", "bize": "us",
    "beni": "me", "seni": "you", "onu": "it", "bunu": "it", "sunu": "it",
    "kendimi": "myself", "kendini": "yourself", "kendim": "myself",
    "bu": "this", "bunlar": "these", "boyle": "like this", "soyle": "like that",
    "herkes": "everyone", "kimse": "nobody", "hic kimse": "nobody",
    "her sey": "everything", "hicbir sey": "nothing", "biri": "someone",
    # --- soru sözcükleri ---
    "ne": "what", "neden": "why", "nicin": "why", "nasil": "how", "nerede": "where",
    "nereye": "where", "nereden": "where", "neresi": "where", "kim": "who",
    "kime": "who", "kimi": "who", "kimin": "whose", "hangi": "which",
    "hangisi": "which", "kac": "how many", "kadar": "how much", "nedir": "what is",
    # --- bağlaçlar, edatlar, belirteçler ---
    "ve": "and", "ile": "with", "veya": "or", "yada": "or", "ama": "but",
    "fakat": "but", "ancak": "but", "cunku": "because", "eger": "if", "icin": "for",
    "gibi": "like", "sonra": "after", "once": "before", "beraber": "together",
    "birlikte": "together", "hala": "still", "artik": "now", "yine": "again",
    "tekrar": "again", "hep": "always", "asla": "never", "hic": "never",
    "bazen": "sometimes", "genellikle": "usually", "belki": "maybe",
    "kesinlikle": "definitely", "gercekten": "really", "cok": "very",
    "fazla": "too much", "biraz": "a bit", "az": "little", "en": "most",
    "daha": "more", "hem": "and", "ki": "", "de": "", "da": "",
    # --- onay / ret ---
    "evet": "yes", "hayir": "no", "yok": "no", "var": "there is", "tamam": "ok",
    "peki": "ok", "olur": "ok", "tabi": "of course", "dogru": "right",
    "yanlis": "wrong", "aynen": "yes", "belki de": "maybe",
    # --- selamlaşma, nezaket ---
    "merhaba": "hello", "selam": "hi", "selamlar": "hi", "hey": "hey", "alo": "hello",
    "gunaydin": "good morning", "iyi aksamlar": "good evening",
    "iyi geceler": "good night", "iyi gunler": "bye",
    "tesekkurler": "thanks", "tesekkur": "thanks", "sagol": "thanks",
    "eyvallah": "thanks", "lutfen": "please", "pardon": "sorry",
    "kusura bakma": "sorry", "affedersin": "sorry", "ozur": "sorry",
    "hoscakal": "bye", "gorusuruz": "see you", "gule gule": "bye",
    "nasilsin": "how are you", "naber": "how are you", "ne haber": "how are you",
    "iyiyim": "i am fine", "fena degil": "not bad", "idare eder": "not bad",
    # --- duygular, ruh halleri ---
    "uzgun": "sad", "mutsuz": "unhappy", "mutlu": "happy", "sevincli": "happy",
    "kizgin": "angry", "ofkeli": "angry", "sinirli": "angry", "stresli": "stressed",
    "endiseli": "worried", "kaygili": "anxious", "korkmus": "scared",
    "yalniz": "lonely", "yorgun": "tired", "bitkin": "exhausted",
    "tukenmis": "exhausted", "uykulu": "sleepy", "hasta": "ill",
    "iyi": "good", "kotu": "bad", "berbat": "awful", "harika": "great",
    "mukemmel": "perfect", "sikilmis": "bored", "saskin": "confused",
    "suclu": "guilty", "utanmis": "ashamed", "kiskanc": "jealous",
    "minnettar": "grateful", "umutsuz": "hopeless", "depresif": "depressed",
    "panik": "panic", "gergin": "tense", "huzursuz": "restless",
    "aglama": "crying", "agliyorum": "i am crying", "yalnizim": "i am lonely",
    "depresyondayim": "i am depressed", "panik atak": "panic attack",
    # --- vücut ---
    "bas": "head", "kafa": "head", "yuz": "face", "goz": "eye", "kulak": "ear",
    "burun": "nose", "agiz": "mouth", "dis": "tooth", "dil": "tongue",
    "bogaz": "throat", "boyun": "neck", "omuz": "shoulder", "kol": "arm",
    "dirsek": "elbow", "el": "hand", "bilek": "wrist", "parmak": "finger",
    "tirnak": "nail", "gogus": "chest", "karin": "stomach", "sirt": "back",
    "bel": "back", "kalca": "hip", "bacak": "leg", "diz": "knee",
    "ayak": "foot", "topuk": "heel", "deri": "skin", "cilt": "skin",
    "sac": "hair", "kan": "blood", "kalp": "heart", "akciger": "lung",
    "mide": "stomach", "bobrek": "kidney", "beyin": "brain", "sinir": "nerve",
    "kemik": "bone", "eklem": "joint", "kas": "muscle", "vucut": "body",
    "cene": "jaw", "dudak": "lip", "damak": "palate", "bademcik": "tonsil",
    "kaburga": "rib", "dis eti": "gum",
    # --- sağlık ---
    "agri": "pain", "sanci": "pain", "ates": "fever", "oksuruk": "cough",
    "nezle": "cold", "grip": "flu", "bulanti": "nausea", "ishal": "diarrhoea",
    "kabiz": "constipation", "alerji": "allergy", "kasinti": "itching",
    "kizariklik": "rash", "sislik": "swelling", "yara": "wound",
    "kanama": "bleeding", "uykusuzluk": "insomnia", "halsizlik": "fatigue",
    "tansiyon": "blood pressure", "seker hastaligi": "diabetes",
    "diyabet": "diabetes", "astim": "asthma", "migren": "migraine",
    "iltihap": "infection", "doktor": "doctor", "hastane": "hospital",
    "eczane": "pharmacy", "ilac": "medicine", "recete": "prescription",
    "agri kesici": "painkiller", "parasetamol": "paracetamol",
    "antibiyotik": "antibiotics", "ameliyat": "surgery", "tedavi": "treatment",
    "tahlil": "test", "randevu": "appointment", "saglik": "health",
    "hastalik": "illness", "semptom": "symptom", "dis doktoru": "dentist",
    "nefes": "breath", "pil": "battery",
    # --- yemek / mutfak ---
    "yemek": "food", "ekmek": "bread", "sut": "milk", "peynir": "cheese",
    "yumurta": "egg", "et": "meat", "tavuk": "chicken", "balik": "fish",
    "pirinc": "rice", "makarna": "pasta", "patates": "potato",
    "domates": "tomato", "sogan": "onion", "sarimsak": "garlic", "un": "flour",
    "seker": "sugar", "tuz": "salt", "yag": "oil", "tereyagi": "butter",
    "yogurt": "yoghurt", "meyve": "fruit", "sebze": "vegetable",
    "elma": "apple", "muz": "banana", "portakal": "orange", "limon": "lemon",
    "cilek": "strawberry", "uzum": "grape", "karpuz": "watermelon",
    "kavun": "melon", "kiraz": "cherry", "seftali": "peach", "armut": "pear",
    "havuc": "carrot", "salatalik": "cucumber", "biber": "pepper",
    "patlican": "aubergine", "kabak": "courgette", "fasulye": "beans",
    "mercimek": "lentil", "nohut": "chickpea", "bulgur": "bulgur",
    "yulaf": "oats", "kahve": "coffee", "cay": "tea", "su": "water",
    "meyve suyu": "juice", "bira": "beer", "sarap": "wine", "bal": "honey",
    "recel": "jam", "cikolata": "chocolate", "biskuvi": "biscuit",
    "kek": "cake", "corba": "soup", "salata": "salad", "sandvic": "sandwich",
    "pilav": "rice", "kofte": "meatballs", "dondurma": "ice cream",
    "firin": "oven", "tencere": "pan", "tava": "frying pan", "ocak": "hob",
    "mikrodalga": "microwave", "buzdolabi": "fridge", "dondurucu": "freezer",
    "bulasik makinesi": "dishwasher", "tarif": "recipe", "malzeme": "ingredient",
    "kahvalti": "breakfast", "ogle yemegi": "lunch", "aksam yemegi": "dinner",
    "atistirmalik": "snack", "tatli": "dessert", "icecek": "drink",
    "porsiyon": "portion", "bardak": "glass", "kasik": "spoon", "fincan": "cup",
    # --- ev ---
    "ev": "house", "daire": "flat", "oda": "room", "mutfak": "kitchen",
    "banyo": "bathroom", "yatak odasi": "bedroom", "salon": "living room",
    "bahce": "garden", "balkon": "balcony", "cati": "roof", "duvar": "wall",
    "zemin": "floor", "kapi": "door", "pencere": "window", "anahtar": "key",
    "kilit": "lock", "merdiven": "stairs", "garaj": "garage", "masa": "table",
    "sandalye": "chair", "koltuk": "sofa", "yatak": "bed", "dolap": "cupboard",
    "perde": "curtain", "hali": "carpet", "ayna": "mirror", "lamba": "lamp",
    "ampul": "bulb", "utu": "iron", "supurge": "hoover", "kombi": "boiler",
    "kalorifer": "radiator", "petek": "radiator", "musluk": "tap",
    "lavabo": "sink", "tuvalet": "toilet", "dus": "shower", "kuvet": "bath",
    "priz": "socket", "aku": "battery", "temizlik": "cleaning",
    "camasir": "laundry", "cop": "rubbish", "raf": "shelf", "tavan": "ceiling",
    "camasir makinesi": "washing machine", "kurutma makinesi": "dryer",
    "elektrik supurgesi": "hoover",
    # --- para / iş ---
    "para": "money", "banka": "bank", "kredi": "loan", "borc": "debt",
    "fatura": "bill", "maas": "pay", "ucret": "pay", "meslek": "job",
    "is gorusmesi": "interview", "ozgecmis": "cv", "patron": "boss",
    "mudur": "manager", "calisan": "employee", "vergi": "tax", "kira": "rent",
    "depozito": "deposit", "sigorta": "insurance", "emeklilik": "pension",
    "tasarruf": "saving", "butce": "budget", "fiyat": "price",
    "maliyet": "cost", "ucuz": "cheap", "pahali": "expensive",
    "odeme": "payment", "kart": "card", "nakit": "cash", "hesap": "account",
    "toplanti": "meeting", "izin": "leave", "vardiya": "shift",
    "mesai": "overtime", "issizlik": "unemployment",
    # --- aile ---
    "aile": "family", "anne": "mum", "anneanne": "nan", "babaanne": "nan",
    "baba": "dad", "dede": "grandad", "kardes": "brother", "abi": "brother",
    "abla": "sister", "ogul": "son", "cocuk": "child", "bebek": "baby",
    "torun": "grandchild", "es": "partner", "kari": "wife", "koca": "husband",
    "sevgili": "partner", "arkadas": "friend", "dost": "friend",
    "komsu": "neighbour", "teyze": "aunt", "amca": "uncle",
    "dayi": "uncle", "kuzen": "cousin", "hamile": "pregnant", "gebe": "pregnant",
    "nisanli": "engaged", "evli": "married", "bekar": "single",
    "bosanmis": "divorced",
    # --- giysi ---
    "kiyafet": "clothing", "gomlek": "shirt", "tisort": "t-shirt",
    "pantolon": "trousers", "kot": "jeans", "etek": "skirt",
    "elbise": "dress", "ceket": "jacket", "mont": "coat", "palto": "coat",
    "kazak": "jumper", "hirka": "cardigan", "corap": "socks",
    "ayakkabi": "shoes", "terlik": "slippers", "sapka": "hat", "bere": "hat",
    "atki": "scarf", "eldiven": "gloves", "kemer": "belt", "canta": "bag",
    "semsiye": "umbrella", "gozluk": "glasses",
    # --- teknoloji ---
    "bilgisayar": "computer", "laptop": "laptop", "telefon": "phone",
    "tablet": "tablet", "ekran": "screen", "klavye": "keyboard",
    "fare": "mouse", "internet": "internet", "wifi": "wifi",
    "sifre": "password", "uygulama": "app", "yazilim": "software",
    "site": "website", "fotograf": "photo", "kamera": "camera",
    "video": "video", "mesaj": "message", "eposta": "email", "sarj": "charge",
    "kablo": "cable", "batarya": "battery", "yazici": "printer",
    "kulaklik": "headphone",
    # --- ulaşım / seyahat ---
    "araba": "car", "arac": "car", "bisiklet": "bike",
    "motosiklet": "motorbike", "otobus": "bus", "tren": "train",
    "ucak": "plane", "bilet": "ticket", "pasaport": "passport",
    "valiz": "suitcase", "otel": "hotel", "tatil": "holiday",
    "seyahat": "travel", "yolculuk": "journey", "taksi": "taxi",
    "lastik": "tyre", "fren": "brake", "motor": "engine",
    "benzin": "petrol", "ehliyet": "licence", "otopark": "parking",
    "istasyon": "station", "havaalani": "airport",
    # --- hayvanlar ---
    "kedi": "cat", "kopek": "dog", "tavsan": "rabbit", "hamster": "hamster",
    "papagan": "parrot", "kus": "bird", "at": "horse", "inek": "cow",
    "koyun": "sheep", "hayvan": "animal", "evcil hayvan": "pet",
    # --- okul / iş ---
    "okul": "school", "ogrenci": "student", "ogretmen": "teacher",
    "sinav": "exam", "ders": "lesson", "universite": "university",
    "odev": "homework", "mezuniyet": "graduation", "sinif": "class",
    "kres": "nursery", "anaokulu": "nursery", "burs": "scholarship",
    # --- fiiller (mastar) ---
    "yapmak": "make", "etmek": "do", "gitmek": "go", "gelmek": "come",
    "almak": "get", "vermek": "give", "istemek": "want", "sevmek": "like",
    "bilmek": "know", "dusunmek": "think", "soylemek": "say", "demek": "say",
    "gormek": "see", "bakmak": "look", "icmek": "drink",
    "uyumak": "sleep", "calismak": "work", "kosmak": "run",
    "yurumek": "walk", "pisirmek": "cook", "temizlemek": "clean",
    "yikamak": "wash", "kirmak": "break", "acmak": "open",
    "kapatmak": "close", "baslamak": "start", "durmak": "stop",
    "bitmek": "finish", "odemek": "pay", "satmak": "sell",
    "kiralamak": "rent", "tasinmak": "move", "ucmak": "fly",
    "surmek": "drive", "binmek": "ride", "okumak": "read",
    "yazmak": "write", "dinlemek": "listen", "izlemek": "watch",
    "oynamak": "play", "denemek": "try", "kullanmak": "use",
    "bulmak": "find", "kaybetmek": "lose", "kazanmak": "win",
    "oturmak": "sit", "beklemek": "wait", "sormak": "ask",
    "anlamak": "understand", "ogrenmek": "learn", "unutmak": "forget",
    "hissetmek": "feel", "aglamak": "cry", "gulmek": "laugh",
    "bagirmak": "shout", "tartismak": "argue",
    # --- sıfatlar ---
    "buyuk": "big", "kucuk": "small", "uzun": "long", "kisa": "short",
    "yuksek": "high", "alcak": "low", "yeni": "new", "eski": "old",
    "genc": "young", "yasli": "old", "hizli": "fast", "yavas": "slow",
    "sicak": "hot", "soguk": "cold", "ilik": "warm", "islak": "wet",
    "kuru": "dry", "kirli": "dirty", "kolay": "easy", "zor": "hard",
    "agir": "heavy", "hafif": "light", "guclu": "strong", "zayif": "weak",
    "saglikli": "healthy", "sagliksiz": "unhealthy",
    "tehlikeli": "dangerous", "guvenli": "safe", "acik": "open",
    "kapali": "closed", "dolu": "full", "bos": "empty", "guzel": "nice",
    "cirkin": "ugly",
    # --- doğa / çevre ---
    "gunes": "sun", "yagmur": "rain", "kar": "snow", "ruzgar": "wind",
    "hava": "weather", "sicaklik": "temperature", "bulut": "cloud",
    "firtina": "storm", "sis": "fog", "deniz": "sea", "gol": "lake",
    "nehir": "river", "dag": "mountain", "orman": "forest", "park": "park",
    "sokak": "street", "cadde": "street", "yol": "road", "sehir": "city",
    "kasaba": "town", "koy": "village", "ulke": "country",
    "dunya": "world",
    # --- boş zaman / ölçü ---
    "kitap": "book", "film": "film", "muzik": "music", "sarki": "song",
    "oyun": "game", "spor": "sport", "futbol": "football",
    "basketbol": "basketball", "yuzme": "swimming", "kosu": "running",
    "yuruyus": "walk", "egzersiz": "exercise", "fitness": "fitness",
    "yoga": "yoga", "hedef": "goal", "plan": "plan", "fikir": "idea",
    "soru": "question", "cevap": "answer", "sorun": "problem",
    "problem": "problem", "yardim": "help", "tavsiye": "advice",
    "oneri": "suggestion", "kilo": "weight", "gram": "gram",
    "kilogram": "kilo", "litre": "litre", "derece": "degree",
    "santigrat": "celsius", "metre": "metre", "santimetre": "centimetre",
    "gun": "day", "hafta": "week", "ay": "month", "yil": "year",
    "dakika": "minute", "saniye": "second", "saat": "hour",
    "diyet": "diet", "kalori": "calories", "protein": "protein",
    "vitamin": "vitamin", "karbonhidrat": "carb",
    "bugun": "today", "yarin": "tomorrow", "dun": "yesterday",
    "gece": "night", "sabah": "morning", "aksam": "evening",
    "oglen": "noon", "ogleden sonra": "afternoon", "simdi": "now",
    "erken": "early", "gec": "late",
    # --- yaygın çekimli biçimler ---
    "agriyor": "hurts", "agrir": "hurts", "aciyor": "hurts", "acir": "hurts",
    "sizliyor": "aches", "kasiyor": "itches", "kasiniyor": "itches",
    "sismis": "is swollen", "sisti": "is swollen", "kizardi": "is red",
    "kizarmis": "is red", "uyusmus": "is numb", "uyusuyor": "is numb",
    "kaniyor": "is bleeding", "kirilmis": "is broken", "kirildi": "is broken",
    "burkulmus": "is sprained", "hastayim": "i am ill",
    "kotuyum": "i feel bad", "yorgunum": "i am tired",
    "bitkinim": "i am exhausted", "acim": "i am hungry",
    "susadim": "i am thirsty", "uykum var": "i am sleepy",
    "istiyorum": "i want", "lazim": "i need", "gerekiyor": "i need",
    "bilmiyorum": "i dont know", "anlamiyorum": "i dont understand",
    "anladim": "i understand", "yapamiyorum": "i cant do it",
    "bozuk": "broken", "makine": "machine", "moralim": "mood",
    "hissediyorum": "feel", "saklamak": "keep", "saklanir": "keep",
    "tutulur": "keep", "konur": "keep", "calismiyor": "not working",
    "arizali": "broken", "kirik": "broken",
    # --- sık kullanılan kısa sözcükler ve çekimler ---
    "bir": "a", "sey": "thing", "zaman": "time", "insan": "person",
    "adam": "man", "kadin": "woman", "erkek": "man", "bitti": "finished",
    "bitiyor": "finishing", "gitti": "gone", "gidiyor": "going",
    "geliyor": "coming", "degil": "not", "mi": "", "mu": "", "miyim": "",
    "musun": "", "misin": "", "yapiyorum": "i am doing",
    "calisiyorum": "i am working", "gidiyorum": "i am going",
    "geliyorum": "i am coming", "yoruldum": "i am tired",
    "aciktim": "i am hungry", "sikildim": "i am bored",
    "uzuldum": "i am sad", "sevdim": "i like it",
    "her gun": "every day", "her hafta": "every week",
    "her zaman": "always", "ne zaman": "when",
    "uyuyamiyorum": "i cant sleep", "uyumuyor": "wont sleep",
    "stresliyim": "i am stressed", "endiseliyim": "i am worried",
    "kaygiliyim": "i am anxious", "uzgunum": "i feel sad",
    "mutluyum": "i feel happy", "kizginim": "i feel angry",
    "sinirliyim": "i feel angry", "gerginim": "i am tense",
    "doktora": "to a doctor", "gitmeli": "should i go",
    "gitmeliyim": "i should go", "cikarildim": "i was made redundant",
}

# Bilinen İngilizce sözcükler: karışık bir satırda ("milk nasıl saklanır") Türkçe olmayan
# sözcük atılmaz, olduğu gibi korunur. Sözlükten türetilir ki elle liste büyümesin.
_ENGLISH = lexicon.CORE_WORDS | frozenset(
    word for word in lexicon.COMMON.split() if word.isalpha())

# Türkçede tek tek çevrilmesi yanlış olan çok sözcüklü adlar. Sözcük çevirisinden önce
# değiştirilirler ("çamaşır makinesi" -> "washing machine").
_PHRASE_WORDS = (
    ("camasir makinesi", "washing machine"),
    ("bulasik makinesi", "dishwasher"),
    ("kurutma makinesi", "dryer"),
    ("elektrik supurgesi", "hoover"),
    ("yatak odasi", "bedroom"),
    ("aksam yemegi", "dinner"),
    ("ogle yemegi", "lunch"),
    ("meyve suyu", "juice"),
    ("dis eti", "gum"),
    ("agri kesici", "painkiller"),
    ("panik atak", "panic attack"),
    ("kilo vermek", "lose weight"),
    ("kilo veririm", "lose weight"),
    ("zayiflamak", "lose weight"),
    ("kan basinci", "blood pressure"),
    ("seker hastaligi", "diabetes"),
    ("evcil hayvan", "pet"),
    ("is gorusmesi", "job interview"),
    ("her sey", "everything"),
    ("ne kadar", "how much"),
)

# Tek başına görüldüğünde satırın Türkçe olduğunu kesinleştiren sözcükler. İngilizcede de
# geçen (is, at, can, bin, not, son, kilo ...) sözcükler buraya alınmaz.
SURE_WORDS = frozenset("""
merhaba selam selamlar gunaydin tesekkurler tesekkur sagol eyvallah lutfen pardon
nasilsin naber nasil neden nicin nerede nereye nereden hangi kadar icin degil evet
hayir tamam peki gorusuruz hoscakal yok var bir bu ne kim kac cunku fakat
ancak eger veya yada aile anne kardes yemek ekmek sut zayiflamak diyet
uzgun mutlu kizgin sinirli stresli endiseli yorgun hasta doktor agri ates
moralim bozuk cok yorgunum
sepsis septisemi dokuntu nobet hamileyim gebelik gebeligimde kanamam kanama
gogsum gogsumde sikisiyor sikisti uyustu uyusuyor sarkiyor basamiyorum
konusamiyorum sisiyor bayildim bayilacak nefes
""".split())

_NUMBERS = re.compile(r"[0-9]+(?:[.,][0-9]+)*")
_WORD = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)?")


def _is_turkish(folded, typed):
    """Satır Türkçe mi: Türkçe harf, kesin sözcük ya da sözlük kapsamına bakılır."""
    if has_turkish_letters(typed):
        return True
    words = [word for word in _WORD.findall(folded) if not word.isdigit()]
    if not words:
        return False
    if any(word in SURE_WORDS for word in words):
        return True
    if any(_verb_english(word) for word in words):
        return True
    hits = sum(1 for word in words if word in TO_ENGLISH)
    return hits >= 2 and hits * 2 >= len(words)


def is_turkish(text):
    """Satırın Türkçe okunması gerekip gerekmediği."""
    folded = fold(text)
    return _is_turkish(folded, str(text or ""))


# ---------------------------------------------------------------------------
# Türkçe fiil çekimleri
# ---------------------------------------------------------------------------
#
# Sağlık ve güvenlik satırları neredeyse her zaman bir olay anlatır ("pil yuttum",
# "elim yandı", "kafamı vurdum") ve bilgi tabanı bu olayları İngilizce geçmiş zamanla
# tanır. Ek soyma tek başına yetmiyor: "yuttum" -> "yut" gövdesini bulur ama gövde bir
# ada değil bir eyleme karşılık gelir. Aşağıdaki tablo gövdeyi ve üç İngilizce biçimini
# tutar (taban, geçmiş, şimdiki); ekler `_VERB_ENDINGS` ile çözülür.
_VERBS = (
    ("yut", "swallow", "swallowed", "swallowing"),
    ("yan", "burn", "burnt", "burning"),
    ("kir", "break", "broke", "breaking"),
    ("vur", "hit", "hit", "hitting"),
    ("isir", "bite", "bit", "biting"),
    ("dus", "fall", "fell", "falling"),
    ("kan", "bleed", "bled", "bleeding"),
    ("sars", "shake", "shook", "shaking"),
    ("bayil", "faint", "fainted", "fainting"),
    ("kus", "vomit", "vomited", "vomiting"),
    ("oksur", "cough", "coughed", "coughing"),
    ("hapsir", "sneeze", "sneezed", "sneezing"),    ("kes", "cut", "cut", "cutting"),
    ("bogul", "choke", "choked", "choking"),
    ("uyan", "wake", "woke", "waking"),
    ("uyu", "sleep", "slept", "sleeping"),
    ("ic", "drink", "drank", "drinking"),
    ("ye", "eat", "ate", "eating"),
    ("al", "take", "took", "taking"),
    ("gel", "come", "came", "coming"),
    ("git", "go", "went", "going"),
    ("dur", "stop", "stopped", "stopping"),
    ("kurtul", "get rid", "got rid", "getting rid"),
)

# Ekler uzundan kısaya denenir. Katlanmış yazıda ünlü uyumu iki biçime iner
# ("kırdım"/"kirdim" -> dim, "vurdum" -> dum); (d|t) ve (m|n) yumuşamayı taşır.
_VERB_ENDINGS = (
    (r"(?:d|t)(?:i|u)ler$", "past3pl"),
    (r"(?:d|t)(?:i|u)m$", "past1"),
    (r"(?:d|t)(?:i|u)k$", "past1pl"),
    (r"(?:d|t)(?:i|u)n$", "past2"),
    (r"(?:d|t)(?:i|u)$", "past3"),
    (r"(?:m|n)(?:i|u)yorum$", "neg1"),
    (r"(?:i|u)yorum$", "pres1"),
    (r"(?:i|u)yorsun$", "pres2"),
    (r"(?:i|u)yorlar$", "pres3pl"),
    (r"(?:m|n)(?:i|u)yor$", "neg3"),
    (r"(?:i|u)yor$", "pres3"),
    (r"(?:i|u)nc[ae]$", "when1"),
    (r"(?:m|y)[ae]k$", "inf"),
    (r"(?:i|u)r$", "aor3"),
)


def _verb_english(token):
    """Çekimli bir fiilin İngilizce karşılığı ("kırdım" -> "i broke"), yoksa boş dize."""
    token = fold(token).strip("'")
    if len(token) < 3:
        return ""
    for stem, base, past, ing in _VERBS:
        heads = (stem, stem + stem[-1]) if stem[-1] in CONSONANTS else (stem,)
        for head in heads:
            if not token.startswith(head):
                continue
            rest = token[len(head):]
            for pattern, form in _VERB_ENDINGS:
                if not re.fullmatch(pattern, rest):
                    continue
                return {
                    "past1": "i " + past,
                    "past1pl": "we " + past,
                    "past2": "you " + past,
                    "past3": past,
                    "past3pl": "they " + past,
                    "pres1": "i am " + ing,
                    "pres2": "you are " + ing,
                    "pres3": "is " + ing,
                    "pres3pl": "are " + ing,
                    "neg1": "i am not " + ing,
                    "neg3": "is not " + ing,
                    "when1": "when i " + base,
                    "inf": base,
                    "aor3": base,
                }[form]
    return ""


# ---------------------------------------------------------------------------
# Sözcük çevirisi
# ---------------------------------------------------------------------------

def word_english(token):
    """Bir Türkçe sözcüğün İngilizce karşılığı, yoksa boş dize."""
    token = fold(token).strip("'")
    if not token:
        return ""
    direct = TO_ENGLISH.get(token)
    if direct is not None:
        return direct
    # Çekimli fiil, ada benzeyen bir gövdeden önce denenir: "yandı" -> "burnt",
    # "yan" (yan) gövdesine düşüp "side" olmasın.
    verb = _verb_english(token)
    if verb:
        return verb
    for candidate in stems(token):
        found = TO_ENGLISH.get(candidate)
        if found is not None:
            return found
    return ""


def english_of(text):
    """Bir Türkçe söz öbeğini, bilinen sözcüklerden oluşan İngilizce öbeğe çevirir."""
    folded = fold(text)
    for turkish_phrase, english in _PHRASE_WORDS:
        folded = re.sub(r"\b" + re.escape(turkish_phrase) + r"\b", " " + english + " ", folded)
    out = []
    for token in _WORD.findall(folded):
        if token.isdigit():
            out.append(token)
            continue
        found = word_english(token)
        if found:
            out.extend(found.split())
        elif token in _ENGLISH:
            # Karışık bir satır: İngilizce sözcük olduğu gibi kalır.
            out.append(token)
    return " ".join(out)


# ---------------------------------------------------------------------------
# Kalıplar
# ---------------------------------------------------------------------------

def _say(english):
    def build(_match):
        return english
    return build


def _how_to(match):
    verb = _HOW_VERB.get(match.group("verb"), "do")
    what = english_of(match.group("what"))
    return ("how do i %s %s" % (verb, what)).strip()


def _what_is(match):
    what = english_of(match.group("what"))
    return ("what is %s" % what).strip() if what else ""


def _where_is(match):
    what = english_of(match.group("what"))
    return ("where is %s" % what).strip() if what else ""


def _is_there(match):
    what = english_of(match.group("what"))
    return ("is there %s" % what).strip() if what else ""


def _i_need(match):
    what = english_of(match.group("what"))
    return ("i need %s" % what).strip() if what else ""


def _i_want(match):
    what = english_of(match.group("what"))
    return ("i want %s" % what).strip() if what else ""


def _i_want_to(match):
    verb = _TO_VERB.get(match.group("verb"), "do")
    what = english_of(match.group("what"))
    return ("i want to %s %s" % (verb, what)).strip()


def _how_long(match):
    what = english_of(match.group("what"))
    return ("how long does %s last" % what).strip() if what else ""


def _how_long_keep(match):
    what = english_of(match.group("what"))
    return ("how long can i keep %s" % what).strip() if what else ""


def _my_part(match):
    part = english_of(match.group("part"))
    verb = _PART_VERB.get(match.group("verb"), "hurts")
    return ("my %s %s" % (part, verb)).strip() if part else ""


def _did_it_to_my_part(match):
    """"kolumu kırdım" -> "i broke my arm"; "elim yandı" -> "i burnt my hand"."""
    part = english_of(match.group("part"))
    verb = _DID_TO_PART.get(match.group("verb"), "")
    return ("i %s my %s" % (verb, part)).strip() if part and verb else ""


def _pet_bit_me(match):
    """"köpeğim beni ısırdı" -> "my dog bit me" (bilgi tabanı "bit me" öbeğini arıyor)."""
    pet = _PET.get(match.group("pet"), "dog")
    verb = "scratched" if match.group("verb") == "tirmaladi" else "bit"
    return "my %s %s me" % (pet, verb)


def _someone_banged_their_head(match):
    """"oğlum kafasını vurdu" -> "my son hit his head"."""
    who = english_of(match.group("who"))
    return ("my %s hit his head" % who).strip() if who else "hit his head"


def _feel(match):
    english = _FEELINGS_TO_SAY.get(match.group("feel"))
    return english or ""


def _symptom(match):
    english = _SYMPTOMS.get(match.group("symptom"))
    return english or ""


def _broken(match):
    thing = english_of(match.group("thing"))
    return ("%s is broken" % thing).strip() if thing else ""


def _cant_pay(match):
    thing = english_of(match.group("thing"))
    return ("i cant pay %s" % thing).strip() if thing else "i cant pay"


def _where_keep(match):
    what = english_of(match.group("what"))
    return ("where do i keep %s" % what).strip() if what else ""


_HOW_VERB = {
    "yapilir": "make", "pisirilir": "cook", "temizlenir": "clean",
    "kullanilir": "use", "kurulur": "set up", "acilir": "open",
    "kapatilir": "close", "cozulur": "fix", "hazirlanir": "make",
    "kaynatilir": "boil", "kizartilir": "fry", "tamir edilir": "fix",
    "saklanir": "keep",
}

_TO_VERB = {
    "yapmak": "make", "pisirmek": "cook", "almak": "get", "ogrenmek": "learn",
    "denemek": "try", "kullanmak": "use", "temizlemek": "clean",
    "tamir etmek": "fix", "kaynatmak": "boil", "kizartmak": "fry",
}

_PART_VERB = {
    "agriyor": "hurts", "agrir": "hurts", "aciyor": "hurts", "acir": "hurts",
    "sizliyor": "aches", "kasiyor": "itches", "kasiniyor": "itches",
    "sismis": "is swollen", "sisti": "is swollen", "kizardi": "is red",
    "kizarmis": "is red", "uyusmus": "is numb", "uyusuyor": "is numb",
    "kaniyor": "is bleeding", "kirilmis": "is broken", "kirildi": "is broken",
    "burkulmus": "is sprained",
}

# Bir vücut bölümüne yapılan şey, birinci kişi: "kolumu kırdım" -> i broke my arm.
_DID_TO_PART = {
    "yandi": "burnt", "yanmis": "burnt", "yaktim": "burnt",
    "kirdim": "broke", "kirildi": "broke", "burktum": "sprained",
    "kestim": "cut", "vurdum": "hit", "carptim": "hit", "dusurdum": "dropped",
}

# "köpeğim beni ısırdı" gibi bir cümlede hayvanın adı İngilizceye çevrilir.
_PET = {
    "kopegim": "dog", "kopek": "dog", "kedim": "cat", "kedi": "cat",
    "tavsanim": "rabbit", "kusum": "bird", "at": "horse",
}

_FEELINGS_TO_SAY = {
    "uzgunum": "i feel sad", "mutsuzum": "i feel unhappy",
    "mutluyum": "i feel happy", "kizginim": "i feel angry",
    "sinirliyim": "i feel angry", "stresliyim": "i am stressed",
    "endiseliyim": "i am worried", "kaygiliyim": "i am anxious",
    "korkuyorum": "i am scared", "yalnizim": "i am lonely",
    "yorgunum": "i am tired", "bitkinim": "i am exhausted",
    "uykum var": "i am sleepy", "moralim bozuk": "i feel low",
    "keyfim yok": "i feel low", "kotuyum": "i feel bad",
    "iyiyim": "i am fine", "hastayim": "i am ill",
    "kendimi kotu hissediyorum": "i feel bad",
    "kendimi iyi hissetmiyorum": "i feel unwell",
    "kendimi yalniz hissediyorum": "i feel lonely",
    "hicbir sey yapmak istemiyorum": "i dont want to do anything",
    "agliyorum": "i am crying",
    "panik atak geciriyorum": "i am having a panic attack",
    "kaygim cok yuksek": "i am very anxious",
    "depresyondayim": "i am depressed",
}

_SYMPTOMS = {
    "atesim var": "i have a fever", "atesim cikti": "i have a fever",
    "midem bulaniyor": "i feel sick",
    "ishalim": "i have diarrhoea", "kabizim": "i am constipated",
    "oksuruyorum": "i have a cough", "gribim": "i have flu",
    "nezleyim": "i have a cold", "basim agriyor": "my head hurts",
    "basim donuyor": "i feel dizzy", "nefes alamiyorum": "i cant breathe",
    "nefes darligi cekiyorum": "i am breathless",
    "uyuyamiyorum": "i cant sleep", "hic uyuyamiyorum": "i cant sleep",
    "kasiniyorum": "i am itching", "karnim agriyor": "my stomach hurts",
    "disim agriyor": "my tooth hurts", "bogazim agriyor": "my throat hurts",
    "sirtim agriyor": "my back hurts", "omzum agriyor": "my shoulder hurts",
    "dizim agriyor": "my knee hurts", "kafam agriyor": "my head hurts",
    "midem agriyor": "my stomach hurts", "kulagim agriyor": "my ear hurts",
    "gozum agriyor": "my eye hurts", "belim agriyor": "my back hurts",
    "kalbim hizli atiyor": "my heart is racing",
    "bayilacak gibi hissediyorum": "i feel faint",
}

# Tam satır kalıpları: katlanmış, noktalama ayıklanmış bir cümleye `fullmatch` ile uygulanır.
_RULES = [
    # --- kriz / kendine zarar (önce gelir, hiçbir şey onları gölgelemez) ---
    (re.compile(r"intihar etmek istiyorum|intihar etmeyi dusunuyorum|intihar dusuncesi"), _say("i want to kill myself")),
    (re.compile(r"intihar"), _say("suicide")),
    (re.compile(r"kendimi oldurmek istiyorum|kendimi oldurecegim"), _say("i want to kill myself")),
    (re.compile(r"kendime zarar vermek istiyorum|kendimi kesiyorum|kendimi kesmek istiyorum"), _say("i want to hurt myself")),
    (re.compile(r"olmek istiyorum|olecegim|olum istiyorum"), _say("i want to die")),
    (re.compile(r"yasamak istemiyorum|yasiyor olmak istemiyorum"), _say("i dont want to be here")),
    (re.compile(r"her sey bitsin istiyorum|hersey bitsin|artik yasamak istemiyorum"), _say("i want it all to end")),
    (re.compile(r"hayatimdan biktim|yasamaktan biktim"), _say("i am sick of my life")),
    # --- kriz: acil kartlara götüren bedensel satırlar ---
    # Her kalıp, bilgi tabanının gerçekten acil kartına bağladığı bir İngilizce satıra çevrilir;
    # yanlış eşleme yeni bir tıbbi iddia doğuracağı için yalnızca doğrulanmış satırlar var.
    (re.compile(r"(?:gogsum(?:de)?\s+(?:cok\s+)?(?:sikisiyor|sikisti|agriyor|agridi|sizliyor)"
                r"|gogsumde\s+(?:sikisma|agri|basinc)\s+(?:var|hissediyorum)"
                r"|gogsumde\s+(?:bir\s+)?(?:sikisma|agri)\s+var)"), _say("my chest hurts")),
    (re.compile(r"(?:yuzumun\s+bir\s+tarafi|yuzum|agzim)\s+(?:sarkiyor|kaydi|egildi)"
                r"|peltek\s+konusuyorum"), _say("my face is drooping")),
    (re.compile(r"(?:sol\s+|bir\s+)?kolum\s+(?:uyustu|uyusuyor|hissiz|uyusuk)"),
     _say("my left arm is numb")),
    (re.compile(r"konusamiyorum|konusmakta\s+zorlaniyorum|kelimeleri\s+cikaramiyorum"),
     _say("i cant speak properly")),
    (re.compile(r"(?:hamileyim|gebe(?:yim)?|gebeligimde)\s+(?:.*?\s+)?kanamam\s+var"
                r"|(?:hamilelikte|gebelikte)\s+kanama\w*"), _say("i am bleeding in pregnancy")),
    (re.compile(r"(?:ates\w*(?:\s+var)?\s+ve\s+dokuntu\w*(?:\s+var)?"
                r"|dokuntu\w*(?:\s+var)?\s+ve\s+ates\w*(?:\s+var)?"
                r"|atesle\s+birlikte\s+dokuntu\w*)"), _say("my child has a fever and a rash")),
    (re.compile(r"(?:bogazim|girtlagim)\s+(?:sisiyor|sisti|sismis)"), _say("my throat is swelling")),
    (re.compile(r"(?:dudaklarim|dilim|yuzum)\s+(?:sisiyor|sisti|sismis)"), _say("my lips are swelling")),
    (re.compile(r"(?:sepsis|septisemi)\s+(?:oldum|oldugumu\s+dusunuyorum|geciriyorum)"
                r"|kanim\s+zehirlendi"), _say("i think i have sepsis")),
    (re.compile(r"(?:dusup|duserek|dusunce)\s+kafami\s+(?:vurdum|carptim)"
                r"|kafami\s+(?:cok\s+)?sert\s+vurdum"), _say("i fell and hit my head")),
    (re.compile(r"(?:bacagima|ayagima|ustune)\s+(?:basamiyorum|agirlik\s+veremiyorum)"),
     _say("i cant put weight on it")),
    (re.compile(r"(?:aniden|birden)\s+(?:cok\s+)?(?:siddetli\s+)?basim\s+agridi"
                r"|basim\s+(?:aniden|birden)\s+(?:cok\s+)?(?:siddetli\s+)?agriyor"
                r"|hayatim(?:in)?\s+en\s+kotu\s+bas\s+agrisi"), _say("i have a sudden severe headache")),
    (re.compile(r"(?:ben\s+)?nobet\s+geciriyorum|(?:esim|oglum|kizim|annem|babam|arkadasim)"
                r"\s+nobet\s+geciriyor"), _say("i am having a seizure")),
    (re.compile(r"nobet\s+gecirdim"), _say("i just had a fit")),
    (re.compile(r"(?:asiri\s+doz\s+aldim|fazla\s+ilac\s+aldim|fazla\s+ilac\s+ictim"
                r"|cok\s+fazla\s+ilac\s+aldim)"), _say("i took an overdose")),
    # --- selamlaşma ---
    (re.compile(r"merhaba|selam|selamlar|hey|alo"), _say("hello")),
    (re.compile(r"gunaydin"), _say("good morning")),
    (re.compile(r"iyi aksamlar|iyi aksam"), _say("good evening")),
    (re.compile(r"iyi geceler"), _say("good night")),
    (re.compile(r"nasilsin|nasilsiniz|naber|ne haber|nasil gidiyor|nasil gidiyorsun"),
     _say("how are you")),
    (re.compile(r"iyiyim|iyiyim sen nasilsin|fena degil|idare eder"), _say("i am fine")),
    (re.compile(r"tesekkurler|tesekkur ederim|cok tesekkurler|cok sagol|sagol|sag ol|eyvallah|tsk"),
     _say("thanks")),
    (re.compile(r"lutfen|rica ederim"), _say("please")),
    (re.compile(r"ozur dilerim|pardon|kusura bakma|affedersin"), _say("sorry")),
    (re.compile(r"hoscakal|gule gule|gorusuruz|gorusmek uzere|iyi gunler|kendine iyi bak|bay bay"),
     _say("bye")),
    (re.compile(r"evet|tabii|tabi|aynen|kesinlikle"), _say("yes")),
    (re.compile(r"hayir|yok|olmaz"), _say("no")),
    (re.compile(r"tamam|ok|okey|peki|olur"), _say("ok")),
    (re.compile(r"sen kimsin|kimsin|adin ne|ismin ne|adın ne"), _say("what is your name")),
    (re.compile(r"ne yapiyorsun|napiyorsun|ne yaptin|naptin"), _say("what are you doing")),
    (re.compile(r"yardim eder misin|yardimci olur musun|yardim edebilir misin|bana yardim et"),
     _say("can you help me")),
    (re.compile(r"yardim lazim|yardima ihtiyacim var|yardim istiyorum"), _say("i need help")),
    (re.compile(r"ne yapmaliyim|ne yapmam lazim|ne yapabilirim"), _say("what should i do")),
    (re.compile(r"anlamiyorum|anlamadim|ne demek istiyorsun"), _say("i dont understand")),
    (re.compile(r"bilmiyorum|bilmem"), _say("i dont know")),
    (re.compile(r"bunu yapamam|yapamiyorum"), _say("i cant do it")),
    # --- kilo / diyet ---
    (re.compile(r"nasil kilo veririm|kilo nasil verilir|nasil zayiflarim|"
                r"nasil zayiflayabilirim|kilo vermek istiyorum|"
                r"kilo vermek icin ne yapmaliyim|zayiflamak icin ne yapmaliyim"),
     _say("how do i lose weight")),
    (re.compile(r"canim(?: cok)? sikiliyor|sikildim"), _say("i am bored")),
    (re.compile(r"cok aciktim"), _say("i am very hungry")),
    (re.compile(r"isten cikarildim|isten atildim|isimden cikarildim|issiz kaldim"),
     _say("i lost my job")),
    (re.compile(r"bebegim uyumuyor|bebek uyumuyor"), _say("my baby wont sleep")),
    (re.compile(r"kopegim yemek yemiyor|kopegim yemiyor"), _say("my dog is not eating")),
    (re.compile(r"kedim yemek yemiyor|kedim yemiyor"), _say("my cat is not eating")),
    (re.compile(r"kopegim yemiyor|kopegim hasta"), _say("my dog is ill")),
    (re.compile(r"sinavim var ve stresliyim|sinavim var cok stresliyim|"
                r"sinavim var ve endiseliyim"), _say("i have an exam and i am stressed")),
    (re.compile(r"sinavim var"), _say("i have an exam")),
    (re.compile(r"doktora gitmeli miyim|doktora gitmeliyim mi|hastaneye gitmeli miyim"),
     _say("should i see a doctor")),
    (re.compile(r"param yok ne yapmaliyim"), _say("i have no money what should i do")),
    (re.compile(r"param yok|param kalmadi"), _say("i have no money")),
    (re.compile(r"kimse beni sevmiyor"), _say("nobody likes me")),
    (re.compile(r"ise yaramazim|kendimi degersiz hissediyorum"), _say("i feel useless")),
    (re.compile(r"basarisizim"), _say("i am a failure")),
    (re.compile(r"kendimi yalniz hissediyorum"), _say("i feel lonely")),
    (re.compile(r"yoruldum"), _say("i am tired")),
    (re.compile(r"aciktim"), _say("i am hungry")),
    (re.compile(r"uzuldum"), _say("i feel sad")),
    # --- ruh hâli ---
    (re.compile(r"(?:ben\s+)?(?P<feel>uzgunum|mutsuzum|mutluyum|kizginim|sinirliyim|stresliyim|"
                r"endiseliyim|kaygiliyim|korkuyorum|yalnizim|yorgunum|bitkinim|uykum var|"
                r"moralim bozuk|keyfim yok|kotuyum|iyiyim|hastayim|"
                r"kendimi kotu hissediyorum|kendimi iyi hissetmiyorum|"
                r"kendimi yalniz hissediyorum|hicbir sey yapmak istemiyorum|"
                r"agl[iı]yorum|panik atak ge[cç]iriyorum|depresyondayim)"),
     _feel),
    # --- belirtiler ---
    (re.compile(r"(?P<symptom>atesim var|atesim cikti|midem bulaniyor|midem bulan[iı]yor|"
                r"ishalim|kabizim|oksuruyorum|gribim|nezleyim|basim donuyor|"
                r"nefes alamiyorum|nefes darligi cekiyorum|uyuyamiyorum|hic uyuyamiyorum|"
                r"kasiniyorum|kalbim hizli atiyor|bayilacak gibi hissediyorum)"),
     _symptom),
    # --- vücut bölümüne yapılan şey: "kolumu kırdım", "elim yandı" ---
    # Fiil çekimi tek başına "arm i broke" verir; bilgi tabanı "i broke my arm" öbeğini
    # aradığı için iyelik burada kurulur.
    (re.compile(r"(?P<part>[a-z]+?)(?:imi|umu|ini|unu|mi|mu|im|um|i|u)\s+"
                r"(?P<verb>yandi|yanmis|yaktim|kirdim|kirildi|burktum|kestim|vurdum|carptim|"
                r"dusurdum)$"),
     _did_it_to_my_part),
    (re.compile(r"(?P<pet>kopegim|kopek|kedim|kedi|tavsanim|kusum|at)\s+(?:beni\s+)?"
                r"(?P<verb>isirdi|tirmaladi)$"), _pet_bit_me),
    (re.compile(r"(?P<who>oglum|kizim|cocugum|bebegim|esim|annem|babam|kardesim)\s+"
                r"kafasini\s+(?:vurdu|carpti|carptirdi)$"), _someone_banged_their_head),
    # --- sahiplik + ağrı: "başım ağrıyor" -> "my head hurts" ---
    (re.compile(r"(?P<part>[a-z]+?)(?:im|um|m|i|u|si|su)?\s+"
                r"(?:cok|asiri|biraz|hafif|fena)?\s*"
                r"(?P<verb>agriyor|agrir|aciyor|acir|sizliyor|kasiyor|kasiniyor|"
                r"sismis|sisti|kizardi|kizarmis|uyusmus|uyusuyor|kaniyor|"
                r"kirilmis|kirildi|burkulmus)"),
     _my_part),
    # --- sağlık olayları: fiil çekimi tek başına yetmediğinde ---
    # "eşim nefes almıyor" kelime kelime "partner breath is not taking" olurdu; olayın
    # kendisi ("not breathing") bilgi tabanının aradığı şey.
    (re.compile(r"(?:.*\s)?(?:nefes\s+)?(?:alm[iu]yor|alam[iu]yor)$"), _say("not breathing")),
    (re.compile(r"nefes\s+al[a-z]*miyorum|nefes\s+alamiyorum|nefes\s+almiyorum"),
     _say("i cant breathe")),
    (re.compile(r"(?:bebegim|bebek)[a-z]*\s+.*(?:sarsmak|sallamak)\s+istiyorum"),
     _say("i want to shake the baby")),
    (re.compile(r"(?:bebegim|bebek|oglum|cocugum)?\s*susmuyor"), _say("my baby wont stop crying")),
    (re.compile(r"(?:sarsmak|sallamak)\s+istiyorum"), _say("i want to shake the baby")),
    (re.compile(r"(?:kafami|basimi)\s+(?:vurdum|carptim|carptirdim)"), _say("i hit my head")),
    (re.compile(r"(?:kafasini|basini)\s+(?:vurdu|carpti)"), _say("hit head")),
    (re.compile(r"(?:pil|battery|dugme\s+pil)\s+(?:yuttum|yuttu)"),
     _say("i swallowed a battery")),
    (re.compile(r"(?:madeni\s+para|dis|cam|igne|jilet|vida|tirnak)\s+yuttu"),
     _say("swallowed it")),
    (re.compile(r"kan\s+(?:kusuyor|kusuyorum|kusuyoruz)"), _say("vomiting blood")),
    (re.compile(r"kendimi\s+(?:cok\s+)?kotu\s+hissediyorum"), _say("i feel really bad")),
]

# Kısmi (tam satır olmayan) kalıplar; önce `_RULES`, sonra bunlar denenir.
_PARTIAL = [
    (re.compile(r"(?P<what>.+?)\s+nasil\s+"
                r"(?P<verb>yapilir|pisirilir|temizlenir|kullanilir|kurulur|acilir|"
                r"kapatilir|cozulur|hazirlanir|kaynatilir|kizartilir|saklanir|tamir edilir)"),
     _how_to),
    (re.compile(r"(?P<what>.+?)\s+ne\s+kadar\s+(?:sure\s+)?"
                r"(?P<verb>saklayabilirim|saklayabilir miyim|saklarim|bozulmadan durur)"),
     _how_long_keep),
    (re.compile(r"(?P<what>.+?)\s+ne\s+kadar\s+(?:sure(?:de|yi)?\s+)?"
                r"(?:kalir|dayanir|surer|tutar)"),
     _how_long),
    (re.compile(r"(?P<what>.+?)\s+nerede\s+(?:saklanir|saklanmali|tutulur|konur|durur)"),
     _where_keep),
    (re.compile(r"(?P<thing>.+?)\s+(?:bozuk|bozuldu|calismiyor|arizali|kirik)"),
     _broken),
    (re.compile(r"(?P<thing>.+?)\s+(?:odeyemiyorum|odeyemiyorum|odeyemem)"),
     _cant_pay),
    (re.compile(r"(?P<what>.+?)\s+(?P<verb>yapmak|pisirmek|almak|ogrenmek|denemek)\s+istiyorum"),
     _i_want_to),
    (re.compile(r"(?P<what>.+?)\s+istiyorum"), _i_want),
    (re.compile(r"(?P<what>.+?)\s+lazim"), _i_need),
    (re.compile(r"(?P<what>.+?)\s+var\s+mi"), _is_there),
    (re.compile(r"(?P<what>.+?)\s+nedir"), _what_is),
    (re.compile(r"(?P<what>.+?)\s+ne$"), _what_is),
    (re.compile(r"(?P<what>.+?)\s+nerede(?:dir)?"), _where_is),
]

# Noktalama bölünürken korunur: "merhaba, başım ağrıyor" iki ayrı cümle gibi okunur.
_CLAUSE_SPLIT = re.compile(r"([,.;!?]+)")


def _a_clause(clause):
    """Bir cümleyi (noktalamasız) İngilizceye çevirir; tanınmazsa sözcük sözcük dener."""
    folded = fold(clause).strip()
    if not folded:
        return ""
    for pattern, build in _RULES:
        match = pattern.fullmatch(folded)
        if match:
            return build(match)
    for pattern, build in _PARTIAL:
        match = pattern.search(folded)
        if match:
            return build(match)
    return english_of(folded)


def as_english(text):
    """Türkçe satırı anlama motorunun okuyacağı İngilizce satıra çevirir.

    İngilizce satırlar olduğu gibi döner. Noktalama korunur, böylece soru işareti ve ünlem
    okuması (`signals`) kaybolmaz.
    """
    typed = str(text or "")
    if not _is_turkish(fold(typed), typed):
        return typed
    pieces = _CLAUSE_SPLIT.split(typed)
    out = []
    for piece in pieces:
        if not piece:
            continue
        if _CLAUSE_SPLIT.fullmatch(piece):
            out.append(piece)
            continue
        english = _a_clause(piece)
        if english:
            out.append(english)
    line = " ".join("".join(out).split())
    # Hiçbir parça çevrilemediyse satırı olduğu gibi bırak: boş bir satır göndermek,
    # anlama motorunun hiçbir şey görmemesi demektir ("hamileyim" gibi tek sözcükler).
    return line or typed


def turkish_replies():
    """Türkçe yanıt katmanı henüz yok; bu iş İP-06 ve İP-07'de yapılır."""
    return {}

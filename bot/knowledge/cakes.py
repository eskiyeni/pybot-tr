"""Bir parti pastasının kaç kişiye yeteceği ve istenen sayıda kişiyi doyuran kalıbın boyutu.

Bu modül, dishes.py'daki `cake-size` satırı için boyutlandırma basamaklarını tutar: pasta şekilleri, 
her birinin kaç kişiye yettiği ve satırdaki kişi sayısı için en az sayıda kalıbı seçen aritmetik. 
Cooking.py dosyası depo sınırı olan 1 MB'a yaklaştığı için bu veriler burada tutulmaktadır.

Aynı zamanda satırın anahtarını, engelleme listesini ve bunları okuyan yanıt fonksiyonunu da yönetir.
"""
import re

ANSWERS = ("cooking", "food-and-drink")


# Parti pastalarının şekilleri ve her birinin kaç kişiye yettiği. Satırdaki bir sayı boyut sorusudur - 
# "20 kişi için pasta", "40 kişi için kaç cupcake" - bu nedenle yanıt, tüm tabloyu okumak yerine 
# o sayıyı karşılayan kalıbı belirtir.
_CAKE_SHAPES = (("20cm kalıp", "20cm kalıplar", 8, 10),
                ("23cm kalıp", "23cm kalıplar", 12, 14),
                ("25cm kalıp", "25cm kalıplar", 18, 20),
                ("30 x 20cm dikdörtgen tepsi", "30 x 20cm dikdörtgen tepsiler", 15, 18))
_CAKE_COUNTS = {"bir düzine": 12, "düzine": 12, "on": 10, "on iki": 12, "on beş": 15,
                "on altı": 16, "on sekiz": 18, "yirmi": 20, "yirmi beş": 25,
                "otuz": 30, "otuz beş": 35, "kırk": 40, "kırk beş": 45,
                "elli": 50, "altmış": 60, "yetmiş": 70, "seksen": 80, "doksan": 90,
                "yüz": 100, "bir yüz": 100}
_CAKE_CLOCK = ("dakika", "dakikalar", "dk", "saat", "saatler", "cm", "g", "kg",
               "derece", "dereceler", "saniye", "saniyeler", "yüzde", "yüzde")
_CAKE_DAY_BEFORE = ("Pastayı bir gün önceden pişirin, iyice sarın ve servis günü buttercream ile doldurun.")
_CAKE_SIZE = ("Kalıp boyutuna göre belirleyin: 20cm 8-10 kişiye, 23cm 12-14 kişiye, 25cm 18-20 kişiye "
              "yeter; 30 x 20cm'lik bir dikdörtgen tepsi ise kare kesildiğinde 15-18 kişiye yeter.")
_CAKE_DOUBLE = ("Tarifi ikiye katlamak için her malzeme ağırlığını ikiyle çarpın ve aynı ısı ve sürede "
                "iki ayrı kalıba paylaştırın.")
_CAKE_DECOR = ("Katmanlar arasına ve üstüne sürülen buttercream veya şekerli krema bir parti pastası "
               "için yeterlidir: kremayı pasta henüz ılıkken sürün, pastayı önce soğutun ve üzerine "
               "bir avuç meyve veya şekerleme ekleyebilirsiniz.")
# Boyut belirtmeden pasta isteyen satırlar - "doğum günü partisi için pasta", "oğlum için doğum günü pastası".
# Bunlar ana yanıtı korur: sadece ne pişireceğine dair bir soruya tüm tabloyu okutup cevap vermek yanlıştır.
_CAKE_BASE = ("İki katlı çikolatalı veya Madeira sünger kek herkesin sevdiği kolay bir tercihtir: bir gün "
              "önceden pişirin, iyice sarın ve servis günü buttercream ile doldurun. Bir adet 20cm kalıp "
              "8-10 kişiyi doyurur.")
# Pasta satırını boyut sorusuna dönüştüren kelimeler.
# "kaça" tek başına bir kişi sayısı değildir: "pastada kaç karanfil var" bir içerik miktarıdır.
_CAKE_SIZE_WORDS = ("ne kadar pasta", "boyut", "boyutlandı", "büyük", "daha büyük", "servis", "servis etmek",
                    "kişi", "misafir", "kalabalık", "porsiyon", "dilim", "yedirmek", "beslemek",
                    "doyurmak", "kafa")
# Cupcake bir pasta kalıbı değildir.
_CUPCAKE_WORDS = ("cupcake", "cupcakeler", "kup kek", "kup kekler", "mini kek", "mini kekler")
_CUPCAKE_KEEP = ("Tepsi başına on iki adet ve kişi başı iki adet; yani bir 12'li tepsi altı kişiye yeter: "
                  "180 derecede (fanlı 160C) 12-18 dakika pişirin ve aynı gün süsleyin.")


def _cake_count(text):
    """Satırdaki pastanın kaç kişi için olduğunu belirler, sayı yoksa 0 döner."""
    text = " " + str(text or "").lower() + " "
    found = []
    for pattern in (r"\b(\d{1,3})\s+(?:kişi|misafir|çocuk|yetişkin|porsiyon|"
                    r"dilim|tane|kafa)\b",
                    r"\b(?:icin|için)\s+(\d{1,3})\b",
                    r"\b(?:doyurur|besler|servis eder)\s+(\d{1,3})\b",
                    r"\b parti\s+ (\$)?\s*(\d{1,3})\b"):
        for match in re.finditer(pattern, text):
            after = text[match.end():].strip().split(" ")
            if after and after[0].strip(",.") in _CAKE_CLOCK:
                continue
            # Handle cases with capture groups differently if needed
            val = match.group(1) if match.groups()[0] and match.groups()[0].isdigit() else (match.group(2) if len(match.groups()) > 1 and match.groups()[1] and match.groups()[1].isdigit() else None)
            if val: found.append(int(val))
    for words, value in _CAKE_COUNTS.items():
        if re.search(r"\b" + words + r"\b", text):
            found.append(value)
    return max(found) if found else 0


_CAKE_DOUBLE_WORDS = ("ikiye katlamak", "katlamak", "yarıya indirmek", "yarılamak", "yarı miktar", "ölçeklendirmek",
                      "ölçek arttırmak", "daha büyük parti", "iki katı", "iki parti")
_CAKE_DECOR_WORDS = ("krema", "şekerleme", "süslemek", "süsleme", "süsledim", "buttercream", "frosting", "doldurmak",
                      "dolgu", "sıkmak", "krema sıkmak", "yazmak", "mutlu yıllar yazmak")


def _cake_asks(text, words):
    """Satırın bu tür bir soru olup olmadığını belirler."""
    text = " " + str(text or "").lower() + " "
    for word in words:
        if " " in word:
            if word in text:
                return True
        elif re.search(r"\b" + word + r"\b", text):
            return True
    return False


def _cake_tin_size(text):
    """Satırda belirtilen kalıbın boyutunu döner."""
    text = " " + str(text or "").lower().replace(" cm", "cm") + " "
    if re.search(r"\b30\s*x\s*20\s*cm\b", text):
        return _CAKE_SHAPES[3]
    for shape in _CAKE_SHAPES[:3]:
        size = shape[0].split("cm")[0]
        if re.search(r"\b" + size + r"\s*cm\b", text):
            return shape
    return None


def _cake_tins(count):
    """Sayıyı karşılayan en az kalıp kombinasyonunu hesaplar."""
    best = None
    for n20 in range(0, 9):
        for n23 in range(0, 9):
            for n25 in range(0, 9):
                for ntr in range(0, 9):
                    counts = (n20, n23, n25, ntr)
                    tins = sum(counts)
                    if not tins or tins > 12:
                        continue
                    low = sum(n * shape[2] for n, shape in zip(counts, _CAKE_SHAPES))
                    high = sum(n * shape[3] for n, shape in zip(counts, _CAKE_SHAPES))
                    if high < count:
                        continue
                    kinds = len([n for n in counts if n])
                    score = (tins, kinds, high - count)
                    if best is None or score < best[0]:
                        best = (score, counts, low, high)
    return best


_CAKE_NUMBERS = ("", "bir", "iki", "üç", "dört", "beş", "altı")


def cake_plan(memory, understood):
    """Parti pastası planı: sayıya göre kalıp veya genel tavsiye."""
    line = " " + str((understood or {}).get("clean") or "") + " "
    count = _cake_count(line)
    if not count:
        shape = _cake_tin_size(line)
        if shape is not None:
            if "tepsi" in shape[0]:
                said = f"Bir {shape[0]} kare kesildiğinde {shape[2]} ila {shape[3]} kişiye yeter."
            else:
                said = (f"Bir {shape[0].replace(' kalıp', '')} iki katlı sünger kek {shape[2]} ila "
                        f"{shape[3]} kişiye yeter.")
            return " ".join((said, _CAKE_DAY_BEFORE, _CAKE_DOUBLE)).strip()
        if _cake_asks(line, _CAKE_DOUBLE_WORDS):
            return _CAKE_DOUBLE.strip()
        if _cake_asks(line, _CAKE_DECOR_WORDS):
            return _CAKE_DECOR.strip()
        if _//cake_asks(line, _CUPCAKE_WORDS):
            return _CUPCAKE_KEEP
        if _cake_asks(line, _CUPCAKE_WORDS):
            return _CUPCAKE_KEEP
        if _cake_asks(line, _CAKE_SIZE_WORDS):
            return " ".join((_CAKE_SIZE, _CAKE_DAY_BEFORE, _CAKE_DOUBLE)).strip()
        return _CAKE_BASE
    if _cake_asks(line, _CUPCAKE_WORDS):
        trays = -(-count * 2 // 24)
        said = (f"{count * 2} adet cupcake, {count} kişi için: kişi başı iki adet, 180 derecede 12-18 "
                "dakika pişirin ve aynı gün süsleyin.")
        if trays > 1:
            said += f" Toplam {trays} tepsi gerekir (her tepsi 12 adet)."
        return said
    counts = low = high = None
    for index, shape in enumerate(_CAKE_SHAPES[:3] if count <= 20 else ()):
        if count <= shape[3]:
            counts = tuple(1 if i == index else 0 for i in range(4))
            low, high = shape[2], shape[3]
            break
    if counts is None:
        fit = _cake_tins(count)
        if not fit:
            return None
        _score, counts, low, high = fit
    tins = sum(counts)
    parts = [f"{_CAKE_NUMBERS[n]} {_CAKE_SHAPES[i][0] if n == 1 else _CAKE_SHAPES[i][1]}"
             for i, n in enumerate(counts) if n]
    if tins == 1:
        shape = parts[0].split(" ", 1)[1]
        if "tepsi" in shape:
            said = f"Bir {shape} kare kesildiğinde {low} ila {high} kişiye yeter, yani {count} kişiyi karşılar."
        else:
            said = (f"Bir {shape.replace(' kalıp', '')} iki katlı sünger kek {low} ila {high} kişiyi doyurur, "
                    f"yani bir kalıp {count} kişiye yeter.")
    else:
        kinds = len(parts)
        said = (f"{', '.join(parts[:-1])} ve {parts[-1]}" if kinds > 1 else parts[0])
        said = (f"{said[0].upper()}{said[1:]} "
                f"{'besler' if tins > 1 else 'besler'} {low} ila {high} kişi arasında, yani toplamda "
                f"{count} kişiye yeter.")
    return " ".join((said, _CAKE_DAY_BEFORE,
                     "Her malzeme ağırlığını ikiyle çarpın ve aynı ısı ve sürede aynı boyutlardaki iki kalıba paylaştırın.")).strip()


CAKE_KEY = (("pasta", "pastalar", "cupcake", "cupcakeler", "mini kekler"),
            ("doğum günü", "parti", "kutlama", "kutlamak",
             "kişi", "misafir", "kalabalık", "sayı", "ölçek", "ölçeklendirme", "büyütmek",
             "kaç kişi", "servis", "sunum", "beslemek", "doyurmak",
             "dilim", "porsiyon"))
CAKE_AVOID = ("ne kadar sürer", "süre", "sıcaklık", "lavabo", "battı", "çöktü", "yapışmış", "yanmış",
              "yanık", "kuruyemiş", "fındık", "alerji", "gluten", "vegan", "yumurta", "yumurtalar",
              "yumurtasız", "tereyağı", "un", "şeker", "kakao", "vanilya",
              "hangi kalıp", "hangi kalıp boyutu", "kalıp boyutu", "kaç kalıp",
              # Spice amounts.
              "karanfil", "tarçın", "muskat", "karabiber", "karabiber", "zerdeçal", "paprika", "kakule",
              "safran", "köri", "baharat", "baharatlar", "çay kaşığı", "yemek kaşığı",
              "saklamak", "korumak", "son kullanma", "dondurmak", "buzdolabı",
              # Calories.
              "kalori", "kaloriler", "kcal")
_EGG_BATTER = ("Sünger hamuru için, 200g un ve 300ml süt için dört yumurta kullanın ve bir tutam tuz ekleyip yarım saat dinlendirin:Yorkshire pudingi'nin kabarmasını sağlayan yumurtalardır, bu yüzden miktarını azaltmayın. 12'li kalıbı doldurur.")
_EGG_PANCAKE = ("İki yumurta, 150g un ve 300ml süt yaklaşık sekiz ince pankek yapar, bu da dört kişiye yeter. Daha fazla yumurta onları daha zengin yapar ama daha kolay yırtılırlar; pancake sayısı artmaz.")
_EGG_MERINGUE = ("Her bir yumurta beyazı için 50g pudra şekeri; dört kişilik bir beze için iki yumurta beyazı gerekir: beyazları sertleşene kadar çırpın, sonra şekeri kaşık kaşık ekleyin ve parmaklarınız arasında pürüzsüz hissedilene kadar devam edin.")
_EGG_SPONGE = ("Yumurtaları kabuklarıyla tartın ve aynı ağırlıkta yumuşak tereyağı, pudra şekeri ve kabartma tozuyla un kullanın: üç yumurta 20cm'lik iki katlı bir pasta kalıbını doldurur (yaklaşık 175g her biri), dört yumurta ise 23cm'lik olanı. Yumurtalar temel ölçüdür, bu yüzden sabit bir sayı yoktur - daha büyük bir pasta için daha fazla yumurta tartılır.")
_EGG_SKIP = ("Karışıma eklemeyin: Yoğurt, ezilmiş muz veya üç yemek kaşığı keten tohumu suyu yumurtanın yerini tutabilir. Yumurtasız sünger kekler biraz daha ufalanır ve daha çabuk bayatlar, bu yüzden bir iki gün içinde tüketin. Ancak beze veya jenواز gibi tariflerde yumurta ikamesi çalışmaz.")


def cake_eggs(memory, understood):
    """Pasta için yumurta sayısı: miktarlar diğer malzemelere göre belirlenir."""
    line = " " + str((understood or {}).get("clean") or "") + " "
    if _cake_asks(line, ("lazım mı", "gerekli mi", "şart mı", "olmadan olur mu", "yumurta olmadan", "yumurtaları atsam", "yumurtasız")):
        return _EGG_SKIP
    if _cake_asks(line, ("yorkshire", "hamur", "toad in the hole", "popover")):
        return _EGG_BATTER
    if _cake_asks(line, ("pankek", "pancakes", "crepe", "krep", "damla kek")):
        return _EGG_PANCAKE
    if _cake_asks(line, ("beze", "mereng", "pavlova")):
        return _EGG_MERINGUE
    return _EGG_SPONGE


CAKE_EGGS_AVOID = ("yerine", "yerine kullanmak", "ikame", "ikamesi", "değiştirmek", "swap", "yumurtasız",
                    "vegan", "keten tohumu", "alerji", "alerjik")
CAKE_EGGS_KEY = (("pasta", "pastalar", "sünger kek", "victoria sponge", "madeira", "doğum günü pastası", "sandviç pasta", "yorkshire pudingi", "hamur",
                   "pankekler", "pancake", "beze", "merengler", "cupcakeler", "cupcake"),
                  ("yumurtalar", "yumurta", "kaç yumurta"))

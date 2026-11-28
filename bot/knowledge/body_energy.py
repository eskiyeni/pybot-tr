"""Bir kişinin sahip olduğu enerji, satın alınan enerji (elektrik/gaz) değildir.

Bu alanı yanıtlar şeridi yönetir. Buradaki her şey veridir: satırlar anlamla anahtarlanır 
(öğle yemeğinden sonraki durgunluk ve beraberinde gelen yorgunluk) ve sağduyulu bir arkadaşın 
vereceği şekilde ifade edilir.

Neden `sleep` veya `home` içinde değil de burada olduğu: Tarife yanıtı (`cheapest-hours`), 
`energy` kelimesini günün saatleriyle eşleştirir, çünkü iki kademeli tarifelerde gece daha ucuzdur 
ve insanlar makineleri ne zaman çalıştırmaları gerektiğini sorarlar. Dolayısıyla "öğleden sonra 
enerjimi nasıl yüksek tutabilirim" ve "öğleden sonraları hiç enerjim kalmıyor" gibi sorulara 
Ekonomi 7 ve kurutma makinesiyle yanıt verilmişti - bu, bilgi tabanındaki en özgüvenli yanlış yanıttı. 
`sleep` modülünde `afternoon-slump` vardır ve doğruyu söyler, ancak `energy` kelimesini taşıyan hiçbir 
satır, tarife satırı aynı öğleden sonradan puan aldığı sürece oraya ulaşamazdı.

Bu yüzden bu satır vücut enerjisini kendi konusu olarak alır ve koruyucu (guard) fonksiyonu sayesinde 
tarifeler, faturalar, sayaçlar ve beyaz eşyaları dışarıda tutar.
"""
import re

from .lookup import entry

# Bu alanın yanıtladığı konular, bot/understanding/topics.py'daki id'ler olarak belirlenmiştir.
ANSWERS = ("sleep", "health")

# Evin enerjisi değil, vücudun enerjisidir: "enerjim yok" ve "enerjimi yükseltmek" 
# insanların bunu söyleme şeklidir; sayaçlar burada yer almaz. Öğle yemeğinden sonra 
# uykulu hissetmek zaten `sleep` modülünün `afternoon-slump` satırı tarafından güzelce yanıtlanır, 
# bu yüzden o konuyu çalmak yerine sadece `energy` kelimesine odaklanıyoruz.
_A_BODYS_ENERGY = (
    "enerjim yok", "enerjiyi yükseltmek", "enerjimi korumak", "enerji seviyeleri", 
    "enerji düzeyi", "daha fazla enerji", "daha az enerji", "düşük enerji", 
    "enerji eksikliği", "enerji çöküşü", "enerji düşüşü", "enerji durgunluğu", 
    "enerji azalması", "enerjim kalmadı", "enerjimi geri kazanmak", "tüm gün enerji",
)

# Durgunluğun günün hangi saatinde olduğuyla ilgili kelimeler. Tarife satırı da saatleri sorgular, 
# bu yüzden onları ayıran şey liste değil, koruyucu fonksiyondur.
_IN_THE_DAY = (
    "öğleden sonra", "öğle sonrası", "öğle yemeğinden sonra", "yemekten sonra", 
    "öğle vakti", "gün ortası", "gün içinde", "gündüz", "işten sonra", 
    "saat 14:00", "saat 15:00", "saat 16:00", "saat ikide", "saat üçte", "saat dörtte", 
    "yemek sonrası", "öğle arası", "her öğleden sonra", "çoğu öğleden sonra", "tüm öğleden sonra",
)

# Evin enerjisi: tarife, fatura, sayaç, beyaz eşya, radyatör. Bunlardan herhangi biri 
# varsa, konu para veya makinelerdir.
_THE_HOUSE = re.compile(
    r"\b(?:tarife|tarifeler|ekonomi\s*7|indirimli\s*saat|pik\s*saat|kwh|kilovat|sayaç|metre|endeks|okuma|"
    r"fatura|faturalandırılmış|sabit\s*ücret|otomatik\s*ödeme|tedarikçi|değiştirmek|"
    r"elektrik|gaz|ısıtma|kombi|kazan|radyatör|şofben|termosifon|"
    r"çamaşır\s*makinesi|yıkama\s*makinesi|kurutma\s*makinesi|kurutucu|bulaşık\s*makinesi|şarj|ücret|"
    r"batarya|pil|araba|panelvan|en\s*ucuz|daha\s*ucuz|ucuz|fiyat|maliyet|birim\s*fiyat)\b",
    re.IGNORECASE)


def _the_energy_is_the_bodys(understood):
    """Satırdaki enerjinin evin değil, kişinin enerjisi olup olmadığını belirler.

    True dönerse bu satır yanıt verebilir. Tarife, fatura, sayaç veya beyaz eşyayla 
    ilgili bir satır burada elenir ve kendi yanıtını korur; aynı şekilde araba veya telefon 
    şarjı ile ilgili satırlar da elenir.
    """
    reading = understood or {}
    words = " ".join(str(one) for one in (reading.get("words") or ()))
    text = str(reading.get("clean") or reading.get("text") or "") or words
    return not _THE_HOUSE.search(text)


ENTRIES = [
    entry("the-afternoon-dip",
           (_A_BODYS_ENERGY, _IN_THE_DAY),
           "Öğle yemeğinden sonraki o halsizlik biyolojik saatinizden kaynaklanır; tembellik veya "
           "iradesizlik değildir ve geçicidir. Büyük bir tabak beyaz karbonhidrat tüketmek yerine "
           "protein ve lif içeren bir öğle yemeği yiyin; ardından enerjinizin en düşük olduğu anda "
           "bir fincan daha kahve içmek yerine on dakika gün ışığına çıkın ve kısa bir yürüyüş yapın. "
           "Bol su için, kafein alımını saat 14:00'ten öncesine çekin ki geceleri uykunuz etkilenmesin "
           "ve eğer imkanınız varsa uzun bir uyku yerine 15 dakikalık kısa bir kestirme yapın.",
           bias=2,
           guard=_the_energy_is_the_bodys),
]

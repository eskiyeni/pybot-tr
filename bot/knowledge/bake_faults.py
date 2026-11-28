"""Pişirme kusurları, diğer yemek kartlarından ayrı tutulmuştur.

Bir pişirme kusuru, hem hatayı hem de meydana geldiği ürünü içerir: Bir cheesecake'teki çatlak, 
bir makaronla aynı değildir; sulanan bir mereng, küçülen bir tart hamuruyla aynı değildir. 
`cooking.py` sadece dağıtıcıya ulaşan tek bir girdiyi (`bake-fault`) tutar; tablolar burada 
bulunur çünkü o dosya 1 MiB boyut sınırındadır ve yüklenemeyen bir kart kimseye yardımcı olmaz.

Taşıma sırasında hiçbir şey değişmedi: Aynı anahtarlar, her pişirme işlemi için aynı paragraf 
ve yemek kartlarının kullandığı esnek eşleştirme yöntemi (`_same`) korunmuştur (yumurta/yumurtalar, 
merengler/mereng gibi).
"""


def _same(word, wanted):
    """Bir kelimenin diğeriyle yüzeysel olarak eşleşmesini sağlar: yumurta/yumurtalar, patates/patatesler."""
    return bool(word) and bool(wanted) and (word == wanted or word.startswith(wanted))


# Bir pişirme kusuru hem hatayı hem de gerçekleştiği ürünü kapsar: Bir cheesecake'teki çatlak,
# bir makarondaki çatlak ile aynı değildir; sulanan bir mereng, çekmiş bir hamur işiyle aynı değildir
# ve her birinin nedeni farklıdır. Giriş tek olduğu için, ürün ve hatayı belirten bir satır aşağıdaki 
# tek dağıtıcıya ulaşır ve dosyadaki diğer hiçbir şeyin bundan haberdar olmasına gerek kalmaz.
_BAKE_THING = ("cheesecake", "cheesecakes", "ganaş", "ganache", "mereng", "meringue", "meringues", 
               "makaron", "macaron", "macarons", "şu", "choux", "profiterol", "profiteroles", 
               "profiterole", "ekler", "éclairs", "eclair",
               "hamur işi", "tart", "tarts", "pay", "pie", "turta",
               "brownie", "brownies",
               "kek hamuru", "cake mixture", "cake batter", "pandispanya")
_BAKE_FAULT = ("çatlak", "çatlamış", "çatlamalar", "ayrılmış", "kesilmiş", "pütürlü", "kumlu",
               "sulanma", "sulandı", "boncuklanma", "çekmiş", "küçülmüş", "kabarmadı", 
               "yükselmedi", "ayağı yok", "içi boş", "donmadı", "oturmadı", "çöktü", "çökmüş", 
               "sulu", "pütürlü", "kumlu",
               "yumuşak", "yumuşadı", "yumuşama", "yumuşadı", "hamurlaştı", "yapışkan", 
               "sakızımsı", "sönük", "çökmüş")


def _bake_fault(memory, understood):
    """Sekiz yaygın pişirme kusuru, her biri kendi nedeni ve çözümüyle birlikte sunulur."""
    words = [str(word).lower() for word in (understood.get("words") or [])]
    said = " ".join(words)

    def has(*wanted):
        return any(_same(word, want) for word in words for want in wanted)

    def says(*phrases):
        return any(phrase in said for phrase in phrases)

    if has("cheesecake", "cheesecakes"):
        if has("pütürlü", "kumlu", "kesilmiş"):
            return ("Pütürlü bir cheesecake kesilmiştir: Fırın çok sıcaktı ya da yumurtalar eklendikten "
                    "sonra çok uzun süre çırpıldı. Benmari usulü 150°C'de (fanlı 130°C) pişirin, malzemeleri "
                    "sadece birbirine karışana kadar karıştırın ve fırın kapağı aralık şekilde fırında "
                    "yavaşça soğumasını bekleyin. Hala yenilebilir; pütürlü olması bir lezzet kusuru değil, "
                    "sadece bir doku farkıdır.")
        if has("sulu", "hamurlu", "donmadı"):
            return ("Sulu bir cheesecake ya az pişmiştir ya da çok erken buzdolabına kaldırılmıştır: Ortası "
                    "hafif sallanana kadar fırında kalmalı, ardından soğutucuya girmeden önce tepside bir saat "
                    "soğumalı. Buharın kremamsı bir yapı sağladığını unutmayın, bu yüzden benmari usulü 150°C'de "
                    "(fanlı 130°C) pişirin ve soğutmadan önce tepsiyi iyice süzün.")
        return ("Cheesecake, çok yüksek ısıda piştiğinde veya çok hızlı soğutulduğunda çatlar: Benmari usulü "
                "150°C'de (fanlı 130°C) pişirin; sadece orta kısmı sallandığında fırını kapatın ve kapağı "
                "aralık halde bir saat boyunca içinde bırakın. Çatlaklar kozmetiktir; soğuk cheesecake'in üzerine "
                "bir kaşık ekşi krema sürerek kapatabilirsiniz. Yavaş soğursa bir dahaki sefere çatlamayacaktır.")
    if has("ganaş", "ganache"):
        return ("Ayrışmış bir ganaş ya çok ısınmıştır ya da soğuk krema sıcak çikolataya eklenmiştir: Kaynama "
                "noktasının hemen altındaki suda, ocaktan alıp nazikçe ısıtın ve tekrar birleşene kadar bir "
                "yemek kaşığı sıcak süt veya krema ekleyip karıştırın. Bir dahaki sefere sıcak kremayı doğranmış "
                "çikolatanın üzerine dökün, bir dakika bekleyin ve merkezden dışa doğru karıştırın; her zaman "
                "kaşık ve kabın kuru olduğundan emin olun.")
    if has("mereng", "meringue", "meringues"):
        weeping = ("Mereng, şeker tamamen çözünmediğinde veya az piştiğinde sulanır: Fırına vermeden önce "
                   "parmaklarınızla biraz ovuşturduğunuzda pürüzsüz hissettirmelidir, kumlu olmamalıdır. "
                   "Düşük ısıda ve yavaşça, 100°C'de (fanlı 80°C) bir buçuk saat pişirin, ardından fırın "
                   "kapağı aralık halde soğumaya bırakın ve nemli olmayan, kuru bir günde hazırlayın.")
        if has("sulanma", "sulandı", "boncuklanma", "pütürlü", "kumlu"):
            return weeping
        if has("yumuşak", "yumuşadı", "hamurlu", "yapışkan", "sakızımsı", "sönük", "çökmüş"):
            return ("Mereng, yeterince kurumadığında veya nemli bir ortamda saklandığında yumuşar: 100°C'de "
                    "(fanlı 80°C) bir buçuk saat pişirin ve kağıttan kolayca ayrıldığından emin olmak için "
                    "birini kontrol ederek kaldırın; ardından kapak aralık fırında soğutun ve hava geçirmez "
                    "bir kapta saklayın - asla buzdolabına koymayın, bu onun çökmesine neden olur. Yapışkan olanlar "
                    "aynı ısıda 15 dakika daha pişmelidir; sakızımsı olanlarda ise şeker daha yavaş çırpılmalı "
                    "ve daha uzun, daha yavaş pişirilmelidir.")
        return weeping
    if has("makaron", "macaron", "macarons"):
        if has("içi boş"):
            return ("İçi boş bir makaron ya az pişmiştir ya da yumurta akları çok fazla çırpıldığı için iç kısım "
                    "yukarı kalkmadan kabuk setleşmiştir: Yumurta aklarını yumuşak-orta tepelere kadar çırpın, "
                    "hamuru kurdele şeklinde akana dek karıştırın ve yaklaşık 20 saniyede eski haline dönüyorsa "
                    "durun; 150°C'de (fanlı 130°C) bir iki dakika daha pişirin. Kabukların üzerinde deri oluşana "
                    "kadar dinlendirin - daha fazla beklerseniz ayaklanmak yerine içi boşalır.")
        if has("yumuşak", "yumuşadı", "hamurlu", "yapışkan", "sakızımsı", "sönük", "çökmüş"):
            return ("Dolumdan bir gün sonra yumuşayan makaron, dolgunun neminin kabuğa geçmesidir ve aslında "
                    "makaronun böyle olması beklenir: Hava geçirmez bir kutuda saklayın ve iki üç gün içinde "
                    "tüketin; buzluktan çıkardıysanız yemeden 20 dakika önce çıkarın çünkü soğuk kabuğu sakızımsı yapar. "
                    "Fırından yumuşak çıkanlar ise ya az pişmiştir ya da cilt oluşması için yeterince dinlendirilmemişlerdir: "
                    "Dokunduğunuzda kuru olacak kadar, 30 ila 60 dakika dinlendirin, ardından 150°C'de (fanlı 130°C) "
                    "2 dakika daha pişirin ve tepsinin arkasındaki bir tanesini kontrol edin.")
        return ("Makaronlar, fırın çok sıcak olduğunda veya sıkılmış kabuklar dinlendirilmediğinde çatlar: Tepsiyi "
                "vurarak havayı alın, cilt oluşana kadar 30 ila 60 dakika bekletin, ardından fırın kapağı hafif "
                "aralık şekilde 150°C'de (fanlı 130°C) pişirin. Hamuru spatuladan yavaşça kurdele gibi akana kadar "
                "karıştırın - fazla karıştırırsanız yayılırlar, az karıştırırsanız çatlarlar - ve içi boş olanlar "
                "genellikle 5°C daha düşük ısı ve iki dakika daha fazla pişirme ister.")
    if has("şu", "choux", "profiterol", "profiteroles", "ekler", "eclair"):
        return ("Şu hamuru, hamur çok ıslak olduğunda veya fırın kapağı açıldığında kabarmaz: Unu ekledikten sonra "
                "tencereyi ateşte bir dakika boyunca kurutun, yumurtaları kaşıktan V şeklinde düşene kadar çırpın "
                "ve 200°C'de (fanlı 180°C) ilk 20 dakika boyunca kapıyı kapalı tutun. Islak hamur setleşmek yerine "
                "buharlașır ve soğuk fırın hamurun kaymasına neden olur.")
    if has("brownie", "brownies"):
        return ("Setleşmeyen brownie'ler az pişmiştir: 180°C'de (fanlı 160°C) 20 ila 25 dakika, bir kürdan sokulduğunda "
                "birkaç nemli kırıntı gelecek şekilde (ama sıvı hamur olmayacak şekilde) pişirin ve ardından tepside "
                "tamamen soğumaya bırakın - acele ediyorsanız buzdolabında bir saat bekletebilirsiniz - çünkü "
                "soğudukça sertleşirler. Akışkan orta kısım sıcak tereyağı ve şekerden kaynaklanır, bu yüzden "
                "daha fazla un eklemek yerine 5 dakika daha pişirin.")
    if has("hamur işi", "tart", "tarts", "pay", "pie") or says("pay crust", "pie shell", "pastry case"):
        if has("yumuşak", "yumuşadı", "hamurlu", "yapışkan", "yağlı", "ıslak", "sönük"):
            return ("Yumuşak hamur işleri ya çok fazla yağ/su içerir ya da yağ ısınmıştır: Tereyağı ağırlığını unun "
                    "yaklaşık yarısı kadar kullanın, soğuk tereyağını ekmek kırıntıları görünene kadar karıştırın "
                    "ve sadece birleşene kadar azar azar buzlu su ekleyin. Mümkün olduğunca az dokunun, buzdolabında "
                    "20 dakika dinlendirin ve bastırmak yerine unlanmış yüzeyde açın - mutfak sıcaksa kaseyi ve "
                    "ellerinizi soğutun, çünkü ısınan tereyağı hamuru sönükleştirir.")
        if has("çatlak", "çatlamış", "çatlamalar") and not has("çekmiş", "küçülmüş"):
            return ""
        return ("Hamur işleri, glüten çok fazla çalıştırıldığında veya kalıba zorlayarak gerdirildiğinde çeker: "
                "Açmadan önce buzdolabında 20 dakika dinlendirin, çekmek yerine yavaşça yerleştirin ve kenarları "
                "bastırmak yerine yukarı sarkıtın. Astarlı kalıbı pişirmeden önce 15 dakika soğutursanız şeklini "
                "koruyacaktır.")
    if has("kek hamuru", "cake mixture", "cake batter", "pandispanya") or says("cake mixture", "cake batter"):
        return ("Kesilmiş bir kek hamuru, soğuk yumurtaların sıcak tereyağına çok hızlı eklenmesiyle oluşur ve "
                "kolayca düzelir: Ölçtüğünüz unun bir yemek kaşığı kadarını ekleyip çırpın ve kaseyi bir dakika "
                "boyunca ılık suya oturtun. Bir dahaki sefere oda sıcaklığında yumurtalar kullanın ve onları azar azar "
                "ekleyip her birinden sonra iyice çırpın, böylece karışım ayrışmayacaktır.")
    return ""


_BAKE_FAULT_FAMILIES = (
    (("kuru", "kurumuş", "fazla pişmiş", "sert", "tok"),
     "Bu durum neredeyse her zaman fırındaki sürenin fazlalığından veya unun tartılmak yerine ölçekle alınmasından kaynaklanır",
     "tarif süresinden 5 dakika önce fırından çıkarın, unu tartarak kullanın ve henüz sıcakken üzerine süt veya şurup sürün",
     "yanında puding, krema veya bir kaşık reçelle servis edin ya da ufalayıp trile yapımında kullanın"),
    (("ufalanan", "kırıntı", "dağılan", "kumlu", "kuru ve ufalanan"),
     "Bağlayıcı olarak yeterli yağ veya yumurta kullanılmamış ya da ürün henüz sıcakken kesilmiş",
     "tereyağı ve şekeri tartın, fazladan bir yumurta sarısı ekleyin ve ters çevirmeden önce tepside 10 dakika bekletin",
     "bir kaseye alıp meyve ve krema ile tüketin veya trile tabanı olarak kullanın"),
    (("çökmüş", "çökkü", "çökme", "sönmüş"),
     "Az pişmiş, ilk 20 dakikada fırın kapağı açılmış veya çok fazla kabartıcı eklenmiş; bunların üçü de ürünün hızla yükselip sonra düşmesine neden olur",
     "fırın kapağını açmadan 180°C'de (fanlı 160°C) pişirin, kalıbı üçte iki oranında doldurun ve çıkarmadan önce kürdanla kontrol edin",
     "çöken kısmı reçel ve krema ile doldurun veya ılık bir puding olarak servis edin"),
    (("basık", "kabarmadı", "yükselmedi", "kabarma yok"),
     "Kabartma tozu tarihi geçmiş olabilir, un çok sert çırpılmış olabilir veya fırın istenen sıcaklığa ulaşmamıştır",
     "150 g un için bir çay kaşığı kabartma tozu kullanın, unu bir kaşıkla nazikçe karıştırın ve fırının tamamen ısındığından emin olun",
     "ortadan bölüp içini doldurun, trileye dönüştürün veya ılık olarak pudingle servis edin"),
    (("hamursu", "yapışkan", "ortası ıslak", "ortası hamur", "ağır", "çiğ", "içi ıslak", "yayvan"),
     "Isıdan ziyade süreye ihtiyacı vardı: Dışı pişip setleşirken içi hala ıslak kaldı, ayrıca göz kararı ölçülen karışımlar tariften daha ıslak olur",
     "üzerine folyo kapatarak aynı ısıda 5 ila 10 dakika daha pişirin, süt, tereyağı ve unu tartın, kontrolü kenardan değil merkezden yapın",
     "üzerine folyo kapatıp 160°C'de 10 dakika daha fırınlayın veya ılık bir puding olarak tüketin"),
    (("soluk", "renksiz", "rengi yok", "üstü beyaz", "sararmış", "kahverengileşmemiş"),
     "Isı eksikliği veya şeker azlığı vardır: Soluk bir pişirme işlemi ya çok alt rafta yapılmıştır ya da fırın derece değerinin altındadır, şekerin azaltıldığı tarifler yavaş kızarır",
     "tarif ısısında bir raf yukarıda pişirin ve fırını bir termometre ile kontrol edin - 180°C dediği halde 160°C olan bir fırın her zaman soluk ürün verir",
     "hala lezzetlidir ve pandispanyanın üstünü kızartmak için bir dakika ızgara altına tutmak yeterlidir"),
    (("sabunsu", "kimyasal", "karbonat tadı", "metalik"),
     "Çok fazla karbonat kullanılmış veya etkileşime girecek asidik bir madde eksik; her iki durum da sabunsu bir tat bırakır",
     "150 g un için silme bir çay kaşığı kullanın; bunu sadece buttermilk, yoğurt, limon veya kakao içeren tariflerde kullanın, asidik olmayanlarda kabartma tozu tercih edin",
     "sabunsu tat tehlikeli değildir - bir kaşık reçel veya glazür tadın çoğunu örtecektir"),
    (("yapışmış", "yapışıyor", "kırılmış", "parçalandı"),
     "Kalıbın her yeri yağlanmamıştı veya ürün henüz sıcakken kalıptan çıkarılmaya çalışıldı",
     "kalıbı yağlayın, tabana ve iki kenara pişirme kağıdı serin, ardından kenarlardan bıçakla geçirin ve çıkarmadan önce 10 dakika bekleyin",
     "kırılan parçaları reçel veya krema ile birbirine yapıştırın, kimse anlamayacaktır"),
)


def _bake_always(memory, understood):
    """\"Ne pişirsem hep ... oluyor\" şeklindeki şikayetler için neden ve çözüm sunar."""
    said = " ".join(str(word).lower() for word in ((understood or {}).get("words") or []))
    line = str((understood or {}).get("text") or (understood or {}).get("clean") or "").lower()
    both = said + " " + line
    for words, cause, fix, _use in _BAKE_FAULT_FAMILIES:
        if any(word in both for word in words):
            return "%s. Bir dahaki sefere: %s." % (cause, fix)
    return ""

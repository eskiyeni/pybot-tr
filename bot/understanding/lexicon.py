"""Sözlük verileri: Yaygın kelimeler, sohbet dili, yazım yanlışları.
"""

import re

# Yaygın Türkçe kelimeler. Typo düzeltme sistemi için geniş bir küme.
COMMON = """
ben sen o biz siz onlar bu şu ki da de ve ile veya ama fakat ancak çünkü lakin rağmen eğer
nasıl niçin neden nereye nereden ne zaman kim hangi hangisi ne acaba gerçekten aslında tabi
belki ihtimalle kesinlikle mutlaka genellikle çoğunlukla çoğu zaman bazen ara sıra asla hiç
hep her her zaman artık hala henüz çok fazla az biraz oldukça bayağı epey yeterince
yalnızca sadece tek hem de aynı zamanda özellikle yan yana arasinda boyunca karşısında yukarisinda
asagisinda icinde disinda yonunde gore dair ilgili hususunda bakimindan sonucunda
nedeniyle sebebiyle sayesinde karşılığında
""")

# Kendini yargılama/ruh hali kelimeleri.
COMMON += """
başarısızlık başarısız yetersiz değersiz umutsuz utanmış zavallı yük sahtekar hayal kırıklığı
rezalet bencil kıskançlık boşuna israf
""")

COMMON += """
konuşmak söylemek demek anlatmak çağırmak davet etmek hatırlatmak sormak cevaplamak bilmek
öğrenmek tanımak anlamak düşünmek hissetmek istemek sevmek nefret etmek denemek başlamak
durdurmak devam etmek tutmak koymak yapmak etmek gitmek gelmek dönmek varmak ulaşmak
bakmak görmek izlemek okumak yazmak dinlemek duymak koklamak tatmak dokunmak
uyumak uyanmak dinlenmek yemek içmek pişirmek yakmak haşlamak kızartmak temizlemek
düzenlemek tamir etmek kurmak inşa etmek büyümek gelişmek azalmak artmak değişmek
""")

COMMON += """
selam merhaba hey günaydın tünaydın iyi akşamlar iyi geceler hoşçakal güle güle bay bay
teşekkürler sağol lütfen özür dilerim pardon evet hayır olur tamam peki doğru kesin tabii
güzel harika mükemmel kötü berbat korkunç çok iyi daha iyi en iyi daha kötü en kötü gerçekten
fazla çok az biraz yeterince neredeyse hemen hala yine tekrar her zaman asla
genellikle bazen belki muhtemelen kesinlikle aslında temel olarak dürüst olmak gerekirse
açıkça zaten her şekilde herhangi bir yerde her yere burada orada nerede ne zaman niçin nasıl
kim kimi kime neyden neye doğru yakın uzak yanında karşısında arkasında önünde
""")

COMMON += """
iç dış üst alt ön arka sağ sol orta merkez çevre taraf bölge alan yer konum mevki
şehir kasaba köy ülke dünya kıta deniz göl nehir akarsu dağ tepe vadı ova orman
bahçe park sokak cadde yol köprü tünel bina ev okul hastane eczane dükkan mağaza
market banka ofis fabrika istasyon havaalanı liman gar tren otobüs uçak araba taksi
bisiklet motosiklet gemi tekne uçak kanat tekerlek motor fren direksiyon cam kapı pencere
duvar tavan taban yer zemin halı perde masa sandalye koltuk yatak dolap raf mutfak
banyo tuvalet oda salon balkon teras çatı bahçe garaj anahtar kilit çanta kutu
""")

COMMON += """
kafa yüz göz kulak burun ağız diş dil boğaz boyun omuz kol dirsek el bilek parmak
göğüs karın sırt bel kalça bacak diz ayak tırnak deri saç kan kalp akciğer mide
böbrek beyin sinir kemik eklem kas vücut sağlık hastalık sancı ağrı ateş öksürük
hapşırma nezle grip soğukluk ateşli halsizlik yorgunluk uyku uykusuzluk stres
kaygı panik korku endişe üzüntü mutluluk sevinç öfke nefret kıskançlık şüphe
""")

COMMON += """
Anne baba kardeş oğul kız abi abla kardeş çocuk bebek torun yeğen hala teyze
am dayı kuzen eş koca karı sevgili partner aile akraba komşu arkadaş dost tanıdık
meslek iş patron müdür çalışan işçi memur doktor hemşire öğretmen öğrenci mühendis
mimar avukat polis asker askerî
""")

COMMON += """
Kitap okumak yazı yazmak film izlemek dizi takip etmek müzik dinlemek şarkı söylemek
oyun oynamak spor yapmak yürüyüşe çıkmak koşmak yüzmek bisiklete binmek tenis futbol
basketbol voleybol karate yoga meditasyon dans etmek tiyatro sinema konser sergi müze
»)

COMMON += """
Bilgisayar laptop telefon mobil tablet ekran klavye fare internet wifi eposta şifre
yazılım uygulama site online indirme yükleme batarya şarj kablo yazıcı fotoğraf kamera
video çağrı mesaj tekst sms whatsapp instagram twitter facebook youtube google
»)

COMMON += """
yavaş hızlı ağır hafif büyük küçük geniş dar uzun kısa yüksek alçak yeni eski genç
yaşlı kolay zor basit karmaşık çabuk yavaş dikkatli güvenli tehlikeli açık kapalı
dolu boş ücretsiz ucuz pahalı temiz kirli güçlü zayıf yüksek sessiz
""")

COMMON += """
TL lira dolar euro kuruş para maliyet fiyat ucuz pahalı değer
""")

COMMON += """
pantolon pantolon ayakkabı bot çizme çorap gömlek tshirt kazak hırka ceket mont palto
etek elbise takım şapka bere eldiven atkı kemer cüzdan çanta sırtçantası şemsiye
yün odun pamuk keten ipek deri plastik metal altın gümüş bakır demir
yüzük kolye küpe saat makyaj tıraş bıçağı diş fırçası macun havlu sabun şampuan
yastık battaniye çarşaf perde halı paspas minder ayna tablo afiş çöp kovası sepet
şişe bardak fincan tabak kâse bıçak çatal kaşık tava tencere tepsi kavanoz folyo
ütü süpürge mop bez deterjan çamaşır suyu
acı krema sos baharat tuz şeker un maya hamur
bilimkurgu şiir şaka bilmece bulmaca sınav ders
vitamin protein lif karbonhidrat kalori diyet kilo kas
spor egzersiz fitness jimnastik koşu yüzme yoga
bütçe tasarruf sigorta kredi kira ev sahibi kiracı depozito fatura makbuz
mülakat özgeçmiş başvuru son tarih toplantı eposta iş arkadaşı yönetici
ödev sınav tekrar not dönem ders sınıf öğretmen öğrenci
volkan deprem fırtına gök gürültüsü şimşek gökkuşağı bulut yağmur kar rüzgar sis buz
yaprak ağaç bitki toprak gübre yabaniot tohum ampul
kedi köpek tavşan hamster papağan balık yavru
renk favori tercih
""")

COMMON += """
eklendi benimle seninle onunla bizimle sizinle onlarla adına adına hesabına
ilgili alakalı konusu hakkında dair yönelik ilişkin
""")

COMMON += """
acele etmek tartışmak şikayet etmek dırdır etmek bağırmak ağlamak paniklemek
ertelemek kumar oynamak fazla harcamak sigara içmek ısırmak kaşınmak hapşırmak
kusmak dökmek çekilmek eritmek çözmek keskinleştirmek kireç çözmek boyamak
toparlamak süpürmek budamak temizlemek ovmak ıslatmak asmak katlamak açmak
endişelenmek stres olmak mahvetmek horlamak salya akıtmak titremek terlemek
yanmak boğulmak nefes nefese kalmak vurmak dövmek şişmek karıncalanmak
dans etmek kramp girmek acele etmek diz çökmek seksek oynamak toplamak
yazmak budamak toz almak cilalamak serpmek yoğurmak çırpmak karıştırmak ezmek
soyma doğrama dilimleme rendeleme sıkma
""")

COMMON += """
savaştı tartıştığı fikirleri savunanlar finansal durumlar
""")

COMMON += """
nemli sersemlemiş huzursuz rahatsız bulanık şişmiş baş dönmesi gergin tetikte
uykulu depresif titrek dengesiz balgamlı hırıltılı burun akıntısı sümüklü ağrılı
titrek şişkin ürpertili boğuk hapşıran
gürültülü baş dönmesi mide bulantısı
""")

# Temel kelimeler
CORE = """
ben sen o biz siz onlar bu şu ki da de ve ile veya ama fakat ancak çünkü
nasıl niçin neden nereye nereden ne zaman kim hangi hangisi ne acaba gerçekten
Evet Hayır Olur Tamam Peki Doğru Kesin Tabii Güzel Harika Mükemmel Kötü Berbat
Yapmak Gitmek Gelmek Görmek Bakmak Bilmek İstemek Sevmek Almak Vermek Konuşmak
Saymak Düşünmek Hissetmek Başlamak Durmak Çalışmak Okumak Yazmak Dinlemek
Bugün Yarın Dün Gece Sabah Akşam Hafta Ay Yıl Saat Dakika Saniye
Teşekkürler Sağol Lütfen Özür dilerim Merhaba Selam Hey Efendim
"""

def _words(text):
    words = []
    for line in str(text or "").splitlines():
        line = line.split("#", 1)[0]
        for word in line.split():
            bare = word.replace("-", "").replace("'", "")
            if bare.isalpha():
                words.append(word.lower())
    return frozenset(words)

# Duygular ve Ruh Halleri
FEELINGS = _words("""sad üzgün mutlu sevinçli kızgın öfkeli sinirli stresli
endişeli kaygılı korkmuş dehşete düşmüş heyecanlı sıkılmış yalnız üzgün hayal kırıklığı
pişman suçlu utangaç kafası karışmış çaresiz kapana kısılmış tükenmiş
yorgun bitkin uykulu uyuşuk enerjisiz mutlu memnun gururlu minnettar şükran dolu
sıkılmış monoton bezmiş ruhsuz boş
berbat rezalet kötü lanet olsun moralim bozuk
şaşkın şaşırmış meraklı ilgili hayran
melankolik efkarlı kederli yaslı acılı
depresif çökmüş umutsuz karanlık
""")

# Fiziksel durumlar
A_BODY_STATE = frozenset("""solgun beyazımsı grimsi lekeli benekli şişmiş
yapış yapış kızarmış ateşli titrek sarsıntılı hassas boğuk sümüklü burun akıntısı""".split())

# Genel durumlar
A_STATE = frozenset("""yaralı incinmiş çaresiz memnun kafası karışmış kırık sarhoş
ayık parasız bitkin tükenmiş aç açlık bastıran öfkeli donmuş kaynayan ağrılı
kaşınan titreyen terleyen
çoka dolu manka yamuk tikitiki bitik""".split()) | A_BODY_STATE

STATES_SAID_ONTO_IM = FEELINGS | A_STATE | frozenset("""
hasta intihara meyilli iyi tamam okay güzel daha iyi harika bitti sıkıştım kayboldum
geri döndüm evde buradayım meşgul özgür doydum
""".split())

STATES_WITHOUT_G = frozenset(word[:-1] for word in FEELINGS | A_STATE if word.endswith("g"))

# Ortak İsimler (Türkiye popüler isimler)
COMMON_NAMES = frozenset("""
Ahmet Mehmet Ali Hüseyin Mustafa Osman Kemal Ömer Faruk İbrahim İsmail Yusuf
Ayşe Fatma Emine Hatice Zeynep Elif Meryem Leyla Canan Songül Güler
Can Mert Berk Deniz Emre Burak Serkan Volkan Hakan Murat Erdem Tolga
Selin Pelin Nilgün Özlem Yasemin Burcu Ebru Tuğba Meltem Gizem Aslı
""")

SOUNDS_LIKE_A_FEELING = {}

CORE_WORDS = frozenset(CORE.split())

# Sohbet dili ve kısaltmalar
CHAT = {
    "slm": "selam", "nbr": "ne haber", "naptn": "ne yaptın", "tmm": "tamam",
    "ok": "tamam", "okey": "tamam", "pls": "lütfen", "lutfen": "lütfen",
    "tşk": "teşekkürler", "tşkler": "teşekkürler", "saol": "sağol", "sgl": "sağol",
    "idk": "bilmiyorum", "bilmem": "bilmiyorum", "valla": "gerçekten", "hani": "hatırlat",
    "naber": "ne haber", "nasılsın": "nasıl gidiyor", "iyiym": "iyiyim", "sn": "sen",
    "bn": "ben", "bz": "biz", "sz": "siz", "onlr": "onlar",
    "gnaydın": "günaydın", "iyakşmlar": "iyi akşamlar", "ibgeceler": "iyi geceler",
    "bay": "hoşçakal", "bb": "hoşçakal", "cb": "cevap", "cwp": "cevap",
    "napıyosun": "ne yapıyorsun", "napyosun": "ne yapıyorsun", "napion": "ne yapıyorsun",
    "neredesin": "neredesin", "nerdesin": "neredesin", "ndyorsun": "ne diyorsun",
    "noluyo": "ne oluyor", "niye": "neden", "naştı": "nasıl oldu",
    "eyvallah": "teşekkürler", "cansın": "teşekkürler", "Adamsın": "teşekkürler",
    "hahaha": "gülüyorum", "hehe": "gülüyorum", "lol": "gülüyorum", "rofl": "gülüyorum",
    "omg": "aman tanrım", "vay": "şaşırdım", "hadda": "üstelik",
    "bi": "bir", "mı": "mı", "mi": "mi", "mu": "mu", "mü": "mü",
}

CHAT.update({
    "tşk": "teşekkür ederim", "tks": "teşekkürler", "tnx": "teşekkürler",
    "sgl": "sağ olasın", "saols": "sağ ol",
})

CHAT.update({
    "bugün": "bugün", "yarına": "yarın", "dünkü": "dün", "azim": "az önce",
})

CHAT.update({
    "bday": "doğum günü", "xmas": "noel",
    "kanka": "arkadaş", "kanki": "arkadaş", "brom": "arkadaş",
})

CHAT.update({
    "wuu2": "ne yapıyorsun", "wu2": "ne yapıyorsun", "wuu": "ne yapıyorsun",
})

TYPED_CONTRACTIONS = {}

CONTRACTIONS = {}

CHAT.update({
    "tel": "telefon", "telfon": "telefon",
    "av": "sahip", "hve": "sahip",
    "gf": "kız arkadaş", "bf": "erkek arkadaş",
    "sed": "dedi", "syas": "söylüyor",
    "cba": "uğraşamam", "cbf": "uğraşamam",
    "giv": "ver", "gimme": "bana ver",
    "gona": "yapacağım", "gonig": "gidiyor",
    "nt": "değil", "cnt": "yapamaz",
    "havnt": "yok", "avent": "yok",
    "shudnt": "yapmamalı", "cudnt": "yapamadı", "wudnt": "yapmazdı",
    "dats": "bu", "das": "bu", "dere": "orada",
    "tryna": "deniyorum",
    "tnx": "teşekkürler", "tnks": "teşekkürler",
})

CHAT.update({
    "avnt": "yapmadım", "havnt": "yapmadım",
    "ment": "kastettim",
    "normaly": "normalde", "usualy": "genelde",
    "cupple": "birkaç",
    "prezzie": "hediye", "prezzy": "hediye",
})

CHAT.update({
    "decs": "süslemeler",
    "lic": "lisans",
    "hosp": "hastane",
})

CHAT.update({
    "brekkie": "kahvaltı",
    "biccy": "bisküvi",
    "choccy": "çikolata",
    "sarnie": "sandviç",
})

MISSPELLINGS = {}
"""

"""Bir makinenin çıkardığı ses, makinenin kendi kartının ismiyle tanımadığı bir kelimeyle ifade edildiğinde kullanılır.

"Radyatör takırdıyor" ve "laptop fanı çok gürültü yapıyor" ifadeleri, "radyatör gürültülü" ve "laptop fanı yüksek sesli"
ifadeleriyle aynı hataları tanımlar; ancak şu ana kadar sadece ikinci çift kart üzerinden yanıt alabiliyordu:
ilk çift girdiği gibi geri yansıtılıyordu ("Anladım - radyatör takırdıyor").

Radyatör kartı ve laptop fanı kartı, her kanalın düzenlediği iki farklı dosyada bulunur ve kelime listelerindeki
bir değişiklik her zaman çatışmaya (conflict) yol açar. Bu iki satır, sesin yalın kelimelerine göre anahtarlanmış
aynı kartlardır, bu yüzden burada kendi alanlarını oluştururlar ve kritik bir dosyayı hareket ettirmeye gerek kalmaz.
Makinenin hala isimlendirilmesi gerekir ve kelimelerin bir ses hakkında olması şarttır; böylece sızdıran bir radyatör,
havasını almak gereken bir cihaz, soğuk tepe, termostat, tartışma veya oda fanı gibi durumlar eski yanıtlarını korurlar.

Her satır bir kartı aynalar ve hangisi olduğunu belirtir: `radiator-plain-noise`, `home.py` içindeki
`radiator-noise` yanıtının borular versiyonudur; `laptop-fan-plain-noise` ise `technology.py` içindeki
`laptop-fan-loud` yanıtının havalandırmalar versiyonudur. Kartlardan birinin ifadesi yeniden yazılırsa, buradaki
satırın da onu takip etmesi gerekir; bu, kritik dosyaları düzenlememenin bedelidir.
"""
from .lookup import entry

ANSWERS = ("home-and-diy", "technology")

# Sesin yalın kelimeleri: makine duyulabilir olduğunda ve kişi hangi parçanın buna neden olduğunu
# bilmediğinde kullanılan kelimeler.
_NOISE = ("gürültü", "takırtı", "takırdamak", "gürültü koparmak", "uğultu", "uğuldamak",
          "sağır edici", "gürültülü", "titretmek", "kükremek", "uluma", "patırtı", "kakofoni")

_PIPES = ("Tıkırtı ve klik sesleri, boruların ısınırken genleşmesidir; bu normaldir ve sistem ısındığında durur. "
          "Darbe veya gurultu sesleri hava veya hapsolmuş su olduğu anlamına gelir: radyatörlerin havasını alın "
          "ve kazan basıncının 1 ile 1,5 bar arasında olduğunu kontrol edin. Isıtma çalışırken radyatör takırdıyor "
          "veya uğulduysa, vana yarı açık olabilir veya pompa çok hızlı ayarlanmış olabilir: vanayı tamamen açın "
          "ve pompayı bir kademe düşürün.")

_VENTS = ("Sıcak olduğu için kendini soğutmaya çalışıyor, bu yüzden havalandırmaları bir hava spreyiyle temizleyin "
           "ve Görev Yöneticisi veya Etkinlik Monitörü'nden işlemciyi neyin kullandığını kontrol edin. Dört yıllık "
           "bir dizüstü bilgisayarın genellikle sadece tozlarının temizlenmesi ve yeni termal macun sürülmesi "
           "(bir tamir dükkanında yaklaşık 40 sterlin civarı) yeterlidir; eğer gürültü boştayken de devam ediyorsa, "
           "fan rulmanı gidiyordur.")

ENTRIES = [
    entry("radiator-plain-noise", (("radyatör", "radyatörler"), _NOISE),
          _PIPES,
          # Sızdıran bir radyatör, üstü soğuk kalan, termostat ve hava alma sorularının her biri farklı bir iştir
          # ve bunların hiçbiri sesle ilgili değildir.
          avoid=("sızıntı", "sızdırmak", "sızıyor", "sızdırdı", "soğuk", "daha soğuk", "hava almak", "havasını almak",
                 "havasını aldı", "termostat", "vana", "vanalar", "basınç", "bar", "çalışmıyor",
                 "çalışmıyor", "çalışmıyor", "ısıtmıyor", "ısıtmayacak", "radyatör boyası",
                 "boyama", "boyamak", "çıkarmak", "sökmek", "değiştirmek", "boyut", "ebat", "kaç tane")),

    entry("laptop-fan-plain-noise", (("laptop", "laptoplar", "macbook", "dizüstü bilgisayar", "dizüstü bilgisayarlar", "notebook", "notebooklar"), _NOISE),
          _VENTS,
          # Yalın bir "fanım" ifadesi vınlayan bir oda fanıdır ve diğer makinelerin gürültülerinin kendi satırları vardır:
          # bu satır sadece cümle bir laptop belirttiğinde yanıt verir.
          avoid=("fanım", "fanlı ısıtıcı", "tavan", "masa fanı", "ayaklı fan", "yer fanı",
                 "kule tipi fan", "kutu fan", "duvar fanı", "oda fanı", "banyo", "mutfak",
                 "aspiratör", "davlumbaz", "fırın", "buzdolabı", "dondurucu", "kazan", "kombi", "radyatör",
                 "çamaşır makinesi", " bulaşık makinesi", "kurutma makinesi", "araba", "panelvan",
                 "motor", "konsol", "playstation", "ps5", "ps4", "xbox", "nintendo",
                 "bilgisayar fanı", "pc fanı", "masaüstü", "kasa", "şarj olmuyor", "açılmıyor",
                 "açılmıyor", "siyah ekran", "yavaş", "aşırı ısınma")),
]

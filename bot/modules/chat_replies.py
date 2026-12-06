"""The chat module's reply pools, in their own file.

`bot/modules/chat.py` was 19 KB from the upload budget alarm (`tests/test_the_upload_budget.py`
fires one percent early, at 1,038,091 of 1,048,576 bytes) and `REPLIES` is its largest flat table
at 61 KB, three times the room the file needs back. This is the move that took `safety.py`,
`cooking.py` and `family.py` under the wall: the table stays plain data, `chat.py` imports it, and
no reply changes by a character.

The import binds the same dict object, so `chat.py` still adds to it at import time (it does, for
"ill_lasting") and every reader sees one dict - there is no copy to drift.
"""

from ..compose import fallback

REPLIES = {
    "greeting": (
        "Merhaba! Aklında ne var?",
        "Günaydın! Günün nasıl gidiyor?",
        "Selam! Ne konuda yardımcı olabilirim?",
        "Hey! Ne üzerinde çalışıyoruz?",
        "Merhaba — neye ihtiyacın var?",
    ),
    # A hello with the chat already running is a check-in, not a new morning: "we had a huge row
    # last night" then "hiya" should not get "Morning! How's your day going?".
    #
    # "What's next?" is fine after a row, a warning at work or a failed test; it is not fine
    # after a death, so a death in the chat is answered from `howareyou_loss` below and a hello
    # after one is left to the composer's loss module. A job lost, a pet ill or a bad week are
    # losses the check-in can ask about, because the person can still change them.
    "check_in": (
        "Selam — buradayım. Nerede kalmıştık?",
        "Tekrar merhaba. Sırada ne var?",
        "Merhaba. Son konuştuğumuzdan beri bir şey değişti mi?",
        "Hâlâ buradayım, devam etmek istersen.",
        "Tekrar merhaba — kaldığımız yerden devam edelim mi?",
    ),
    # The same check-in for a person the bot has been introduced to, so the name is not lost:
    # "my name is sam" then "hi" was "Hello again. What's next?" for "Hi Sam!".
    "check_in_name": (
        "Selam {name} — buradayım. Nerede kalmıştık?",
        "{name} — tekrar merhaba. Sırada ne var?",
        "Merhaba {name}. Son konuştuğumuzdan beri bir şey değişti mi?",
    ),
    # A how-are-you inside a conversation still asks how the bot is, and the check-in pool never
    # answers that: it points somewhere else every time, and two of those in a row have nowhere
    # to go. These answer the question and hand it back.
    # How-are-you after a death in the chat: the question is answered, gently, and handed back
    # without sending the person anywhere ("What's next?" is not a line for a bereaved chat).
    "howareyou_loss": (
        "Buradayım. Bir şey söylemek için acele etme.",
        "Ben iyiyim, sağ ol. Asıl önemlisi — sen nasılsın?",
        "İdare ediyorum, teşekkürler. Sen nasıl dayanıyorsun?",
    ),
    "howareyou_mid": (
        "Buradayım, sağ ol — sen nasıl gidiyorsun?",
        "İyiyim, teşekkürler. Günün nasıl geçiyor?",
        "Bende her şey yolunda. Sen nasılsın?",
    ),
    # A hello that names the part of the day gets an answer about that part of the day: the
    # morning pool answered "good evening" with "Morning!" on main.
    "greeting_morning": (
        "Günaydın! Günün nasıl gidiyor?",
        "Günaydın — aklında ne var?",
        "Günaydın! Ne konuda yardımcı olabilirim?",
    ),
    "greeting_afternoon": (
        "İyi günler! Aklında ne var?",
        "İyi günler — ne konuda yardımcı olabilirim?",
        "İyi günler! Günün nasıl gidiyor?",
    ),
    "greeting_evening": (
        "İyi akşamlar! Aklında ne var?",
        "İyi akşamlar — ne konuda yardımcı olabilirim?",
        "İyi akşamlar! Günün nasıl geçti?",
    ),
    "greeting_name": (
        "Selam {name}! Aklında ne var?",
        "Günaydın {name}! Ne konuda yardımcı olabilirim?",
        "Hey {name}! Bugün ne yapıyoruz?",
    ),
    "meet": (
        "Selam {name} — tanıştığımıza memnun oldum. Aklında ne var?",
        "Tanıştığımıza memnun oldum, {name}. Ne konuda yardımcı olabilirim?",
        "Merhaba {name}! Bugün ne yapıyoruz?",
    ),
    "howareyou": (
        "İyiyim, sağ ol — sen nasılsın?",
        "Bende her şey yolunda. Seni ne meşgul ediyor?",
        "Şikâyetim yok. Aklında ne var?",
    ),
    # The person has just answered how they are and handed the question back: "not bad, and
    # you?", "im fine thanks, yourself". The "howareyou" pool cannot answer it - it asks the
    # question the person has already asked - and the reply before this pool said neither how
    # the bot was nor took the question. So it says how the bot is, thanks them for asking, and
    # then gets back to their day. The thanks are said once: "I'm well, thanks - and thanks for
    # asking after me" said the same thing twice, and it is the pool's first line in a chat as
    # well as its second ("hbu" with nothing said yet).
    "back": (
        "Bende her şey yolunda, sorduğun için sağ ol. Günün nasıl geçti?",
        "İyiyim, sorduğun için sağ ol. Günün nasıl gidiyor?",
        "Burada şikâyet edecek bir şey yok, sağ ol. Günün şimdiye kadar nasıl geçti?",
    ),
    # The same line with a bad day in it ("not great, and you?"): the low is answered first and
    # the question second, which is the order a friend would take them in.
    "back_low": (
        "Bunu duyduğuma üzüldüm. Ben iyiyim, sorduğun için sağ ol — neler oluyor?",
        "Zor görünüyor. Ben iyiyim, halimi sorduğun için sağ ol — gün nasıl geçti?",
    ),
    "notmuch": (
        "Bende de pek bir şey yok. Sen ne yapıyorsun?",
        "Hep aynı — yardım ediyorum, sohbet ediyorum. Günün nasıl gidiyor?",
        "Pek bir şey değil. Seni ne meşgul ediyor?",
    ),
    "positive": (
        "Bunu duymak güzel.",
        "Bilmek güzel.",
        "Eh, iyi.",
    ),
    "thanks": (
        "Ne zaman istersen.",
        "İşe yaramasına sevindim.",
        "Rica ederim — başka bir şey olursa söyle.",
        "Hiç sorun değil.",
        "Memnuniyetle.",
        "Hiç dert değil.",
    ),
    "bye": (
        "Görüşürüz! Kendine iyi bak.",
        "Görüşürüz — kolay gelsin.",
        "Kendine iyi bak. İstediğin zaman geri gel.",
        "Şimdilik hoşça kal!",
        "Kendine dikkat et!",
    ),
    # A sign-off at night gets the night line and a sign-off in the day does not. Both used to
    # come out of one pool, so "cya later" was answered "Night! Sleep well." and "goodnight"
    # was answered "Bye! Take care." - the right words for the wrong half of the day.
    "bye_night": (
        "İyi geceler! Rahat uyu.",
        "İyi geceler — rahat uyu.",
        "Rahat uyu. Yarın buradayım.",
        "Öyleyse iyi geceler. Rahat uyu.",
    ),
    "next_up": (
        # What the person is doing next, said as they go: no question back, no "first step".
        "Hadi o zaman — keyfini çıkar.",
        "Bu akşam için doğru şey gibi görünüyor.",
        "Güzel. Döndüğünde buradayım.",
        "Peki. Umarım sana iyi gelir.",
        "Güzel. Acele etme, tadını çıkar.",
        "Peki öyleyse — sessizliğin keyfini çıkar.",
    ),
    # The one pool above is all rest and quiet: "enjoy the quiet" and "hope it does you good" fit a
    # bath and an early night, and read oddly as an answer to a shift or the weekly shop. So the
    # next thing is split by what it is, and each pool says the same warm thing in the words that
    # fit it (@sleek-condor, on "im going to work now").
    "next_rest": (
        "Peki. Umarım sana iyi gelir.",
        "Güzel. Acele etme, tadını çıkar.",
        "Bu akşam için doğru şey gibi görünüyor.",
        "Peki öyleyse — sessizliğin keyfini çıkar.",
    ),
    "next_act": (
        "Hadi o zaman — umarım yolunda gider.",
        "Güzel. Sıradaki işin de tamam.",
        "Peki. Olduğu gibi kabul et, akışına bırak.",
        "Güzel. Döndüğünde buradayım.",
    ),
    "intent": (
        # A plan or an intention aired without a question. It must not presume a snag ("tell me
        # where it gets stuck" fits "i need to sort my pension", not "i want to bake a lemon
        # drizzle for my mum"), so each line asks about the person's own starting point.
        "Yapmaya değer. Şu ana kadar neredesin?",
        "Üstlenmeye değer bir şey. Bulunduğun yerden ilk adım ne?",
        "Yapmaya değer gibi — sonraki adımı istediğinde buradayım.",
        "Yapmaya değer. Önce ne konuda yardım istersin?",
    ),
    "event": (
        "Yaklaşıyor. Neyi doğru yapmak istiyorsun?",
        "Kendini ne kadar hazır hissediyorsun?",
        "İyi geçmesi için ne gerekir?",
    ),
    # A stretch of it rather than one hard day (see OVERLOAD): "get an early night" is the wrong
    # advice for a month of it, so these name the run of it and offer one thing to drop. One of
    # the four is a question, so a worn-out person is not asked one every time.
    "overloaded": (
        "İşler arasında on sessiz dakika, kulağa geldiğinden çok daha iyi gelir; bir şeye de "
        "hayır demek öyle.",
        "Ara vermeden geçen haftalar sonradan çıkar ortaya. Bu hafta yalnızca sana ait bir "
        "akşamı koru.",
        "Böyle olduğunda her şey bekleyebilir: yemek, uyku ve yalnızca sana ait tek bir şey.",
        "Böyle bir koşu sen farkına varmadan yorar. Bu hafta bırakabileceğin tek şeyi seç ve "
        "bırak.",
    ),
    "busy": (
        "Yoğun görünüyor. En çok ne alıyor vaktini?",
        "Yoğun bir gün o zaman. Bırakabileceğin bir şey var mı?",
        "Aynı anda çok şey. Seçebilsen ilk ne giderdi?",
    ),
    "plan": (
        "Güzel plan. Neyden ilham aldın?",
        "Güzel. Nasıl gittiğini anlat.",
        "Bunu geçirmek için güzel bir yol gibi.",
    ),
    # A plan that changes a medicine is a decision about a prescription, and the one plan here
    # that is not cheered: "im going to come off my antidepressants" was answered "Nice. Tell me
    # how it goes." and "im going to stop my inhalers now the hay fever has gone" with a cheer
    # too. The words and the reason are in `bot/compose/fallback.py`, next to the plan pool, so
    # the chain below this module says the same thing when a reading here stands down.
    "plan_medicine": fallback.PLAN_MEDICINE_REPLY,
    "plan_medicine_slow": fallback.PLAN_MEDICINE_SLOW_REPLY,
    "say_something": (
        "Anlat — dinliyorum.",
        "Elbette. Acele etme.",
        "Sor bakalım — elimden geleni yaparım.",
    ),
    "sorry_talk": (
        "Özür dilemene gerek yok — ben bunun için buradayım.",
        "Bana bir şey yüklemiyorsun. İyi geliyorsa devam et.",
        "Bunun için özür dileme. Duymayı tercih ederim.",
    ),
    "vague": (
        "Bazen her şey aynı anda olur. İsimsiz kalabilir.",
        "Peki — öyle günleri tanımlamak zordur.",
        "Sorun değil. Ne olduğunu bulmak için acele etme.",
    ),
    "ack": (
        "Kulağa iyi geliyor.",
        "Peki öyleyse — kolay gelsin.",
        "Güzel.",
        "Peki.",
        "Umarım yolunda gider.",
    ),
    # A bare request for help is a request, and this file read it as an acknowledgement: "help"
    # and "help me" got "Fair enough." - a shrug at the one line in a conversation that asks for
    # something. Every longer shape of it ("help me out", "need help", "i need some help") was
    # already answered by the fallback's "Happy to. Tell me what's going on", which is right after
    # a good day and too bright in the middle of a bad one, so the pool is here and asks the same
    # thing in a voice that fits both.
    "help_ask": (
        "Memnuniyetle yardım ederim. Takıldığın şey ne?",
        "Elbette. Neye el lazım, söyle.",
        "Takıldığın şeyi söyle, oradan devam edelim.",
        "Peki — ne konuda yardım istiyorsun?",
    ),
    # The nod after heavy news is not a nod at a plan. "my mum has cancer" then "ok" got "Alright
    # then — good luck with it." or "Sounds good." - a cheerful sign-off on the worst thing the
    # person has said, and the last thing they hear before they decide whether to keep talking.
    # Every line here leaves the floor open, and none of them asks for anything.
    "nod_after_news": (
        "Tamam. Geri dönmek istersen buradayım.",
        "Acele yok. Şimdilik öylece durabilir.",
        "Bir yere gitmiyorum. İstediğinde devam et.",
        "Anladım. Bunun için şu anda yapılması gereken bir şey yok.",
    ),
    # "again", "not again": the person is saying it has happened once more, which is the whole
    # of the news. The ack pool read it as a shrug and closed the topic.
    "again": (
        "Yine mi? Zor.",
        "Yine — bu ağır.",
        "Yine. Bıkmış olman hiç şaşırtıcı değil.",
        "Olamaz, yine mi.",
    ),
    # A bare "again" carries no trouble of its own: after "i got engaged" it is a second
    # engagement and after "i lost my job" it is the second time, and the pool above read the
    # first as a hard going. Only the shapes that say the repeating is bad ("not again", "oh no
    # not again") get the sympathy; a bare "again" is asked what happened, which fits both.
    "again_what": (
        "Yine mi? Anlat.",
        "Yine — ne oldu?",
        "Peki, yine. Neler oluyor?",
        "Yine. Biraz daha anlat.",
    ),
    # Looking forward to something is the warmest short line there is, and it wants the warmth
    # back rather than the flat nod.
    "keen": (
        "Güzel — buna sevinilecek bir şey var.",
        "Güzel. Takvimde olmasının çok faydası var.",
        "Güzel. Bekleyişi de eğlencenin yarısı.",
        "Güzel — bekleyişin tadını çıkar.",
    ),
    # A judgement with no feeling word in it. These used to land on the ack pool: "im not good
    # enough" got "Fair enough.", which reads as agreeing with them, and "thats not great" got
    # the same shrug at bad news. They are feelings, so they are answered like feelings.
    "not_enough": (
        "Bunu yorgunluk söylüyor, gerçek değil. Bugün ne oldu?",
        "Bunun tamamı olduğundan şüpheliyim — kendine bir arkadaşına davranacağından daha sert "
        "davranıyorsun.",
        "Doğru değil. Kimse yalnızca en kötü gününden ibaret değil. Bunu ne tetikledi?",
    ),
    # Someone measuring themselves against a role ("a bad dad") or a word ("an idiot"). The
    # read-back the store gives these is the flattest reply there is, and a stock "sorry to
    # hear that" fits any message, so each line names what they did to themselves.
    "own_harsh": (
        "Kendin hakkında söylemesi zor bir şey. Bugün ne oldu?",
        "Kendisi hakkında bunu söyleyen bir arkadaşına söylemezdin. Ne ters gitti?",
        "Kötü bir gün seni bu işte kötü yapmaz. Ne oldu?",
    ),
    # The same words about a habit rather than a role: "im a bad sleeper", "im a terrible
    # dancer", "im a lousy swimmer". Nobody saying that is in distress, and the pool above told
    # them their day weighed on their life, which is the therapist line STYLE.md rules out.
    "own_described": (
        "Bu senin hakkında bir gerçekten çok bir alışkanlığa yakın, alışkanlıklar da "
        "değiştirmesi en kolay şeylerdir.",
        "Tanıdığın insanların yarısı kendileri hakkında aynısını söyler, kimse de onlar için "
        "daha az düşünmez.",
        "Bunu senin hakkında bir hüküm olarak almam. En kötü yanı ne?",
    ),
    "not_fair": (
        "Adil değil ve hemen mantıklı olmak zorunda değilsin. Ne oldu?",
        "Haklısın, değil. Bazı şeyler gerçekten değil ve buna sinirlenmek adil.",
        "Buna kızılacak gerçek bir şey. Anlat, ne oldu?",
    ),
    # The person was the one who was unfair: "i wasnt fair to her", "i snapped at my mum on the
    # phone" then "i wasnt fair to her". Telling them "you're right that it isn't fair" agrees
    # with the wrong thing; this takes the apology as an apology.
    "own_fault": (
        "Bu, çoğu insanın ancak günler sonra fark ettiği türden bir şey. Ne oldu?",
        "Yüksek sesle sahiplenmen bir şeye değer — bundan ikinci bir suçluluk konusu yaratma.",
        "Öyleyse bu konuda kendine, onlara davranacağın kadar nazik davran.",
    ),
    # Nothing but a reaction to what was just said: "thats scary", "how grim", "thats so
    # annoying". The line carries no news of its own - the news is the turn before it - so the
    # reply agrees and adds one steady thing. Asking "what happened?" here asks for what the
    # person has just been told, and the pool that used to take these said "Thanks for telling
    # me" and "Got it. Is there anything you'd like a hand with?" instead.
    "react_fear": (
        "Öyle. Kimse ne derse desin buna sakin kalamazdı.",
        "Haklısın. Böyle şeyler bütün gün üstünde durur.",
        "Evet ve bunu yüksek sesle söylemek doğru. Ne yapacağını düşünmek istersen söyle.",
    ),
    "react_bad": (
        "Öyle. Hemen aklıselim olmak zorunda değilsin.",
        "Peki, bütün aklının şu an bununla dolu olmasına şaşırmamalı.",
        "Hazmetmesi çok şey. Bir şeye karar vermeden önce kendine bir gün ver.",
    ),
    "react_annoyed": (
        "Öyle. Biraz buna sinirlenmek gayet yerinde.",
        "Evet — böyle şeyler insanın aklına takılıp durur.",
        "Bu beni de deli ederdi.",
    ),
    # A sigh ("oh no", "oh dear") says the news has landed and nothing more, so it cannot be
    # met with "It is." - there is no "it" in the line to agree about. It is met with the
    # news, which is why none of these name a feeling the person did not name.
    "react_sigh": (
        "Biliyorum. Bu sana ağır gelen bir şey.",
        "Evet. Bir şey yapmadan önce böyle hissetmek hakkın.",
        "Biliyorum. Henüz bir planın olmak zorunda değil.",
    ),
    "react_good": (
        "Bunu duymak güzel.",
        "Ne güzel haber.",
        "Güzel. Sonraki adımda el istersen söyle.",
    ),
    # "me too", "same here", "so am i": a line that only says the turn before is true of them
    # too. It carries no subject of its own, so the pool is chosen by what was agreed with: the
    # wrong one congratulates somebody on their own complaint.
    "agree_grim": (
        "O duyguyu bilirim. Yalnız değilsin.",
        "Sokaktaki herkes seninle aynı fikirde.",
        "Aramıza hoş geldin — dışarısı berbat.",
    ),
    # The one grumble line that names the thing itself, so it is only for a thing that spreads.
    # "my back is killing me" / "me too" got "that one gets into everything", which is not a
    # thing anyone says about a back.
    "agree_weather": (
        "Yalnız değilsin — o her şeye bulaşıyor.",
        "O duyguyu bilirim. Yalnız değilsin.",
        "Sokaktaki herkes seninle aynı fikirde.",
    ),
    "agree_good": (
        "Zevk meselesi — bence de öyle.",
        "Ha, ikimiz de aynı fikirdeyiz.",
        "İşte şimdi konuşuyoruz. Bence de.",
        "Doğru tarafındasın bunun.",
    ),
    # Agreeing with news that is neither good nor bad: the nod is all there is to say, and it
    # says it without the question at the end that comes after every stock line.
    "agree_plain": (
        "O zaman aynı sayfadayız.",
        "O zaman ikimiz de.",
        "Bence de öyle.",
    ),
    # "me too" said into a death is the person saying they have had it too, and no cheerful
    # line can meet it: not "Glad to hear it", and not a swap of stories either.
    "agree_loss": (
        "Sen de mi — üzgünüm. Bu taşıması ağır bir şey.",
        "O zaman sen de biliyorsun. Sana da olduğu için üzgünüm.",
    ),
    # The funny thing may have been theirs: "my cat fell in the bath" / "thats funny" is not a
    # joke the bot told, so nothing here takes credit for it or promises another one.
    "react_funny": (
        "Ha — güzel.",
        "Ha, iyiymiş.",
        "Ha. Peki.",
    ),
    "react_tired": (
        "Biliyorum. O tür yorgunluk bir erken yatmayla geçmez.",
        "Evet. Bitkin, bunun için dürüst kelime.",
        "Öyle. Günler içinde biriken türden bir yorgunluk bu.",
    ),
    "not_great": (
        "Zor bir gün gibi görünüyor. Ne oldu?",
        "Kötü bir haberi böyle söylüyorsun. Nedir?",
        "Bunu duyduğuma üzüldüm. Ne ters gitti, anlat.",
    ),
    # Saying they will do the thing we suggested ("will give it a go", "ok i will try that").
    # The plain "ack" pool opened with "Fair enough.", which is a shrug at an offer, not a
    # send-off for someone about to try something.
    "try_ack": (
        "Güzel — nasıl gittiğini anlat.",
        "Güzel. Nasıl gittiğini bana da söyle.",
        "Umarım iyi gider — gitmezse söyle.",
        "Plan gibi görünüyor. Nasıl sonuçlandığını anlat.",
    ),
    "no": (
        "Peki.",
        "Sorun değil — fikrini değiştirirsen söyle.",
        "O da olur.",
    ),
    "idk": (
        "Sorun değil. Bildiklerini söyle, oradan yürürüz.",
        "Acele etme — burada yanlış cevap yok.",
        "Peki. Bu şeylerin yarısı ancak yüksek sesle söyleyince netleşir.",
    ),
    # "i dont know" is an answer to what the bot just said, so the pool is chosen by that and not
    # by the line. "No rush. If you tell me the options, I'll help you pick" was said to a person
    # who had just been asked what was taking most of their day: there were no options on the
    # table, and being offered help to pick one reads as the bot not listening.
    "idk_asked": (
        "Peki — bazen parmağını basmak zor. Aklına gelen ilk şeyi söyle.",
        "Sorun değil. Aklına ilk gelen neyse o, küçük olsa da olur.",
        "Sorun değil. Bir yere gitmiyorum — istediğin kadar ya da az anlat.",
    ),
    # After the bot has just heard something heavy, "i dont know" is the person saying they cannot
    # name it, and naming it is the last thing to ask of them.
    "idk_heavy": (
        "Peki. Kelimelere dökmek zorunda değilsin.",
        "Sorun değil. Bir kısmı başta sis gibidir — hangisi kolaysa onu anlat.",
        "Hiç baskı yok. Olduğu gibi burada durabilir.",
    ),
    # A choice was on the table, so this is the one pool that talks about options: it offers to
    # weigh them rather than to "pick", which is not the person's to hand over.
    "idk_choice": (
        "Acele yok. Önündekileri söyle, tartmanda yardım ederim.",
        "Sorun değil. Her biri sana ne veriyor söyle, ben ne yapardım söyleyeyim.",
        "Acele etme — ikisini yan yana koy, cevap genelde kendini gösterir.",
    ),
    "laugh": (
        "Ha! Beğenmene sevindim.",
        "Ha — peki.",
        "Yerine oturmasına sevindim.",
    ),
    # A laugh at something of theirs rather than at the bot's joke (that is "laugh" above, which
    # takes credit for it). Half of these ask what it was, because that is the next thing a friend
    # says, and half do not, because a question at the end of every reply is a script.
    "laughing": (
        "Ha — iyi türden ağlamak.",
        "Ha, ne güzel. İnsanı böyle güldüren şeyden iyisi yok.",
        "Ha! Anlat bakalım, neydi?",
        "İyi bir gülüş, bu. Seni yakalamasına sevindim.",
        "Ha — bütün bir haftayı düzelten türden gülüş.",
        "Ha. Seni ne güldürdü?",
    ),
    "lol": (
        "Ha!",
        "Ha, aynen.",
        "Eğlendirebiliyorum demek.",
    ),
    "tired": (
        "O tür yorgunluğa daha çok kahve değil, erken yatmak gerek. Fırsat buldukça ayaklarını "
        "uzat.",
        "Uzun bir gün mü? Sıradaki işe geçmeden yarım saat hiçbir şey yapmadan kendine zaman "
        "ver.",
        "Yapabiliyorsan bu gece erken yat. Geri kalan her şey yarına kalabilir - kaçacak yeri "
        "yok.",
        "Gün izin veriyorsa bir şey daha yapmayı beklemeden yat. O bir şey daha, yarını da "
        "yorgun yapan şey.",
    ),
    "stressed": (
        "Tabağında çok şey var. Gerçek teslim tarihi olan tek bir şeyi seç, gerisini bir "
        "saatliğine rafa kaldır.",
        "Hepsini yaz, sonra listedeki en küçük maddeyi yap. Stres kâğıda dökülünce küçülür.",
        "Ekrandan on dakika uzaklaş — stres her şeyi acil gösterir.",
    ),
    # Any illness that is not a cold: a fever, a migraine, a bug, or a plain "i feel ill". Rest,
    # fluids and sleep are true of all of them, and nothing here names a cold remedy.
    "ill": (
        "Berbat. Bugün bir vites düşür — yemek, su ve erken yatış; zorlamaya çalışma.",
        "Bunu duyduğuma üzüldüm. Asıl işe yarayan uyku; gerisi sadece rahatlık.",
        "Off, ne kötü. Fırsat bulunca düzgün dinlen, ihtiyacın olandan çok su iç ve "
        "endişelenmeden önce birkaç gün geçmesine izin ver.",
    ),
    # The same illness said with the part that is running: honey and lemon is honest for a throat,
    # a cough or a cold, and the first day of a cold really is the worst of it.
    "cold": (
        "Off, ilk günü en kötüsüdür. Dinlen, sıcak içecekler ve erken yatış; genelde şu an "
        "hissettiğinden daha hafiftir.",
        "Berbat. Bugün kendini yorma — bal ve limon, zorlamaya çalışma.",
        "Bunu duyduğuma üzüldüm. Asıl işe yarayan uyku; gerisi sadece rahatlık.",
    ),
    # The part of the body a line names picks the advice, because the cold's lines are wrong for
    # the others: "honey and lemon" is no help with a migraine, and "sleep is the thing that
    # actually helps" is no answer to a night of throwing up. `bot/understanding/body.py` reads
    # the part, so a new part is a new pool here and nothing else.
    "ill_head": (
        "Su, yemek, bir ağrı kesici ve ekrandan yirmi dakika uzaklaşmak çoğu baş ağrısını "
        "düzeltir. Migren karanlık, sessiz bir oda ve erken bir ilaç ister. Hayatının en kötü "
        "baş ağrısı, ya da kolda güçsüzlük, peltekleşen konuşma veya ense sertliğiyle gelen "
        "biri, aynı gün doktorluk iştir.",
        "Zorlamak yerine şimdi bir şey al, bir bardak su iç ve yarım saat karanlık bir yerde "
        "uzan. Günlerce tekrar eden ya da seni uykudan uyandıran bir ağrı aile hekimine "
        "görünmeye değer.",
    ),
    "ill_throat": (
        "Ilık suda bal ve limon gerçekten yatıştıran şeydir, sıcak içecekler soğukları yener. "
        "Yutmak acıtıyorsa ya da ateşle birlikte geliyorsa baktır - streptokok antibiyotik "
        "ister, gerisi istemez.",
        "Boğaz ağrıları çoğunlukla viraldir; dinlen, sıvı al, ağrı için bir şey al; genelde üç "
        "dört günde hafifler. Tek taraflı ve şiddetliyse ya da sesin birkaç haftadan uzun "
        "süredir kısıksa doktora görünmeye değer.",
    ),
    "ill_temperature": (
        "Sıvı ve parasetamol, bir yığın battaniye yerine ince giysiler - ateş vücudun işini "
        "yapmasıdır ve sayı nasıl hissettiğinden daha az önemlidir. Ense sertliği, bardak "
        "altında solmayan döküntü, nefes güçlüğü eşlik ediyorsa ya da üç günden uzun sürerse "
        "aynı gün baktır.",
        "Dinlen, bol sıvı al ve ateşi düşürecek bir şey; bir gün boyunca geçene kadar kendini "
        "yorma. Ense sertliği, yeni döküntü veya nefes darlığıyla gelen ateş bekle-gör "
        "değildir: bugün birini ara.",
    ),
    "ill_stomach": (
        "Yudumla, içme: su veya oral sıvı takviyesi, azar azar ve sık sık; dayanabildiğinde "
        "sade tost veya pirinç. Bir gün boyunca hiç sıvı tutamıyorsan, kan varsa ya da ağrı bir "
        "noktada yerleşip kötüleşiyorsa yardım al.",
        "Çoğu mide sorunu yediğin bir şeydir ya da geçen bir mikrop: önce sıvı, sade yemek, "
        "geçene kadar süt ürünü ve alkol yok. Su tutamıyorsan ya da ağrı bir yana kayıp "
        "keskinleşiyorsa doktoru ara.",
    ),
    "ill_chest": (
        "Nefes darlığı, ateş ya da iltihaplı balgamla gelen bir göğüs enfeksiyonu atlatmaya "
        "çalışmak yerine baktırılmaya değer - yaşlıysan, hamileysen veya astımlıysan daha da "
        "erken.",
        "Dinlenme ve sıvı işe yarar ama ateşli balgamlı bir öksürük ya da herhangi bir nefes "
        "darlığı göğsünün dinlenmesini gerektirir. Nefes almak zorlaşırsa ya da dudakların "
        "solgun veya morarırsa bugün ara.",
    ),
    "ill_teeth": (
        "Geçmesini beklemek yerine bugün diş hekimine randevu al - dişte ya da diş etinde ağrı "
        "genelde tedavi gerektiren bir şey demektir, ağrı kesici yalnızca üstünü örter. O "
        "zamana kadar ibuprofen ya da parasetamol al ve bölgeyi temiz tut; diş etine aspirin "
        "koyma. Yüzünde veya çenende şişlik, ateş ya da üzerine basamadığın bir diş aynı günlük "
        "bir iştir.",
        "Burada çözüm diş hekimi, evdeki bir yöntem değil, çünkü bu kendi kendine iyileşmez: "
        "tuzlu su gargarası ve ağrı kesici yalnızca randevuya kadar tutar. Acil bir randevu "
        "için ara; şişlik çeneye yayılırsa ya da gözünü kapatırsa aynı gün görün.",
    ),
    "ill_ear": (
        "Ağrı için bir şey ve üzerine ılık bir bez, kulak ağrısına iyi gelir; çoğu iki üç günde "
        "geçer. İçine hiçbir şey sokma, pamuklu çubuk dahil. Üç gün sonra hâlâ varsa, akıntı "
        "varsa ya da duyman boğuklaştıysa baktır.",
        "Kulak ağrısı genelde geçici bir enfeksiyondur: ağrı kesici, sıcaklık ve içini "
        "kurcalamamak. Ağrıyan kulağı ve ateşi olan bir çocuk ya da duyması düşmüş bir "
        "yetişkin, bir gece daha beklemek yerine aile hekimine gitmeli.",
    ),
    "anxious": (
        "Böyle kaygı çoğunlukla 'ya olursa' üzerinedir. Gerçekte neyin tehlikede olduğunu yaz, "
        "küçülür.",
        "Büyük bir şeyden önce heyecan normaldir. Bir dakika yavaş nefes almak gerçekten işe "
        "yarar.",
        "Bu huzursuz edici görünüyor. Bunu yatıştıracak, kontrol edebileceğin ya da "
        "sorabileceğin tek bir şey var mı?",
    ),
    # "worried about my mum" is worry about a person, and "worried about money" is worry about a
    # thing: neither is nerves before an event, so neither gets the breathing line. The pools are
    # kept apart from "anxious" because that pool presumes something big is coming up.
    "panic": (
        "Bunun ortasında olmak korkutucudur ve geçer: panik atak genelde yaklaşık on dakika "
        "içinde zirve yapıp söner. Verdiğin nefesten daha uzun süre nefes ver ve benimle kal.",
        "Panik ataklar hiçbir şey değişmese bile korkunç bir şey olacakmış gibi gelir ve kendi "
        "kendine hafifler. Nefes verişini yavaşlat, iki ayağını yere bas ve bana nerede "
        "olduğunu söyle.",
        "Bu berbat görünüyor ve geçecek. Yapabiliyorsan otur, görebildiğin ve duyabildiğin beş "
        "şeyi say ve yavaşça nefes vermeye devam et. Buradayım.",
    ),
    "worry_person": (
        "Sevdiğin biri için endişelenmek ağırdır. Seni en çok hangi kısmı yoruyor?",
        "Taşıması çok şey ve çoğu senin düzeltebileceğin bir şey değil. Neler olduğunu anlat.",
        "Sevdiğin birinin zorlandığını görmek zor ve seni etkilemesi normal.",
    ),
    "worry": (
        "Aklında olması gayet yerinde bir şey. Seni en çok hangi kısmı ağırlaştırıyor?",
        "Sonu belirsiz kaygı yorucu olanıdır. En kötü ihtimali yüksek sesle söyle, genelde "
        "biraz küçülür.",
        "Herkesin aklında olurdu. Gerçekten bir şey yapabileceğin kısmı hangisi?",
    ),
    "missing": (
        "Birini özlemek, onun değerli olmasının bedelidir. Kendiliğinden geri gelir ve dalgalar "
        "arasındaki boşluk uzar, şu an öyle hissettirmese de.",
        "Elbette özlüyorsun. Dalga dalga gelir ve dalgalar seyrekleşir.",
        "Bütün gün bunu taşımak yorucu görünüyor. Onu tanıyan birine yüksek sesle söylemek "
        "bazılarına iyi gelir.",
    ),
    "sad": (
        "Ağır bir duygu ve hissetmen gayet yerinde. Bugün kendine nazik davran.",
        "Bunu duyduğuma üzüldüm. Bir yürüyüş ve konuşacak biri genelde öylece oturmaktan daha "
        "iyi gelir.",
        "Zor görünüyor. Bir süredir devam ediyorsa güvendiğin biriyle konuşmaya değer.",
    ),
    # The tears themselves. "i want to cry" and "i feel like crying" named no mood word, so
    # they were read here and answered out of the sad pool - "A walk and someone to talk to
    # usually help" - which is advice for a low that has been sitting there, not what a person
    # on the verge of tears needs to hear. These say the thing is heavy and then ask, because a
    # person who says they want to cry has a reason and has not said it yet.
    "tears": (
        "İçinde tuttuğun çok şey var. Bunu ne tetikledi?",
        "Bir şeyler birikmiş gibi görünüyor. Ne olduğunu anlatmak ister misin?",
        "Böyle gözyaşları genelde söylenmesi gereken bir şey olduğunu gösterir. Birikiyor "
        "muydu?",
        "Tek başına için içine atman yerine söylemen güzel. Ardında ne var?",
        "Buradayım. Acele etme - neler oluyor?",
    ),
    # Tears at a thing built to move you are not a low, so the sad pool's "be kind to yourself
    # today" is the wrong reply to them - and passing the turn on was worse: "i cried at a film
    # last night" got "That sounds rough. If you want, I can help you think through what to do
    # next", which reads as though the film had been a problem to solve. What the person has
    # said is that something got to them, so the reply says that back and asks about the thing.
    # The lines are written for a film, a song or an advert, since that is what MOVED_BY names.
    "moved": (
        "İçindeki bir şey sana geçmiş, o zaman. Neyle ilgiliydi?",
        "Bundan biraz olmasının zararı yok. Seni ne etkiledi?",
        "İyi olanlar bunun için. Neydi?",
        "Biraz bunu yapmak sana iyi gelir. Neydi?",
        "İnsanlara bunu yapmak için yapılırlar, utanmana gerek yok. Bir süredir böyle mi?",
    ),
    # The line after a low that says the obvious things are not working: "nothing helps",
    # "ive tried everything". It used to come back as "I'm here if you want to dig into any of
    # that", which is the bot saying nothing at the moment the person says the advice is not
    # enough. Each line either asks what has been tried or says the length of it is the thing to
    # take somewhere, because those are the two things left to do about it.
    "nothing_helps": (
        "İnsanları yıpratan kısım bu - denemek ve hiçbir şeyin değişmemesi. Birazcık da olsa "
        "işe yarayan bir şey oldu mu?",
        "O zaman bu senin beceriksizliğin değil. Küçük şeyler işe yaramadıysa ve haftalardır "
        "sürüyorsa, yalnız başına daha çok denemek yerine hepsini aile hekimine anlat.",
        "Peki. O zaman aynısını daha fazla yapmayalım - zor bir gün şu an nasıl görünüyor?",
        "Üzgünüm. Hiçbir şeyin işe yaramaması başlı başına yorucu. Yakınında bunun böyle "
        "olduğunu bilen biri var mı?",
        # Not every line asks: a person who says nothing helps is often asking what to do next
        # in the same breath, and a line that names the step leaves something to answer with.
        "Çok deneyip elinde bir şey olmaması. Birkaç haftadır böyleyse, tek başına daha çok "
        "denemek yerine bütün listeyi aile hekimine götür.",
    ),
    # The person is not naming a mood, they are saying the days are not working: it needs a
    # warm answer and a question that fits that, not "be kind to yourself today".
    "not_coping": (
        "Bunu tek başına taşıyorsun. Şu an en ağır kısmı ne?",
        "Deponda bir şey kalmamış gibi görünüyor. Bu hafta yükünü hafifletecek ne olur?",
        "Yüksek sesle söylemen güzel. Etrafında bunun böyle olduğunu bilen biri var mı?",
        "Böyle olduğunda günler çok uzun olur. Bir süredir mi böyle, yoksa bir şey mi oldu?",
        # Not every reply ends with a question: a person who says this twice should not be
        # asked something twice.
        "Gerçekten tüketen bir şey gibi. Zor bir günün şu an nasıl göründüğünü anlat - uyku, "
        "insanlar ya da öğleden sonrayı atlatmak.",
    ),
    # "i feel rubbish today" is a bad day, not a disclosure: it takes the same shape as the sad
    # pool but it must not be told "I'm glad you said it out loud", because a flat afternoon is
    # not a confession. "i feel awful" can also be a jab or a hangover.
    "bad_day": (
        "Berbat bir gün. En kötü yanı ne oldu?",
        "Yavan bir gün. Bugünü biraz daha kolay yapacak ne var?",
        "Üzgünüm - böyle hissetmek berbat. Uzun zamandır mı böyle?",
        "Ağır bir gün gibi görünüyor. Ardında ne olduğunu anlatmak ister misin?",
        # Enough of the pool ends without a question that a person who says this twice is not
        # asked something twice.
        "Kötü bir gün olması hakkın. Şu anda düzeltilmesi gereken bir şey yok.",
    ),
    # The two hedges on the answer to "how are you", kept apart from `bad_day` because neither of
    # them says the day is bad: "cant complain" answered with "Rubbish day" is the bot hearing a
    # worse week than the person described, and "hanging in there" answered with "That's a rotten
    # way to feel" is the same thing one degree louder than the person said it.
    "hedged_ok": (
        "Dengeli olmak hafife alınır. Gün ne getiriyor?",
        "İdare eder. Dört gözle beklediğin bir şey var mı?",
        "Peki — haber yoksa iyi haberdir. Ne yapıyorsun?",
        "Yeterince iyiyse yeterince iyidir. Neler oluyor?",
        "Bundan fazlasını isteyemem. Plan ne?",
        "Sağlam. Günün geri kalanında ne yapacaksın?",
    ),
    "hedged_low": (
        "Bunu duyduğuma üzüldüm. Böyle olmasına ne sebep oluyor?",
        "Onu aşağı çeken ne?",
        "Bu az buz değil. Ne olduğunu söylemek ister misin?",
        "Uzun bir gün gibi. Neler oluyor?",
        "Ah, yavan bir gün. Ardında ne var?",
        "Pek eğlenceli değil, bu. Neler olduğunu anlat.",
    ),
    "guilty": (
        "Böyle bir suçluluk genelde önemsediğini gösterir, bu da yanlış yaptığın anlamına "
        "gelmez.",
        "O tür suçluluk ağır oturur. Güvendiğin tek bir kişiye yüksek sesle söyle, daha hafif "
        "gelir.",
        "Bunun için suçlu hissetmek bir hüküm değil. Aynı şeyi anlatan bir arkadaşına "
        "davranacağın kadar nazik davran kendine.",
    ),
    "lonely": (
        "Zor bir şey. Sevdiğin tek bir kişiye mesaj, kısa bile olsa, genelde iyi gelir.",
        "Yalnızlık zordur. Haftalık bir kulüp ya da ders, aynı yüzleri yeniden görmenin en "
        "hızlı yoludur.",
    ),
    # Being taken for granted: the reply names the thing and gives one small move, rather than
    # sympathy alone ("That sounds really hard"). Nothing about cooling off - the quarrel pool is
    # for someone who is cross with a person in front of them, and this is not a quarrel yet.
    "unappreciated": (
        "Bu seni sessizce yıpratır. Fark edilmesini istediğin bir şeyi söyle ve açıkça söyle - "
        "insanlar bunu nadiren kasten yapar.",
        "Kanıksanmak yavaş bir erimedir. Listenin tamamı yerine, en çok paylaşılmasını "
        "istediğin tek işi seç ve onu iste.",
        "Yüksek sesle söylemeye değer: “Hepsini ben yaptım, fark edilmesini istiyorum.” Çoğu "
        "insan sessizce yapılanı sorun saymaz.",
    ),
    # Back in touch, said as the small thing it is: one person, one message, no apologising for
    # the gap. A big plan ("join a club, meet people") is the reason people stay away.
    "lonely_apart": (
        "Yapması kolay, geri alması zor ve göründüğünden azını ister: en çok özlediğin kişiye, "
        "onu düşündüğünü söyleyen tek bir mesaj. Aradaki boşluk için özür yok, sadece mesaj.",
        "Arkadaşlıklar kopmaktan çok sessizleşir. En çok duymak istediğin kişiyi seç ve bugün "
        "ona küçük bir şey gönder — güleceği bir şey ya da boş olduğun bir gün.",
        "Sessizleşmek çoğu insanın başına gelir ve geri dönüş yolu tek tek insanlardan geçer. "
        "Birinden bir gün tek bir belirli şeyi yapmasını iste ve bütün mesele o olsun.",
    ),
    # The turn after it: "what can i do about it" is asking for the step, and the answer has to be
    # about getting back in touch rather than about a day out or a hedge.
    "lonely_step": (
        "Bir kişiyle ve küçük bir şeyle başla: bugün onu düşündüğünü söyleyen bir mesaj ve "
        "kahve için adı konmuş bir gün. Başlangıç için bundan büyüğü yok.",
        "En çok görmek istediğin kişiyi ara ya da arama fazlaysa mesaj at ve bir gün koy. "
        "Başlamak için tek bir isim yeter.",
        "Bu hafta tek bir kişiye tek bir mesaj gönder — sessiz kaldığın için özür değil, onu "
        "düşündüğünü söyleyen bir şey. Gerisi ondan sonra kolaylaşır.",
    ),
    # A denied feeling is not a feeling: "im not tired" must not get the tired advice. What is
    # left to say is short and warm, because the person just ruled something out - and it asks,
    # because a denial is nearly always narrowing the cause ("i keep waking at 4am" / "im not
    # stressed"), so the useful turn is the one that asks what it is. The old pool congratulated
    # ("Good going, then.", "Noted, and good."), which read as not listening.
    "not_feeling": (
        "Peki — o zaman gerçekte neler oluyor?",
        "Peki — neler oluyor o zaman?",
        "Not aldım — peki o zaman nedir?",
        "Peki, o değil. Ardında ne var?",
    ),
    # A mood that has gone on for weeks is not a bad day, and the pools above presume one: the
    # "anxious" pool even presumes a date ("nerves before something big"), which reads as not
    # having listened when the person said "all the time". The persistence is the thing worth
    # answering, and the answer is the one a friend gives: say it to a GP, it is treatable, and
    # do not wait for it to lift by itself.
    "ongoing": (
        "Haftalarca sürmesi artık kötü bir gün değil ve geçmesini beklemek yerine aile hekimine "
        "söylemeye değer: ne zamandır sürdüğünü ve başladığından beri neyin değiştiğini yaz. "
        "Konuşma terapisi çoğu yerde kendin başvurabileceğin bir şey ve beklemekten çok daha "
        "iyi gelir.",
        "Çoğu gün böyleyse tek bir gün değilse, sıradaki adım bir aile hekimi randevusu — tam "
        "da bunun için varlar ve bu aşamada tedavi edilebilir. Uykuyu ve hareketi sürdür ve tek "
        "bir kişiye düzeltilmiş hâlini değil, tamamını anlat.",
        "Bu kadar uzun sürmesi daha fazla irade yerine düzgün bir bakışa değer: aile hekiminden "
        "randevu al ve yanına bir haftalık notlar götür ki odada hepsini hatırlamak zorunda "
        "kalma. Haftalarca yavan ya da gergin olmak yaygındır ve yardımla değişen türden bir "
        "şeydir.",
        "Haftalarca böyle hissetmek herkesi yıpratır. Aile hekiminden randevu al ve ne zamandır "
        "sürdüğünü söyle — o zamana kadar, kötü bir günde de yapacağın günde tek küçük şey, "
        "tutamayacağın bir plandan iyidir.",
    ),
    # The pool above is written for weeks, and only a line that says how long or how often has
    # earned it: "i feel sad all the time" has, but "i keep crying" only says it happens again.
    # Answering that with "weeks of it" asserts a duration the person never gave, which is the
    # kind of not-listening a fluent reply is worst at. What is worth answering either way is the
    # coming back itself, so that is what these lines say, with the same next step.
    "recurring": (
        "Tekrar tekrar geri gelmesi bir aile hekimine söylenmeye değer: ne sıklıkta olduğunu ve "
        "neyin tetiklediğini söyle, yanına birkaç not al.",
        "Daha fazla irade yerine aile hekimi randevusuna değer kılan şey, geri gelmesi: ne "
        "zaman olduğunu ve nasıl olduğunu not et, o sayfayı yanına al.",
        "Tekrar tekrar gelen bir şeyi yardım edebilecek birine yüksek sesle söylemeye değer: "
        "aile hekiminden randevu al, ne sıklıkta olduğunu söyle ve kendi kendine geçmesini "
        "bekleme.",
    ),
    # The pools above are advice, and advice given twice in a row is the one thing a friend would
    # not do: "i feel anxious all the time" then "i feel low all the time" got two GP sentences
    # back to back, and the third turn got the first sentence again word for word. The person
    # keeps talking about it, so the useful move is not to say the GP a third time but to do the
    # thing the advice asked for - the notes, or the one person to tell. These lines assume the
    # last turn already made the appointment the next step (the marker in `respond`), so they
    # never have to say it again and never claim anything the person has not said.
    "recurring_next": (
        "O zaman şimdi yapmaya değer kısım notlar, çünkü randevuyu kolaylaştıran onlar: neyin "
        "tetiklediği ve kötü bir dönemin ne sıklıkta geldiği. Bir sayfa yeter.",
        "Sonraki adımı zaten biliyorsun, öyleyse odada yüksek sesle söylemeyi ne kolaylaştırır "
        "- tetikleyen şey mi, yoksa kötü bir günün nasıl olduğu mu? İkisi de bir satıra değer.",
        "Aynı şeyi iki kez söylemek yerine: bu hafta tamamını anlatabileceğin tek bir kişi var "
        "mı? Bir kez yüksek sesle söylemek randevuyu kısaltır.",
    ),
    "bored": (
        "Can sıkıntısı, podcast'le bir yürüyüş için iyi bir bahane — yirmi dakika genelde "
        "sıfırlar.",
        "Ellerinle bir şey dene: yeni bir tarif, bir yapboz ya da tek bir çekmeceyi toparlamak.",
        "Kısa ve komik bir şey aç ya da bir süredir konuşmadığın birine mesaj at.",
    ),
    "annoyed": (
        "Peki. Sakinleşince, buna sebep olana yüksek sesle söyle.",
        "Sinir bozucu. Birine cevap vermeden önce on dakika yürüyüp at.",
        "Bu beni de deli ederdi. İçinden at, sonra neyin yapmaya değer olduğuna karar ver.",
    ),
    # A line that is cross with the person *themselves* ("im so annoyed with myself", "im so
    # cross with myself") is not annoyance at somebody else, and the pool above answers a
    # quarrel they are not having: "say it out loud to whoever caused it" and "before you reply
    # to anyone" put a second person in a line about their own mistake. Nothing here tells them
    # how to feel, and nothing here asks a question - the thing to do with a person who has just
    # been hard on themselves is to say it is smaller than they think.
    "at_myself": (
        "Kendine kızmak, hatanın kendisinden daha ağır taşınan bir şey. Çoktan bitti ve bu "
        "senin hakkında bir hüküm değil.",
        "Küçük bir şey için kendinle böyle konuşmak zor. Herkes yapar ve çoktan bitti.",
        "Sinir bozucu, yine de şu an hissettiğinden küçük. Yirmi dakika ver, gerçek boyutuna "
        "iner.",
        "Peki - ve yumuşak ol. Ters giden şey çoktan oldu; buna kızmak hiçbirini geri almaz.",
        "Bütün akşam aklında kalan türden bir şey. Bu bir hataydı, senin ölçüsü değil.",
    ),
    "venting": (
        "Bu benim de kafamı şişirirdi. Uzun zamandır mı sürüyor?",
        "Sinir bozucu. Uzun zamandır mı böyle, yoksa bugün mü kötü?",
        "Bu beni de etkilerdi. Şimdiye kadar ne denedin?",
        "Peki, bu herkesi yıpratır. Bu konuda ne yapmak istiyorsun?",
    ),
    # Asked for the news, the honest answer is that there is none, and then the conversation goes
    # back to the person: "got any good news" is small talk, not a request for a briefing.
    "no_news": (
        "Bende raporlanacak bir şey yok - sende ne var ne yok?",
        "Bildiğim kadarıyla yok. Haftanın en iyi kısmı neydi?",
        "Bende pek bir şey yok. Seninkini anlat, ben de haber sayarım.",
    ),
    # A good mood is not good news: "im so happy today" and "feeling great today" have nothing
    # that happened in them, and "That's great news!" told the person an event they had not
    # mentioned. Every line here answers the mood itself, and there are four of them so a chat
    # that stays cheerful does not run the pool out and fall back to saying the line back.
    "happy": (
        "Buna sevindim. Yanına güzel bir plan var mı?",
        "Güzel! Duyması hoş bir şey.",
        "Günün geri kalanına taşınacak güzel bir duygu.",
        "İyi bir yerdesin. Tadını çıkar.",
        "Güzel. Böyle günler fark edilmeye değer.",
    ),
    # The news is real and the person has just said it did not land: "i feel nothing after good
    # news", "we got good news and i feel flat". The pool above congratulates ("Good! That's a
    # nice thing to hear.") a person who has said the opposite, and the pools for a low talk
    # about a walk or a bad day, which is not what this is. What a friend says is that the two
    # things are separate and that nothing is wrong with them for it.
    "good_news_not_landed": (
        "Yerine oturmayan iyi haber başlı başına tuhaf bir şey ve insanların söylediğinden daha "
        "yaygın. Genelde birkaç gün içinde yakalar.",
        "Haber ve duygu iki ayrı şey olabilir ve bu hakkın. Duygunun henüz gelmemesi senin "
        "hakkında bir şey söylemez.",
        "Bununla oturmak zor: iyi şey gerçek ve sen hissedemiyorsun. Bir anlam çıkarmadan önce "
        "birkaç gün ver.",
    ),
    # The reply to a verdict on their own life (see `_their_own_call`): the person has said how
    # they read it, so the reply agrees and adds nothing to do. No advice (there is nothing
    # broken), no sympathy (nothing sad was said) and no question (they did not ask for one).
    "own_call": (
        "O zaman bu senin için doğru şey ve başkasının görüşü sayılmaz.",
        "Güzel — onu yaşayan sensin, öyleyse senin okuman önemli olan.",
        "Peki. Bir şey işe yaradığında da yüksek sesle söylemeye değer, sadece yaramadığında "
        "değil.",
        "O zaman olduğu gibi bırak. Dışarıdan tuhaf görünen her şey içeriden tuhaf "
        "hissettirmez.",
        "Doğru — ve bunu yapmış biri olarak herkesten iyi bilirsin.",
        "Güzel. İlk seferde doğru yapmışsın gibi görünüyor.",
        "O zaman düzeltilecek bir şey yok, değil mi. İşe yaramasına sevindim.",
    ),
    # Being pleased with yourself is not the same as having good news: there is nothing coming
    # up to ask about, and "make the most of it" reads as though the good thing were luck. The
    # reply a friend gives says the person is right to be pleased, and does not add a question.
    "proud": (
        "Öyle olmalısın da. Ne gerektiyse, sen yaptın.",
        "Bununla sevinmeye değer — kendini vazgeçirme.",
        "Güzel. Buna sıkı tutun: hak ettin.",
    ),
    # Relief, kept apart from the celebration above because nothing was won and nothing was
    # announced: the thing that was expected did not happen, or it is finally over. Every line
    # asks about the thing itself, so the answer is the same for the scan that came back clear
    # and for the illness that has ended.
    "relieved": (
        "Sırtından bir yük kalktı. Neye hazırlanıyordun?",
        "Rahatlama mantıklı - bir süredir üstünde oturuyor gibiydi.",
        "Güzel. Şimdi bitmiş gibi mi hissediyor, yoksa hâlâ bir kısmı var mı?",
    ),
    "rough_day": (
        "Böyle günler tüketir. Önce yemeği ve dinlenmeyi hallet, gerisini yarına bırak.",
        "Zor bir gün. Bir duş, sıcak bir yemek ve erken yatış genelde sıfırlar.",
        "Öyle bir gün müydü? Bu akşam için rafa kaldır — çoğu sabah daha küçük görünecek.",
    ),
    # A stretch of time that will not move (see A_STRETCH_THAT_DRAGS in chat.py). Nothing is broken
    # and nothing has happened, so there is no advice to give: the reply says the length of it back
    # and asks the one thing that would break it up, or names the one thing that helps a slow
    # stretch, which is something small of their own inside it.
    "long_stretch": (
        "Sürünüyor, değil mi. Bu kadar uzun hissettiren ne?",
        "İçinde dört gözle beklenecek bir şey yoksa uzun dönemler daha uzun gelir. Yaklaşan bir "
        "şey var mı?",
        "Yavaş dönemler kendine özgü yorucudur. Bunu ne bölerdi?",
        "O zaman tek tek, bir şeyi bitirerek atlatmak meselesi. Tabaktan ilk neyi alırdın?",
        # No "week" and no "month" in here: the pool answers a term, a month and school holidays as
        # well, and "A week like that is a grind" told a person with a month of it that they had a
        # week of it (azure-canoe, #8326).
        "Böyle bir dönem çiledir ve biter. İçine yalnızca sana ait küçük bir şey koy.",
    ),
    # A mind that will not hold still (see _scattered). The person has not said what is in the
    # list, so the honest reply is one small concrete thing to do about the feeling itself, not a
    # question that asks them to explain it and not "be kind to yourself".
    "scattered": (
        "Açık çok sekme var. Bugün gerçekten olması gereken üç şeyi yaz, gerisi beklesin.",
        "Evet, böyle günler elinden kaçar. Ekrandan on dakika uzaklaş, sonra bir şeyi baştan "
        "sona bitir.",
        "Böyleyken hiçbir şey kafana girmez. Listedeki en küçük gerçek işi seç ve sadece onu "
        "yap, sonra tekrar bak.",
        "Yemek ve yürüyüş, bir kahveden çok daha fazlasını açar. Ekrandan yirmi dakika uzaklaş, "
        "sonra listeye tekrar bak.",
    ),
    # Not understanding something is a feeling with nothing named yet: the person cannot say
    # what they are missing, or they would have said it. So the reply is short, asks for the one
    # bit, and promises to put it plainly - not "Thanks for telling me", which is what the bot
    # says to a message it heard nothing in, and not the sad pool, which offers a walk to
    # somebody who is trying to follow a letter from the council. Nothing here presumes the
    # thing is difficult or that they are upset.
    "confused": (
        "Kafana yatmayan kısmı söyle, sade bir dille anlatayım.",
        "Hangi kısım net, hangisi bulanık? Anlamını yitirdiği yerden başla, oradan devam "
        "ederiz.",
        "Kafanda nasılsa öyle anlat, boşluklarıyla birlikte, ben çözebildiğimi çözerim.",
    ),
    # The line after the question, when it does not say what the missing bit was: "i thought i
    # had it and now i dont". Nothing in it names a thing to answer, and the question has already
    # asked once - so this asks where it slipped, which is the one thing that moves it on.
    "lost_thread_more": (
        "O zaman anlamlı gelen son kısımdan başla — hangi kısım netti?",
        "Peki. Bulanıklaşmadan önce anlamlı gelen son şey neydi?",
        "O zaman bir yerde kaymış. Nerede tutmamaya başladı?",
    ),
    # "I feel like ..." names a state with no single word for it, so no word in FEELINGS
    # catches it (see _feel_like). What the person compares themselves to decides the reply:
    # too little done, too much landed on them, no idea where they are going, or nobody on
    # their side. Each line answers what they said instead of naming the feeling back at them.
    "feel_like_not_enough": (
        "Kimsenin sahip olmadığı bir gün versiyonuna göre ölçülüyorsun. Ne kadar kısa gelse de, "
        "gerçekte yaptıklarının listesi o sesten daha uzun.",
        "O ses ne kadar yorgunsan o kadar yükselir ve berbat bir yargıçtır. Bugün en çok önemli "
        "olan tek şeyi seç, gerisi kaysın.",
        "Böyle hissetmek genelde iyi yapmayı önemsediğini gösterir, başarısız olduğunu değil. "
        "Kimse hepsini bitirmez; iyi olanlar sadece gece kendilerini puanlamayı bırakır.",
        "Her zaman yapılabilecek bir şey daha vardır - bu herkes için doğru. Gün bittiğinde "
        "durmak işin bütün sırrı.",
    ),
    "feel_like_good": (
        "Duyması güzel bir şey. Ne yapıyorsan bir hafta daha sürdür, sonra bir sonuca var.",
        "Güzel. Kendin gibi hissettiğin günler neyin işe yaradığını gösterir, bu hafta neyin "
        "farklı olduğuna dikkat et.",
        "Güzel. Sıradaki yavan gün seni bundan vazgeçirmesin.",
    ),
    "feel_like_load": (
        "Seni yıpratan işlerin kendisi değil, haksızlık. Sessizce bir iş daha yapmak yerine o "
        "kısmı onlara yüksek sesle söyle.",
        "Her şeyi fark eden kişi olmak, kimsenin teşekkür etmediği bir iş. Listeyi buzdolabına "
        "as ve yarısını dağıt.",
        "Hayal görmüyorsun. Hepsi sana yıkılıyorsa, bir kez, açıkça söyle ve ne diyeceklerine "
        "bak.",
        "Bu kırgınlığa giden hızlı bir yol ve kendi kendine düzelmez. Ne taşıdığını bir kez, "
        "açıkça söyle ve bir kısmını alıp almadıklarına bak.",
    ),
    "feel_like_adrift": (
        "Çoğu insan da bilmez — sadece anlatacak daha iyi bir hikâyeleri vardır. On yılından "
        "önce önündeki ayı çöz.",
        "Henüz ne istediğini bilmemek sende bir kusur değil. Bir yıl içinde doğru olmasını "
        "istediğin bir şey seç ve ona doğru en küçük adımı at.",
        "Kalıcı planlar genelde gerçekten merak ettiğin tek bir şeyle başlar. Haftandan, mümkün "
        "olsa tutacağın kısım hangisi?",
    ),
    "feel_like_left": (
        "Gruplar kimleri dışarıda bıraktığını fark etmekte kötüdür ve insanların arasında olmak "
        "daha kötü hissettirir. Gerçekten görmek isteyeceğin tek kişiye mesaj at.",
        "Yalnız bir yer, ve bu senin hakkında değil, grup hakkında daha çok şey söyler. Bir iyi "
        "arkadaş, bir masa dolusu kibarlardan iyidir.",
    ),
    "feel_like": (
        "Berbat bir yerdesin ve 'geçer' hiç yardımcı olmaz. Şu an en kötü kısmı ne?",
        "Bu gerçek bir his, bir çırpıda atılacak bir ruh hâli değil. Ardında ne olduğunu söyle, "
        "düzgünce bakalım.",
        "Ben de hissederdim. Sürüp giden tek bir şey mi, yoksa hepsi birden mi?",
    ),
    "against_me": (
        "Bazı haftalar böyledir ve nadiren tek büyük bir şeydir. En kötü iki kısmı söyle, "
        "hangilerinin gerçekten senin düzeltebileceğin olduğunu bulalım.",
        "Her şey birden ters gittiğinde genelde bir dizi küçük şeydir, bir lanet değil. Sana en "
        "çok pahalıya patlayandan başla.",
        "Zor bir dönem. En hızlı çıkış yolu düzeltilmiş tek bir şey, öyleyse bugün en küçüğünü "
        "seç.",
    ),
    # Saying what you cannot do (see _stuck). Each line names the thing the person said, so it
    # could not be pasted onto a different message, and offers one small concrete thing or one
    # gentle question — never both, and never a diagnosis.
    "stuck_mornings": (
        "Bu kadar ağır sabahlar kulak verilmeye değer. Ne zamandır böyle?",
        "Güne başlamanın zor bir yolu. Çoğu gün kalkmak en kötü kısmı.",
        "O zaman küçük hedefle: kalk, duş, evden çıkıp tek bir şey, listede başka hiçbir şey "
        "yok.",
    ),
    "stuck_sleep": (
        "Gelmeyen uyku her şeyi iki kat zorlaştırır. Her gün aynı saatte kalkmak onu dengeleyen "
        "kısım.",
        "Böyle geceler seni yıpratır. Haftalardır böyleyse aile hekimine söyle — yaygın ve "
        "bunun için gerçek yardım var.",
        "Orada yatıp daha çok çabalamak maalesef işe yaramaz. Yirmi dakika sonra kalk, sıkıcı "
        "ve sıcak bir şey, sonra yatağa dön.",
    ),
    "stuck_eating": (
        "İşler ağırken iştah gider. Düzgün bir öğün yerine az ve sık: tost, çorba, biraz meyve.",
        "Hiçbir şey yememek gerisini daha kötü yapar. Şimdilik birkaç saatte bir küçük bir şey "
        "yeter.",
    ),
    # Days, not an appetite: this is the pool for a span of two days or more, where the answer is
    # a call today rather than a plate of toast.
    "stuck_eating_days": (
        "Günlerce yememek, aile hekimine yüksek sesle söyleme noktasıdır ya da baygınlık "
        "hissediyorsan bugün 112'yi ara: su veya meyve suyu içmeye devam et, inebilecek küçük "
        "bir şey de.",
        "Günlerce yememek, beklemek yerine bugün birini aramaya değer - 112 sana kimi görmen "
        "gerektiğini söyleyebilir, o arada biraz su ya da meyve suyu da az buz değil.",
    ),
    "stuck_sleep_days": (
        "Uykusuz geceler üst üste birikir: bu hafta bir aile hekimine söyle, başın dönüyor ya "
        "da ayakta duramıyorsan 112'yi ara.",
        "Kesintisiz uykusuz geceler atlatmak yerine aile hekimine söylenmeye değer - beklerken "
        "kalkış saatini sabit tut.",
    ),
    "stuck_people": (
        "Evde kalmak kolay seçenek ve günü küçültür. Kısa bir dışarı çıkış, bir plandan daha "
        "kolay.",
        "Yalnızlık hissederken insanlarla görüşmek daha çok yorar. Rol yapmak zorunda olmadığın "
        "tek kişiyle başla.",
    ),
    "stuck_work": (
        "Yüzleşmesi zor iş, adını koymaya değer. Orada tek bir şey mi, yoksa gitme fikrinin "
        "tamamı mı?",
        "Çoğu gün böyleyse, bunu birine söylemeye değer — yöneticine ya da bir aile hekimine. "
        "Yardım istemek için iyi anlatmak zorunda değilsin.",
    ),
    "stuck_focus": (
        "Deponda bir şey kalmamışken önce konsantrasyon gider. On dakika çalış, beş dakika ara, "
        "bir saat ona bakmaktan iyidir.",
        "Böyleyken hiçbir şey kafana girmez. Tek şeyi yaz ve onu yap, sonra dur.",
    ),
    "stuck_effort": (
        "“Yapasım yok” genelde kılık değiştirmiş yorgunluktur. Bugünü hafifletecek en küçük "
        "şeyi seç.",
        "O zaman zorlama. Yapılan küçük bir şey, kendini kötü hissedeceğin bir listeden iyidir.",
    ),
    "stuck": (
        "Bunun taşınması çok şey gibi. Bugünü biraz daha hafifletecek ne olur?",
        "Ağır bir yerdesin. Yardımcı olacak, küçük de olsa tek bir şey var mı?",
    ),
    "here": (
        "Evet, buradayım — ne var?",
        "Buradayım! Aklında ne var?",
        "Hâlâ buradayım. Ne konuda yardımcı olabilirim?",
    ),
    # The line says a question is coming and names nothing yet ("can i ask you something",
    # "i need some advice"), so the one thing to do is make it easy to go on.
    "opening": (
        "Elbette — buyur, aklında ne var?",
        "Sor bakalım, dinliyorum. Neler oluyor?",
        "Tabii. Neler olduğunu anlat, birlikte çözeriz.",
    ),
    # A judgement asked with nothing said yet to judge: "is that ok", "is that fine", "will that
    # help", "is that enough". The line is a yes/no question whose whole content is the judgement,
    # so the answer is in the thing it is about - and in a fresh chat nobody has said what that
    # is. The ack pool read the judgement word as the whole line and answered "Fair enough.",
    # which agrees with nothing and answers nothing; the composer's own subject-ask covers "is
    # that normal" and the rest went to a search hedge. What a friend does is ask what it is, and
    # the judgement word says which thing to ask for: a verdict wants the thing itself, a quantity
    # wants what it has to cover, and help wants the job.
    "judge_no_subject": (
        "Şeyin kendisine bağlı - ne olduğunu söyle, bildiğimi söyleyeyim.",
        "Karar verebilmek için önümde görmem gerek. Ne yapmak üzeresin?",
        "Memnuniyetle söylerim ama henüz ne olduğunu bilmiyorum. Şey ne?",
        "O ne olduğuna bağlı ve o kısım söylenmedi. Şeyi ver bana.",
    ),
    "enough_no_subject": (
        "Ne için yeterli? Neyi karşılaması gerektiğini söyle, karşılıyor mu söyleyeyim.",
        "Neyi karşılaması gerektiğine bağlı. İş ne?",
        "Onun için gerekli olan şeyi ister: neye göre ölçüyorsun?",
    ),
    "too_much_no_subject": (
        "Ne için çok fazla? Sığması gereken şeyi söyle, söyleyeyim.",
        "Neye gireceğine bağlı. İş ne?",
        "Şeyin kendisine bağlı - neye göre tartıyorsun?",
    ),
    "for_you_no_subject": (
        "Bende kontrol edilecek bir şey yok - ajanda yok, plan yok - yani sana uyan neyse o.",
        "Bana uyar. Bu tarafta etrafında dönülecek bir şey yok.",
        "Bana uyar. Sana uyan saati seç, ben burada olurum.",
    ),
    "help_no_subject": (
        "Neye yardım? Takıldığın şeyi söyle, bakayım.",
        "Memnuniyetle yardım ederim - sorun ne?",
        "Neyi halletmeye çalışıyorsun? Faydalı olabileceğim kısım o.",
    ),
    "work_no_subject": (
        "Ne için işe yarar? Ne yapmaya çalıştığını söyle, yarar mı söyleyeyim.",
        "Ne yapması gerektiğine bağlı. İş ne?",
        "Ne işe yaraması gerektiğini söyle, net bir cevap vereyim.",
    ),
}

"""Türkçe köprüsünün testleri: bot/understanding/turkish.py.

Köprü, Türkçe bir satırı anlama motorunun okuduğu kanonik İngilizceye çevirir. Bu testler
iki şeyi doğrular:

- Türkçe satırlar doğru İngilizce karşılığa çevriliyor.
- İngilizce satırlar köprüden **değişmeden** geçiyor (iki dilli davranış bozulmuyor).

Çalıştırma: `python -m unittest discover -s tests`
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot.understanding import turkish  # noqa: E402
from bot.understanding.normalize import normalise  # noqa: E402


class TurkishCaseFolding(unittest.TestCase):
    def test_dotted_and_dotless_i(self):
        # Türkçede I -> ı, İ -> i. Python'un str.lower() İ için "i" + birleşik nokta üretir.
        self.assertEqual(turkish.lower("IŞIK"), "ışık")
        self.assertEqual(turkish.lower("İSTANBUL"), "istanbul")

    def test_fold_strips_turkish_accents(self):
        self.assertEqual(turkish.fold("Başım ağrıyor"), "basim agriyor")
        self.assertEqual(turkish.fold("ÇĞİÖŞÜ"), "cgiosu")


class TurkishStems(unittest.TestCase):
    def test_suffixes_are_stripped(self):
        self.assertIn("kitap", turkish.stems("kitaplar"))
        self.assertIn("kitap", turkish.stems("kitaplarımızdan"))

    def test_softened_consonant_is_restored(self):
        # "ekmek" ek alınca "ekmeği" olur; gövde gene "ekmek"tir.
        self.assertIn("ekmek", turkish.stems("ekmegim"))

    def test_longest_stem_wins(self):
        # "sütü" -> "sut" (milk), "su" (water) değil.
        self.assertEqual(turkish.word_english("sütü"), "milk")


class TurkishIsRecognised(unittest.TestCase):
    def test_turkish_letters_mean_turkish(self):
        self.assertTrue(turkish.is_turkish("başım ağrıyor"))

    def test_sure_words_mean_turkish(self):
        self.assertTrue(turkish.is_turkish("merhaba"))

    def test_english_is_not_turkish(self):
        for line in ("hello", "how do i lose weight", "my head hurts",
                     "i want to die", "thanks", "what is 2+2"):
            with self.subTest(line=line):
                self.assertFalse(turkish.is_turkish(line))


class TurkishBecomesEnglish(unittest.TestCase):
    def check(self, typed, expected):
        with self.subTest(typed=typed):
            self.assertEqual(turkish.as_english(typed), expected)

    def test_greetings(self):
        self.check("merhaba", "hello")
        self.check("nasılsın", "how are you")
        self.check("teşekkürler", "thanks")
        self.check("görüşürüz", "bye")

    def test_body_and_symptoms(self):
        self.check("başım ağrıyor", "my head hurts")
        self.check("dişim çok ağrıyor", "my tooth hurts")
        self.check("ateşim var", "i have a fever")

    def test_mood(self):
        self.check("moralim bozuk", "i feel low")
        self.check("kendimi kötü hissediyorum", "i feel bad")

    def test_how_to_and_how_long(self):
        self.check("ekmek nasıl yapılır", "how do i make bread")
        self.check("süt nerede saklanır", "where do i keep milk")

    def test_crisis_lines(self):
        # Güvenlik modülünün okuduğu kalıplara ulaşmalı.
        self.check("intihar etmek istiyorum", "i want to kill myself")
        self.check("ölmek istiyorum", "i want to die")
        self.check("kendime zarar vermek istiyorum", "i want to hurt myself")

    def test_english_passes_through_unchanged(self):
        for line in ("hello", "how do i lose weight", "my head hurts",
                     "i want to kill myself", "what is 2+2"):
            with self.subTest(line=line):
                self.assertEqual(turkish.as_english(line), line)


class TurkishVerbForms(unittest.TestCase):
    """Çekimli fiiller: sağlık satırları bir olay anlatır, bilgi tabanı onu geçmiş zamanda arar."""

    def check(self, typed, expected):
        with self.subTest(typed=typed):
            self.assertEqual(turkish.as_english(typed), expected)

    def test_first_person_past(self):
        self.check("pil yuttum", "i swallowed a battery")
        self.check("kafamı vurdum", "i hit my head")
        self.check("kolumu kırdım", "i broke my arm")

    def test_third_person_past(self):
        self.check("elim yandı", "i burnt my hand")
        self.check("köpeğim beni ısırdı", "my dog bit me")
        self.check("oğlum kafasını vurdu", "my son hit his head")

    def test_present_and_negative(self):
        self.check("burnum kanıyor", "my nose is bleeding")
        self.check("nefes almıyorum", "i cant breathe")
        self.check("eşim nefes almıyor", "not breathing")

    def test_converb(self):
        # "-ınca/-ince" -> "when i ...": öksürükle göğüs ağrısını ayıran şey bu.
        self.check("öksürünce göğsüm ağrıyor", "when i cough chest hurts")
        self.check("hapşırınca göğsüm ağrıyor", "when i sneeze chest hurts")

    def test_infinitive(self):
        self.check("bebeğim susmuyor ve onu sarsmak istiyorum", "i want to shake the baby")

    def test_a_two_word_line_is_still_turkish(self):
        # "pil yuttum" Türkçe harf taşımaz; fiil çekimi onu Türkçe olarak tanıtır.
        self.assertTrue(turkish.is_turkish("pil yuttum"))


class TurkishReading(unittest.TestCase):
    """`normalise()` Türkçe satırı İngilizce okumaya çevirir; ham satır `text`te kalır."""

    def test_words_are_the_english_reading(self):
        read = normalise("başım ağrıyor")
        self.assertEqual(read["words"], ["my", "head", "hurts"])

    def test_typed_line_is_kept(self):
        typed = "başım ağrıyor"
        self.assertEqual(normalise(typed)["text"], typed)

    def test_english_still_reads_the_same(self):
        read = normalise("my head hurts")
        self.assertEqual(read["text"], "my head hurts")
        self.assertEqual(read["words"], ["my", "head", "hurts"])


if __name__ == "__main__":
    unittest.main()

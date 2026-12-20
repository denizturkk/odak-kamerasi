import unittest

import numpy as np

from telefon import Algilayici, MODEL, Takip


class TakipTesti(unittest.TestCase):
    def test_kisa_goruntu_form_acmaz(self):
        takip = Takip()
        self.assertFalse(takip.guncelle(True, 0))
        self.assertFalse(takip.guncelle(False, 0.25))
        self.assertFalse(takip.guncelle(True, 0.9))

    def test_kisa_kayip_sayaci_sifirlamaz(self):
        takip = Takip()
        takip.guncelle(True, 0)
        takip.guncelle(True, 0.45)
        takip.guncelle(False, 0.55)
        self.assertTrue(takip.guncelle(True, 0.75))

    def test_tekrarda_yalnizca_birer_kez_acilir(self):
        takip = Takip()
        gecisler = []
        for i in range(120):
            once = takip.acik
            var = 10 <= i <= 40 or 65 <= i <= 95
            if takip.guncelle(var, i / 10) != once:
                gecisler.append(takip.acik)
        self.assertEqual(gecisler, [True, False, True, False])

    def test_kapanma_suresi_son_goruntuden_baslar(self):
        takip = Takip()
        takip.guncelle(True, 0)
        takip.guncelle(True, 1)
        self.assertTrue(takip.guncelle(False, 2))
        self.assertTrue(takip.guncelle(True, 2.1))
        self.assertTrue(takip.guncelle(False, 2.4))
        self.assertFalse(takip.guncelle(False, 3.4))

    @unittest.skipUnless(
        MODEL.exists(), "Model için önce Baslat.command çalıştırılmalı"
    )
    def test_bos_kare(self):
        model = Algilayici()
        rgb, skor, _ = model.tara(np.zeros((720, 1280, 3), dtype=np.uint8))
        self.assertEqual(rgb.shape, (640, 640, 3))
        self.assertLess(skor, 0.15)


if __name__ == "__main__":
    unittest.main()

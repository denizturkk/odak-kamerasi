"""Telefonu görünce McDonald's Türkiye iş başvurusunu gösterir."""

import argparse
import sys
import time
import traceback
from io import BytesIO

import AppKit as Mac
import cv2
import WebKit
from Foundation import NSData, NSObject, NSTimer, NSURL, NSURLRequest
from PIL import Image

from goruntu import gosterge
from telefon import Algilayici, Takip

BASVURU = "https://mcdonalds.peoplebox.biz/portal/apply/mcdonalds"


def pencere(ad, x, ust, genislik, boy):
    alan = Mac.NSMakeRect(x, ust - boy, genislik, boy)
    stil = Mac.NSWindowStyleMaskTitled | Mac.NSWindowStyleMaskClosable
    win = Mac.NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
        alan, stil, Mac.NSBackingStoreBuffered, False
    )
    win.setReleasedWhenClosed_(False)
    win.setTitle_(ad)
    return win


def kamera_ac(numara):
    import objc
    from Foundation import NSBundle, NSDate, NSRunLoop

    NSBundle.bundleWithPath_("/System/Library/Frameworks/AVFoundation.framework").load()
    aygit = objc.lookUpClass("AVCaptureDevice")
    kamera = cv2.VideoCapture(numara, cv2.CAP_AVFOUNDATION)
    if kamera.isOpened():
        return kamera
    # OpenCV ilk izin penceresine yanıt gelmeden geri dönebiliyor.
    son = time.monotonic() + 120
    while (
        aygit.authorizationStatusForMediaType_("vide") == 0 and time.monotonic() < son
    ):
        NSRunLoop.currentRunLoop().runUntilDate_(
            NSDate.dateWithTimeIntervalSinceNow_(0.2)
        )
    if aygit.authorizationStatusForMediaType_("vide") == 3:
        kamera.open(numara, cv2.CAP_AVFOUNDATION)
    return kamera


class OdakKamerasi(NSObject):
    def webView_didFailProvisionalNavigation_withError_(self, web, navigation, hata):
        self.webView_didFailNavigation_withError_(web, navigation, hata)

    def webView_didFailNavigation_withError_(self, web, navigation, hata):
        if hata.code() == -999:  # WebKit başka bir sayfaya geçerken isteği iptal etti.
            return
        print("Form yüklenemedi.", hata.localizedDescription(), flush=True)
        web.loadHTMLString_baseURL_(
            f"""<!doctype html><html lang="tr"><meta charset="utf-8">
            <body style="padding:10%;font:20px -apple-system,sans-serif">
            <h1>Başvuru formu yüklenemedi</h1>
            <p>İnternet bağlantını kontrol et.</p>
            <a href="{BASVURU}">Tekrar dene</a></body></html>""",
            None,
        )

    def hazirla_(self, ayar):
        self.ayar = ayar
        self.takip = Takip(bekle=ayar.bekle, kapat=ayar.kapat)
        self.model = Algilayici()
        self.kamera = kamera_ac(ayar.kamera)
        if not self.kamera.isOpened():
            raise RuntimeError(
                "Kamera açılamadı. Sistem Ayarları > Gizlilik ve Güvenlik > Kamera "
                "altından Terminal'e izin verip tekrar dene."
            )
        alan = Mac.NSScreen.mainScreen().visibleFrame()
        ust = alan.origin.y + alan.size.height - 44
        sol = alan.origin.x + 24
        en = min(500, int(alan.size.width * 0.39), int((alan.size.height - 72) / 1.1))
        boy = round(en * 1.1)
        self.onizleme = pencere("Odak Kamerası", sol, ust, en, boy)
        self.resim = Mac.NSImageView.alloc().initWithFrame_(
            self.onizleme.contentView().bounds()
        )
        self.resim.setImageScaling_(Mac.NSImageScaleProportionallyUpOrDown)
        self.onizleme.setContentView_(self.resim)
        self.onizleme.makeKeyAndOrderFront_(None)

        genislik = min(880, alan.size.width - en - 66)
        self.form = pencere(
            "McDonald’s Türkiye  ·  İş Başvurusu",
            sol + en + 18,
            ust,
            genislik,
            alan.size.height - 68,
        )
        ayarlar = WebKit.WKWebViewConfiguration.alloc().init()
        ayarlar.setWebsiteDataStore_(WebKit.WKWebsiteDataStore.nonPersistentDataStore())
        self.web = WebKit.WKWebView.alloc().initWithFrame_configuration_(
            self.form.contentView().bounds(), ayarlar
        )
        self.web.setNavigationDelegate_(self)
        self.form.setContentView_(self.web)
        # İlk algılamada pencereyi hemen gösterebilmek için formu önceden yükle.
        self.web.loadRequest_(
            NSURLRequest.requestWithURL_(NSURL.URLWithString_(BASVURU))
        )
        self.sayac = (
            NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
                1 / 30, self, "guncelle:", None, True
            )
        )
        print("Hazır. Çıkmak için kamera penceresini kapat.", flush=True)

    def guncelle_(self, sayac):
        try:
            if not self.onizleme.isVisible():
                self.bitir_(sayac)
                return
            ok, kare = self.kamera.read()
            if not ok:
                raise RuntimeError("Kamera görüntüsü kesildi.")
            rgb, skor, kutu = self.model.tara(kare)
            telefon_var = skor >= self.ayar.esik
            if not telefon_var:
                kutu = None
            resim = Image.fromarray(rgb)

            simdi = time.monotonic()
            onceki = self.takip.acik
            basvuru_acik = self.takip.guncelle(telefon_var, simdi)
            if basvuru_acik and not onceki:
                self.form.orderFrontRegardless()
                if not self.ayar.sessiz:
                    Mac.NSSound.soundNamed_("Glass").play()
                print("Yakalandın! McDonald’s iş başvurusu açıldı.", flush=True)
            elif onceki and not basvuru_acik:
                self.form.orderOut_(None)
                print("Telefon gitti. Odak moduna döndün.", flush=True)

            ekran = gosterge(resim, self.takip, simdi, kutu)
            with BytesIO() as bellek:
                ekran.save(bellek, format="JPEG", quality=93)
                veri = NSData.dataWithData_(bellek.getvalue())
            self.resim.setImage_(Mac.NSImage.alloc().initWithData_(veri))
        except Exception:
            traceback.print_exc()
            self.hata = True
            self.bitir_(sayac)

    def bitir_(self, sayac):
        sayac.invalidate()
        self.form.orderOut_(None)
        self.onizleme.orderOut_(None)
        self.web.setNavigationDelegate_(None)
        self.web.stopLoading()
        app = Mac.NSApplication.sharedApplication()
        app.stop_(None)
        # Zamanlayıcı içinde stop çağrısı, sonraki olaya dek bekleyebilir.
        olay = Mac.NSEvent.otherEventWithType_location_modifierFlags_timestamp_windowNumber_context_subtype_data1_data2_(
            Mac.NSEventTypeApplicationDefined, (0, 0), 0, 0, 0, None, 0, 0, 0
        )
        app.postEvent_atStart_(olay, True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sessiz", action="store_true", help="Uyarı sesini kapat")
    p.add_argument("--esik", type=float, default=0.15, help="Telefon algılama eşiği")
    p.add_argument("--kamera", type=int, default=0, help="Kamera numarası")
    p.add_argument("--bekle", type=float, default=0.7, help="Açılma süresi (saniye)")
    p.add_argument("--kapat", type=float, default=1.2, help="Kapanma süresi (saniye)")
    ayar = p.parse_args()
    if ayar.kamera < 0:
        p.error("Kamera numarası negatif olamaz.")
    if not (0 < ayar.esik <= 1 and 0 < ayar.bekle < 60 and 0 < ayar.kapat < 60):
        p.error("Eşik 0 ile 1, süreler 0 ile 60 saniye arasında olmalı.")
    app = Mac.NSApplication.sharedApplication()
    app.setActivationPolicy_(Mac.NSApplicationActivationPolicyRegular)
    uygulama = OdakKamerasi.alloc().init()
    uygulama.hata = False
    uygulama.kamera = None
    try:
        uygulama.hazirla_(ayar)
        app.activateIgnoringOtherApps_(True)
        app.run()
    except RuntimeError as hata:
        print(hata, file=sys.stderr)
        return 1
    finally:
        if uygulama.kamera is not None:
            uygulama.kamera.release()
    return int(uygulama.hata)


if __name__ == "__main__":
    sys.exit(main())

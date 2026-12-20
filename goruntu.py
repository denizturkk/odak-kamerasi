"""Kamera önizlemesinde odak durumunu ve telefonu işaretler."""

from PIL import Image, ImageDraw, ImageFont

from telefon import BOYUT


def yazi_tipi(boy):
    try:
        return ImageFont.truetype(
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf", boy
        )
    except OSError:
        return ImageFont.load_default(size=boy)


baslik = yazi_tipi(30)
kucuk = yazi_tipi(20)
etiket = yazi_tipi(17)
zemin = "#101319"
yesil, sari, kirmizi = "#51edaa", "#ffca38", "#fa3646"


def gosterge(resim, takip, simdi, kutu=None):
    ekran = Image.new("RGB", (BOYUT, BOYUT + 64), zemin)
    ekran.paste(resim, (0, 64))
    ciz = ImageDraw.Draw(ekran)
    if takip.acik:
        renk, metin = kirmizi, "Yakalandın!"
        ciz.rectangle((0, 0, BOYUT, 63), fill=renk)
    elif takip.ilk is not None:
        renk, metin = sari, "Telefon algılandı"
        ciz.rectangle((0, 59, BOYUT * takip.ilerleme(simdi), 63), fill=sari)
    else:
        renk, metin = yesil, "Odak modu"
    murekkep = "white" if takip.acik else renk
    ciz.ellipse((21, 24, 37, 40), fill=murekkep)
    ciz.text((53, 32), metin, font=baslik, fill=murekkep, anchor="lm")
    if takip.acik:
        ciz.text((617, 32), "McDonald’s  →", font=kucuk, fill="white", anchor="rm")
    if kutu:
        x1, y1, x2, y2 = kutu
        y1, y2 = y1 + 64, y2 + 64
        ciz.rounded_rectangle((x1, y1, x2, y2), 8, outline=renk, width=4)
        tx = min(x1, BOYUT - 86)
        ty = max(65, y1 - 29)
        ciz.rounded_rectangle((tx, ty, tx + 85, ty + 27), 6, fill=renk)
        ciz.text(
            (tx + 42, ty + 13),
            "Telefon",
            font=etiket,
            anchor="mm",
            fill="white" if takip.acik else zemin,
        )
    return ekran

"""Kareden telefon tespiti ve kısa kesintilere dayanıklı aç/kapa kararı."""

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

MODEL = Path(__file__).with_name("yolo11n.onnx")
BOYUT = 640
TELEFON = 67  # COCO 'cell phone'


class Algilayici:
    def __init__(self):
        ayar = ort.SessionOptions()
        ayar.intra_op_num_threads = 4
        self.model = ort.InferenceSession(
            str(MODEL), sess_options=ayar, providers=["CPUExecutionProvider"]
        )
        self.girdi = self.model.get_inputs()[0].name

    def tara(self, kare):
        # Kamera ve model aynı, aynalanmış kareyi görür.
        h, w = kare.shape[:2]
        boy = min(h, w)
        x, y = (w - boy) // 2, (h - boy) // 2
        merkez = kare[y : y + boy, x : x + boy]
        resim = cv2.resize(cv2.flip(merkez, 1), (BOYUT, BOYUT))
        rgb = cv2.cvtColor(resim, cv2.COLOR_BGR2RGB)
        girdi = np.ascontiguousarray(rgb.transpose(2, 0, 1)[None], dtype=np.float32)
        tahmin = self.model.run(None, {self.girdi: girdi / 255})[0][0]
        # Tek bir telefon yeterli. En yüksek skorlu kutuyu al.
        skorlar = tahmin[4 + TELEFON]
        i = int(skorlar.argmax())
        cx, cy, w, h = tahmin[:4, i]
        kutu = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        return (
            rgb,
            float(skorlar[i]),
            tuple(int(v) for v in np.clip(kutu, 0, BOYUT - 1)),
        )


@dataclass
class Takip:
    bekle: float = 0.7
    kapat: float = 1.2
    acik: bool = False
    ilk: float | None = None
    son: float | None = None

    def guncelle(self, gorundu, simdi):
        if gorundu:
            if self.ilk is None:
                self.ilk = simdi
            self.son = simdi
            if simdi - self.ilk >= self.bekle:
                self.acik = True
        elif self.son is not None:
            # Birkaç karede telefon kaybolursa pencere titremesin.
            tolerans = self.kapat if self.acik else 0.2
            if simdi - self.son >= tolerans:
                self.acik = False
                self.ilk = self.son = None
        return self.acik

    def ilerleme(self, simdi):
        if self.acik:
            return 1
        if self.ilk is None:
            return 0
        return min(1, (simdi - self.ilk) / self.bekle)

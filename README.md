# Odak Kamerası

Mac’in kamerasında bir telefon göründüğünde McDonald’s Türkiye iş başvuru formunu açan Python uygulaması. Telefonu kadrajdan çıkarınca form gizlenir. Formu otomatik doldurmaz ve başvuru göndermez.

## Kurulum

Apple Silicon işlemcili Mac, macOS 15 veya üzeri ve [Python 3.13](https://www.python.org/downloads/macos/) gerekir. Arayüz macOS’un AppKit ve WebKit bileşenlerini kullanır.

Terminal’de şu komutları çalıştırın.

```sh
git clone https://github.com/denizturkk/odak-kamerasi.git
cd odak-kamerasi
./Baslat.command
```

Git kullanmıyorsanız [ZIP dosyasını indirin](https://github.com/denizturkk/odak-kamerasi/archive/refs/heads/main.zip), arşivi açın ve klasörün içinde Terminal’den `zsh Baslat.command` komutunu çalıştırın.

İlk açılışta başlatıcı proje içinde bir Python sanal ortamı oluşturur, bağımlılıkları ve yaklaşık 11 MB boyutundaki [YOLO11n modelini](https://huggingface.co/webnn/yolo11n/tree/main/onnx) indirir. Modelin SHA-256 özetini doğrular. Sonraki açılışlarda aynı klasörde `./Baslat.command` yeterlidir.

## Kullanım

1. macOS istediğinde Terminal’e kamera izni verin.
2. Telefonu önizlemenin ortasında tutun. Algılama 0,7 saniye sürerse form ayrı bir pencerede açılır.
3. Telefonu kadrajdan çıkarın. 1,2 saniye sonra pencere gizlenir ve uygulama yeni bir algılamaya hazır olur.
4. Çıkmak ve kamerayı serbest bırakmak için **Odak Kamerası** penceresini kapatın.

Uygulama telefonun görünmesine tepki verir. Bakış yönünüzü, ekrana dokunup dokunmadığınızı veya hangi uygulamayı kullandığınızı takip etmez. Masada görünen bir telefon da formu açabilir.

## Ayarlar

| Seçenek | Varsayılan | İşlev |
| --- | --- | --- |
| `--kamera` | `0` | Kamera numarasını seçer. |
| `--esik` | `0.15` | Algılama eşiğini belirler. Yanlış algılamaları azaltmak için yükseltin. |
| `--bekle` | `0.7` | Form açılmadan önce telefonun görünmesi gereken süreyi saniye olarak belirler. |
| `--kapat` | `1.2` | Telefon kaybolduktan sonra formun kaç saniye açık kalacağını belirler. |
| `--sessiz` | Kapalı | Uyarı sesini kapatır. |

Örneğin formun iki saniye sonra sessizce açılması için şu komutu kullanın.

```sh
./Baslat.command --bekle 2 --sessiz
```

Kamera açılmazsa **Sistem Ayarları → Gizlilik ve Güvenlik → Kamera** bölümünde Terminal’in iznini kontrol edin. Birden fazla kamera varsa `./Baslat.command --kamera 1` komutunu deneyin.

## Kendi projenize uyarlama

- [telefon.py](telefon.py) dosyasında `Algilayici.tara`, OpenCV karesinden telefonun skorunu ve konumunu çıkarır. `Takip.guncelle`, kısa algılama kesintilerini süzerek pencerenin açık kalıp kalmayacağına karar verir.
- [odak.py](odak.py) kamera ve pencere yönetimini içerir. Farklı bir sayfa açmak için `BASVURU` adresini ve pencere başlığını değiştirin. Başka bir işlemi tetiklemek için `guncelle_` içindeki `if basvuru_acik and not onceki` koşulunu kullanın.
- [goruntu.py](goruntu.py) önizleme yazılarını ve telefonun çevresindeki kutuyu çizer.

Kurulumdan sonra testleri kamera kullanmadan çalıştırabilirsiniz.

```sh
.venv/bin/python -m unittest -v
```

## Gizlilik

Kamera görüntüsü cihazda işlenir, diske kaydedilmez ve sunucuya gönderilmez. Uygulama açılışta [iş başvuru sayfasını](https://mcdonalds.peoplebox.biz/portal/apply/mcdonalds) geçici bir WebKit oturumunda yükler. Bu sayfa internet bağlantısı gerektirir. Kişisel tarayıcı sekmelerinize erişilmez.

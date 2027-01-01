# TIRIG: Arayüz, Görüntü ve Dil

Genel görünüm kuralları `UI_Design.md` dosyasındadır ve burada tekrarlanmaz. Bu belge yalnızca bu programa özgü kararları içerir.

## 1. Kullanıcı ne yapmak istiyor?

Bir kişiyi bir ortama koyup **"vücudunun neresi, ne zaman, kaç derece oluyor?"** sorusuna yanıt almak. Ekranın merkezinde bu yüzden beden görüntüsü ve zaman çubuğu bulunur, gösterge kartları değil.

Hedef kullanıcı: mühendis, araştırmacı, öğrenci.

## 2. Ana ekran

```
+----------------------------------------------------------------------------------+
| [logo] TIRIG        Dosya  Çalıştırma  Yardım                       TR | EN      |
+--------------------+----------------------------------+--------------------------+
| KİŞİ               |                                  | SEÇİLİ BÖLGE: GÖVDE      |
| (Erkek|Kadın|Çocuk)|          [ beden görüntüsü ]     | Kesit: iç içe 4 halka    |
| Yaş  Boy  Kilo     |                                  |  Çekirdek   37,1 °C      |
| Yağ oranı          |     36,1           +- 40 °C      |  Kas        36,5 °C      |
|                    |   34,0  34,9       |             |  Yağ        35,0 °C      |
| GİYSİ              |      33,1          |  renk       |  Deri       34,2 °C      |
| [takım seç     v]  |                    |  ölçeği     |--------------------------|
|                    |                    +- 20 °C      | TÜM VÜCUT                |
| ORTAM              |                                  |  Ortalama deri  34,1 °C  |
| evre tablosu:      |  Görünüm: Deri | Çekirdek | Fark |  Terleme        42 W/m²  |
| süre hava nem hız  +----------------------------------+  Deri kan akışı 21 L/h   |
| + evre ekle        |  > |----------o--------------|   |  Metabolik ısı  58 W/m²  |
|                    |  00:42 / 02:00                   |--------------------------|
| ETKİNLİK           +----------------------------------+ GÜVEN                    |
| (Dinlenme|Egzersiz)|                                  |                          |
| [Oturma        v]  | Grafik: sıcaklık - zaman         |  Çocuk terleme katsayısı |
|                    | (bölge seçilebilir)              |  varsayım  [kaynaklar]   |
| [ Hesapla ]        |                                  |                          |
+--------------------+----------------------------------+--------------------------+
| Hazır  |  Uyarı: 13-17 yaş için model doğrulanmadı                              |
+----------------------------------------------------------------------------------+
```

- Sol panel sabit genişlikte (yaklaşık 300 px), orta alan esner, sağ panel gizlenebilir.
- Bedende bir bölgeye tıklamak sağ paneli ve grafiği o bölgeye geçirir.
- Zaman çubuğu görüntüyü, sayıları ve grafikteki dikey çizgiyi birlikte hareket ettirir.
- Tek ana düğme **Hesapla**dır. Girdi değişince eski sonuç silinmez, "girdi değişti, yeniden hesapla" notu çıkar.
- Hesap ayrı iş parçacığında çalışır; pencere donmaz, iptal edilebilir.
- En küçük pencere 1280 × 720. Windows ölçek ayarlarında (%125, %150) metin taşmamalı.

### Girdiler

| Alan | Varsayılan | Sınır |
|---|---|---|
| Grup | Erkek | Erkek, Kadın, Çocuk (erkek/kız alt seçimi) |
| Yaş | 25 (çocuk: 10) | 6-90 |
| Boy | 172 cm (kadın 163, çocuk 138) | 100-210 |
| Kilo | 74,4 kg (kadın 60, çocuk 32) | 15-150 |
| Yağ oranı | %15 (kadın 25, çocuk 15) | 5-50 |
| Ortam evresi | 60 dk, 29 °C, %40, 0,1 m/s | En az 1 evre; ışınım sıcaklığı varsayılan olarak havayla aynı |
| Etkinlik türü | Oturma/dinlenme | Oturma/dinlenme, egzersiz (bisiklet); bazal üstü ısının bölgelere dağılımını seçer |
| Metabolik ısı | Oturma 58 W/m² | Oturma, ayakta 70, elle giriş |

Hatalı değerin açıklaması alanın hemen altında yazar. Grup değişince elle değiştirilmemiş alanlar yeni varsayılanı alır, elle girilenler korunur.

### Diğer pencereler

- **Karşılaştırma:** iki çalışmayı yan yana gösterir (örneğin aynı ortamda çocuk ve yetişkin). İki beden aynı renk ölçeğini kullanır. Programın en güçlü ekranı budur.
- **Katsayılar:** bütün katsayılar aranabilir tabloda; değer, birim, kaynak, güven. Salt okunur.
- **Hakkında:** sürüm, lisans, atıf, tıbbi kullanım uyarısı.

## 3. Beden görüntüsü

- Üç çizim: erkek, kadın, çocuk. Önden, sade, nötr vektör siluet. **Kendi çizimimiz olmalı**; internetten çizim alma.
- SVG dosyası; her segment ayrı kimlik taşır: `head, trunk, arms, hands, legs, feet`. Çocuk çiziminde baş oranı büyüktür, erkeğin küçültülmüşü değildir.
- Her segment tek renktir. Segmentler arasında yumuşak geçiş yapma: model o ayrıntıyı hesaplamaz, görüntü yanıltıcı olur.
- Bölgelerin üzerinde sıcaklık değeri yazar; kapatılabilir.
- Üç görünüm: **Deri**, **Çekirdek**, **Fark** (set noktasından veya başlangıçtan).
- Kesit çizimi: seçili bölgenin dört katmanı iç içe halka; yarıçaplar modeldeki geometriyle orantılı.

### Sıcaklık renkleri

- Deri ve çekirdek: `inferno` türü, algısal olarak düzgün, renk körlüğüne uygun ölçek. Gökkuşağı (jet) ölçeği kullanma.
- Fark: mavi - nötr gri - kırmızı, ortası sıfır.
- Ölçek varsayılan olarak 20-40 °C'de **sabittir**; zaman ilerlerken kendiliğinden değişmez. Kullanıcı sınırları değiştirebilir.
- Bu renkler yalnızca veri içindir; düğme ve menülerde kullanılmaz.

## 4. Görsel kimlik

| Değişken | Değer |
|---|---|
| Zemin | `#F4F5F6` |
| İçerik alanı | `#FFFFFF` |
| Ana metin | `#23282D` |
| İkincil metin | `#5F6871` |
| Ayırıcı çizgi | `#D9DDE1` |
| Vurgu (tek) | `#1F4E5F` koyu petrol |
| Başarı / uyarı / hata | `#2E7D4F` / `#B26A00` / `#B3261E` |
| Yazı tipi | Segoe UI, yoksa Inter |
| Köşe yuvarlaklığı | 4 px |
| Boşluk adımı | 4 px'in katları |

Hepsi `ui/theme.py` içinde tek yerde tanımlanır. Rakamlar eşit genişlikli (tabular) yazılır, zaman ilerlerken oynamaz. Panelleri kartlarla değil ayırıcı çizgilerle böl.

### Logo

Göktürk yazısındaki Er (r) harfi, kollarını kaldırmış bir insan gibi; üstündeki sıcak nokta baş ve ısı kaynağıdır. Dosyalar `src/tirig/assets/logo/` klasörüne konur.

| Dosya | Kullanım |
|---|---|
| `tirig-logo.svg` | Açık zemin: README, Hakkında |
| `tirig-logo-dark.svg` | Koyu zemin |
| `tirig-mark.svg` | Üst çubuk, dışa aktarılan şekil köşesi |
| `tirig-mark-mono.svg` | Tek renk baskı |
| `tirig-icon.svg`, `tirig-icon-512.png`, `tirig.ico` | Uygulama simgesi (Windows: `.ico`) |

- Renkler: petrol `#1F4E5F`, sıcak nokta `#D84E2A` (koyu zeminde `#F0653F`), yazı `#17303A`. Sıcak renk yalnızca logoda kullanılır; düğme ve menülere taşınmaz.
- Çevresinde en az baş noktasının çapı kadar boşluk bırak. Döndürme, gölge ve gradient ekleme.
- Yazı eğriye çevrilmiştir (Lexend); yazı tipi yüklemeye gerek yoktur.

## 5. Dosya çıktıları

| Çıktı | Biçim | İçerik |
|---|---|---|
| Beden görüntüsü | PNG (300 dpi), SVG | Seçili an; renk ölçeği, zaman ve koşullar üzerinde yazar |
| Zaman dizisi | PNG | Seçilen 4-6 an yan yana, aynı ölçek (makale şekli) |
| Animasyon | GIF | Bütün süre, süre ve hız seçilebilir |
| Grafik | PNG, SVG | Eksen adları ve birimleriyle |
| Veri | CSV | 25 düğüm + toplam değerler, her dakika |
| Çalışma | JSON | Bütün girdiler; yeniden açılabilir |

- Görüntülerdeki metin, o anda seçili dildedir. Dışa aktarma penceresinde dil ayrıca seçilebilir (arayüz Türkçeyken İngilizce makale şekli almak için).
- CSV her zaman nokta ondalık ve İngilizce sütun adı kullanır.
- CSV ve JSON içinde program sürümü yazar.

## 6. Türkçe / İngilizce

- Üst çubukta `TR | EN`. Değişim **anında** olur, program yeniden başlamaz, sonuçlar silinmez. Seçim hatırlanır.
- İlk açılışta: işletim sistemi Türkçeyse Türkçe, değilse İngilizce.
- `i18n/tr.json` ve `i18n/en.json` aynı anahtarları taşır; bir test bunu denetler. Eksik anahtar İngilizceye düşer ve günlüğe yazılır.
- Anahtarlar anlamlı ve gruplu: `person.sex.child`, `result.mean_skin`, `warning.age_unvalidated`.
- Uyarılar, hata iletileri, grafik eksenleri, dosya adları ve Hakkında metni dahil her şey çevrilir.
- Ekranda Türkçede ondalık virgül (34,2), İngilizcede nokta (34.2). Girdi alanları ikisini de kabul eder.
- Düğme ve sütun genişlikleri iki dilde de taşmamalı.

### Terim listesi

| Anahtar | Türkçe | English |
|---|---|---|
| core | Çekirdek | Core |
| muscle | Kas | Muscle |
| fat | Yağ | Fat |
| skin | Deri | Skin |
| head / trunk / arms | Baş / Gövde / Kollar | Head / Trunk / Arms |
| hands / legs / feet | Eller / Bacaklar / Ayaklar | Hands / Legs / Feet |
| mean_skin | Ortalama deri sıcaklığı | Mean skin temperature |
| sweating | Terleme | Sweating |
| shivering | Titreme | Shivering |
| skin_blood_flow | Deri kan akışı | Skin blood flow |
| metabolic_heat | Metabolik ısı | Metabolic heat |
| radiant_temp | Işınım sıcaklığı | Mean radiant temperature |
| clothing | Giysi | Clothing |
| set_point | Set noktası | Set point |
| confidence | Güven | Confidence |
| published / derived / read_from_graph / assumed | Yayın / Türetilmiş / Grafikten / Varsayım | Published / Derived / Read from graph / Assumed |

## 7. Güvenin gösterilmesi

- Sonucu etkileyen `varsayim` etiketli katsayılar sağ panelde listelenir.
- Geçerlilik dışı seçimlerde (13-17 yaş, kız çocuk, aralık dışı ortam) durum çubuğunda amber uyarı kalıcı olarak görünür ve dışa aktarılan görüntüye de yazılır.
- Hesap engellenen tek grup 6 yaş altıdır.

## 8. Kabul ölçütleri

1. Program açılır; varsayılanlarla Hesapla'ya basınca beden, grafik ve sayılar dolar. 2 saatlik benzetim 5 saniyeden kısa sürer.
2. Erkek, kadın ve çocuk seçimi çizimi ve varsayılanları değiştirir.
3. TR/EN geçişinde ekranda çevrilmemiş metin kalmaz ve sonuç kaybolmaz. İki dilin de ekran görüntüsünü alıp incele.
4. Zaman çubuğu görüntü, sayı ve grafiği birlikte oynatır.
5. Bölüm 5'teki bütün çıktılar oluşur, açılır ve her iki dilde doğrudur.
6. Kaydedilen JSON açıldığında aynı sonuç çıkar.
7. 1280×720 ile 1920×1080'de ve %150 ölçekte taşma yoktur.
8. `UI_Design.md` bölüm 16'daki kontrol listesi, gerçek ekran görüntüleri üzerinden uygulanmıştır.

## 9. İlk sürümde olmayanlar

Isıl konfor tahmini (PMV ve benzeri), 3B beden, koltuk teması, kışlık giysi, yaşlı modeli, CFD bağlantısı. Kod bunlara kapı bırakabilir ama düğmesi veya boş ekranı konmaz.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="src/tirig/assets/logo/tirig-logo-dark.svg">
    <img src="src/tirig/assets/logo/tirig-logo.svg" alt="TIRIG" width="300">
  </picture>
</p>

# TIRIG: İnsan Vücudu Isıl Modeli

<p align="center"><a href="README.md">English</a> · Türkçe</p>

<p align="center"><a href="https://github.com/hasanccvs/tirig-human-thermal-model/actions/workflows/tests.yml"><img src="https://github.com/hasanccvs/tirig-human-thermal-model/actions/workflows/tests.yml/badge.svg?branch=main" alt="Test durumu"></a></p>

<h3 align="center">Vücudun neresi, ne zaman, kaç derece olur? Her katsayının kaynağı belli.</h3>

<p align="center">Erkek, kadın ve çocuk için insan ısıl modeli, tek bir masaüstü programında.<br>Bütün hesap kendi bilgisayarında yapılır.</p>

<p align="center"><a href="#ne-için-kullanılır">Ne için kullanılır</a> · <a href="#örnekler">Örnekler</a> · <a href="#neler-yapabilirsin">Neler yapabilirsin</a> · <a href="#model-fiziği">Model fiziği</a> · <a href="#sayılarla-denetim">Sayılarla denetim</a> · <a href="#sırada-ne-var">Sırada ne var</a> · <a href="#çalıştır">Çalıştır</a> · <a href="#pythondan-kullan">Python</a> · <a href="#bilinen-sınırlar">Bilinen sınırlar</a> · <a href="#kaynaklar">Kaynaklar</a></p>

<p align="center"><img src="docs/media/animation_tr.gif" alt="29 °C’den 17 °C’ye, sonra 42 °C’ye geçen bir erkeğin deri sıcaklığı" width="420"></p>

<p align="center"><sub>On saniyede üç saat: bir saat 29 °C, bir saat 17 °C, bir saat 42 °C. Her bölge tek renktir, çünkü model o bölge için tek değer hesaplar.</sub></p>

> **Durum: erken sürüm, 0.1.0. Tıbbi kullanım için değildir.** TIRIG'i tıbbi karar veya güvenlik kararı vermek için kullanmayın. Sonuçlar ortalama bir kişi için model tahminidir.


## Ne için kullanılır

TIRIG, bir odanın yalnızca sıcak olup olmadığını değil, vücudun zamanla nasıl tepki verdiğini görmek istediğinde işe yarar.

- **Eğitim:** Ellerin neden çekirdekten önce soğuduğunu veya terlemenin ne işe yaradığını, oynatılabilen bir şekille göster.
- **Araştırma:** Deneyden önce koşulları dene veya ölçtüğün eğriyi kaynakları açık bir modelle karşılaştır.
- **Giysi ve ortam:** Aynı kişi için farklı giysileri, hava hızlarını veya ışınım sıcaklıklarını karşılaştır.
- **Çocuk ve yetişkin:** İkisini aynı odaya koy, farkı gör.
- **Makale ve sunum şekilleri:** 300 dpi, SVG veya animasyon olarak, Türkçe ya da İngilizce dışa aktar.

Tıbbi karar veya güvenlik kararı için değildir; konfor puanı da vermez.

## Örnekler

Bunları **Dosya > Çalışma aç** ile açabilirsin; dosyalar [`examples`](examples) klasöründe.

**Soğuk bir oda.** Önce neresi soğur? Eller ve ayaklar: 17 °C'de bir saat sonra 25,3 ve 23,2 °C'ye inerler, gövde çekirdeği ise yalnızca 0,4 °C düşer.

<p align="center"><img src="docs/media/cold_room_tr.png" alt="Yan yana altı beden, 0-120 dakika arasında soğuma" width="860"></p>

**Sıcakta çocuk ve yetişkin.** Aynı oda, 40 °C'de aynı bir saat: on yaşındaki çocuğun ortalama derisi 0,7 °C daha sıcak.

<p align="center"><img src="docs/media/child_and_adult_tr.png" alt="Karşılaştırma penceresi: erkek ve erkek çocuk aynı renk ölçeğinde, altında fark tablosu" width="820"></p>

**Serin odada giysi.** 20 °C'de iki saat sonra gömlek, ceket ve pantolon neyi değiştirir? Ortalama deri 3,2 °C daha sıcaktır, titreme ısısı 26'dan 1,3 W/m²'ye iner.

<p align="center"><img src="docs/media/clothing_tr.png" alt="Karşılaştırma penceresi: aynı erkek 20 °C’de çıplak ve giyinik" width="820"></p>

<sub>Dosyalar: [cold_room](examples/cold_room.json) · [hot_room_man](examples/hot_room_man.json) · [hot_room_boy](examples/hot_room_boy.json) · [cool_room_nude](examples/cool_room_nude.json) · [cool_room_suit](examples/cool_room_suit.json) · [cold_to_hot](examples/cold_to_hot.json). Bunlar model sonucudur, ölçüm değildir.</sub>

## Neler yapabilirsin

Koşullar solda, beden ortada, sayılar sağda. Zaman çubuğu hepsini birlikte hareket ettirir.

<p align="center"><img src="docs/media/first_run_tr.gif" alt="Soğuk bir evre ekleme, hesaplama, sonucu oynatma ve ayakları seçme" width="860"></p>

<p align="center"><sub>Evre ekle, Hesapla’ya bas, sonucu oynat. Bir bölgeye tıklayınca katmanlarının zamanla değişimi görünür.</sub></p>

| **İki kişiyi karşılaştır.** Bir erkek ve on yaşında bir çocuk aynı odada, önce 29 °C sonra 40 °C. Şekiller ve sayılar birlikte ilerler. | **Bir sayının nereden geldiğine bak.** Katsayıları ada, kaynağa veya güven düzeyine göre ara. "varsayım" yazınca neyin varsayıma dayandığı çıkar. |
|---|---|
| <img src="docs/media/compare_tr.gif" alt="Erkek ve erkek çocuğu aynı renk ölçeğinde oynatan karşılaştırma penceresi"> | <img src="docs/media/sources_tr.gif" alt="Katsayı tablosunda arama"> |

| Alan | Ne yapar |
|---|---|
| Kişi | Erkek, kadın veya çocuk, 6-90 yaş; yaş, boy, kilo ve yağ oranı bedenin kendisini değiştirir |
| Ortam | İstenen sayıda evre; hava ve ışınım sıcaklığı, nem ve hava hızı |
| Etkinlik | Oturma/dinlenme veya egzersiz (bisiklet): fazla ısının nerede oluştuğunu belirler; ısı miktarı ayrıca seçilir |
| Giysi | Çıplak hal ve ısıl mankende ölçülmüş beş takım |
| Beden görüntüsü | Deri, çekirdek veya fark; zaman ilerlerken sabit kalan renk ölçeği |
| Karşılaştırma | İki çalışma yan yana, aynı ölçekte |
| Katsayılar | Birimi, kaynağı ve güven düzeyiyle bütün değerler, aranabilir |
| Çıktı | 300 dpi PNG, SVG, GIF, CSV ve çalışma dosyası; şekiller Türkçe veya İngilizce |
| İki dil | Türkçe ve İngilizce, program çalışırken değişir |

Sonuç varsayım olan bir katsayıya dayanıyorsa sağ panel onu adıyla yazar. Sonuç fizyolojik sınırların dışındaysa program bunu söyler, sayıları olduğu gibi bırakır.

## Model fiziği

Bedende 25 düğüm vardır: her biri dört katmanlı (çekirdek, kas, yağ, deri) altı bölge ve merkezi kan. Her doku düğümü tek bir ısı dengesine uyar:

$$C \frac{dT}{dt} = Q - E - BF (T - T_{blood}) + TC_{in} (T_{in} - T) - TC_{out} (T - T_{out}) - H_{env}$$

Q üretilen ısı, E buharlaşma, BF kan akışı, TC komşu katmanlara iletkenlik, H deriden ortama geçen ısıdır. Kontrol sistemi terlemeyi, deri kan akışını ve titremeyi sıcaklıkların set noktalarından ne kadar uzak olduğuna göre yönetir.

Bazalın üstündeki ısı kaslara verilir. Egzersizde Stolwijk'in bisiklet dağılımı kullanılır, ısının %60'ı bacaklardadır. Dinlenirken baş dışındaki bölgelerin bazal ısı payları kullanılır: başın bazal ısısı beyinden gelir, otururken fazla ısı orada üretilmez. Bu bir varsayımdır.

[Bütün denklemler ve katsayılar →](docs/MODEL.md)

## Sayılarla denetim

**Stolwijk'in yayınladığı sonuçlara göre.** TIRIG'in denklemleri Stolwijk'ten gelir. Bu tablo denklemlerin doğru kurulduğunu gösterir, bağımsız doğrulama değildir.

| Durum | Büyüklük | TIRIG | Stolwijk 1971 |
|---|---|---:|---:|
| Erkek, egzersiz, 180. dk | Gövde çekirdeği | 38,11 °C | 38,32 °C |
| Erkek, 48 °C'de iki saat | Gövde çekirdeği | 37,42 °C | 37,56 °C |
| Erkek, 17 °C'de iki saat | Ortalama deri | 28,33 °C | 28,78 °C |

**İnsanlarda yapılan ölçümlere göre.**

| Deney | Büyüklük | TIRIG | Ölçüm |
|---|---|---:|---:|
| Erkek çocuk, 35 °C'de egzersiz (Leites 2016) | Çekirdek artışı | 0,55 °C | 0,6 °C |
| | Ter | 282 mL | 500 mL |
| Erkek, kiloya eşit ısı (Leites 2016) | Çekirdek artışı | 0,67 °C | 0,7 °C |
| | Ter | 564 mL | 1122 mL |
| Erkek, watta eşit ısı (Leites 2016) | Çekirdek artışı | 0,33 °C | 0,3 °C |
| | Ter | 305 mL | 710 mL |
| Erkek çocuk, oturarak, 17 °C'ye soğutma (Inoue 2006) \* | Çekirdek | 37,1 °C | 37,5 °C |
| | Uyluk derisi | 31,4 °C | 29,7 °C |
| | Karın derisi | 30,5 °C | 31,7 °C |
| | Metabolik ısı | 72 W/m² | 76 W/m² |
| Erkek, oturarak, 17 °C'ye soğutma (Inoue 2006) \* | Çekirdek | 36,8 °C | 37,2 °C |
| | Uyluk derisi | 30,9 °C | 31,0 °C |
| | Karın derisi | 29,8 °C | 31,9 °C |
| | Metabolik ısı | 66 W/m² | 63 W/m² |
| Erkek çocuk, oturarak, 40 °C'ye ısıtma (Inoue 2009) \* | Çekirdek artışı | 0,19 °C | 0,07 °C |
| | Ortalama deri, sonda | 36,3 °C | 36,8 °C |
| Erkek, oturarak, 40 °C'ye ısıtma (Inoue 2009) \* | Çekirdek artışı | 0,14 °C | 0,08 °C |
| | Ortalama deri, sonda | 35,7 °C | 36,2 °C |

\* Bağımsız değildir: bu iki deney, dinlenme ısısının bedene nasıl dağıtılacağına yön verdi; 2009 deneyi ayrıca çocuk çarpanlarını denetlemek için kullanıldı. Leites satırlarında hava hızı makalede yazmaz; aynı deneyin ısı kaybından hesaplandı.

Egzersizde çekirdek sıcaklığı iyi uyuşuyor. Leites deneyinde ter, ölçülenin yaklaşık yarısı çıkıyor. Yetişkindeki farkın bir kısmı muhtemelen damlayan terdir; model bunu hesaplamaz. 35 °C'de deriden kuru ısı kaybı çok azdır. Bu kayıp sıfır sayılırsa atılması gereken ısı yaklaşık 773 mL (kiloya eşit), 493 mL (watta eşit) ve 474 mL (çocuk) su buharlaştırabilir; ölçülen ter ise 1122, 710 ve 500 mL'dir.

### Bağımsız doğrulama: Gagnon 2013

Erkekler bir saat oturduktan sonra 90 dakika bisiklet sürdü. Isı üretimi (219-496 W) ve hava sıcaklığı (30-45 °C) yedi koşulda değiştirildi. Bu veriler TIRIG'de hiçbir ayar veya seçim için kullanılmadı. Hata sütununda yedi koşulun RMSE / ortalama mutlak hata / ortalama sapma değerleri yazar.

| Büyüklük | Ölçüm | TIRIG | Hata |
|---|---:|---:|---:|
| Çekirdek artışı, 90. dk (°C) | 0,2-0,8 | 0,18-0,76 | 0,09 / 0,07 / +0,02 |
| Ortalama deri, 90. dk (°C) | 34,2-38,1 | 34,3-36,2 | 0,88 / 0,67 / −0,40 |
| Ter, 90 dk ortalaması, solunum dahil (g/dk) | 2,9-10,3 | 2,7-9,8 | 0,59 / 0,54 / −0,54 |
| Buharlaşma, bisikletin başı (W) | 42-255 | 39-240 | 11 / 9 / −9 |
| Buharlaşma, 10. dk (W) | 72-370 | 29-329 | 61 / 57 / −57 |
| Buharlaşma, 30. dk (W) | 114-429 | 110-397 | 26 / 23 / −23 |
| Buharlaşma, 60. dk (W) | 135-429 | 136-423 | 15 / 11 / −11 |
| Buharlaşma, 90. dk (W) | 153-441 | 143-433 | 9 / 7 / −7 |

Çekirdek sıcaklığı ve ilk saatten sonraki buharlaşma iyi uyuşuyor. İki sonuç kötü:

- **Ter geç başlıyor.** İlk 10-15 dakikada buharlaşma, ölçümün yaklaşık 5-7 dakika gerisinden artıyor. TIRIG'in bütün sürüş boyunca teri yaklaşık %8 az hesaplamasının başlıca nedeni budur.
- **Aşırı sıcakta deri fazla serin.** 45 °C'de ölçümün yaklaşık 2 °C altında kalıyor (38,1 yerine 36,2 °C). En ağır egzersizde ise 0,8 °C fazla sıcak.

Hava hızı makalede yazmaz; 0,1 m/s varsayımdır, 58 W/m² dinlenme ısısı da öyle. 0,2 ve 0,3 m/s'de deri hatası 1,00 ve 0,98 °C, ter hatası 0,61 ve 0,77 g/dk olur. Ter ve buharlaşma grafikten okundu. Ölçülen ter 90 dakikanın tamamının ortalamasıdır ve solunumu içerir: ölçülen buharlaşmanın 0-90 dakika ortalamasıyla 0,06 g/dk RMSE'de tutar, 30-90 dakika ortalamasıyla fark 0,56 g/dk olur. Makale de (s. 2932) solunumun dahil olduğunu yazar. [Yöntem ve bütün koşullar →](docs/MODEL.md#test-12-gagnon-2013)

Dinlenme ısısını bisiklet dağılımı yerine baş dışındaki bölgelerin bazal ısı paylarıyla dağıtmak çekirdek sıcaklığını, titremeyi ve çocuğun kol ve bacaklarını ölçüme yaklaştırdı. Kötüleşen sonuçlar da var: sıcakta ortalama deri sıcaklığı ölçümden daha çok sapıyor (RMSE erkekte 0,38 yerine 0,48 °C, erkek çocukta 0,25 yerine 0,34 °C) ve soğukta çocuğun ayağı 0,1 yerine 0,4 °C fazla soğuk çıkıyor. [Önce ve sonra, bütün sayılar →](docs/MODEL.md#dinlenme-ısısı-değişikliği)

### JOS-3 ile model karşılaştırması

Aynı yetişkin erkek deneyleri TIRIG ve daha yeni, 17 bölgeli bir model olan [JOS-3](https://github.com/TanabeLab/JOS-3) ile hesaplandı. Bu iki modelin karşılaştırmasıdır, doğrulama değildir; çünkü iki Inoue deneyi TIRIG'in dinlenme ısısına yön verdi. Hücrelerde ölçüme göre RMSE / ortalama mutlak hata / ortalama sapma / tek bir noktadaki en büyük mutlak hata yazar.

| Büyüklük | Nokta | TIRIG | JOS-3 |
|---|---:|---:|---:|
| Ortalama deri, sıcak (°C) | 4 | 0,48 / 0,48 / −0,48 / 0,51 | 0,20 / 0,17 / +0,16 / 0,27 |
| Çekirdek, sıcak ve soğuk (°C) | 3 | 0,28 / 0,26 / −0,26 / 0,42 | 0,19 / 0,16 / −0,15 / 0,29 |
| Çekirdek artışı, sıcak (°C) | 1 | 0,06 / 0,06 / +0,06 / 0,06 | 0,20 / 0,20 / +0,20 / 0,20 |
| Dört bölgenin derisi, soğuk (°C) | 4 | 1,04 / 0,63 / −0,48 / 2,05 | 1,58 / 1,37 / −0,07 / 2,60 |
| Metabolik ısı, soğuk (W/m²) | 1 | 3 / 3 / +3 / 3 | 18 / 18 / +18 / 18 |
| Çekirdek artışı, 1 m/s'de egzersiz (°C) | 2 | 0,03 / 0,03 / +0,01 / 0,04 | 0,03 / 0,03 / −0,03 / 0,04 |
| Ter, 1 m/s'de egzersiz (mL) | 2 | 481 / 475 / −475 / 552 | 534 / 529 / −529 / 601 (Esweat)<br>323 / 317 / −317 / 376 (Wle) |

Ortalama deri ve çekirdek sıcaklığında JOS-3, soğukta bölge derilerinde, titremede ve sıcakta çekirdek artışında TIRIG ölçüme daha yakındır. Leites deneyinde ikisi de teri az hesaplar. Üç ter değeri aynı büyüklük değildir: TIRIG salgılanan teri, Esweat yalnızca buharlaşan teri, Wle solunum dahil bütün ağırlık kaybını verir. Satır başına bir ile dört nokta olduğundan bu farklar bir sıralama değil, yalnızca işarettir. Bir hesap TIRIG'de 0,2-0,6 s, JOS-3'te yaklaşık 0,2 s sürer.

Karşılaştırılan yerler: gövde çekirdeği ve gövde derisi Pelvis, kollar LArm, bacaklar LThigh, ayaklar LFoot. 0,5 ve 2,5 m/s sonuçları ile ham veri [`validation/results`](validation/results) klasöründedir.

Çözücünün sayısal hatası varsayılan toleransta 0,0001 °C'nin altındadır; 1e-4 ile 1e-9 arasında sınandı ([yakınsama](docs/MODEL.md#yakınsama)). 333 otomatik test modeli, çıktıları ve arayüzü denetler.

## Sırada ne var

| Sırada | Ne kazandırır |
|---|---|
| Doğrusal evreler | Yavaş yavaş değişen ortam, örneğin 50 dakikada 28 °C'den 40 °C'ye. Model bunu yapıyor, arayüzde henüz yok |
| Bağımsız dinlenme ölçümü | Dinlenme ısısı dağılımının, ona yön vermemiş bir deneyle sınanması; baş derisi dahil |
| Terin başlama hızı | Egzersizin başında terin ölçülen hızla artması; şimdi yaklaşık 5-7 dakika geç kalıyor |
| Ölçülmüş çocuk oranları | Bölge kütlelerinin varsayım yerine ölçümden gelmesi |
| Kadın ve kız çocuk | Henüz yapılmamış olan deneylerle karşılaştırma |

## Çalıştır

Python 3.11 veya daha yenisi gerekir. Program Windows'ta geliştirilip sınanmıştır.

```
git clone https://github.com/hasanccvs/tirig-human-thermal-model.git
cd tirig-human-thermal-model
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[ui]"
.venv\Scripts\python -m tirig
```

<details>
<summary>Testler ve doğrulama betikleri</summary>

```
.venv\Scripts\python -m pip install -e ".[ui,test]"
.venv\Scripts\python -m pytest
.venv\Scripts\python validation\adult_male.py
.venv\Scripts\python validation\child_report.py
.venv\Scripts\python validation\gagnon_2013.py
.venv\Scripts\python validation\convergence.py
.venv\Scripts\python -m pip install -e ".[benchmark]"
.venv\Scripts\python validation\jos3_comparison.py
```

</details>

## Python'dan kullan

Hesap yalnızca NumPy ve SciPy ister: proje klasöründe `python -m pip install .` komutu arayüz olmadan kurar.

```python
from tirig.core.body import Person, Sex
from tirig.core.scenario import Scenario, Surroundings

person = Person(Sex.MALE, age=25, height=172, weight=74.4, fat=15)
room = Surroundings(minutes=60, air=40, humidity=40, velocity=0.1)
result = Scenario(person, "nude", (room,), activity=58, activity_type="rest").run()
print(result.at(3600).mean_skin)
```

| Girdi | Alanlar ve birimleri |
|---|---|
| `Person` | `sex` (`Sex.MALE` erkek, `Sex.FEMALE` kadın), `age` 6-90 yaş, `height` boy 100-210 cm, `weight` kilo 15-150 kg, `fat` yağ, vücut kütlesinin %5-50'si |
| `Surroundings` | Bir evre: `minutes` süre dk, `air` hava °C, `humidity` nem %, `velocity` hava hızı m/s, isteğe bağlı `radiant` ışınım sıcaklığı °C; yazılmazsa `air` ile aynıdır |
| `Scenario` | `person`; `clothing` giysi (`"nude"`, `"A"`, `"C"`, `"E"`, `"G"` veya `"H"`, bkz. [Tablo 5.1](docs/MODEL.md#tablo-51-giysi-takımları)); `surroundings`, art arda gelen evreler (tuple); `activity`, ısı üretimi W/m², bazalın altındaysa bazala yükseltilir; `activity_type`, `"rest"` dinlenme veya `"exercise"` egzersiz (varsayılan) |

`Scenario.run()` set noktalarından başlar ve bir `Result` verir. Dizilerde her dakika ve her evrenin sonu için bir satır vardır.

| Sonuç | İçerik | Birim |
|---|---|---|
| `time` | Baştan geçen süre | s |
| `tissue` | Sıcaklıklar, `[zaman, bölge, katman]` sırasıyla; bölgeler baş, gövde, kollar, eller, bacaklar, ayaklar, katmanlar çekirdek, kas, yağ, deri | °C |
| `blood` | Merkezi kan sıcaklığı | °C |
| `metabolism` | Titreme dahil ısı üretimi | W |
| `sweat` | Salgılanan ter, buharlaşma ısısı olarak | W |
| `skin_evaporation` | Deriden buharlaşma | W |
| `skin_blood_flow` | Deri kan akışı | L/sa |
| `energy_balance_error` | Üretilen ısının açıklanamayan payı; 0,005'i aşarsa hesap hata verir | - |
| `at(saniye)` | Bir andaki durum: `tissue`, `blood` ve alan ağırlıklı ortalama deri `mean_skin` | °C |

`metabolism`, `sweat` ve diğer akışlar bütün vücut içindir; W/m² için `result.body.total_area` (m²) değerine bölün. `tirig.core.scenario.notices(scenario)` ve `result_notices(result)` programın göstereceği uyarıların kodlarını verir, `tirig.core.results.write_csv(path, result)` bütün sonucu kaydeder.

Sonuçları kayıtlı iki örnek defter vardır, ikisi de İngilizcedir: [40 °C'de bir erkek ve bir çocuk](examples/notebooks/man_and_boy_at_40C.ipynb) ve [Gagnon 2013 deneyinde ölçülen ve hesaplanan buharlaşma](examples/notebooks/gagnon_2013.ipynb). Çalıştırmak için `python -m pip install -e ".[notebook]"` ile kurup `python -m jupyter lab` ile açın.

## Bilinen sınırlar

- Kız çocuk ve 12-18 yaş için doğrulanmadı. Yaşlılığın etkisi modelde yok.
- Kadın modeli ve giyinik sonuçlar bir deneyle karşılaştırılmadı. Giysi değerleri yetişkin erkek mankeninde ölçülmüştür.
- Testler 17-48 °C hava sıcaklığını kapsar; bu aralığın dışında program uyarı verir. Aralığın içinde olmak sonucun doğrulandığı anlamına gelmez.
- Dinlenme ısısının dağılımı varsayımdır; başa pay verilmemesi de buna dahildir. Burada kullanılan hiçbir deneyde baş derisi ölçülmemiştir.
- Sıcakta dinlenirken ortalama deri yaklaşık 0,5 °C fazla serin çıkar.
- Soğukta çocuğun önkolu ve uyluğu yaklaşık 1,6 °C fazla sıcak, karnı 1,2 °C fazla soğuk; erkeğin karnı 2 °C fazla soğuk çıkar. Çekirdek ikisinde de yaklaşık 0,4 °C düşüktür. Uzun süreli soğukta çekirdek gerçekte daha hızlı soğur.
- Egzersizin başında ter yaklaşık 5-7 dakika geç artar.
- 45 °C'de egzersizde ortalama deri yaklaşık 2 °C fazla serin çıkar.
- Damlayan ter hesaplanmaz. Leites deneyinde ter, ölçülenin yaklaşık yarısı çıkar.
- Aşırı sıcakta model olanaksız değerler verebilir; örneğin 50 °C ve %100 nemde bir saat sonra çekirdek 46 °C çıkar. Program uyarır, ama sonucu değiştirmez.
- Isıl konfor tahmini yoktur.

## İçeride ne var

| Klasör | İçerik |
|---|---|
| [`src/tirig/core`](src/tirig/core) | Katsayılar, beden kurucu, kontrol sistemi, ısı alışverişi ve çözücü (NumPy, SciPy) |
| [`src/tirig/ui`](src/tirig/ui) | Masaüstü programı (PySide6, pyqtgraph) |
| [`src/tirig/export.py`](src/tirig/export.py) | Şekiller ve animasyonlar (matplotlib) |
| [`src/tirig/i18n`](src/tirig/i18n) | Türkçe ve İngilizce metinler |
| [`validation`](validation) | Yayınlanmış ölçümlerle karşılaştırmalar |
| [`docs/MODEL.md`](docs/MODEL.md) | Denklemler, tablolar ve testler |
| [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CHANGELOG.md`](CHANGELOG.md) | Katkı kuralları ve değişiklikler, İngilizce |

Hesap arayüzden bağımsızdır ve Python'dan kullanılabilir.

## Anahtar kelimeler

insan ısıl modeli · ısı düzenleme · termofizyoloji · biyolojik ısı geçişi · Stolwijk 25 düğümlü model · deri sıcaklığı · çekirdek sıcaklığı · sıcak stresi · soğuk stresi · terleme · titreme · giysi yalıtımı · çocuk · zamana bağlı benzetim · biyomedikal mühendisliği · Python · PySide6

## Kaynaklar

Programdaki denklemler, katsayılar ve ölçümler bu kaynaklardan gelir. Her katsayının kaynağı programda da yazar.

**Model**

1. Stolwijk JAJ (1971). *A mathematical model of physiological temperature regulation in man.* NASA CR-1855. 25 düğümlü yapı, standart erkeğin bütün tabloları, kontrol sistemi ve yetişkin testleri.
2. Stolwijk JAJ, Hardy JD (1966). Temperature regulation in man: a theoretical study. *Pflügers Archiv* 291:129-162. İletkenliklerin dayandığı silindir geometrisi.
3. Gordon RG, Roemer RB, Horvath SM (1976). A mathematical model of the human temperature regulatory system: transient cold exposure response. *IEEE Transactions on Biomedical Engineering* 23(6):434-444. [doi:10.1109/TBME.1976.324601](https://doi.org/10.1109/TBME.1976.324601) Solunum kaybı katsayısı.
4. Munir A, Takada S, Matsushita T (2009). Re-evaluation of Stolwijk's 25-node human thermal model under thermal-transient conditions: prediction of skin temperature in low-activity conditions. *Building and Environment* 44:1777-1787. [doi:10.1016/j.buildenv.2008.11.016](https://doi.org/10.1016/j.buildenv.2008.11.016) Oturma hali için ışınım ve taşınım katsayıları.
5. Li B, Yang Y, Yao R, Liu H, Li Y (2017). A simplified thermoregulation model of the human body in warm conditions. *Applied Ergonomics* 59:387-400. [doi:10.1016/j.apergo.2016.09.010](https://doi.org/10.1016/j.apergo.2016.09.010) Kadın için hedef sıcaklık ve terleme çarpanı.

**Beden ve giysi**

6. Du Bois D, Du Bois EF (1916). A formula to estimate the approximate surface area if height and weight be known. *Archives of Internal Medicine* 17:863-871. Yüzey alanı.
7. Schofield WN (1985). Predicting basal metabolic rate, new standards and review of previous work. *Human Nutrition: Clinical Nutrition* 39 Suppl 1:5-41. Bazal metabolizma denklemleri.
8. FAO/WHO/UNU (2004). *Human energy requirements.* FAO Food and Nutrition Technical Report Series 1. Rome. Schofield denklemlerinin burada kullanılan biçimi.
9. Lund CC, Browder NC (1944). The estimation of areas of burns. *Surgery, Gynecology and Obstetrics* 79:352-358. Çocuklarda vücut oranları.
10. Nomoto A, Takahashi Y, Yoda S, Ogata M, Tanabe S, Ito S, Aono Y, Yamamoto Y, Mizutani K (2020). Measurement of local evaporative resistance of a typical clothing ensemble using a sweating thermal manikin. *Japan Architectural Review* 3(1). [doi:10.1002/2475-8876.12124](https://doi.org/10.1002/2475-8876.12124) Giysi takımları, giysi alan katsayısı ve doyma buhar basıncı.
11. Bue G, Watts C, Rhodes R, Anchondo I, Westheimer D, Campbell C, Vogel M, Vonau W, Conger B, Stein J (2015). Experimentally determined overall heat transfer coefficients for spacesuit liquid cooled garments. *45th International Conference on Environmental Systems.* NASA 20150004602. Teri litreye çevirmek için suyun buharlaşma ısısı.

**Çocuklar ve denetimde kullanılan deneyler**

12. Inoue Y, Ichinose-Kuwahara T, Nakamura S, Ueda H, Yasumatsu H, Kondo N, Araki T (2009). Cutaneous vasodilation response to a linear increase in air temperature from 28 °C to 40 °C in prepubertal boys and young men. *Journal of Physiological Anthropology* 28(3):137-144. [doi:10.2114/jpa2.28.137](https://doi.org/10.2114/jpa2.28.137) Sıcak deneyi, Test 9.
13. Inoue Y, Nakamura S, Yonehiro K, Kuwahara T, Ueda H, Araki T (2006). Regional differences in peripheral vasoconstriction of prepubertal boys. *European Journal of Applied Physiology* 96:397-403. [doi:10.1007/s00421-005-0080-x](https://doi.org/10.1007/s00421-005-0080-x) Soğuk deneyi, Test 10.
14. Leites GT, Cunha GS, Obeid J, Wilk B, Meyer F, Timmons BW (2016). Thermoregulation in boys and men exercising at the same heat production per unit body mass. *European Journal of Applied Physiology* 116(7):1411-1419. [doi:10.1007/s00421-016-3400-4](https://doi.org/10.1007/s00421-016-3400-4) Egzersiz deneyi, Test 11.
15. Shibasaki M, Inoue Y, Kondo N, Aoki K, Hirata K (1999). Relationship between skin blood flow and sweating rate in prepubertal boys and young men. *Acta Physiologica Scandinavica* 167:105-110. [doi:10.1046/j.1365-201x.1999.00597.x](https://doi.org/10.1046/j.1365-201x.1999.00597.x) Çocuklarda gövde damar genişlemesi.
16. Notley SR, Akerman AP, Meade RD, McGarr GW, Kenny GP (2020). Exercise thermoregulation in prepubertal children: a brief methodological review. *Medicine and Science in Sports and Exercise* 52(11):2412-2422. [doi:10.1249/MSS.0000000000002391](https://doi.org/10.1249/MSS.0000000000002391) Çocuklar üzerine genel bilgi.
17. Gagnon D, Jay O, Kenny GP (2013). The evaporative requirement for heat balance determines whole-body sweat rate during exercise under conditions permitting full evaporation. *Journal of Physiology* 591(11):2925-2935. [doi:10.1113/jphysiol.2012.248823](https://doi.org/10.1113/jphysiol.2012.248823) Bağımsız doğrulama, Test 12.
18. Ramanathan NL (1964). A new weighting system for mean surface temperature of the human body. *Journal of Applied Physiology* 19(3):531-533. [doi:10.1152/jappl.1964.19.3.531](https://doi.org/10.1152/jappl.1964.19.3.531) Ortalama deri sıcaklığı ağırlıkları, Test 12.
19. ASHRAE. *ASHRAE Handbook: Fundamentals*, ısıl konfor bölümü. Solunumla buharlaşma, Test 12.

**Fizyolojik sınırlar, yalnızca uyarı için**

20. Bynum GD, Pandolf KB, Schuette WH, Goldman RF, Lees DE, Whang-Peng J, Atkinson ER, Bull JM (1978). Induced hyperthermia in sedated humans and the concept of critical thermal maximum. *American Journal of Physiology* 235(5):R228-R236. [doi:10.1152/ajpregu.1978.235.5.R228](https://doi.org/10.1152/ajpregu.1978.235.5.R228) Çekirdek sıcaklığı.
21. Armstrong LE, Hubbard RW, Jones BH, Daniels JT (1986). Preparing Alberto Salazar for the heat of the 1984 Olympic Marathon. *The Physician and Sportsmedicine* 14(3):73-81. [doi:10.1080/00913847.1986.11709011](https://doi.org/10.1080/00913847.1986.11709011) Terleme.
22. Charkoudian N (2010). Mechanisms and modifiers of reflex induced cutaneous vasodilation and vasoconstriction in humans. *Journal of Applied Physiology* 109(4):1221-1228. [doi:10.1152/japplphysiol.00298.2010](https://doi.org/10.1152/japplphysiol.00298.2010) Deri kan akışı.

**Yalnızca model karşılaştırması**

23. Takahashi Y, Nomoto A, Yoda S, Hisayama R, Ogata M, Ozeki Y, Tanabe S (2021). Thermoregulation model JOS-3 with new open source code. *Energy and Buildings* 231:110575. [doi:10.1016/j.enbuild.2020.110575](https://doi.org/10.1016/j.enbuild.2020.110575) TIRIG'de JOS-3 kodu veya katsayısı kullanılmaz.

## Lisans

[MIT](LICENSE)

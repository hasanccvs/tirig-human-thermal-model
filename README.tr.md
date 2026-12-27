<picture>
  <source media="(prefers-color-scheme: dark)" srcset="src/tirig/assets/logo/tirig-logo-dark.svg">
  <img src="src/tirig/assets/logo/tirig-logo.svg" alt="TIRIG" height="90">
</picture>

**İnsan ısıl modeli.** [English](README.md)

TIRIG tek bir soruyu yanıtlar: Bir insanın vücudunun neresi, ne zaman, kaç derece olur? Erkek, kadın veya çocuk seçin, giysisini ve ortamı belirleyin. Program vücut sıcaklıklarını zamana bağlı hesaplar, beden görüntüsü ve grafik olarak gösterir.

Ad, Eski Türkçede "diri, canlı" anlamına gelen *tirig* sözcüğünden gelir.

![Ana ekran](docs/screenshots/main_tr.png)

> **Tıbbi kullanım için değildir.** TIRIG'i tıbbi karar veya güvenlik kararı vermek için kullanmayın. Sonuçlar ortalama bir kişi için model tahminidir.

## Neler yapar?

- 25 düğümlü model: 6 vücut bölgesi, her birinde 4 katman (çekirdek, kas, yağ, deri) ve merkezi kan; zamana bağlı çözüm
- Terleme, deri kan akışı ve titreme
- Cinsiyet, yaş, boy, kilo ve yağ oranından kurulan beden, 6-90 yaş
- Çıplak hal ve ölçülmüş beş giysi takımı; hava ve ışınım sıcaklığı ayrı girilir
- Kaynağı ve güven düzeyiyle birlikte bütün katsayıların listesi
- İki çalışmayı aynı renk ölçeğinde yan yana karşılaştırma
- PNG, SVG, GIF ve CSV çıktıları; yeniden açılabilen çalışma dosyası
- Program çalışırken değişen Türkçe ve İngilizce arayüz

![Zamanla deri sıcaklığı](docs/examples/time_series_tr.png)

## Kurulum ve çalıştırma

Python 3.11 veya daha yenisi gerekir. Program Windows'ta geliştirilip sınanmıştır. Proje klasöründe:

```
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[ui]"
.venv\Scripts\python -m tirig
```

Hesap, arayüz olmadan da çalışır:

```python
from tirig.core.body import Person, Sex
from tirig.core.scenario import Scenario, Surroundings

person = Person(Sex.MALE, age=25, height=172, weight=74.4, fat=15)
room = Surroundings(minutes=60, air=40, humidity=40, velocity=0.1)
result = Scenario(person, "nude", (room,), activity=58).run()
print(result.at(3600).mean_skin)
```

## Deneylerle ne kadar uyuşuyor?

| Karşılaştırma | Sonuç |
|---|---|
| Yetişkin erkek, Stolwijk'in yayınladığı tablolar (egzersiz, 48 °C, 17 °C) | Gövde çekirdeği en çok 0,21 °C, ortalama deri en çok 0,45 °C farklı |
| 35 °C'de egzersiz yapan çocuk ve erkekler (Leites 2016) | Çekirdek artışı çocukta 0,55 °C (ölçüm 0,6), erkeklerde 0,67 (ölçüm 0,7) ve 0,33 (ölçüm 0,3) |
| Aynı deney, ter miktarı | Ölçümün yaklaşık yarısı |
| 17 °C'ye soğutulan çocuk ve erkekler (Inoue 2006) | Çekirdek çocukta 36,8 °C (ölçüm 37,5), erkekte 36,6 °C (ölçüm 37,2). Çocuğun önkolu 2,2 °C, uyluğu 2,7 °C fazla sıcak; karın çocukta 1,5 °C, erkekte 2,2 °C fazla soğuk |
| 40 °C'ye ısıtılan çocuk ve erkekler (Inoue 2009) | Çocuk çarpanlarını denetlemek için kullanıldı, bağımsız doğrulama değildir. Çekirdek artışı çocukta 0,35 °C (ölçüm 0,07), erkekte 0,30 °C (ölçüm 0,08). Ortalama deri ikisinde de 0,4 °C düşük |

Bilinen sınırlar:

- Kız çocuk ve 12-18 yaş için doğrulanmadı. Yaşlılığın etkisi modelde yok.
- Kadın modeli bir deneyle karşılaştırılmadı.
- Giyinik sonuçlar bir deneyle karşılaştırılmadı. Giysi değerleri yetişkin erkek mankeninde ölçülmüştür.
- Testler 17-48 °C hava sıcaklığını kapsar; bu aralığın dışında program uyarı verir. Aralığın içinde olmak sonucun doğrulandığı anlamına gelmez.
- Uzun süreli soğukta çekirdek gerçekte daha hızlı soğur.
- Aşırı sıcakta model olanaksız değerler verebilir; örneğin 50 °C ve %100 nemde bir saat sonra çekirdek 46 °C çıkar. Program bu durumda sonucun fizyolojik sınırların dışında olduğunu yazar, ama sonucu değiştirmez.
- Dinlenmede bazalın üstündeki ısı, bisiklet sürerken olduğu gibi dağıtılır; bu, bacakları fazla ısıtır.

Denklemler, katsayılar ve testler [docs/MODEL.md](docs/MODEL.md) dosyasındadır.

## Testler

```
.venv\Scripts\python -m pip install -e ".[ui,test]"
.venv\Scripts\python -m pytest
```

Modeli yayınlanmış ölçümlerle karşılaştıran betikler `validation/` klasöründedir.

## Temel kaynak

Stolwijk JAJ (1971). *A mathematical model of physiological temperature regulation in man.* NASA CR-1855. Tam liste [docs/MODEL.md](docs/MODEL.md) dosyasındadır.

## Lisans

[MIT](LICENSE)

# TIRIG: Model Tanımı

Türkçe · [English](MODEL.en.md)

Bu belge, makalelere bakmadan modeli kurmaya yetecek denklemleri ve sayıları içerir.

**Birimler.** Kaynak tablolar kcal/h kullanır; tablolar kaynakla karşılaştırılabilsin diye çevrilmemiştir. Kodda yükleme sırasında SI birimlerine çevir: `1 kcal/h = 1,163 W`, `1 kcal/°C = 4186,8 J/K`. Kan için `1 L/h` akış, `1 kcal/h°C` ısı taşır.

**Güven etiketleri.** Her katsayı şu etiketlerden birini taşır:

| Etiket | Anlamı |
|---|---|
| `yayin` | Makalede doğrudan verilmiş |
| `turetilmis` | Yayınlanmış sayılardan hesaplanmış |
| `grafik` | Makaledeki grafikten okunmuş, yaklaşık |
| `varsayim` | Kaynağı yok; deneyle ayarlanacak |

---

## 1. Yapı

6 segment × 4 katman + merkezi kan = **25 düğüm**.

- Segmentler: baş, gövde, kollar, eller, bacaklar, ayaklar (sağ ve sol birlikte)
- Katmanlar (içten dışa): çekirdek, kas, yağ, deri
- Düğüm numarası: `N = 4*segment + katman` (0'dan başlar), merkezi kan `N = 24`

Kodu, ileride gövde göğüs/sırt/karın olarak bölünebilecek şekilde yaz: segment sayısı sabit 6 olarak gömülmesin.

## 2. Isı dengesi

Her doku düğümü için:

```
C * dT/dt = Q - E - BF*(T - Tkan) + (içten gelen iletim) - (dışa giden iletim) - (deri ise: ortama ısı)
```

Merkezi kan:

```
Ckan * dTkan/dt = toplam( BF * (T - Tkan) )
```

- Komşu katmanlar arası iletim: `TC * (T_iç - T_dış)`
- Kas: `Q = QB + DAG*İş + CHILM*Titreme`, `BF = BFB + (Q - QB)` (kcal/h ve L/h cinsinden)
- Çekirdek ve yağ: `Q` ve `BF` bazal değerde sabit

`İş` = toplam metabolik ısı - bazal ısı - dışa yapılan mekanik iş.

`DAG`, bazalın üstündeki ısının bölgelere dağılımıdır ve etkinlik türüne bağlıdır:

| Etkinlik türü | DAG | Güven |
|---|---|---|
| `exercise` (bisiklet) | WORKM, Tablo 3.3 | `yayin` |
| `rest` (oturma/dinlenme) | baş 0; diğerlerinde bölgenin dört katmanındaki QB toplamı / baş dışındaki QB toplamı | `varsayim` |

- Her iki türde de ısı ve ona bağlı kan akışı kas katmanına verilir.
- `rest` payları kişinin kendi bedeninden hesaplanır. Standart erkekte: baş 0; gövde 0,863; kollar 0,032; eller 0,006; bacaklar 0,095; ayaklar 0,004.
- Başa pay verilmez, çünkü bazal ısısı beyinden gelir; otururken bazalın üstündeki ısı orada üretilmez.
- Çekirdekte varsayılan tür `exercise`, arayüzde yeni çalışmada `rest`'tir. Türü yazmayan eski çalışma dosyaları `exercise` olarak açılır, sonuçları değişmez.

### Solunum kaybı (gövde çekirdeğinden)

```
E_sol = 0,0023 * (toplam metabolizma, kcal/h) * (44 - Pa)      Pa: havanın buhar basıncı, mmHg
```

Buradaki toplam metabolizma = bazal + iş. Titreme ısısı katılmaz; kaynağın denklemi de böyledir (`74,4 + WORKI`).

> Kaynağın metninde 0,023 yazar, bu baskı hatasıdır. Kaynağın kendi kodu ve Gordon 1976 0,0023 kullanır.

## 3. Yetişkin erkek: temel tablolar

Standart erkek: 172 cm, 74,4 kg, 1,8877 m², %15 yağ. Kaynak: Stolwijk 1971 (NASA CR-1855). Güven: `yayin`.

### Tablo 3.1 Düğümler

Kütle kg; C kcal/°C; QB kcal/h; EB kcal/h; BFB L/h; Tset °C.

| Segment | Katman | Kütle | C | QB | EB | BFB | Tset |
|---|---|---|---|---|---|---|---|
| bas | cekirdek | 3.01 | 2.22 | 12.84 | 0 | 45.00 | 36.96 |
| bas | kas | 0.37 | 0.33 | 0.10 | 0 | 0.12 | 35.07 |
| bas | yag | 0.37 | 0.22 | 0.11 | 0 | 0.13 | 34.81 |
| bas | deri | 0.27 | 0.24 | 0.08 | 0.63 | 1.44 | 34.58 |
| govde | cekirdek | 12.18 | 9.82 | 45.38 | 9.00 | 210.00 | 36.89 |
| govde | kas | 17.90 | 16.15 | 5.00 | 0 | 6.00 | 36.28 |
| govde | yag | 7.07 | 4.25 | 2.13 | 0 | 2.56 | 34.53 |
| govde | deri | 1.35 | 1.21 | 0.40 | 3.25 | 2.10 | 33.62 |
| kollar | cekirdek | 2.25 | 1.41 | 0.70 | 0 | 0.84 | 35.53 |
| kollar | kas | 3.37 | 3.04 | 0.95 | 0 | 1.14 | 34.12 |
| kollar | yag | 0.97 | 0.58 | 0.17 | 0 | 0.20 | 33.59 |
| kollar | deri | 0.48 | 0.43 | 0.13 | 1.20 | 0.50 | 33.25 |
| eller | cekirdek | 0.26 | 0.14 | 0.08 | 0 | 0.10 | 35.41 |
| eller | kas | 0.07 | 0.06 | 0.20 | 0 | 0.24 | 35.38 |
| eller | yag | 0.15 | 0.09 | 0.03 | 0 | 0.04 | 35.30 |
| eller | deri | 0.19 | 0.17 | 0.05 | 0.45 | 2.00 | 35.22 |
| bacaklar | cekirdek | 6.94 | 4.24 | 2.23 | 0 | 2.69 | 35.81 |
| bacaklar | kas | 10.19 | 9.17 | 2.86 | 0 | 3.43 | 35.30 |
| bacaklar | yag | 2.38 | 1.43 | 0.43 | 0 | 0.52 | 34.31 |
| bacaklar | deri | 1.20 | 1.08 | 0.32 | 2.85 | 2.85 | 34.10 |
| ayaklar | cekirdek | 0.43 | 0.23 | 0.13 | 0 | 0.16 | 35.14 |
| ayaklar | kas | 0.07 | 0.06 | 0.02 | 0 | 0.02 | 35.03 |
| ayaklar | yag | 0.22 | 0.13 | 0.04 | 0 | 0.05 | 35.11 |
| ayaklar | deri | 0.24 | 0.22 | 0.07 | 0.62 | 3.00 | 35.04 |
| kan | - | 2.50 | 2.25 | 0 | 0 | 0 | 36.71 |

- Toplamlar (kontrol için): C 59,17; QB 74,45; EB 18,00; BFB 285,13; deri BFB 11,89.
- **Bacak yağı Tset:** kaynakta 35,31 basılmıştır; denge hesabı 34,3 verir. 34,31 kullan (`turetilmis`).
- Gövde çekirdeğinin EB değeri (9,00) solunum kaybıdır. Hesapta bunun yerine bölüm 2'deki formülü kullan, ikisini birden ekleme.

### Tablo 3.2 Segmentler

TC kcal/h°C; alan m²; hr ve hc kcal/m²h°C (çıplak, 0,1 m/s).

| Segment | TC cekirdek-kas | TC kas-yag | TC yag-deri | Alan | hr | hc |
|---|---|---|---|---|---|---|
| bas | 1.38 | 11.40 | 13.80 | 0.1326 | 5.50 | 2.75 |
| govde | 1.37 | 4.75 | 19.80 | 0.6804 | 4.50 | 2.15 |
| kollar | 1.20 | 8.90 | 26.20 | 0.2536 | 4.30 | 3.00 |
| eller | 5.50 | 9.65 | 9.90 | 0.0946 | 3.00 | 3.35 |
| bacaklar | 9.00 | 12.40 | 64.00 | 0.5966 | 4.00 | 2.75 |
| ayaklar | 14.00 | 17.70 | 14.10 | 0.1299 | 4.00 | 3.00 |

### Tablo 3.3 Kontrol dağılımları

| Segment | SKINR | SKINS | SKINV | SKINC | WORKM | CHILM |
|---|---|---|---|---|---|---|
| bas | 0.0695 | 0.081 | 0.132 | 0.05 | 0.00 | 0.02 |
| govde | 0.4935 | 0.481 | 0.322 | 0.15 | 0.30 | 0.85 |
| kollar | 0.0686 | 0.154 | 0.095 | 0.05 | 0.08 | 0.05 |
| eller | 0.1845 | 0.031 | 0.121 | 0.35 | 0.01 | 0.00 |
| bacaklar | 0.1505 | 0.218 | 0.230 | 0.05 | 0.60 | 0.07 |
| ayaklar | 0.0334 | 0.035 | 0.100 | 0.35 | 0.01 | 0.00 |

SKINR: deri algısı, SKINS: terleme, SKINV: damar genişlemesi, SKINC: damar daralması, WORKM: iş (bisiklet; yalnızca `exercise` türünde, bölüm 2), CHILM: titreme. CHILM toplamı kaynakta 0,99'dur; olduğu gibi bırak.

## 4. Kontrol sistemi

```
Err[N]  = T[N] - Tset[N]
WARMS   = toplam( SKINR * max( Err_deri, 0) )
COLDS   = toplam( SKINR * max(-Err_deri, 0) )          her zaman >= 0
Err1    = baş çekirdeğinin Err değeri
COLD1   = max(-Err1, 0)

SWEAT = 320 * Err1 + 29  * (WARMS - COLDS)      kcal/h
DILAT = 117 * Err1 + 7,5 * (WARMS - COLDS)      L/h
STRIC = -5 * (Err1 + WARMS - COLDS)             birimsiz
CHILL = 21 * COLD1 * COLDS                      kcal/h
```

Dördünde de negatif sonuç sıfır alınır. Sonra her segmentte:

```
E_deri  = (EB + SKINS*SWEAT) * 2^(Err_deri/10)         en çok Emax
BF_deri = (BFB + SKINV*DILAT) / (1 + SKINC*STRIC) * 2^(Err_deri/10)
```

- **İşaret uyarısı:** Kaynağın FORTRAN kodunda COLD negatif bırakılmıştır; metindeki tanım (pozitif) doğrudur. Yukarıdaki biçimi kullan.
- Kan akışındaki yerel etki kaynağın bir yerinde 10 °C, başka yerinde 6 °C'dir. 10 kullan; değeri parametre yap.

## 5. Ortam, giysi, buharlaşma

Çıplak deri:

```
hc(v)  = hc * (v / 0,1)^0,5
Isı    = Alan * [ hr*(Tderi - Tışınım) + hc(v)*(Tderi - Thava) ]
Emax   = Alan * 2,2 * hc(v) * (Pdoyma(Tderi) - Pa)        kcal/h, mmHg
```

Lewis oranı 2,2 (mmHg, kcal) = 16,5 K/kPa (SI). Hız 0,1 m/s'nin altına inerse 0,1 al.

Doyma buhar basıncı (Nomoto 2020, denklem 9; güven: `yayin`):

```
Pdoyma(T) = exp( 16,653 - 4030,18 / (T + 235) )        kPa, T: °C
```

Giyinik deri (SI birimleriyle):

```
Rcl = 0,155 * Icl                      m²K/W
fcl = 1 + 0,31 * Icl
Kuru  = Alan * (Tderi - To) / ( Rcl + 1/(fcl*(hc+hr)) )
Emax  = Alan * (Pdoyma - Pa) / ( Recl + 1/(fcl*16,5*hc) )
To    = (hr*Tışınım + hc*Thava) / (hr + hc)
```

`Pdoyma` ve `Pa` kPa; `Recl` tablodan m²Pa/W olarak gelir, **1000'e bölüp** m²kPa/W yap.

Oturma hali için hr/hc (W/m²K, Munir 2009): baş 6,4/3,2; gövde 5,2/2,5; kollar 5,0/3,5; eller 3,5/3,9; bacaklar 4,7/3,2; ayaklar 4,7/3,5. Güven: `yayin`.

### Tablo 5.1 Giysi takımları

Kaynak: Nomoto 2020, oturan erkek manken. 13 bölgeden 6 segmente alan ağırlıklı çevrildi (`turetilmis`). Icl clo; Recl m²Pa/W.

| Kod | Takım | Özellik | bas | govde | kollar | eller | bacaklar | ayaklar |
|---|---|---|---|---|---|---|---|---|
| ciplak | Çıplak / mayo | Icl | 0 | 0 | 0 | 0 | 0 | 0 |
| ciplak | | Recl | 0 | 0 | 0 | 0 | 0 | 0 |
| A | Tişört, şort, spor ayakkabı | Icl | 0.00 | 1.10 | 0.21 | 0.00 | 0.24 | 0.62 |
| A | | Recl | 0.0 | 29.3 | 3.9 | 1.7 | 4.2 | 18.2 |
| C | Polo yaka, uzun pantolon, spor ayakkabı | Icl | 0.01 | 0.93 | 0.18 | 0.00 | 0.49 | 0.65 |
| C | | Recl | 0.0 | 21.4 | 1.8 | 0.0 | 6.7 | 25.0 |
| E | Kısa kollu gömlek, pantolon, ayakkabı | Icl | 0.01 | 1.23 | 0.29 | 0.00 | 0.59 | 0.99 |
| E | | Recl | 0.0 | 24.8 | 5.2 | 0.9 | 11.5 | 47.3 |
| G | Uzun kollu gömlek, ceket, pantolon, ayakkabı | Icl | 0.02 | 2.38 | 1.68 | 0.15 | 0.78 | 0.97 |
| G | | Recl | 0.0 | 45.3 | 33.0 | 4.5 | 13.7 | 59.3 |
| H | İş ceketi, iş pantolonu, iş ayakkabısı | Icl | 0.00 | 1.29 | 0.78 | 0.08 | 0.53 | 1.12 |
| H | | Recl | 0.0 | 32.5 | 17.4 | 2.9 | 8.3 | 58.5 |

Bunlar yetişkin erkek ölçümüdür. Kadın ve çocukta aynı değerler `varsayim` etiketiyle kullanılır. Kalın kışlık giysi ve koltuk teması ilk sürümde yok.

## 6. Beden kurucu: kişiden tabloya

Girdi: cinsiyet, yaş, boy H (cm), kilo M (kg), yağ oranı BF (%).

1. **Yüzey alanı** (DuBois): `A = 0,007184 * H^0,725 * M^0,425`
2. **Segment alanları:** Tablo 6.1'deki oranlar × A
3. **Segment kütleleri:** Tablo 6.1'deki oranlar × M. Merkezi kan `2,5 * M/74,45` kg gövde çekirdeğinden düşülür.
4. **Katmanlar:** toplam yağ `M*BF/100`, segmentlere standart erkekteki yağ dağılımıyla paylaştırılır. Kalan kütle çekirdek, kas ve deriye standart oranlarla bölünür.
5. **Isı kapasitesi:** `C = C_std * kütle/kütle_std` (her düğüm için)
6. **Bazal ısı:** `QB = QB_std * kütle/kütle_std`; ardından hepsi aynı çarpanla ölçeklenip toplam Tablo 6.2'deki değere eşitlenir.
7. **Bazal kan akışı:** çekirdek, kas, yağ `BFB_std * QB/QB_std`; deri `BFB_std * alan/alan_std`
8. **EB (deri):** `EB_std * alan/alan_std`
9. **İletkenlik:** `TC = TC_std * G/G_std`. G aşağıdaki geometriden gelir.
10. **Kontrol kazançları:** SWEAT, DILAT ve CHILL katsayıları `A/1,8877` ile çarpılır.
11. **Set noktaları:** kontrol kapalı, iş yok, 0,1 m/s, %30 nem. Hava sıcaklığını, baş çekirdeği hedef değere gelene kadar ara (ikiye bölme). Bulunan 25 sıcaklık set noktalarıdır. Hedefler: erkek 36,96; kadın 36,7; çocuk 37,26 °C.

Geometri (Stolwijk ve Hardy 1966). Segment hacmi V (1 kg = 1 L), alanı S:

```
r = 2V/S          L = S² / (4*pi*V)
katman dış yarıçapı   ro = karekök( birikimli hacim / (pi*L) )
katman merkezi        rm = karekök( (ri² + ro²) / 2 )
G = 2*pi*L * (rm1 + rm2)/2 / (rm2 - rm1)
```

Gövde için G hesabında merkezi kan düşülmemiş kütleyi kullan. G hem kişi hem standart erkek için aynı formülle hesaplanır; böylece standart erkekte tablo değerleri aynen geri gelir.

### Tablo 6.1 Segment oranları (%)

| Segment | Erkek alan | Kadin alan | Erkek kutle | Kadin hacim / Erkek hacim |
|---|---|---|---|---|
| bas | 7.00 | 6.49 | 5.40 | 5.58 / 5.34 |
| govde | 36.02 | 36.07 | 55.10 | 57.00 / 56.70 |
| kollar | 13.41 | 12.70 | 9.50 | 6.52 / 7.78 |
| eller | 5.00 | 4.50 | 0.90 | 0.90 / 0.88 |
| bacaklar | 31.74 | 33.92 | 27.80 | 28.70 / 27.90 |
| ayaklar | 6.86 | 6.32 | 1.30 | 1.34 / 1.43 |

Kaynak: Stolwijk 1971. Kadın kütlesi: erkek kütle oranı × (kadın hacim / erkek hacim), sonra toplam 100'e getirilir (`turetilmis`).

**Çocuk oranları.** Lund-Browder tablosunda baş+boyun payı 5-9 yaşta %15, 10-14 yaşta %13, 15 yaşta %11, yetişkinde %9; uyluk+baldır payı sırasıyla %27, %29, %31, %33. Diğer bölgeler yaşla değişmez.

- Yaş düğümleri 7,5 / 12,5 / 15 / 18; aralarda doğrusal geçiş, 7,5'in altında sabit.
- Alan: erkek oranı × (çocuk payı / yetişkin payı), sonra 100'e getir (`turetilmis`).
- Kütle: erkek oranı × (çocuk payı / yetişkin payı)^1,5, sonra 100'e getir (`varsayim`; Jensen 1986 bulununca değiştirilecek).

### Tablo 6.2 Bazal metabolizma (kcal/gün = a*M + b)

Kaynak: Schofield denklemleri. Güven: `yayin`.

| Yas | Erkek a | Erkek b | Kadin a | Kadin b |
|---|---|---|---|---|
| 3-10 | 22.706 | 504.3 | 20.315 | 485.9 |
| 10-18 | 17.686 | 658.2 | 13.384 | 692.6 |
| 18-30 | 15.057 | 692.2 | 14.818 | 486.6 |
| 30-60 | 11.472 | 873.1 | 8.126 | 845.6 |
| 60+ | 11.711 | 587.7 | 9.082 | 658.5 |

Standart erkek (Tablo 3.1) bu denklemle değil, kendi 74,45 kcal/h değeriyle çalışır.

## 7. Grup farkları

| Katsayı | Erkek | Kadın | Çocuk (6-12) | Kaynak, güven |
|---|---|---|---|---|
| Baş çekirdeği hedefi | 36,96 °C | 36,7 °C | 37,26 °C | Stolwijk `yayin`; Li 2017 `yayin`; dört deneyde +0,2-0,4 °C `turetilmis` |
| Terleme çarpanı | 1,0 | 0,5 | 0,7 (aralık 0,5-0,9) | Li 2017 (111/223) `yayin`; çocuk `varsayim`, ayarlanacak |
| Damar genişlemesi, gövde | 1,0 | 1,0 | 1,5 (aralık 1,2-2,5) | Inoue 2009, Shibasaki 1999; `varsayim`, ayarlanacak |
| Damar genişlemesi, diğer | 1,0 | 1,0 | 1,0 | Aynı deneyler: önkol ve uylukta fark yok |
| Terleme dağılımı | Tablo 3.3 | Tablo 3.3 | Tablo 3.3 | Çocukta bölgesel veriler çelişkili; değiştirme |

- Kadınlarda titremenin daha erken ve güçlü başladığı bilinir (Stolwijk 1971), ama sayı yoktur. Katsayıyı değiştirme; ekranda bilgi notu göster.
- **Kız çocuk için deney verimiz yok.** Seçilebilir, ama "doğrulanmadı" uyarısı çıkar.

### Geçerlilik sınırları

| Durum | Davranış |
|---|---|
| 6 yaş altı | Hesaplama, açıklama göster |
| 6-12 yaş | Çocuk modeli |
| 13-17 yaş | Hesapla, "doğrulanmadı" uyarısı. Çarpanlar 12 yaş ile 18 yaş değerleri arasında doğrusal (`varsayim`) |
| 60 yaş üstü | Hesapla, "yaşlılık etkisi modelde yok" uyarısı |
| Hava 17 °C altı veya 48 °C üstü | "Sınanan aralığın dışında (17-48 °C)" uyarısı. Bölüm 9'daki testler bu aralıktadır; aralık içinde olmak sonucun doğrulandığı anlamına gelmez |
| Sonuç fizyolojik sınırı aşarsa | "Sonuç fizyolojik sınırların dışında" uyarısı; sonuç kırpılmaz. Sınırlar aşağıda |
| Uzun süreli soğuk | Bilinen hata: çekirdek gerçekten hızlı soğur |

### Sonuç sınırları

Yalnızca uyarı içindir, hesaba girmez. Kullanıcı onayı: 27.12.2026.

| Büyüklük | Sınır | Kaynak |
|---|---|---|
| Baş veya gövde çekirdeği | 42,0 °C | Bynum 1978: insanda kritik üst sıcaklık tahmini 41,6-42,0 °C |
| Terleme | 3,7 L/sa | Armstrong 1986: Olimpiyat maratoncusunda ölçülen değer |
| Deri kan akışı | 8 L/dk (480 L/sa) | Charkoudian 2010: şiddetli ısı yükünde üst değer |

Terleme ve kan akışı sınırları `alan / 1,8877` ile kişiye ölçeklenir (`varsayim`). Terleme W'tan L/sa'e 2438 kJ/kg ile çevrilir (1048 Btu/lbm, NASA raporu 20150004602).

## 8. Çözüm yöntemi

- `scipy.integrate.solve_ivp`, `method="LSODA"`, `rtol=1e-6`, `atol=1e-6`. Denklem katıdır: el kasının zaman sabiti yaklaşık 14 saniyedir, açık yöntem küçük adım ister.
- Ortam veya iş ani değiştiğinde çözümü o anda böl, yeni parçayı son sıcaklıklarla başlat.
- Enerji dengesini her çalışmada denetle: depolanan ısı ile giren-çıkan farkı, toplam metabolik ısının %0,5'ini geçmesin.
- Başlangıç: set noktaları veya kullanıcının seçtiği ortamda denge.

### Yakınsama

Çözücü adımını kendisi seçtiği için küçültülecek sabit bir adım yoktur. Bunun yerine `rtol` ve `atol` birlikte 1e-4'ten 1e-9'a değiştirildi ve her sonuç 1e-9 ile karşılaştırıldı (`validation/convergence.py`, ham veri `validation/results/convergence.csv`). Tablodaki değerler bütün dakikalar ve 25 düğüm içindeki en büyük sıcaklık farkıdır, °C:

| Tolerans | Sıcak, erkek (Test 9) | Soğuk, erkek çocuk (Test 10) | Egzersiz, erkek (Test 11) |
|---|---|---|---|
| 1e-4 | 0,0016 | 0,0043 | 0,0026 |
| 1e-5 | 0,00089 | 0,00042 | 0,00041 |
| **1e-6 (varsayılan)** | 0,00009 | 0,00007 | 0,00008 |
| 1e-7 | 0,00001 | 0,00001 | 0,00002 |
| 1e-8 | 0,000003 | 0,0000006 | 0,0000009 |

Varsayılan toleransta sayısal hata 0,0001 °C'nin altındadır; modelin ölçümlerden sapmasının yanında önemsizdir. Varsayılan değiştirilmedi.

## 9. Testler

**Referans** sütunları, bu tarifin bağımsız bir deneme koduyla hesaplanmış sonuçlarıdır; yeni kod bunları 0,05 °C içinde vermelidir. **Tablo** sütunları Stolwijk'in yayınladığı değerlerdir.

**Test 1. Toplamlar.** Bölüm 3'teki kontrol toplamları tutmalı.

**Test 2. Set noktaları.** Kontrol kapalı, 29,45 °C, %30 nem, 0,1 m/s, iş yok: 25 düğümün hepsi Tset'e en çok 0,15 °C uzak olmalı (referansta en büyük fark 0,12).

**Test 3. Egzersiz.** 30 °C, %30 nem; 30'ar dakika: dinlenme, M=124,3, dinlenme, M=223,5, dinlenme, M=370,2 kcal/m²h, dinlenme. M'nin tamamı ısıdır, mekanik iş çoktan düşülmüştür. Hız dinlenmede 0,1, egzersizde **0,43 m/s**.

| Dakika | Gövde çek. tablo | Gövde çek. referans | Deri ort. tablo | Deri ort. referans |
|---|---|---|---|---|
| 30 | 37,08 | 36,91 | 34,00 | 34,14 |
| 60 | 37,26 | 37,08 | 34,25 | 34,35 |
| 120 | 37,70 | 37,53 | 34,81 | 34,66 |
| 180 | 38,32 | 38,11 | 35,41 | 35,39 |
| 210 | 37,20 | 37,05 | 34,90 | 34,71 |

Kabul: tabloya göre en çok 0,25 °C.

> Kaynağın metni egzersizde 0,1 m/s der. Bu hızla deri sıcaklığı 1,8 °C sapar; 0,43 m/s ıslak alan yüzdesinden geriye hesaplanmıştır (`turetilmis`).

**Test 4. Sıcak ve soğuk.** %30 nem, 0,1 m/s, iş yok.

| Koşul | An | Gövde çek. tablo | Gövde çek. referans | Deri ort. tablo | Deri ort. referans |
|---|---|---|---|---|---|
| 30 dk 30 °C, 120 dk 48 °C | 150. dk | 37,56 | 37,42 | 36,82 | 36,70 |
| 60 dk 43 °C, 120 dk 17 °C | 180. dk | 36,54 | 36,37 | 28,78 | 28,33 |

Kabul: sıcakta 0,2 °C, soğukta 0,5 °C. Deri ortalaması testlerde ısı kapasitesi ağırlıklıdır; arayüzde alan ağırlıklı kullan.

**Test 5. Giysi sınırı.** Icl=0 ve Recl=0 iken giyinik formül çıplak formülle aynı sonucu vermeli.

**Test 6. Yön.** Aynı ortamda giysi artınca deri sıcaklığı düşmemeli. Nem artınca sıcakta Emax azalmalı.

**Test 7. Kendine dönüş.** 172 cm, 74,45 kg, %15 yağ, erkek girildiğinde TC değerleri tablodan en çok %3, toplam bazal ısı en çok %3 farklı olmalı.

> TC sınırı önce %2 idi; ölçülen en büyük sapma %2,96 olunca kullanıcı kararıyla %3 yapıldı (27.12.2026). Sapma iki yerden gelir: DuBois alanı (1,874 m²) tablo alanından (1,888 m²) küçüktür ve Tablo 6.1'in basılı oranları Tablo 3.1-3.2 ile tam uyuşmaz.

**Test 8. Beden kurucu referansları.**

| Kişi | Alan m² | Bazal kcal/h | Nötr hava °C (set noktası araması) |
|---|---|---|---|
| Erkek 25 y, 172 cm, 74,45 kg, %15 | 1,874 | 75,5 | 29,29 |
| Kadın 25 y, 163 cm, 60 kg, %25 | 1,644 | 57,3 | 30,12 |
| Erkek çocuk 9,6 y, 135 cm, 30,4 kg, %14,9 | 1,074 | 49,8 | 28,65 |

**Test 9. Inoue 2009, sıcak: ayar deneyi.** Etkinlik türü `rest`. Çıplak (mayo), oturarak. 60 dk 28 °C, sonra 50 dakikada doğrusal 40 °C, 10 dk 40 °C'de bekleme. Nem %40. Hız yazılmamış, 0,1 m/s al. Metabolik ısı ölçülmemiş; aynı deneklerin Inoue 2006 değerlerini kullan: çocuk 65, yetişkin 54 W/m².

| Ölçüm | Çocuk (9,6 y, 135 cm, 30,4 kg, %14,9) | Yetişkin (22,1 y, 173 cm, 66,7 kg, %13,9) |
|---|---|---|
| Rektal, başlangıç / son | 37,54 / 37,61 | 37,11 / 37,19 |
| Deri ortalaması 0, 20, 40, 60. dk (`grafik`) | 33,95 / 35,05 / 36,3 / 36,8 | 33,9 / 34,8 / 35,8 / 36,2 |

Ayarlanabilir katsayılar yalnızca çocuk terleme çarpanı ve gövde damar genişlemesi çarpanıdır. Deneme kodunun bölüm 7'deki başlangıç katsayılarıyla (ayar yapılmadan) verdiği sonuç, başlangıç / 60. dakika: çocuk rektal 37,07 / 37,42, deri 34,04 / 36,40; yetişkin rektal 36,74 / 37,04, deri 33,46 / 35,79. Bu referans değerleri `exercise` dağılımıyla hesaplanmıştır; testte de öyle denetlenir. Deri ortalaması burada alan ağırlıklıdır.

> **Ayar sonucu (27.12.2026):** Çarpanlar 0,7 ve 1,5'te bırakıldı. Çocuk ile yetişkin arasındaki deri farkı esas alınınca bu değerler zaten en iyi bölgededir, ama en iyi bölge geniştir (0,7/1,2 ile 0,9/2,5 arası neredeyse aynı). Yalnızca çocuğun mutlak deri sıcaklığı esas alınsaydı sonuç 0,5 / 2,5 olurdu; bu seçilmedi, çünkü yetişkin modelindeki yaklaşık 0,4 °C'lik ortak sapmayı çocuk katsayılarına yüklerdi. Güven etiketi `varsayim` olarak kalır.
>
> Bu tarama `exercise` dağılımıyla yapılmıştı. `rest` ile yinelenince (01.01.2027) 0,7 / 1,5 yine en iyi bölgededir: çocuk-yetişkin farkının RMSE değeri 0,315 °C, taramanın en iyisi 0,310 °C. Çarpanlar değiştirilmedi.

**Test 10. Inoue 2006, soğuk: dağılıma yön veren deney.** Etkinlik türü `rest`. Aynı denekler, mayo, oturarak. 60 dk 28 °C, 10 dk 30 °C, sonra 60 dakikada doğrusal 17 °C. Nem %40.

| 60. dakika | Çocuk | Yetişkin |
|---|---|---|
| Önkol derisi | 29,0 | 29,9 |
| Karın derisi | 31,7 | 31,9 |
| Ayak derisi | 28,3 | 28,0 |
| Uyluk derisi (`grafik`) | 29,7 | 31,0 |
| Rektal (`grafik`) | 37,5 | 37,2 |
| Metabolik ısı W/m², başta / sonda (`grafik`) | 65 / 76 | 54 / 63 |

**Test 11. Leites 2016, egzersiz: doğrulama.** Etkinlik türü `exercise`. Şort ve ayakkabı, 35 °C, %35 nem, 4 × 20 dk bisiklet, aralarda 10 dk dinlenme (toplam 110 dk). Hız yazılmamış; ısı kaybından yaklaşık 2,5 m/s hesaplandı (`turetilmis`), 0,5-2,5 aralığında duyarlılığa bak.

| Grup | Kişi | Isı üretimi | Rektal artış | Ter |
|---|---|---|---|---|
| Çocuk | 11,5 y, 152,1 cm, 42,3 kg, %17,4 | 233,6 W | 0,6 ± 0,2 °C | 500 mL |
| Yetişkin, kiloya eşit | 22,9 y, 174,5 cm, 71,1 kg, %16,7 | 396,5 W | 0,7 ± 0,2 °C | 1122 mL |
| Yetişkin, watta eşit | aynı | 233,6 W | 0,3 ± 0,2 °C | 710 mL |

> **Ter yorumu:** Modelin teri bu deneyde ölçülenin yaklaşık yarısıdır. 35 °C'de kuru ısı kaybı sıfır sayılırsa buharlaşabilecek su = (üretilen ısı - depolanan ısı) / 2438 kJ/kg; depolanan ısı 3,47 kJ/(kg K) × kütle × rektal artış, aralarda üretim bazaldır. Sonuç yaklaşık 773 / 493 / 474 mL (kiloya eşit / watta eşit / çocuk), ölçülen ter 1122 / 710 / 500 mL. Yetişkindeki farkın bir kısmı muhtemelen damlayan terdir; model bunu hesaplamaz.

### Test 12. Gagnon 2013

**Egzersiz: bağımsız doğrulama.** Hiçbir ayarda veya seçimde kullanılmadı. `validation/gagnon_2013.py`; ham veri `validation/results/gagnon_2013_points.csv`.

- Kişi: erkek, 28 y, 181 cm, 82,7 kg, %18 yağ. Şort ve sandalet, `nude` alındı.
- Protokol: aynı odada 60 dk oturma (`rest`, 58 W/m², `varsayim`), sonra 90 dk bisiklet (`exercise`).
- Hava hızı yazılmamış: 0,1 m/s (`varsayim`), 0,2 ve 0,3 m/s duyarlılık için.
- Deri: Ramanathan, 0,6 gövde + 0,4 bacak. Çekirdek: gövde çekirdeği. Artış bisikletin başından 90. dakikaya kadardır.
- Ölçülen buharlaşma solunumu içerir. Modelde deri buharlaşmasına 0,0173·M·(5,87 - pa) W eklenir (ASHRAE; M W, pa kPa). Dış iş verilmediği için M yerine M-W kullanıldı; solunum payı bu yüzden biraz düşüktür. g/dk için 2426 J/g.
- Ter ve buharlaşma grafikten okundu (`grafik`, Şekil 2 ve Şekil 1).

Ölçüm / TIRIG, 0,1 m/s. Ter 0-90. dakika ortalamasıdır ve solunumu içerir:

| Hava °C | M-W, W | pa kPa | Rektal artış °C | Deri, son °C | Ter g/dk | Buharlaşma 0. dk W | 10. dk | 30. dk | 90. dk |
|---|---|---|---|---|---|---|---|---|---|
| 30,17 | 219 | 1,3 | 0,2 / 0,18 | 34,5 / 34,3 | 2,9 / 2,72 | 42 / 39 | 72 / 29 | 114 / 110 | 153 / 143 |
| 30,17 | 377 | 1,3 | 0,5 / 0,47 | 34,2 / 34,4 | 6,5 / 6,07 | 42 / 39 | 197 / 123 | 271 / 258 | 296 / 298 |
| 30,17 | 496 | 1,3 | 0,8 / 0,76 | 34,4 / 35,2 | 9,4 / 8,34 | 44 / 39 | 305 / 201 | 394 / 353 | 422 / 403 |
| 30,33 | 292 | 0,8 | 0,4 / 0,31 | 34,4 / 34,3 | 4,75 / 4,32 | 50 / 41 | 115 / 75 | 203 / 181 | 225 / 218 |
| 35,16 | 292 | 0,8 | 0,3 / 0,37 | 35,4 / 34,8 | 6,65 / 6,15 | 115 / 99 | 207 / 162 | 271 / 256 | 291 / 288 |
| 40,12 | 292 | 0,8 | 0,3 / 0,40 | 36,3 / 35,4 | 8,6 / 7,98 | 183 / 166 | 297 / 245 | 363 / 332 | 362 / 359 |
| 45,27 | 292 | 0,8 | 0,3 / 0,47 | 38,1 / 36,2 | 10,3 / 9,75 | 255 / 240 | 370 / 329 | 429 / 397 | 441 / 433 |

RMSE / ortalama mutlak hata / ortalama sapma (model - ölçüm), yedi koşul:

| Büyüklük | 0,1 m/s | 0,2 m/s | 0,3 m/s |
|---|---|---|---|
| Rektal artış, °C | 0,09 / 0,07 / +0,02 | 0,09 / 0,08 / -0,01 | 0,09 / 0,09 / -0,02 |
| Ortalama deri, °C | 0,88 / 0,67 / -0,40 | 1,00 / 0,64 / -0,64 | 0,98 / 0,66 / -0,66 |
| Ter, g/dk | 0,59 / 0,54 / -0,54 | 0,61 / 0,55 / -0,49 | 0,77 / 0,70 / -0,51 |
| Buharlaşma 0. dk, W | 11 / 9 / -9 | 12 / 11 / -9 | 17 / 15 / -9 |
| Buharlaşma 2. dk, W | 49 / 46 / -46 | 43 / 42 / -42 | 40 / 38 / -38 |
| Buharlaşma 5. dk, W | 68 / 65 / -65 | 68 / 63 / -63 | 69 / 61 / -61 |
| Buharlaşma 8. dk, W | 63 / 60 / -60 | 69 / 62 / -62 | 74 / 62 / -62 |
| Buharlaşma 10. dk, W | 61 / 57 / -57 | 67 / 59 / -59 | 74 / 62 / -62 |
| Buharlaşma 15. dk, W | 50 / 47 / -47 | 54 / 50 / -50 | 61 / 54 / -53 |
| Buharlaşma 30. dk, W | 26 / 23 / -23 | 23 / 21 / -20 | 29 / 27 / -21 |
| Buharlaşma 60. dk, W | 15 / 11 / -11 | 17 / 15 / -8 | 24 / 21 / -9 |
| Buharlaşma 90. dk, W | 9 / 7 / -7 | 15 / 14 / -5 | 24 / 22 / -5 |

- **Ter tanımı:** Şekil 2'deki ter 90 dakikanın tamamının ortalamasıdır ve solunumu içerir. Kanıt: Şekil 1 okumalarının 0-90 dakika yamuk ortalaması Şekil 2 ile 0,06 g/dk RMSE'de tutar; 30-90 dakika ortalamasında fark 0,56 g/dk'dır. Makale s. 2932'de de bildirilen terin solunum kaybını içerdiği yazar.
- **Ter miktarı:** model teri yaklaşık %8 az hesaplar. Başlıca neden terin geç başlamasıdır: eksik buharlaşmanın yaklaşık üçte ikisi ilk 30 dakikada oluşur.
- **Kötü sonuç, başlangıç:** ilk 10-15 dakikada ter geç artar. Ölçülen 5. ve 10. dakika buharlaşmasına model ortalama 6-7 dakika sonra ulaşır.
- **Kötü sonuç, deri:** 45 °C'de deri yaklaşık 2 °C serindir; 496 W'ta 0,8 °C sıcaktır.
- Katsayı ayarı yapılmadı.

### Dinlenme ısısı değişikliği

01.01.2027'ye kadar bazalın üstündeki ısı, kişi otururken de bisiklet dağılımıyla (%60 bacak) veriliyordu. Test 9 ve 10'da önce (`exercise`) ve sonra (`rest`):

| Büyüklük | Yetişkin önce | Yetişkin sonra | Yetişkin ölçüm | Çocuk önce | Çocuk sonra | Çocuk ölçüm |
|---|---|---|---|---|---|---|
| Sıcak: gövde çekirdeği artışı, °C | 0,29 | 0,14 | 0,08 | 0,35 | 0,19 | 0,07 |
| Sıcak: gövde çekirdeği başta / sonda, °C | 36,74 / 37,04 | 36,90 / 37,04 | 37,11 / 37,19 | 37,06 / 37,41 | 37,22 / 37,42 | 37,54 / 37,61 |
| Sıcak: ortalama deri RMSE, °C | 0,38 | **0,48** | - | 0,25 | **0,34** | - |
| Soğuk: gövde çekirdeği, °C | 36,57 | 36,78 | 37,2 | 36,84 | 37,12 | 37,5 |
| Soğuk: metabolik ısı, W/m² | 76 | 66 | 63 | 85 | 72 | 76 |
| Soğuk: önkol, °C | 30,6 | 30,2 | 29,9 | 31,2 | 30,6 | 29,0 |
| Soğuk: karın, °C | 29,7 | 29,8 | 31,9 | 30,2 | 30,5 | 31,7 |
| Soğuk: ayak, °C | 28,0 | **27,9** | 28,0 | 28,2 | **27,9** | 28,3 |
| Soğuk: uyluk, °C | 31,5 | 30,9 | 31,0 | 32,4 | 31,4 | 29,7 |

Kalın yazılanlar kötüleşmiştir.

- Inoue 2009 ve 2006 bu değişikliğe yön verdi; yukarıdaki iyileşme bağımsız doğrulama değildir (kural: ayar ile doğrulama verisi ayrıdır). Dağılım bu deneylere göre sayısal olarak ayarlanmadı, hiçbir katsayı değiştirilmedi.
- **Başın payı:** ilk sürümde başa da bazal payı (%18) veriliyordu ve baş derisi yaklaşık 1 °C ısınıyordu. Bu pay fizyolojik gerekçeyle 0 yapıldı, kalanlar orantılı büyütüldü. Test 9'un başında (28 °C, 60. dk) yetişkinin baş derisi 34,1 °C'dir. Eldeki deneylerde baş derisi ölçülmediğinden bu seçim de sınanmamıştır.

Başın payının etkisi (Test 9 ve 10):

| Büyüklük | Yetişkin %18 | Yetişkin 0 | Çocuk %18 | Çocuk 0 |
|---|---|---|---|---|
| Sıcak: gövde çekirdeği artışı, °C | 0,14 | 0,14 | 0,22 | 0,19 |
| Sıcak: ortalama deri RMSE, °C | 0,46 | **0,48** | 0,35 | 0,34 |
| Soğuk: gövde çekirdeği, °C | 36,71 | 36,78 | 36,99 | 37,12 |
| Soğuk: metabolik ısı, W/m² | 66 | 66 | 75 | **72** |
| Soğuk: önkol / uyluk derisi, °C | 30,1 / 30,9 | 30,2 / 30,9 | 30,4 / 31,3 | **30,6** / **31,4** |

### Model karşılaştırması: JOS-3

`validation/jos3_comparison.py`, Test 9-11'in yetişkin erkek bölümlerini TIRIG ve JOS-3 (Takahashi 2021) ile hesaplar. Bu bir model karşılaştırmasıdır, doğrulama değildir. Program JOS-3'e bağımlı değildir; paket yalnızca isteğe bağlı `benchmark` grubundadır ve kodundan parça alınmamıştır.

- JOS-3 ayarı: oturur, çıplak, PAR = ısı üretimi / JOS-3'ün kendi bazal ısısı; egzersiz aralarında 1. Her model kendi nötr durumundan başlar. Doğrusal evrede JOS-3'e her dakikanın ortasındaki sıcaklık verilir.
- Eşleme: gövde çekirdeği ve derisi = Pelvis, kollar = LArm, bacaklar = LThigh, ayaklar = LFoot.
- Ter: TIRIG salgılanan teri verir. JOS-3 `Esweat` (W, 17 bölgenin toplamı) yalnızca buharlaşan terdir, `Wle` (g/s) deriden difüzyon ve solunum dahil bütün ağırlık kaybıdır.

| Yetişkin erkek | Hız m/s | Ölçüm | TIRIG | JOS-3 |
|---|---|---|---|---|
| Sıcak: ortalama deri 0, 20, 40, 60. dk, °C | 0,1 | 33,9 / 34,8 / 35,8 / 36,2 | 33,4 / 34,4 / 35,3 / 35,7 | 34,1 / 35,1 / 36,0 / 36,2 |
| Sıcak: çekirdek artışı, °C | 0,1 | 0,08 | 0,14 | 0,28 |
| Soğuk: önkol / karın / ayak / uyluk, °C | 0,1 | 29,9 / 31,9 / 28,0 / 31,0 | 30,2 / 29,8 / 27,9 / 30,9 | 29,4 / 34,5 / 27,0 / 29,6 |
| Soğuk: çekirdek, °C | 0,1 | 37,2 | 36,8 | 36,9 |
| Soğuk: metabolik ısı, W/m² | 0,1 | 63 | 66 | 81 |
| Egzersiz, kiloya eşit: çekirdek artışı, °C | 0,5 / 1 / 2,5 | 0,7 | 0,68 / 0,68 / 0,67 | 0,69 / 0,66 / 0,60 |
| Egzersiz, watta eşit: çekirdek artışı, °C | 0,5 / 1 / 2,5 | 0,3 | 0,34 / 0,34 / 0,33 | 0,31 / 0,28 / 0,23 |
| Egzersiz, kiloya eşit: ter, mL | 0,5 / 1 / 2,5 | 1122 | 574 / 570 / 564 | Esweat 566 / 521 / 443; Wle 742 / 746 / 763 |
| Egzersiz, watta eşit: ter, mL | 0,5 / 1 / 2,5 | 710 | 314 / 311 / 305 | Esweat 294 / 252 / 180; Wle 446 / 451 / 474 |

RMSE, ortalama mutlak hata, ortalama sapma ve en büyük mutlak hata betiğin çıktısında ve README'dedir; ham veri `validation/results/` klasöründedir.

**Ek doğrulama (yetişkin): Munir 2009.** 15 erkek, ortalama 170 cm, 66,6 kg; şort 0,06 clo, 60 W/m². Sıcaklık ölçümleri makalede yalnızca grafik olarak var; sayısallaştırma kullanıcıyla birlikte yapılacak.

| Evre | Süre (dk) | Hava °C | Nem % | Hız m/s |
|---|---|---|---|---|
| 1 | 30 | 29,4 | 46,8 | 0,09 |
| 2 | 20 | 19,5 | 52,8 | 0,21 |
| 3 | 60 | 29,3 | 47,1 | 0,09 |
| 4 | 20 | 38,9 | 46,7 | 0,22 |
| 5 | 20 | 29,4 | 47,1 | 0,10 |

Test 9-12 için sabit bir geçti/kaldı sınırı yok: farkları tablo ve grafikle raporla, kullanıcı değerlendirir.

## 10. Kaynaklar

1. Stolwijk JAJ (1971). A mathematical model of physiological temperature regulation in man. NASA CR-1855.
2. Stolwijk JAJ, Hardy JD (1966). Temperature regulation in man: a theoretical study. Pflügers Arch 291:129-162.
3. Gordon RG, Roemer RB, Horvath SM (1976). IEEE Trans Biomed Eng 23(6):434-444.
4. Munir A, Takada S, Matsushita T (2009). Building and Environment 44:1777-1787.
5. Li B ve ark. (2017). Applied Ergonomics 59:387-400. *Tablo 4'ü kullanma: katman payları yanlış sütunlara yazılmış.*
6. Nomoto A ve ark. (2020). Jpn Archit Rev 3(1). DOI 10.1002/2475-8876.12124
7. Inoue Y ve ark. (2009). J Physiol Anthropol 28(3):137-144.
8. Inoue Y ve ark. (2006). Eur J Appl Physiol 96:397-403.
9. Leites GT ve ark. (2016). Eur J Appl Physiol 116(7):1411-1419.
10. Shibasaki M ve ark. (1999). Acta Physiol Scand 167:105-110.
11. Notley SR ve ark. (2020). Med Sci Sports Exerc 52:2412. Çocuklarda ısı düzenleme derlemesi.
12. Schofield (1985), FAO/WHO/UNU (2004) raporundaki biçimiyle: bazal metabolizma denklemleri.
13. Lund CC, Browder NC (1944). Surg Gynecol Obstet 79:352-358.
14. Jensen RK (1986). J Biomech 19(5):359-368. *Henüz elimizde yok; çocuk segment kütleleri için.*
15. Bynum GD ve ark. (1978). Am J Physiol 235(5):R228-R236. DOI 10.1152/ajpregu.1978.235.5.R228
16. Armstrong LE ve ark. (1986). Phys Sportsmed 14(3):73-81. DOI 10.1080/00913847.1986.11709011
17. Charkoudian N (2010). J Appl Physiol 109(4):1221-1228. DOI 10.1152/japplphysiol.00298.2010
18. Du Bois D, Du Bois EF (1916). Arch Intern Med 17:863-871. Yüzey alanı denklemi.
19. Bue G ve ark. (2015). ICES 2015, NASA 20150004602. Yalnızca suyun buharlaşma ısısı için.
20. Takahashi Y ve ark. (2021). Energy Build 231:110575. DOI 10.1016/j.enbuild.2020.110575. Yalnızca model karşılaştırması için.
21. Gagnon D, Jay O, Kenny GP (2013). J Physiol 591(11):2925-2935. DOI 10.1113/jphysiol.2012.248823. Bağımsız doğrulama, Test 12.
22. Ramanathan NL (1964). J Appl Physiol 19(3):531-533. DOI 10.1152/jappl.1964.19.3.531. Ortalama deri sıcaklığı ağırlıkları, Test 12.
23. ASHRAE Handbook: Fundamentals, ısıl konfor bölümü. Solunumla buharlaşma, Test 12.

# Karar Günlüğü

Her mimari karar buraya. Format: tarih — karar — gerekçe — alternatif neden elendi.

## 2026-08-11 — Uygulama, sohbet botu değil
Sistem kalıcı bir uygulama olarak kurulur; sohbet arayüzü birincil arayüz değildir.
**Gerekçe:** 30 sn önizleme çalma, kalıcı profil ve geri bildirim döngüsü, kümelemenin
tekrarlanabilirliği, forum taramasının önbelleklenmesi.
**Elenen:** Saf Cowork/sohbet botu — her oturum sıfırdan başlar, aynı araştırma maliyeti
tekrar tekrar ödenir, sistem kullanıcıyı öğrenmez.

## 2026-08-11 — Bulanık kümeleme (FCM)
**Gerekçe:** Bir albüm birden fazla eksene ait olabilir; keskin atama bilgi kaybettirir.
Üyelik dereceleri Faz 2'nin eksen ağırlıkları olarak doğrudan kullanılır.
**Not:** m = 1.3–1.6, öncesinde boyut indirgeme zorunlu.

## 2026-08-11 — Kümeleme R'da, alım/zenginleştirme Python'da  ~~GEÇERSİZ~~
> Bu karar aynı gün geri alındı — bkz. "Kümeleme ve arayüz de Python (K8)".
> Kayıt, neyin neden değiştiğini izleyebilmek için duruyor.

**Gerekçe:** Kullanıcının ana sahası R ve bulanık kümeleme ekosistemi orada olgun;
metadata ve API istemcisi ekosistemi Python'da güçlü.
**Köprü:** Dosya tabanlı (Parquet). `reticulate` kullanılmaz — sınır net olsun.

## 2026-08-11 — RateYourMusic kullanılmayacak
**Gerekçe:** Resmi API yok, scraping ToS'a aykırı.
**Yerine:** MusicBrainz + Discogs + Reddit yeterli kapsama veriyor.

## 2026-08-12 — Davulcu karakteri: iki ölçüt elendi, üçüncüsü tuttu (K12)
Kullanıcının "benzer davulcuları duyabileyim" isteği üç denemede çözüldü.

**Deneme 1 — tempogram entropisi.** Sekiz sanatçıda 0.878–0.891. Eminem 0.892,
Meshuggah 0.890. ELENDİ: hiçbir şey ayırt etmiyor.

**Deneme 2 — HPSS + senkop fazı.** Harmonik/perküsif ayrışımdan sonra onset'lerin
vuruş fazına bakıldı. Françoise Hardy 0.682, Meshuggah 0.600 çıktı. ELENDİ: ölçüt
ters çalışıyor. Sebep — HPSS yoğun mikste davulu ayıramıyor; "perküsif" bileşen
gitar atağını, vokal sessizini de içeriyor. Ayrıca faz eşiği (0.2–0.8) her pop
şarkısında bulunan 8'lik ofbiti de senkop sayıyor.

**Deneme 3 — Demucs ile davul stem'i ayırıp yalnız onu ölçmek. TUTTU.**
Aynı sekiz sanatçıda sonuç müzikal olarak doğru (tablo K12'de). Ayırt eden şey
bant dağılımı: Meshuggah zil %62 / trampet %17 (Haake'nin ride ağırlıklı, trampet
cimri stili), TOOL tekme %41 (Carey'nin tom-tekme sesi), Michael Jackson trampet
%49. Izgara entropisi programlanmış beat'i yakalıyor: Eminem 0.755, insanlar
0.94–0.99.

**Neden işe yaradı:** Önceki iki deneme "davul sesini yalıtmaya çalışan" sinyal
işleme hileleriydi. Demucs eğitilmiş bir kaynak ayrıştırma modeli ve davulu
gerçekten ayırıyor. Ölçüt aynı kaldı, GİRDİ düzeldi.

**Maliyet ve tasarım sonucu:** demucs+torch ≈ 2 GB, MPS'te klip başına ~12 sn.
Bu yüzden analiz albüm düzeyinde değil MÜZİSYEN düzeyinde yapılıyor — 40 davulcu
× 2 klip ≈ 16 dakika, 302 albüm × 10 parça saatler sürerdi. Zaten doğru birim de
bu: soru "bu davulcu nasıl çalıyor".

**Kalite koruması:** Vuruş başına 0.5 notadan az düşen klip atılıyor. Ian Paice
0.18 çıkmıştı — klip sessiz bir pasaja denk gelmiş, 2 klibin medyanını zehirliyordu.

**Kullanıcıya değdiği yer:** Müzisyenler sekmesinde her benzer davulcunun 30 sn
örneği çalınabiliyor. "Danny Carey → Matt Cameron (0.71)" yazmakla kalmıyor,
ikisini arka arkaya dinletiyor.

## 2026-08-12 — Kullanıcı yorumu kaynağı: CritiqueBrainz açık ama ince
Reddit reddedildikten sonra "kullanıcı yorumları" için CritiqueBrainz test edildi
(MetaBrainz'in CC lisanslı inceleme sitesi, anahtarsız API).
**Ölçüldü:** 6 albümde 2 yorum. Kapsama ana sinyal olamayacak kadar ince;
yardımcı sinyal (puan) olarak durabilir.
**Araştırma notu:** AcousticBrainz'in resmi halefi diye bir şey yok; MetaBrainz'in
kendi önerisi "Essentia + kendi ses kaynağın". Bizim önizleme boru hattımız tam
olarak bu — bağımsız olarak aynı tasarıma varmışız.

## 2026-08-12 — Faz 2 aday üretimi: iki strateji, şablonlu gerekçe
`python/discover/adaylar.py`. 302 albümlük kütüphanede 9 stabil eksen için 108 aday
üretildi (52 kredi sıçraması + 56 sahne komşuluğu), 93'ünde 30 sn önizleme var.

**Kredi sıçraması Discogs'tan gider, MusicBrainz'den DEĞİL.** MB'nin `artist=`
araması yalnızca ASIL SANATÇI olduğu kayıtları döndürüyor; "Neil Peart'ın çaldığı
albümler" sorgusu MB API'sinde yok. Discogs `/artists/{id}/releases` `role=Appearance`
ile tam olarak bunu veriyor.

**Yol boyunca çıkan ve düzeltilen kusurlar (hepsi gerçek veriyle görüldü):**
1. Tek müzisyen listeyi dolduruyordu — Casiopea'nın klavyecisi 6 adayın 6'sını almıştı.
   Kişi başına azami 2 aday + kişiler arası dönüşümlü sıralama.
2. Oyun müziği, tren hattı açılış BGM'i, "Fortitude + Magma" paket listeleri aday
   oluyordu. Discogs topluluk koleksiyonu eşiği (≥25) bunları kesiyor; gerçek
   albümler yüzlerce/binlerce koleksiyonda (Gojira Fortitude 4892, oyun müziği 2).
3. Derleme/canlı albümler sızıyordu: `format` alanı master kayıtlarda BOŞ geldiği
   için biçim süzgeci işlemiyordu. Başlık üzerinden ikinci süzgeç eklendi.
4. Mühendis/mix kredisiyle öneri geliyordu ("bu albümü şu mix mühendisi mikslemiş"
   zayıf bir gerekçe). Kredi sıçraması artık yalnızca İCRACI rollerinden gider.
5. **En ciddisi:** Kullanıcının zaten sahip olduğu sanatçı "keşif" diye önerildi.
   ListenBrainz "Masayoshi Takanaka"yı 高中正義 olarak döndürüyor, kütüphanede
   romanize adı var, isim eşleşmesi tutmuyordu — bir eksende ilk 5 adayın 4'ü.
   Kök neden `sanatci_mbid_bul`'daydı: MusicBrainz'de asıl ad Japonca, romanize
   hâli TAKMA AD listesinde. Artık ad + sort-name + bütün takma adlar deneniyor
   ve sahiplik MBID üzerinden süzülüyor. Ayrıca Latin yazımlı ad varsa arayüzde
   o gösteriliyor: "Tatsuro Yamashita (山下達郎)".

**Sonuç örneği (jazz-fusion ekseni):** Issei Noro — Sweet Sphere (Casiopea'nın
gitaristinin solo albümü), Tetsuo Sakurai — Dewdrops (basçısı), Tatsuro Yamashita,
Junko Ohashi, Spyro Gyra.

## 2026-08-12 — Önizlemede kaynak devri: bir kaynak düşerse diğerine geçilir
`onizleme_bul` artık `IstekBasarisiz`i de yakalıyor.
**Gerekçe:** Apple iTunes Search bu IP'yi 403 ile kısıtladığında bütün tur çöküyordu
— oysa Deezer sorunsuz cevap veriyordu. İki kaynak koymanın sebebi tam olarak buydu
ama devir kodu yalnızca `AgYok`u yakalıyordu. Ayrıca 403 yeniden denenebilir sayıldı
(Apple hız sınırını böyle bildiriyor) ve istemciler tur boyunca bir kez kuruluyor —
her aday için yenisini yaratmak rate-limit sayacını sıfırlıyordu.
**Ölçüldü:** düzeltmeden önce 52 adayın 3'ünde önizleme vardı, sonra 40'ında.

## 2026-08-12 — CJK başlıklar normalizasyonda boşa düşüyordu
`normalize()` ASCII dışı her şeyi atınca "ウチュウノアバレンボー" → "" oluyordu.
**Neden tehlikeli:** Boş anahtar, bütün Japonca başlıkları birbirine eşit yapar ve
yanlış eşleşme üretir. Aday tarafında Japon fusion albümleri bol.
**Çözüm:** ASCII sonucu boşsa özgün metnin temizlenmiş hâline geri düşülür.
Kütüphanede etkilenen albüm YOK (ölçüldü), yani album_id'ler oynamadı.

## 2026-08-11 — Kalabalık sinyalinin birimi EKSEN, kütüphane geneli değil
`python/discover/listenbrainz.py`. Komşu sanatçılar kütüphane genelinde toplanınca
sonuç işe yaramıyor; küme (eksen) bazında toplanınca işe yarıyor.
**Ölçüldü (aynı veri, iki farklı toplama birimi):**

| birim | ilk öneriler |
|---|---|
| kütüphane geneli | AC/DC, David Bowie, The Doors, Aerosmith |
| jazz-fusion ekseni | Spyro Gyra, Yellow Magic Orchestra, Victor Wooten, Chuck Loeb |
| hip-hop ekseni | Tyler The Creator, Frank Ocean, Travis Scott |

**Neden:** Ham komşuluk skorları popülerlikle ölçekleniyor. Eksen içinde birden çok
sanatçının komşu listesi kesiştirilince popülerlik sönüyor, ortak nokta kalıyor.
İki düzeltme birlikte gerekiyordu: (1) her kaynak sanatçının listesini kendi içinde
normalize et — Metallica'nın skorları Casiopea'nınkinin kat kat üstünde; (2) log(N/df)
ile herkesin komşusu olan ismi sönümle.
**Sınır:** Tek sanatçılı eksende çalışmıyor — Rush kümesi yine Queen/Beatles veriyor,
çünkü kesiştirilecek ikinci bir liste yok.
**Sonuç:** CLAUDE.md'nin Faz 2 tasarımı ("eksen seçimi + eksene özgü aday stratejileri")
ampirik olarak doğrulandı; aday üretimi eksen başına yapılacak.

## 2026-08-11 — AcousticBrainz ile librosa aynı şeyi ölçmüyor (kalibrasyon)
19 albümde iki kaynak da ölçüldü ve korelasyonlar hesaplandı:

| öznitelik | r | yorum |
|---|---|---|
| spektral merkez | +0.80 | sıralama uyuşuyor, mutlak değer uyuşmuyor (2330 vs 1378) |
| tempo | +0.47 | orta; yarı/iki kat hatası YOK (0/19) |
| tempo IQR | +0.50 | orta |
| dinamik | +0.42 | zayıf — zaten farklı tanım (dB yüzdelik farkı vs Essentia dynamic_complexity) |

**Sonuç:** Ham değerler kaynaklar arası KIYASLANAMAZ. `audio_features` birincil
anahtarı `(album_id, kaynak)` yapıldı; karşılaştırma kaynak içinde z ile
standartlaştırılarak yapılır. En güvenilir ortak eksen spektral merkez.

## 2026-08-11 — `ritmik_karmasiklik` elendi, yerine iki ölçüt
Tempogramın normalize Shannon entropisi ölçüt olarak ATILDI.
**Gerekçe:** Sekiz sanatçıda ölçüldü ve hepsi 0.878–0.891 arasında çıktı — Eminem
0.892, Casiopea 0.879, Gojira 0.891, Meshuggah 0.890. Hiçbir şey ayırt etmiyordu.
**Yerine:** `nabiz_netligi` (tempogram tepe/ortalama) ve `vurus_degiskenligi`
(vuruş aralıklarının değişim katsayısı). Bunlar ayırıyor: Gojira 4.2 / Casiopea 7.7
nabız netliği; Animals As Leaders 0.068 / Michael Jackson 0.019 vuruş değişkenliği.
**Ama adları dürüst olmalı:** bu ikisi nabız DÜZENLİLİĞİNİ ölçer, teknik zorluğu
değil. Meshuggah polritmik olarak en karmaşık gruplardan biri ama metronomik olarak
katı olduğu için "düzenli" çıkıyor (0.033). "İyi davulcu" sorusunun cevabı ses
dalgasında değil; forum katmanında (K10).
**Yan bulgu:** `dinamik_aralik` beklenmedik biçimde güçlü bir sinyal — Gojira ve
Meshuggah 4.2 dB (modern metal mastering'i), Eminem 16.7, TOOL 13.2.

## 2026-08-11 — Müzisyen benzerliğinde ses bloğu standartlaştırılır
`_kosinus(..., standartlastir=True)`.
**Gerekçe:** Ham ses profiliyle kosinüs benzerliği işe yaramıyordu: 6 boyut ve
hepsi pozitif olduğu için bütün vektörler aynı yöne bakıyor. Ölçüldü — ses
ağırlığını 0'dan 0.85'e çıkarmak sıralamayı HİÇ değiştirmedi, yalnızca skorları
0.84'ten 0.98'e şişirdi. Sütun bazında z ile merkezlenince benzerlik ayırt etmeye
başladı.
**Varsayılan ses ağırlığı 0.5, ölçümle seçildi:** 0.5'te Danny Carey → Garstka,
Lopez, Portnoy (isabetli); 0.85'te Mario Duplantier → Ian Paice, Steven Adler
(bozuluyor). Ses öznitelikleri prodüksiyon karakterini ölçtüğü için fazla ağırlık
sonucu bozuyor.

## 2026-08-11 — 30 sn önizleme iki iş görür: dinletme + aday analizi
Faz 2/3'te önerilen albüm kullanıcının kütüphanesinde olmadığı için ses öznitelikleri
hesaplanamaz. iTunes Search / Deezer'ın 30 sn önizlemesi hem çalınacak hem
`parca_analiz(--sure 30)` ile analiz edilecek.
**Kaynak durumu (canlı test edildi):** iTunes ve Deezer anahtarsız ve ücretsiz;
6 örnek albümün 5'inde ikisi de önizleme verdi (Türkçe albüm dahil), niş Japon
fusion grubunda ikisi de vermedi. **Qobuz:** üçüncü taraflara açık ücretsiz API'si
yok, ortaklık gerektiriyor — belgelenmemiş uç nokta kullanmak RateYourMusic için
zaten reddedilen kategoriye girer. **Spotify:** 2024 sonunda yeni uygulamalar için
`preview_url` kapatıldı.
**Yapılacak:** `audio_features`'a `kaynak` sütunu (yerel / önizleme). Önizlemeler
AAC'ye sıkıştırılmış ve ses seviyesi normalize edilmiş olduğu için `dinamik_aralik`
kaynaklar arası kıyaslanamaz; karşılaştırma kaynak içinde standartlaştırılmalı.

## 2026-08-11 — Müzisyen düzeyi ayrı bir nesne (python/muzisyen.py)
Albüm kümelemesinin yanına müzisyen profili ve müzisyen–müzisyen benzerliği eklendi.
**Gerekçe:** Kullanıcının sorusu — "Neil Peart, Mario Duplantier ve Weather Report'un
davulcusu benzer kalibrede adamlar; senin yöntemin bu üçünü kümeleyebilir mi?" —
albüm kümelemesiyle cevaplanamaz. Kredi grafiği BİRLİKTE ÇALMIŞ kişileri bağlar,
BENZER kişileri değil. Peart (Rush, küme 1) ile Duplantier (Gojira, küme 9) hiç aynı
albümde bulunmadı; aralarında hiçbir yol yok ve hiçbir blok ağırlığı onları bir araya
getiremez. Müzisyen kendi başına bir varlık olarak ele alınmadan bu soru sorulamıyor.
**Profil:** rol dağılımı, çaldığı albümlerin tür merkezi, ses profili, kullanıcının
eksenlerine dağılımı, dinleme yükü. Benzerlik bu profillerin kosinüsü.
**Ölçüldü:** Duplantier'e en yakın davulcular — Martin Lopez (Opeth), Sean Reinert
(Cynic/Death), Mike Portnoy (Dream Theater), Matt Garstka (Animals As Leaders),
Danny Carey (TOOL). Peart'a en yakınlar — Ian Paice, Alex Van Halen, Chad Smith.
**Sınır, açıkça raporlanıyor:** ses öznitelikleri boşken benzerlik tür merkezine
düşüyor, yani "aynı TÜRDE çalan" demek oluyor, "aynı KALİBREDE çalan" değil.
Peart'ın listesinin klasik rock davulcularıyla dolması bundan. Kalibre sorusunun
asıl cevabı `ritmik_karmasiklik` — şu an %0 kapsamda.
**Rol filtresi tek yönlü:** "ana rolü davul olan" değil, "davul çalan". Peart'ın en
sık kredisi percussion (12), davul (10) ondan az — ana role bakan filtre onu
davulcu saymıyordu.

## 2026-08-11 — Küme kadrosu: sık geçen değil, ayırt eden
Panel artık "lift" gösteriyor: müzisyenin bu kümedeki payı eksi kütüphane genelindeki
payı.
**Gerekçe:** Sık geçeni göstermek yanıltıcıydı; kütüphanede çok albümü olan sanatçı
hiç ait olmadığı kümede bile listenin başına çıkıyordu.

## 2026-08-11 — Boyut indirgemenin ölçütü açıklanan varyans DEĞİL, ayrışabilirlik
`ayar.bilesen = 8` sabit; "varyansın %80'ini açıkla" kuralı kaldırıldı.
**Gerekçe:** K3 boyut indirgemeyi "üyelikler 1/c'ye yakınsıyor" diye istiyor, yani
amaç varyans korumak değil o çöküşü engellemek. Gerçek kütüphanede ölçüldü
(302 albüm, 1287 öznitelik, %1,4 doluluk):

| boyut | açıklanan varyans | PE(norm) | sonuç |
|---|---|---|---|
| 100 | %86 | 1.00 | yapı yok |
| 30 | %50 | 0.93 | yapı yok |
| 10 | %27 | 0.48 | zayıf yapı |
| 8 | %23 | 0.28 | kullanılabilir |

Varyans hedefi tam ters çalışıyor: %80 varyans 80 bileşen istiyor ve o boyutta
mesafeler tamamen yoğunlaşıyor (en yakın/en uzak komşu farkı kayboluyor).
**Bedel:** Varyansın dörtte üçü atılıyor. Kabul edildi — atılan varyans, her biri
2–3 albümde geçen yüzlerce seyrek müzisyen sütununun kendi başına oluşturduğu
yönlerden ibaret ve bunlar hiçbir albüm çiftini yaklaştırmıyor.

## 2026-08-11 — c seçimi stabilite süzgecinden geçer
`en_iyi_c` artık önce "tüm kümeleri stabil olan" c adaylarını süzüyor, Xie-Beni
kararı onların arasında veriyor. c taramasında her c için 20 bootstrap koşuluyor.
**Gerekçe:** K3 üç ölçüt sayıyor ama ilk uygulamada stabilite yalnızca sonradan
yapılan bir kontroldü. Gerçek veride XB c arttıkça düşmeye devam edip aralığın
sonuna kaçıyordu: c=13'te XB en düşüktü ama kümeler 11 albüme inmiş ve 13'ün
yalnızca 12'si stabildi. Süzgeçle c=6 seçiliyor — altı kümenin altısı da stabil.

## 2026-08-11 — Kredi bloğu ikiye ayrıldı: kim çaldı / kim üretti
`kredi` (ENSTRUMAN_ROLLERI) ve `uretim` (URETIM_ROLLERI) ayrı bloklar, ağırlıkları
1.0 ve 0.5.
**Gerekçe:** Ayrılmadan önce bu kütüphanenin en güçlü kredi bağlantısı **Bob Ludwig**
idi — 15 albümde geçen bir mastering mühendisi. O 15 albümün müzikal ortak yanı yok;
aynı stüdyodan geçmişler. Projenin tezi "kim çaldı", mastering zinciri değil.

## 2026-08-11 — Temsilci ve kadro seçiminde 1/c tabanı
Hem `temsilci_sec` hem arayüzdeki kadro paneli, üyelik 1/c'nin altındaki albümleri
saymıyor.
**Gerekçe:** "Üst %20" yüzdeliği TÜM kütüphane üzerinden hesaplanıyordu; 38 albümlük
bir kümede 302 albümün %80'lik dilimi u=0.13'e denk geliyor ve kümeye ait olmayan
albümler temsilci seçiliyordu. Kadro panelinde aynı hata daha görünürdü: 13 Rush
albümünün 0.1'lik üyelikleri toplanınca hip-hop kümesinin kadrosu Rush görünüyordu.
1/c "hiçbir şey bilmiyoruz" üyeliğidir; altındaki bir albüm o kümeyi temsil edemez.

## 2026-08-11 — MusicBrainz nitelikleri rolün kendisi değil
`MB_DEGISTIRICILER` — "additional", "co", "task", "guest", "solo" gibi nitelikler
ayıklanıp ilişkinin `type` alanına düşülüyor.
**Gerekçe:** MB `type=engineer, attributes=['task']` döndürüyor. Kod nitelikleri
role tercih ettiği için 111 mühendislik/prodüksiyon kredisi "task" diye bilinmeyene
düşüyor ve gerçek rol tamamen kayboluyordu.

## 2026-08-11 — Kümeleme ve arayüz de Python (K8) — ÖNCEKİ KARARI GEÇERSİZ KILAR
Aşağıdaki "Kümeleme R'da, alım/zenginleştirme Python'da" kararı geri alındı. Kümeleme
`python/kumeleme/` altında numpy ile, arayüz Streamlit ile yazıldı.
**Gerekçe:** Boru hattının geri kalanı zaten Python; kümeleme ortada tek başına duran
bir R adasıydı. Faz 2 (aday üretimi, kredi grafiği gezinmesi) ve Faz 3 (Reddit,
özetleme) de Python olacak — kümeleme çıktısı orada yeniden okunacak. İki çalışma
zamanı = iki bağımlılık ağacı + dosya köprüsü.
**Somut sürtünme:** R tarafının Parquet okuyucusu `arrow` bu makinede ikili paket
olarak kurulmadı; köprü daha ilk adımda CSV'ye düşecekti. `fclust` da yoktu.
**Performans gerekçe DEĞİL:** 2000 albüm × ~30 boyut, c taraması + 50 bootstrap iki
dilde de saniyeler. Bunu açıkça not ediyorum çünkü değişikliğin tetikleyicisi
"Python daha hızlı olur" düşüncesiydi ve bu, bu ölçekte doğru değil.
**Bedeli:** `fclust`/`fpc`'nin test edilmiş geçerlilik indeksleri ve Hennig stabilite
yordamı yerine kendi kodumuz — FCM ~30 satır, XB/PE birer formül, bootstrap Jaccard
~50 satır. Karşılığında `tests/test_kumeleme.py` bunların bilinen yapıyı geri
bulduğunu doğruluyor.
**Elenen ara yol:** Kümeleme Python + arayüz Shiny — dil birliğini sağlıyor ama iki
çalışma zamanı sorununu çözmüyordu.

## 2026-08-11 — Sentetik örnek kütüphane ile doğrulama
`scripts/ornek_veri.py` yapısı önceden bilinen 60 albümlük bir kütüphane üretir:
4 sahne, sahneler arası ortak kadro, ve bilinçli olarak iki sahnenin ortasında duran
4 melez albüm.
**Gerekçe:** Gerçek kütüphaneyle test edilirken doğru cevap bilinmiyor; FCM 5 küme
bulduğunda bunun iyi mi kötü mü olduğu söylenemez. Kurulu yapı geri bulunabiliyorsa
kod doğrudur — kümelerin anlamlı olup olmadığı ayrı bir soru ve onu ancak kullanıcı
gerçek kütüphanesinde cevaplayabilir.
**Ölçüldü:** c=4 seçildi, 4 küme de stabil (Jaccard 0.99–1.00), melez albümler
bulanık üyelikte doğru işaretlendi (İki Nehir: %52 + %45).

## 2026-08-11 — Temsilciler kümeleme anında donar
`temsilciler` tablosu eklendi (bkz. veri sözleşmesi).
**Gerekçe:** Arayüz temsilcileri kendi hesaplasaydı, farklı blok ağırlığı ya da
tohumla başka albümler gösterebilirdi; kullanıcı isimlendirdiği kümeyi tanıyamazdı.
Arayüz, çalışmanın verdiği kararı göstermeli.

## 2026-08-11 — Ses bloğu diğer bloklarla aynı mertebeye ölçekleniyor
`matris_kur.py` ses bloğunu, satır normlarının ortalaması 1 olacak şekilde tek bir
katsayıyla böler.
**Gerekçe:** Diğer üç blok satır-L2 ile normalize edildiği için her satırın enerjisi
tam 1; ses bloğu ham robust-z olarak bırakılınca 5 sütunla toplam enerjinin %44'ünü
kapıyordu ve blok ağırlıkları söyledikleri şeyi yapmıyordu (ölçüldü). Satır bazında
normalize etmek yanlış olurdu: medyana yakın, yani bilgi taşımayan bir albümün
değerlerini yapay olarak büyütürdü.
**Sonuç:** Düzeltmeden sonra enerji payları kredi %52, etiket %26, sahne %13, ses %9 —
kredi bloğunun domine etmesi (mimari.md) artık gerçekten sağlanıyor.

## 2026-08-11 — Matriste blok içi normalizasyon: satır L2, seste robust z
Kredi/sahne/etiket blokları satır bazında L2'ye, ses bloğu sütun bazında medyan/IQR'a
normalize edilir. Blok **ağırlıkları** matriste uygulanmaz, kümeleme ayarına bırakılır
(`python/kumeleme/ayar.py`; karar alındığında `R/config.R` planlanıyordu).
**Gerekçe:** Ham sayım kullanılırsa mesafeyi müzikal yakınlık değil, albümün Discogs'ta
ne kadar iyi belgelendiği belirler — 46 kredili albüm 5 kredili albümden "daha büyük"
görünür. Seste ortalama/sd yerine medyan/IQR: tempo ve spektral merkezde aykırı değer
olağan. Ağırlığın kümeleme adımında kalması, parametrelerle oynarken matrisin
yeniden kurulmasını gereksiz kılar.
**Eksik ses verisi:** normalize sonrası 0 (yani medyan) ile doldurulur — albümü ne
kendine ne başkasına yaklaştırır. Kaç albümde eksik olduğu raporlanır.

## 2026-08-11 — Seyreklik eşiği: bir öznitelik en az 2 albümde geçmeli
`--min-album` varsayılanı 2.
**Gerekçe:** Tek albümde geçen müzisyen veya etiket hiçbir albüm çiftini birbirine
yaklaştırmaz, sadece boyut ekler. K3 zaten yüksek boyutta FCM üyeliklerinin 1/c'ye
yakınsadığını söylüyor; matrisi baştan şişirmenin anlamı yok.
**Not:** Eşiğe takılan sütun sayısı ayrıca raporlanır — "veri yok" ile "eşik eledi"
karıştırılmasın diye.

## 2026-08-11 — Kişiler kaynaklar arası isimle birleştirilir
Kredi bloğunda sütunlar `person_id` değil, küçük harfe indirgenmiş isim üzerinden
gruplanır.
**Gerekçe:** Aynı kişi MusicBrainz'de MBID, Discogs'ta `discogs:123` ile gelir; iki
kaynağı birleştiren tek ortak alan isimdir. Birleştirilmezse Terry Brown iki ayrı
sütun olur ve iki albümü paylaştığı halde matriste hiç örtüşmez.
**Bedel:** Adaş müzisyenler tek sütunda toplanır. Kütüphane ölçeğinde (bir kişinin
kütüphanesi) bu riskin maliyeti, kaynak ayrımının maliyetinden düşük.

## 2026-08-11 — Discogs aday kapısı: başlık tutmuyorsa kredi alınmaz
`aday_uygun_mu` — arama sonucunun normalize başlığı (ve varsa sanatçısı) albümle
tutmuyorsa aday reddedilir. Ayrıca master kaydı olan adaya öncelik verilir.
**Gerekçe:** İlk sürümde arama ne döndürdüyse kabul ediliyordu; bu, yanlış albümün
kredilerini kütüphaneye yazma riskiydi — MBID tarafında bu kapı vardı, Discogs'ta
yoktu. Master önceliği ölçüldü: kaset baskısı 0 kredi verirken master'ın ana baskısı
24 kredi verdi (Perdeler).

## 2026-08-11 — API istemcisi tek katman: musicbrainzngs yerine doğrudan HTTP
`musicbrainzngs` bağımlılığı kaldırıldı; MusicBrainz de Discogs de `python/onbellek.py`
üzerinden `requests` ile çağrılıyor.
**Gerekçe:** K5 "her şey önbelleklenir" diyor. Kütüphane kendi HTTP'sini yapınca önbellek
ve rate limit iki ayrı yerde iki farklı biçimde uygulanmak zorunda kalıyordu. Tek katman:
tek anahtarlama, tek yeniden deneme politikası, tek `--cevrimdisi` bayrağı.
**Bedel:** MB'nin şema ayrıntılarını elle ayrıştırmak. Kabul edilebilir — kullanılan uç
nokta sayısı üç.

## 2026-08-11 — Boş sonuç da önbelleklenir, çevrimdışı mod var
404 ve boş arama sonuçları da diske yazılır; `--cevrimdisi` yalnızca önbellekten çalışır.
**Gerekçe:** "Bu albümün Discogs'ta karşılığı yok" bilgisi de bir saniyeye mal olmuştur.
Önbelleklenmezse kredisiz albümler her turda yeniden sorulur ve tur süresi hiç düşmez.
Ölçüldü: 3 albümlük kredi turu 32 sn → 0,2 sn.

## 2026-08-11 — MBID eşleşmesinde şüphe insana sorulur, yıl farkı tek başına şüphe değil
Otomatik kabul yalnızca normalize başlık+sanatçı tam tutuyorsa. Tek tam eşleşme varsa
yıl tutmasa da kabul edilir; birden fazla tam eşleşme varsa ve yıl ayıramıyorsa CSV'ye
düşer.
**Gerekçe:** Yanlış MBID, yanlış kredileri kütüphaneye taşır — kredi grafiği projenin
çekirdeği olduğu için bu hata pahalıdır. Ama etiketteki yıl çoğu zaman yeniden basımın
yılıdır (ölçüldü: Perdeler etiket 2005, MB 2001); bunu şüphe saymak raporu şişirip
insanı okumaz hale getirir. Asıl risk yıl farkı değil, **rakip aday**.

## 2026-08-11 — Bilinmeyen roller sessizce yutulmaz, rapora düşer
`rol_eslemesi.py` sözlüğünde olmayan roller `data/raporlar/bilinmeyen_roller.csv`
dosyasına sayılarıyla yazılır. Müzikal içeriği olmayan roller (artwork, management)
ise bilinçli "atılan" listesindedir ve rapora girmez.
**Gerekçe:** Sözlük asla tam olmayacak. Sessiz düşürme, kredi grafiğinde fark edilmeyen
boşluk bırakır — ilk turda 6 rol yakalandı (minimoog, farfisa, assistant, effects,
cymbal, hi-hat) ve sözlüğe işlendi. Rapor, sözlüğün büyüme mekanizmasıdır.

## 2026-08-11 — Ses analizi parçanın ortasından 60 sn
**Gerekçe:** Tam parça analizi 2000 albümlük kütüphanede saatler sürer; intro/outro da
albümün karakterini temsil etmez. `--sure 0` ile tam analiz açılabilir.
**Not:** Ritmik karmaşıklık ölçütü tempogramın normalize Shannon entropisi (0–1) —
tek ve net nabızda düşük, değişken ritimde yüksek.

## 2026-08-11 — Artımlı taramanın belleği ayrı tabloda, dinleme içe aktarımı idempotent
K6 "hangi kayıtlar yeni?" sorusunu somutlaştırmak için iki şema eklemesi yapıldı
(bkz. veri sözleşmesi): `dosyalar` tablosu (yol, mtime, boyut, album_id) ve
`plays.kaynak` sütunu.
**Gerekçe:** Dosya mtime'ı bir yerde tutulmadan "değişmemişse atla" kuralı çalışmaz;
`albums.eklenme_tarihi` bu iş için yetmez, dosya değil albüm düzeyindedir. Dinleme
tarafında ise (kaynak, albüm, gün, parça) tekilliği aynı dışa aktarımın iki kez
aktarılmasını zararsız kılar — dinleme sayısı öznitelik matrisine giriyor, şişmesi
kümelemeyi bozar.
**Elenen:** Tarama durumunu JSON dosyasında tutmak — veritabanı zaten oradayken ikinci
bir kalıcılık biçimi gereksiz. Dinleme satırlarını olduğu gibi (ham scrobble) yazmak —
tekilleştirme dayanağı kalmaz, tekrar aktarımda çift sayılır.

## 2026-08-11 — Sistem LLM'e bağımlı değil, bütçe 0 TL
Proje sıfır maliyetle geliştirilecek ve çalıştırılacak. Faz 1 ve Faz 2'de hiçbir LLM
çağrısı yok; kullanılan tüm veri kaynakları ücretsiz.
**Karar:** LLM çekirdeğe gömülmez. Faz 3'teki özetleme `ozetle(metinler, mod)` arayüzünün
arkasına konur — varsayılan `cikarimsal` (0 TL), opsiyonel `yerel` (Ollama, M1 Mac) ve
`api` modları. Hiçbir kod yolu LLM'in varlığını varsaymaz.
**Elenen kullanımlar:** küme isimlendirme önerisi (kullanıcı zaten kendisi isimlendiriyor),
öneri gerekçesi (bkz. aşağıdaki karar).

## 2026-08-11 — "Neden bu albüm" şablonla üretilir
**Gerekçe:** Gerekçe, aday üretiminde kullanılan yolun kendisidir; kredi grafiğinden gelen
bir öneri kendi açıklamasını taşır. Şablonun boşlukları sorgudan gelen gerçek sayılarla
dolduğu için modelin üreteceğinden daha güvenilir — uydurma riski yok, doğrulanabilir.
**Sonuç:** Her aday üretim stratejisinin kendi şablonu olur.

## 2026-08-16 — İcra profili dört enstrümana genellendi

**Karar:** `davul_profili` yerine `stem_profili`; Demucs'un dört çıktısı da (drums,
bass, other, vocals) tek geçişte kaydediliyor. Rol → stem eşlemesi ve rol başına
ayrı ölçüt kümesi eklendi.

**Neden:** Kullanıcı gitar ve vokal de istedi. Teknik gerekçe daha güçlü: htdemucs
zaten dört kaynağı birlikte üretiyor, üçünü atmak bedava veriyi atmaktı. Ayrıştırma
maliyetin tamamına yakını; ölçüm kısmı stem başına ~1 sn.

**Ölçüt seçimi neden role bağlı:** Davulun perdesi yok, vokalin tekme payı yok.
Tek bir ortak vektör kullanılsaydı vokalleri karşılaştırırken `tekme_payi` NaN
olurdu ve kosinüs benzerliği rastgele davranırdı. `ROL_SUTUNLARI` her rol için
yalnızca anlamlı sütunları veriyor; eksik ölçüm kişiyi elemiyor, o boyut atlanıyor
(test: `test_eksik_olcum_kisiyi_elemez`).

**Doğrulama işaretleri:** perde medyanı stem'ler arası müzikal olarak tutarlı
çıkıyor — bas ~9 (G1), `other` ~21–29 (A2–F3), vokal ~24 (C3). Yani perde takibi
bir gürültü ölçmüyor, gerçekten kaydın register'ını ölçüyor.

**Alınmayan yol:** htdemucs_6s (piyano ve gitarı ayrı ayırır). Dört-kaynak modelin
altında kalite veriyor ve iki kat süre alıyor; gitar/klavye ayrımı için ödenecek
bedel bu aşamada fazla. Sınır dokümante edilip bırakıldı.

**pyin → yin:** albüm başına 43 sn CPU'dan ~7 sn'ye. Kaybedilen voicing olasılığı
yerine RMS eşiği kondu.

## 2026-08-16 — Stem önbelleği; ton dokusu ölçütünde üç eleme

**Stem önbelleği (`data/cache/stemler/`).** Ayrılmış stem'ler 22.05 kHz mono FLAC
olarak diske alınıyor, anahtar önizleme URL'sinin sha1'i. Albüm başına ~1 MB,
302 albüm ≈ 300 MB.

Gerekçe maliyet dağılımı: ayrıştırma klip başına ~12 sn (MPS), ölçüm ise saniyenin
altında. Öznitelik tasarımı bir kerede oturmuyor — bu projede şimdiye kadar beş
ölçüt ölçülüp elendi. Önbelleksiz her deneme 302 albümü yeniden ayrıştırmak
demekti (~1 saat); önbellekle dakikalar. Bu oturumda üç distorsiyon adayı arka
arkaya sınanabildi, tam da bu yüzden.

**Ton dokusu: üç eleme.** Gitar için "distorsiyonlu mu temiz mi" ölçmek gerekti.
- `duzluk` (spektral düzlük): 0.000–0.012. Demucs kaynak dışı binleri sıfırlıyor,
  geometrik ortalama çöküyor. Thrash (0.002) ile temiz gitar (0.001) ayrılmıyor.
- `tepe_orani` (tepe/RMS dB): yön yanlış. Annihilator 17.7 EN YÜKSEK, Animals As
  Leaders 12.9. 30 sn'lik karışık pasajda tepe/RMS aranjman yoğunluğunu ölçüyor.
- spektral kontrast: A-Ha (temiz synthpop) 24.2 > Annihilator 21.1. Ters.

Kalanlar `harmonik_pay` (HPSS harmonik enerji payı) ve `zcr`. Sekiz sanatçıda
sıralama müzikal olarak doğru: Annihilator 0.774/0.160 … A-Ha 0.973/0.039.

**Ama karar ERTELENDİ.** O sekiz sanatçıda harmonik_pay sıralaması `parlaklik`
sıralamasıyla neredeyse aynı; ölçüt "distorsiyon" mu yoksa sadece "parlaklık" mı
ölçüyor, n=8'de ayrılamaz. İkisi de saklanıyor, ölçüt kümesine alınma kararı tüm
kütüphanede (n≈300) parlaklik kontrol edilerek kısmi korelasyonla verilecek.
Göz kararıyla sekiz satıra bakıp karar vermek, elenen üç ölçütü baştan üretmiş
olan hatanın aynısı olurdu.

**sustain_orani yeniden tanımlandı.** Eski tanım ("RMS tepenin %20'sinin üstünde
kalan kare oranı") sürekli çalan stem'de tanım gereği 1.00 veriyordu — tavana
yapışmış ölçüt hiçbir şey ayırmaz. Yeni tanım nota başına çürüme oranı. Davulda
ayırıyor (April Wine 0.21 – Annihilator 0.94), `other`'da hâlâ dar (0.89–0.99);
o da aynı teste giriyor.

## 2026-08-16 — Ölçüt kümesi denetimle belirlendi; adaylar da profilleniyor

**Ölçüt kümeleri artık elle seçilmiyor.** `olcut_denetimi.py` üretiyor: kısmi
korelasyon + geriye doğru adımsal eleme, n≈270. Kullanıcı seçimi ("denetimden
geçen tam küme"). Rol başına ~10 öznitelik.

Metodolojik iki not:
- **Eleme sıralı olmalı.** Eşzamanlı testte `zil_payi` (Meshuggah %62 ride ile
  müzikal olarak doğrulanmış ölçüt) 0.234 ile elenecek görünüyordu. Artıklığını
  `parlaklik` ile paylaşıyordu — zil parlaktır — ve parlaklık zaten eleniyordu.
  Sıralı elemede parlaklık gidince zil_payi eşiğin üstüne döndü.
- **Bileşimsel sütunlar regresyondan çıkarılır.** tekme+trampet+zil = 1 olduğu
  için artık payları tanım gereği sıfır çıkıyordu; bu bulgu değil aritmetik.

`harmonik_pay` dört stem'de de ayakta kaldı (0.45–0.73). Önceki turda "n=8'de
parlaklıktan ayrılamıyor" diye karar ertelenmişti; n≈270'te ayrıldı ve gitarda
tam tersi çıktı — `parlaklik` elendi, distorsiyon ölçütü kaldı. Kararı ertelemek
doğru olmuş.

**stem_profili artık albums'a bağlı değil.** 108 aday albüm de profilleniyor
(`tur='aday'`). Öneri kartında "Nasıl çalıyorlar" satırı: adayın stem'ine en
yakın KÜTÜPHANE müzisyenleri, rol rol. Kredi grafiğinin söyleyemediği şey buydu.
Göç sırasında bir kez yarıda kalma yaşandı (yeni şemada olmayan elenmiş sütun
yüzünden INSERT patladı, 289 albümlük ölçüm görünmez oldu) — göç artık kendini
toparlıyor, `stem_profili_eski` duruyorsa kopyayı tamamlıyor.

**Yanlış alarm, düzeltildi.** Kredilerde 1289 kişi hem `discogs:NNN` hem
MusicBrainz UUID'siyle görünüyor. Kimlik ikilemesi gibi durdu ama profiller
`person_id`'ye değil `normalize_esleme(person_name)`'e göre gruplanıyor:
bölünen kimlik 0/4541. Tipografik kesme işareti de birleşiyor. Gerçekten ayrı
kalan yalnız takma ad / yazı sistemi farkı (神保彰 ↔ Akira Jimbo, Bob Siebenberg
↔ Bob C. Benberg); bunlar isimden çözülemez, MusicBrainz alias verisi gerekir.
Açık iş olarak duruyor.

## 2026-08-16 — Dinleyici profili ekranı ve grafikler

Kullanıcı isteği: "grafikler de ekleyebilirsin... veyahut dinleyici profilleri
ekleyebiliriz kütüphanene göre sen böyle birisin."

**Referans sorunu ve verilen karar.** "Sen şöyle birisin" bir karşılaştırma
gerektirir. Uydurma bir "ortalama dinleyici" normu ÜRETİLMEDİ — öyle bir veri
yok, üretmek dürüst olmazdı. Yerine iki gerçek çapa:
1. Bu kütüphanede ölçülmüş uçlar (`profil.CAPALAR`): Eminem 0.755 programlanmış
   beat, Meshuggah 0.62 ride ağırlığı, Annihilator 0.77 distorsiyon.
2. Kullanıcının kendi isimlendirdiği kümeler — "Kümelerinin ses imzası" ısı
   haritası. Kümeler kredi ve tür verisinden çıkmıştı; nasıl SESLENDİKLERİ ilk
   kez görünüyor.
Çapası olmayan eksende konum cümlesi kurulmuyor (`_capa_cumlesi` None döner).

**Sayının yanına sesi koymak.** Albüm başına TEK 30 sn klip ölçülüyor ve klip
atipik bir yere denk gelebiliyor — TOOL "Fear Inoculum" en TEMİZ ton çıktı
(0.993), büyük olasılıkla klip temiz arpej girişine düştü. Uç değerleri
gizlemek yerine yanlarına önizleme çalar konuldu: kullanıcı 30 saniyeyi dinleyip
ölçümün albümü temsil edip etmediğine kendi karar veriyor.

**Davul haritasındaki eğilim kısmen aritmetik.** Saçılımda tekme–zil arasında net
bir düşen eğilim var; paylar 1'e toplandığı için bunun bir kısmı yapısal. Başlıkta
yazılı: okunacak şey eğilim değil, ona göre nerede durulduğu ve dikey saçılım.

**Grafik okunabilirliği ölçülerek düzeltildi.** Isı haritasında eksenler yatayda
-35 derece ile denendi, Vega sekiz etiketin yarısını atıyordu; eksenler çevrildi
(eksen adları dikeyde, küme adları yatayda). Uygulama tarayıcıda açılıp
doğrulandı: 6 grafik, 19 önizleme çalar, 0 istisna.

**Test bir hata yakaladı.** `eksen_ozeti` eksik sütunda KeyError atıyordu — eski
bir veritabanı ya da kısmi ölçüm tüm profil ekranını çökertirdi. Sütun kontrolü
eklendi.

## 2026-08-16 — Üçüncü aday stratejisi: bilinçli uzaklık

Faz 2 planının eksik ayağı. Diğer iki strateji kütüphanenin bir adım yakınında
kalıyor (`kredi_sicramasi` zaten dinlenen müzisyenin başka işi, `sahne_komsulugu`
doğrudan komşu); kullanıcının "yeni müzikler keşfedemiyorum" sorununu asıl bu
kırmalı.

**Tanım:** kalabalık grafiğinde iki adım — eksen sanatçıları → 1. adım komşular
(köprüler) → 2. adım komşular. Havuzdan köprüler ve sahip olunanlar çıkarılır.
"Uzak" uydurulmuyor, sayılıyor: birinci adımda görünmemiş olmak.

**İKİ KEZ ÖLÇÜLDÜ, İKİ KEZ BAŞARISIZ OLDU.**

1. *Sıralama = köprü sayısı.* Sonuç doğrudan mainstream: Green Day, The
   Offspring ve en fenası Coldplay — Meshuggah/Slipknot/Gojira/Opeth kümesinde.
   Sebep yapısal: popüler sanatçıya çok köprü işaret eder, tam da popüler olduğu
   için. Köprü çeşitliliği keşif sinyali değil, popülerlik vekiliymiş.
2. *Eksen-özgüllüğü ÇARPAN olarak.* `köprü × skor × ln(1+eksen/df)`. Dokuz
   eksende eşik beşe çıktı, yalnız Bob Dylan elendi; Muse (df=3) ve The
   Offspring (df=4) listenin başında kaldı. Zayıf bir IDF, popülerlik vekiliyle
   çarpılan bir skoru çeviremiyor.

**Çalışan çözüm: özgüllük BİRİNCİL SIRALAMA ölçütü.** `(df artan, destek azalan)`
artı df ≥ eksen/3 olanların tamamen elenmesi. Ölçüm net: metal ekseninde df=1
adaylar Motörhead, Anthrax, Children of Bodom, Dark Tranquillity, Arch Enemy,
Soilwork; aynı eksende çarpımsal puanlamanın getirdikleri Green Day ve AC/DC idi.

Köprü sayısı ile özgüllük gerilimli — df=1 adayların neredeyse hepsi tek köprülü.
Müzikal sinyali taşıyan taraf özgüllük. Bu, `sahne_komsulugu`'ndaki kesişim ve
`kume_kadrosu`'ndaki lift ile aynı aile: popülerlik yanlılığı bu projede üçüncü
kez aynı yolla çözüldü ve üçünde de SIRALAMA ölçütü olarak, çarpan olarak değil.

**Sonuç dürüstçe: kütüphanenin niş olduğu eksende çok iyi, mainstream olduğu
eksende hâlâ zayıf.** "jazz işi" ekseni city pop / Japon AOR getirdi (Kaoru
Akimoto, Mariya Takeuchi, Miki Matsubara, Yumi Matsutoya) — kütüphanede Casiopea
ve 高中正義 olan biri için tam isabet. Metal ekseni melodik death metal getirdi.
Ama hip-hop ve pop eksenlerinde hâlâ Drake, Travis Scott, Maroon 5, U2 çıkıyor.
Bu bir kusur değil sınır: kalabalık grafiği mainstream bir eksenden iki adım
gidince yine mainstream'e varıyor, çünkü elinde başka bilgi yok. Ses uzaklığını
(stem profili) sıralamaya katmak bunu kırabilir — açık iş.

**Yan bulgu: canlı kayıt süzgeci.** MusicBrainz canlı kayıtları da
`primary-type=Album` döndürüyor; ayırt eden `secondary-types`. Süzülmediği için
öneri listesine bootleg konser kayıtları doluyordu (The Killers için ilk üç
adayın ikisi "2004-11-12: Manchester" gibi tarih başlıklıydı; Rage Against the
Machine için "Live & Rare"). `gercek_albumler()` ortak süzgeci eklendi — hata
`sahne_komsulugu`'nda da vardı, ikisi birden düzeldi.

## 2026-08-17 — Ses uzaklığı: kalabalık grafiğinin göremediği boyut

`bilincli_uzaklik`'in raporlanan sınırıydı: kütüphanenin niş olduğu eksende iyi,
mainstream olduğu eksende zayıf. Sebep, kalabalık grafiğinin elinde "bu ikisi
kulağa farklı geliyor" bilgisinin OLMAMASI. O bilgi `stem_profili`'nde var.

`python/discover/ses_uzakligi.py`: adayın ayrılmış stem'leriyle eksenin ses
merkezi arasındaki standartlaştırılmış mesafe.

**Ölçek kütüphane sigması, aday havuzu değil.** Aday havuzuyla ölçeklenirse birim
o gün hangi adayların üretildiğine göre değişir ve iki çalışma kıyaslanamaz.

**Eksik boyut medyanla DOLDURULMUYOR.** Doldurmak enstrümantal bir albüme
"vokali ortalama" demek olurdu. Mesafe yalnız iki tarafta da ölçülmüş
boyutlardan hesaplanıyor, kaç boyuttan çıktığı da dönüyor.

**Kök ortalama kare, ham Öklid değil.** Ham Öklid'de dört stem'i ölçülmüş aday,
yalnız davulu ölçülmüş adaydan otomatik "daha uzak" çıkardı — mesafe boyut
sayısıyla büyür. Normalize edilince farklı kapsamalı adaylar kıyaslanabiliyor.

**Doğrulandı — kütüphanenin kendi içinde ayırıyor.** Metal ekseni (Küme 2) için
uzaklık medyanları: kendi üyeleri 0.76, rock kümeleri 0.89–1.01, jazz 1.10,
hip-hop 1.31, en uzak Küme 3 1.38. Jazz ekseninde ikinci sırada «rush» (prog
rock) çıkıyor — füzyona gerçekten komşu. Ayrım +0.34 / +0.30 sigma.

**Her eksende işe yaramıyor.** «istemiyen» ekseninde kendi üyeleri 0.98, diğerleri
1.01 — fark 0.03, yani ayrım yok. Heterojen bir kümenin ses merkezi anlamlı
değil. Arayüz tabanı gösteriyor, kullanıcı ölçütün o eksende işe yarayıp
yaramadığını kendisi görebiliyor.

Sıralamaya ÜRETİM sırasında giremiyor: uzaklık ancak aday profillendikten sonra
bilinebiliyor. Arayüzde sonradan uygulanan bir sıralama/etiket olarak duruyor.

## 2026-08-17 — İki yazma hatası

**1. Yeniden üretim önizlemeleri siliyordu.** `adaylari_yaz` `INSERT OR REPLACE`
kullanıyordu; satırın TAMAMINI değiştiriyor ve `onizleme_url` sütun listesinde
olmadığı için NULL'a çekiyordu. Ölçüldü: bir yeniden üretimden sonra 253 satırın
253'ünde önizleme silinmişti. `ON CONFLICT ... DO UPDATE SET` ile yalnız üretimin
sahibi olduğu sütunlar güncelleniyor — `profil_yaz`daki ayrımın aynısı.

**2. Bayat adaylar ortada kalıyordu.** Canlı kayıt süzgeci eklendikten sonra
"Rage Against the Machine — Live & Rare" listede durmaya devam etti: kullanıcı
düzeltilmiş bir sistemin düzeltilmemiş çıktısını görüyordu. `bayat_adaylari_temizle`
bu turda üretilmeyen eski satırları siliyor — ama KARAR VERİLENLERİ değil,
beğenilen bir albümün kaydını kaybetmek geri bildirim geçmişini boşa çıkarırdı.
Mevcut veritabanında 8 satır silindi (canlı kayıt, DJ mix, "Chopped Not Slopped"
remiks, Nirvana bootleg'leri), geri bildirimli 3 satır korundu.

## 2026-08-17 — Geri bildirim döngüsü: üç karar, İKİ ayrı eksen

Faz 3'ün son yazılmamış parçası. En kolay hata üç kararı tek bir "iyi–kötü"
ekseninde toplamak olurdu; oysa «zaten biliyorum» bambaşka bir şey söylüyor:

    beğendim         → zevk tuttu   ✓   keşif oldu ✓
    tutmadı          → zevk tutmadı ✗   keşif oldu ✓  (yeni bir şeydi)
    zaten biliyorum  → zevk hakkında BİLGİ YOK     ✗  keşif OLMADI

İki ayrı oran hesaplanıyor: zevk isabeti «zaten biliyorum»u PAYDAYA ALMAZ,
keşif oranı alır. Bir strateji zevkte mükemmel olup keşifte tamamen başarısız
olabilir ve projenin çıkış noktası göz önüne alınınca ikincisi daha ağır bir
başarısızlık.

**İlk ölçüm bunu hemen gösterdi.** `sahne_komsulugu`: zevk isabeti 2/2 (%100)
ama keşif oranı %20 (Wilson %90: %7–%46). On karardan sekizi «zaten biliyorum»,
çoğu Nirvana. Yani kullanıcının kesin seveceği ama zaten bildiği albümleri
buluyor. `kredi_sicramasi` tersi: keşif 3/3 ama zevk 1/3.

**Küçük örneklem: Wilson skor aralığı.** Ham oran bu boyutta yanıltıcı — 1/1 =
%100 ile 80/80 = %100 aynı sayı değil. Normal yaklaşım p=0 ya da p=1'de
genişliği sıfır veriyor, yani tek gözlemde kesinlik iddia ediyor. Arayüz tek
sayı değil aralık gösteriyor.

**Kendi tuzağıma düştüm ve test yakaladı.** Cümle üretimi yalnız
`kesif_ust < 0.75` arıyordu; tek kararlık `bilincli_uzaklik` (n=1, üst sınır
0.73) on kararlık `sahne_komsulugu` ile AYNI alarmı aldı — bu modülün baştan
kaçınmak için yazıldığı hatanın ta kendisi. `ASGARI_N = 4` eklendi.

**Geri bildirimin işe yaradığı yer.** "Eksen ağırlıklarını güncelle" demedik —
kullanıcı ekseni zaten kendi seçiyor, bulanık bir çarpan dürüst olmazdı. Somut
kullanım: bir sanatçıyı «zaten biliyorum» dediysen o sanatçının DİĞER albümleri
de büyük olasılıkla biliniyordur. Öneri listesi onları geri plana atıyor —
ELEMİYOR, çünkü Nirvana'yı bilip «Bleach»i duymamış olabilirsin. Doğrulandı:
grunge ekseninde 4 aday sona alındı ve listenin başı Radiohead oldu.

## 2026-08-17 — Görsel dil tek yerde toplandı

Uygulama dokuz sekmeye büyürken her sekme kendi biçimini üretmişti. `app/tema.py`
ve `.streamlit/config.toml` bunu topluyor.

**Başlık Faz 1'den kalmaydı.** "Ayna — kendi kümelerini isimlendir" uygulamanın
ilk halini anlatıyordu; artık aday üretiyor, icra profili ölçüyor, geri
bildirimden öğreniyor. Yeni başlık ne yaptığını söylüyor ve altında boru
hattının beslendiği aşamalar sayaç olarak duruyor — uygulama sessizce eksik
veriyle çalışabildiği için (stem yoksa icra ekranı boş) bunu sekmeye girip
keşfetmek yerine üstte görmek dürüst.

**Renk seçimi keyfi değil.** Sıralı ölçüler (uzaklık, yayılım) tek renk üzerinden
koyudan açığa; iki yönlü ölçüler (medyandan SAPMA) sıcak–soğuk, çünkü orada
sıfırın iki yanı farklı anlam taşıyor. Strateji rozetlerinin rengi de stratejinin
ne yaptığına bağlı: kadrondan (sıcak) → 1 adım (ara) → 2 adım (soğuk/uzak).

**Kategorik palet elle seçildi.** Altair'in varsayılanı koyu zeminde iki maviyi
yan yana koyuyor ve 12 kümeli bir saçılımda kümeler ayırt edilemiyordu.

**Üç somut kusur ölçülüp düzeltildi:**
- Üst sayaçlar başlığın yanına konunca sayfanın %40'ına sıkışıp etiketler
  "3.." diye kırpılıyordu → tam genişliğe alındı.
- Ham `snake_case` sütun adları arayüze sızıyordu (`bu_rolde_album`, `rol_payi`,
  `sanatcilar`) → `tema.SUTUN_ADLARI` tek sözlükte topladı.
- `from app import tema` dairesel import veriyordu: Streamlit betiğin klasörünü
  de sys.path'e ekliyor, `app` adı hem paketi hem çalışmakta olan modülü
  işaret ediyor → düz modül adıyla alındı.

**`@st.cache_data` içinde `st.metric` çağırmak yanlış.** Önbellek dönüş değerini
saklar, çizimi değil; ikinci çalıştırmada ekrana hiçbir şey basılmaz. Veri
çekme (`_boru_hatti_sayilari`) ve çizim (`_ust_ozet`) ayrıldı.

## 2026-08-17 — Alias birleştirme: aynı kişi, farklı ad

Öneri listesinde görünen kusur: bir aday için "en yakın davulcular" listesinde
aynı kişi iki kez, iki farklı puanla çıkıyordu (神保彰 +0.887, Akira Jimbo
+0.769). Profilleri bölünmüş, her biri albümlerinin yarısından hesaplanmıştı.

`normalize_esleme` bu sınıfı çözemez — ortak token yok. Kaynak MusicBrainz
alias verisi, ama ham alias listesini almak tehlikeli: geniş, bazen grup
adlarını içeriyor. İki kısıt kondu: (1) yalnız iki tarafı da kredilerde var
olan adlar birleşir, (2) yalnız `type=Person`.

**Sonuç: 65 birleşme, hepsi doğrulanabilir.** `bob c benberg → bob siebenberg`,
`edward van halen → eddie van halen`, `joe duplantier → joseph duplantier`
(metal kümesinin kadrosunda!), `lerxst → alex lifeson`, `133 → craig jones`
(Slipknot üye numarası), `marshall mathers → eminem`, `clown → shawn crahan`.

**Kendi eşiğim, çözmeye çalıştığı sorunu gizliyordu.** İlk sürümde hedef küme
"enstrüman rolünde ≥2 albümde geçen MB kimlikli kişiler" idi (262 kişi, ~4 dk).
Başlangıç örneğim 神保彰 bu kümeye GİRMEDİ: MusicBrainz kimliğiyle tek albümde
geçiyor. Oysa bölünmenin tanımı gereği kişinin albümleri ikiye ayrılıyor ve her
yarı eşiğin altında kalabiliyor. Eşik 1'e indirildi (1065 kişi, ~18 dk).

Okuma tarafı İKİ yerde: `muzisyen._anahtar` ve `icra_profili.muzisyen_profilleri`.
Biri birleştirip diğeri birleştirmezse kişi arayüzde görünür ama icra profili
"yok" çıkar — testle sabitlendi.

**Kusur düzeldi, ölçüldü.** Aerosmith «Get Your Wings» için en yakın davulcular
listesi ÖNCE: Neil Peart +0.890, 神保彰 +0.887, Akira Jimbo +0.769 (aynı kişi
iki kez, bölünmüş profillerle). SONRA: Neil Peart +0.894, Michael Derosier
+0.880, Akira Jimbo +0.858 — tek satır, üç klipten hesaplanmış profille ve
daha yüksek benzerlikle.

## 2026-08-18 — Streamlit bırakıldı: Starlette + Jinja2 + elle SVG

Kullanıcı: "streamlit çok amatör duruyor... gerekirse streamliti bırakıp başka
bir yapıya geç."

**Gerekçe biçimsel değildi.** Üç somut sorun:
1. Her etkileşim tüm betiği yeniden çalıştırıyor. Bir aday için 👍'ye basınca
   sayfa baştan kuruluyor ve ÇALAN 30 SANİYELİK ÖNİZLEME KESİLİYORDU — oysa bu
   uygulamanın çekirdek eylemi "dinle ve karar ver".
2. Durum URL'de yok: bir eksene bağlantı verilemiyor, geri tuşu çalışmıyor,
   yenileyince seçim kayboluyor.
3. Görünüm ancak Streamlit'in CSS'ini geri döndürerek denetlenebiliyordu;
   `app/tema.py` giderek Streamlit'e karşı yazılmış bir yama listesine dönüştü.

**Seçilen yığın: Starlette + Jinja2 + uvicorn. YENİ BAĞIMLILIK YOK** — üçü de
zaten kuruluydu, Streamlit'in kendi bağımlılıklarıydı. K8 (tek dil) ve K2 (0 TL)
korunuyor. FastAPI bile eklenmedi; Starlette tek başına yetiyor.

**Grafikler elle SVG** (`web/grafik.py`). Üç seçenek tartıldı: Vega-Lite+JS
(~350 KB ve kendi tipografi varsayımları — Streamlit'te bastırmak için verilen
savaşın aynısı), sunucuda PNG (yeni bağımlılık, yakınlaştırınca bulanık), elle
SVG (bağımlılık sıfır, her ölçekte keskin, `<title>` ile ipucu bedava). Çizilen
dört tür de basit geometri: yatay çubuk, saçılım, ısı haritası, aralık.

**Hesap katmanı HİÇ DEĞİŞMEDİ.** `python/` altındaki modüller zaten DataFrame
döndüren saf fonksiyonlardı; taşıma tamamen görüntü katmanıydı. Bu, katmanları
ayrı tutmanın somut getirisi.

**Kazanılan:** karar verirken ses kesilmiyor (doğrulandı: `fetch` ile kaydediliyor,
`<audio>` elemanı yerinde kalıyor, sayfa yenilenmiyor), aynı düğmeye ikinci kez
basmak kararı geri alıyor, her ekranın kendi URL'si var, ve **görüntü katmanı
artık test edilebilir** — Starlette test istemcisi sunucuyu ayağa kaldırmadan
istek atabiliyor (`tests/test_web.py`). Streamlit'te bunun karşılığı yoktu.

**Yol boyunca üç hata:**
- Starlette 1.3 imzası `TemplateResponse(request, ad, bağlam)`; eski çağrı
  şablon adı yerine sözlük alıp "cannot use 'tuple' as a dict key" gibi
  anlaşılmaz bir hatayla düşüyordu.
- `kendi.get(x) == kendi.get(x)` NaN kontrolü DEĞİL: eksik sütunda ikisi de
  None döner ve `None == None` doğrudur.
- `width:100%` + `height:auto` görünüm kutusunun oranını koruduğu için geniş
  kolonda 720×420'lik saçılım 1094×638'e şişiyordu; `max-height` ile sınırlandı.

`app/` ve `.streamlit/` kaldırıldı. Özellik denkliği sağlandı — MusicBrainz
elle eşleştirme ekranı da taşındı (55 albüm onu bekliyor).

## 2026-08-18 — Çalma listesi katmanı: kullanıcı kaydı olmadan ortak filtreleme

Kullanıcı önerileri beğenmiyordu ve yönü kendisi verdi: "interneti kullan,
bolca şarkı bul, dinleyici tipi bul, playlist bul."

**Teşhis — ölçülen dört sebep:**
1. `plays` boş. Sistem neye SAHİP olduğunu biliyor, neyi SEVDİĞİNİ bilmiyor;
   302 albüm eşit ağırlıkta.
2. Aday havuzu 116 sanatçı — kütüphanedeki 149'un altında.
3. ListenBrainz `similar-artists` sanatçı düzeyinde ve popülerliğe yanlı;
   `sahne_komsulugu` kararlarının %80'i «zaten biliyorum» aldı.
4. 12 küme × 302 albüm = küme başına ~25; zevk tarifi değil kaba bölme.

**Netflix düzeltmesi.** Kullanıcı 70 bin kategoriyi kümelemeyle bulunmuş
sanıyordu. Değil: insan etiketçiler filmleri onlarca boyutta etiketledi,
kategoriler o etiketlerin KOMBİNASYONU. Bu bizim lehimize — albüm başına
ölçtüğümüz eksenler (ızgara entropisi, zil/tekme, harmonik pay, perde aralığı)
zaten aynı türden bir etiket kümesi. Açık iş olarak duruyor.

**Yapılan: çalma listesi hasadı** (`python/discover/calma_listesi.py`).
Kaynak Deezer'ın anahtarsız genel API'si — belgelenmiş uçlar, Reddit/RYM'de
reddedilen "onaysız uç nokta" kategorisine girmiyor (K2 korunuyor).

Sonuç: **482 liste, 45.899 parça, 10.360 ayrı sanatçı.** Aday havuzu 116'dan
10.360'a çıktı. 358 tek-sanatçılık derleme elendi.

**İki tuzak ölçülerek çözüldü:**

1. *Tek sanatçılık listeler.* "meshuggah" aramasının ilk sonucu «100%
   Meshuggah», 50 parçanın 50'si aynı gruptan — birliktelik sinyali sıfır ama
   en alâkalı sonuç olduğu için hep başa geliyor. Bir sanatçı listenin
   yarısından fazlasını kaplıyorsa liste atılıyor.

2. *Popülerlik.* İlk 22 listelik örneklemde ham birliktelik **Van Halen ↔
   Madonna, Haddaway, KC & the Sunshine Band** verdi — bunlar 80'ler PARTİ
   listeleri, sinyal "müzikal benzerlik" değil "ikisi de 80'ler". Çözüm PMI
   (bu projede popülerlik yanlılığının dördüncü kez aynı aileden bir ölçütle
   çözülüşü: kesişim, lift, eksen-özgüllüğü, şimdi PMI).

**482 listede PMI müzikal olarak doğru çıkıyor:** The Ocean ↔ Pineapple Thief /
Devin Townsend / Klone / Caligula's Horse (modern prog metal), Emerson Lake
Palmer ↔ Gentle Giant, Vega ↔ TNK / Dört x Dört (Türkçe rock), King Gizzard ↔
Psychedelic Porn Crumpets, Mushroomhead ↔ Coal Chamber / Ill Niño / Mudvayne,
Adam Nitti ↔ Nathan East (iki füzyon basçısı).

**Yeni strateji PARÇA düzeyinde.** Diğer üçü albüm öneriyor ve önizlemesini
sonradan arıyor; bu parça öneriyor ve önizlemesi hasattan hazır geliyor.
277 parça adayı, 106 yeni sanatçı, hepsi dinlenebilir. Metal ekseninde
Car Bomb / Between the Buried and Me / Pain of Salvation, jazz ekseninde
Spyro Gyra / Nathan East / Alain Caron.

**Yan bulgu — "dinleyici tipi" sinyali liste BAŞLIKLARINDA.** «GYMeshuggah»,
«CHUG», «chill», «instrumental», «fusion», «doom», «soundtrack», «jam»:
kalabalığın kendi kelime dağarcığı. Saklanıyor, çok boyutlu etiketlemenin
kaynağı olacak.

## 2026-08-18 — Öneri kartı sanatçı düzeyinde

Ölçüldü: aday listesinde sanatçı başına ~2,2 albüm ve skora göre sıralama
aynı sanatçının albümlerini arka arkaya diziyordu — bir eksende ilk ON sıra ÜÇ
sanatçıdan ibaretti (RATM ×4, NIN ×4, Nirvana ×2). Kullanıcı on kart kaydırıp
üç fikir görüyordu.

Gerekçe zaten sanatçı düzeyinde ("bunu dinleyenler şunu da dinliyor"); albüm
düzeyinde tekrarlamak bilgi eklemiyordu. Artık bir sanatçı = bir kart,
albümleri/şarkıları kartın içinde ızgarada. Karar da sanatçı düzeyinde —
«zaten biliyorum» zaten grup hakkında bir cümle; veritabanında yine albüm
başına satır duruyor, tek istekte hepsi yazılıyor.

Ayrıca `adaylar.onizleme_parca` eklendi: hangi şarkının çaldığı yazılı olmadan
kart içindeki liste okunmuyordu.

## 2026-08-18 — Önizleme yanlış albümün klibini getiriyordu

Arayüzde görüldü: Mariya Takeuchi'nin üç ayrı albümü (*Beginning* 1978,
*University Street* 1979, *Love Songs* 1980) aynı şarkıyı gösteriyordu —
«Plastic Love», ki 1984 *Variety* albümünden. Üçünün ses uzaklığı da aynıydı
(0.90), yani üçü de aynı klipten ölçülmüştü.

Kök neden: `onizleme_bul` SANATÇIYI doğruluyor (`_uyuyor_mu`) ama ALBÜMÜ
doğrulamıyordu. Zayıf albüm eşleşmesinde arama, sanatçının hit şarkısına
düşüyor. Ölçüldü: 6 grup, 13 aday etkilenmiş (RATM, Smashing Pumpkins,
Tatsuro Yamashita, Junko Ohashi, Geddy Lee dahil).

**Bedeli sadece yanlış şarkı çalmak değildi:** aday albümün stem ölçümü o
klipten yapılıyor, yani `ses_uzakligi` de yanlış albümü anlatıyordu. 49 zehirli
stem ölçümü silindi.

`_album_uyuyor_mu` eklendi. Aşırı katı olmamak için varyantlar kabul ediliyor
(«Gish» ↔ «Gish (Remastered)», «Use Your Illusion I» ↔ «Use Your Illusion 1»)
ama farklı albüm reddediliyor. Doğrulanamıyorsa önizleme YOK sayılıyor —
yanlışını göstermekten iyi.

Bedel kapsamada: albüm adaylarında %90'dan %88'e. Parça adayları (çalma listesi
hasadı) %100 — onların klibi zaten parçanın kendisi, eşleştirme sorunu yok.

## 2026-08-18 — Sözlük ve çok boyutlu etiketleme

**Sözlük** (`python/sozluk.py`, `/sozluk`). 28 terim; her biri dört parça
taşıyor: bir cümlelik tanım, nasıl ölçüldüğü, BU KÜTÜPHANEDE ölçülmüş çapalar
(TOOL zil 0.17 · Meshuggah 0.62 gibi) ve varsa ölçütün bilinen sınırı. Çapalar
gerçek ölçüm; uydurma referans yok (K13). Sınırlar gizlenmiyor — ör. ızgara
entropisinin işini kuyrukta yaptığı, `enerji_payi`nın icra değil prodüksiyon
anlattığı, ses uzaklığının heterojen eksende işe yaramadığı yazılı.

**Etiketleme** (`python/etiket.py`, `/etiketler`). Netflix modeli doğru
anlaşılmış hâliyle: ~76 bin kategori kümelemeyle BULUNMADI, insan etiketlerinin
KOMBİNASYONUYDU. Üç eksen MTG-Jamendo'nun yapısını izliyor (o veri kümesi 195
etiketi tür/enstrüman/ruh-tema diye ayırıyor):

    tür        MusicBrainz etiketleri + dönem + ülke
    enstrüman  ayrılmış stem ölçümleri
    doku       ton, dinamik, tempo

**Eşikler veriden geliyor, elle yazılmıyor.** Bir albüm bir eksende etiket
ancak KUYRUKTAYSA alıyor (üst/alt %20). "Zil ağırlıklı" demek ancak
kütüphanenin geri kalanına göre anlamlı; sabit eşik (örn. > 0.5) başka bir
kütüphanede saçmalardı. Ortadaki albümler etiket ALMIYOR — her albüme her
etiketi yapıştırmak etiketi bilgisizleştirirdi.

Sonuç: 302 albüme 3.527 etiket, 237 ayrı etiket, 60 tarif. Örnekler:
«ağır, yoğun davullu rock» (13 albüm), «geniş dinamik, programlanmış ritimli
rock» (10), «tok, kalın vokallı electronic» (10).

**İki dilbilgisi hatası, ikisini de test yakaladı:**
- Düz birleştirme "davullı", "söyleyişlı", "ritimlı" üretiyordu → ünlü uyumu
  (`_lu`).
- Her onyıla `'ler` ekleniyordu; Türkçede değişiyor — 1990'**lar** (doksanlar),
  1980'**ler** (seksenler), 1960'**lar** (altmışlar).

## 2026-08-18 — Veri kümesi araştırması

Kullanıcı üç bağlantı verdi (FMA, MSD, MTG-Jamendo) + The Atlantic'in AI eğitim
veri kümeleri yazısı.

**Etik not.** Atlantic yazısı FMA içeriğinin ticari AI müzik modellerini
eğitmekte, sanatçılara sorulmadan kullanılmasıyla ilgili. Bizim kullanımımız
farklı kategori — üretken model eğitmiyoruz — ama ses indirilmiyor ve
dağıtılmıyor; yalnız CC BY 4.0 metadata/öznitelik kullanılacaksa kullanılıyor.

**Değerlendirme:**
- **MTG-Jamendo**: 55.525 parça, 195 etiket (87 tür / 40 enstrüman / 56
  ruh-tema). Sesi 508 GB, GEREKMİYOR. Alınan şey ÜÇ EKSENLİ YAPI — etiketleme
  bu modele göre kuruldu.
- **FMA**: `fma_metadata.zip` yalnız 342 MB ve içinde 106.574 parçanın librosa
  öznitelikleri + 161 türlük hiyerarşi var, sesi gerekmeden. Bu, kendi 30 sn
  kliplerimizden aynı öznitelikleri hesaplayıp tür sınıflandırıcısı eğitmeyi
  mümkün kılar — MusicBrainz etiketi olmayan adayları da etiketleyebilmek için.
  AÇIK İŞ.
- **MSD**: asıl değeri Taste Profile (ortak filtreleme) ama MSD↔MusicBrainz
  eşleştirmesi zahmetli ve kullanıcı dinleme geçmişini sonraya bıraktı.
  ERTELENDİ.

## 2026-08-18 — Bağlam etiketleri ve adayların etiketlenmesi

Etiketler kütüphane albümlerinde vardı ama ADAYLARDA yoktu — oysa etiketin asıl
işe yarayacağı yer öneri kartı.

**1. Bağlam etiketleri («dinleyici tipi»).** Çalma listesi başlıkları kalabalığın
müziği hangi bağlama koyduğunu söylüyor: «Evening Chill», «GYMeshuggah»,
«Calm jazz for work», «Dimanche Matin». Kredi grafiği de tür etiketi de bunu
söyleyemiyor.

Sözlük KONTROLLÜ, serbest kelime toplanmıyor. Başlıklarda sanatçı adları
(«GOJIRA DEEZER», «Ritchie Blackmore»), kişisel notlar («new staff», «Jesse
john's») ve coğrafya («Top Croatia») var. Sözlük MTG-Jamendo'nun 56 ruh/tema
etiketinden türetildi, çok dilli varyantlarıyla (relax/chill/douceur/sakin).

**Eşik kararı ölçülerek verildi.** İki listede geçme şartı kapsamayı öldürüyordu:
kütüphanenin 147 sanatçısından yalnız 18'i etiket alıyordu (eşik 1'de 79).
Sebep, liste başlıklarının yalnız %17'sinin sözlükten terim içermesi. Çözüm bu
projede tekrarlayan çözüm — otomatik elemek yerine KANITI GÖSTERMEK: etiket kaç
listeden geldiğini taşıyor, bir listeden gelen bir kişinin kararı, beşten gelen
bir örüntü.

**2. Adayların ölçüm etiketleri.** `aday_olcum_etiketleri` adayın kendi
stem'lerinden etiket üretiyor. Eşikler KÜTÜPHANEDEN, aday havuzundan değil:
etiketin anlamı "senin kütüphanene göre zil ağırlıklı" olmalı. Aday havuzuna
göre ölçeklenirse etiket o gün hangi adayların üretildiğine bağlı hale gelir —
`ses_uzakligi`'ndaki ölçek kararının aynısı. Testle sabitlendi.

**Kartta iki renk.** Gri = adayın kendi ölçümünden (sesin kendisi), mavi ◑ =
çalma listesi bağlamından (insanların onu nereye koyduğu). İki kaynak farklı
şeyler söylüyor, renkle ayrılıyor. Bağlam etiketine tıklayınca aynı etiketli
her şey geliyor. İpucu etiketin ne demek olduğunu yazıyor — «ayak yüklü davul:
bas davul mikste öne çıkıyor».

Sonuç: 176 aday albümde ölçüm etiketi, 3.119 sanatçıda bağlam etiketi.

## 2026-08-18 — Etiketleme: iki başarısız yol, bir çalışan yol

Kullanıcı "Netflix seviyesinde, hatta bugünün teknolojisiyle daha iyisi" istedi
ve veri kümeleri önerdi (FMA, MSD, MTG-Jamendo). Üç yöntem denendi.

### 1. Sıfır-atışlı CLAP etiketleme — YETMEDİ

CLAP sesi ve metni aynı uzaya gömüyor; etiketi doğal dille yazıp eğitimsiz
sınıflandırma yapılabiliyor. Kurulumda iki tuzak aşıldı:
- `laion/larger_clap_music` transformers 5.15'te BOZUK: ses kulesi girdiden
  bağımsız neredeyse sabit gömü veriyor (beyaz gürültü ↔ saf sinüs kosinüs
  0.98), dört etiket de tam 0.25 alıyor. `laion/clap-htsat-unfused` doğru.
- 22.05 kHz sesi 48 kHz diye vermek modele yanlış perde/tempo gösteriyor;
  o durumda her klip "hip hop" çıkıyordu.

Düzeltilince küçük örneklemde doğru göründü (Meshuggah → death metal 0.65,
Opeth → doom 0.68, Eminem → hip hop). Ama TÜM kütüphanede çöktü: TOOL →
"anadolu" 0.96, Eminem → "türk rock" 1.0.

Sebep ölçüldü — İSTEM YANLILIĞI. "anadolu" istemi tüm kütüphanede ortalama
+0.506, "türk rock" +0.505 alıyor; "ambient" +0.091. Bu istemler her şeye
yapışıyor. İstem başına standartlaştırma bazılarını düzeltti (Casiopea:
hard rock → funk) ama başkalarını bozdu (TOOL → klasik). Altıda üç.

### 2. FMA ile denetimli tür sınıflandırıcı — AKTARILAMADI

`fma_metadata.zip` (342 MB, ses gerekmiyor) 106.574 parçanın 518 librosa
özniteliğini ve tür etiketlerini taşıyor. Öznitelikler birebir aynı düzende
yeniden hesaplandı, sınıflandırıcı SANATÇIYA göre bölünmüş testte eğitildi
(rastgele bölme aynı sanatçıyı iki tarafa koyup doğruluğu şişirirdi).

FMA'nın kendi testinde: **doğruluk 0.677, makro F1 0.521** (9 sınıf, şans
0.11). Rock 0.80, Electronic 0.72, Hip-Hop 0.65.

Bizim kliplerimizde ÇÖKTÜ: her şey "Rock" ya da "Experimental". Eminem → Rock,
Casiopea → Rock, Meshuggah → Experimental.

Teşhis iki aşamalı yapıldı. Önce öznitelik uzayı kıyaslandı: 518 sütunun
25'inde |z|>3 sapma vardı ve en sapanlar `spectral_rolloff max` (bizim 4.2 kHz,
FMA 9.4 kHz — TAM YARISI) ve `spectral_bandwidth max`. Sebep bizim erken bir
kararımızdı: stem önbelleği disk tasarrufu için 22.05 kHz, yani Nyquist 11 kHz,
yani tizde hiçbir şey yok. Yukarı örnekleme kaybı geri getirmiyor.

Özgün önizleme 44.1 kHz'te indirilip kullanıldı (ayrıca stem TOPLAMI özgün miks
değil — Demucs artığı spektrumu değiştiriyor). Sapma 25'ten 14'e düştü ama
tahminler düzelmedi. Kalan sebep ALAN KAYMASI: FMA açık lisanslı amatör/bağımsız
müzik, ticari metal ve hip-hop prodüksiyonu onun sınıflarına benzemiyor.

### 3. CLAP BENZERLİK uzayı — ÇALIŞIYOR, ve en iyi sonuç

Aynı gömüler metne eşlemede değil, ALAN İÇİ benzerlikte kullanılınca çok iyi
çalışıyor — orada ne istem yanlılığı var ne alan kayması.

Kütüphane içi komşuluk: Meshuggah → Gojira/The Ocean · Casiopea → Scott
Henderson/Animals As Leaders · Opeth → Dream Theater · Slipknot → Mushroomhead ·
Eminem → Kendrick Lamar.

**Bir düzeltme gerekti: hubness.** Ham kosinüste bir albüm HER ŞEYE en yakın
çıkıyordu («Foo Fighters — Today's Song», beş adayın dördünde) ve skorlar
0.92–0.98'e sıkışmıştı. Gömü uzaylarının bilinen olgusu. Adayın tüm kütüphaneye
ortalama benzerliği çıkarıldı — bu projede popülerlik/hub yanlılığının BEŞİNCİ
kez aynı aileden bir ölçütle çözülüşü (kesişim, lift, eksen-özgüllüğü, PMI,
şimdi hubness).

Düzeltmeden sonra: metal ekseni → Arch Enemy (← Meshuggah), Children of Bodom
(← Meshuggah), Megadeth (← Annihilator). Jazz ekseni → Brad Mehldau
(← Casiopea), Minoru Mukaiya (← Mezzoforte; Mukaiya Casiopea'nın klavyecisi).
Küme 6 → Radiohead «Kid A» (← Joji), Bonobo (← Joji).

Beşinci strateji `ses_benzerligi` olarak eklendi. Projenin baştan beri eksik
parçasıydı: kredi grafiği "kim çalmış", kalabalık "kim dinliyor" diyordu; bu
"kulağa nasıl geliyor" diyor. Gerekçe kendiliğinden doğrulanabilir — hangi
albüme benzediği yazılı, kullanıcı ikisini arka arkaya dinleyebiliyor.

### Arayüz sadeleştirmesi

Dokuz düz menü öğesi üç öbeğe ayrıldı (Keşfet / Kütüphanen / Bakım). Öneriler
sayfasında dört filtre grubu ikiye indi: Eksen ve "Nereden" görünür, geri
kalanı katlanmış ⚙ ayarlar'da. Strateji çoklu-onay yerine tek seçim ve
okunur adlarla ("kadrondaki müzisyenler", "1 adım — komşuların"). Boru hattı
sayaçları katlanabilir oldu.

## 2026-08-18 — Ses kümeleri: türü etiketten değil sesten keşfetmek

Kullanıcı çerçevemi düzeltti: **"sahip olduğumu seviyorum, bu yüzden
kümeliyoruz. j-fusion sahibim, rock sahibim, grunge sahibim. ve seviyorum...
j-fusion önerisi istediğimde elimde olmayan bir öneri gelsin. bu kadar basit.
biz de müzik genrelerine takılı kalmayalım, gerekirse tüm müzikleri analiz edip
yeni genreler keşfedelim."**

Bu düzeltme önemli ve kabul edildi. Ben `plays` tablosunun boş olmasını temel
bir eksik sayıyordum; oysa kütüphane KÜRASYONLA kurulmuş — 302 albümün her biri
zaten bir "evet". Sahiplik tercih sinyalidir. `plays` bir zenginleştirme, ön
koşul değil. (K7'nin "en çok dinlediğin %10'da" şablonu bu yüzden zorunlu
değil, opsiyonel.)

**Yapılan: CLAP gömüsünde kümeleme** (`python/ses_kume.py`). Hiçbir tür etiketi,
kredi ya da metadata kullanılmıyor — yalnız sesin kendisi.

Boyut indirgeme şart çıktı: 512 boyutta siluet 0.10'da takılıyor (mesafe
yoğunlaşması — K3'teki FCM gerekçesinin aynısı), PCA 16 boyutta 0.168.

**Bulunanlar anlamlı ve mevcut kümelemeden FARKLI.** Uyum ARI 0.073, yani
neredeyse ilgisiz — çelişki değil, iki ayrı bakış: `memberships` "kim çalmış,
nasıl etiketlenmiş", `ses_kumesi` "kulağa nasıl geliyor".

    Küme 11  Masayoshi Takanaka · Casiopea · Plini      ← kullanıcının j-fusion'ı
    Küme 5   Kendrick Lamar · Eminem · Madvillain
    Küme 0   Naniwa Express · Steve Vai · Jam Track Central
    Küme 8   Animals As Leaders · Led Zeppelin · Gergo Borlai

Küme adı UYDURULMUYOR: merkeze en yakın üç sanatçıyla anlatılıyor. Etiket
icat etmek yerine "Casiopea · Takanaka · Plini gibi" demek hem doğrulanabilir
hem kullanıcının kendi adını vermesine açık (K4 gerekçesi).

**Sonuç — kullanıcının tam olarak istediği şey.** Küme 11 seçilince gelenler:
Dizzy Gillespie, Antônio Carlos Jobim, Azymuth, Brad Mehldau, The Blackbyrds,
Booker T. & the M.G.'s, Bonobo, Miki Matsubara. Hiçbiri kütüphanede yok,
hepsi o sesin komşusu, ve her biri "senin şu albümüne benziyor" diye
gerekçeli.

**Havuz büyütüldü.** CLAP benzerliği en iyi yöntemdi ama 469 klipte arıyordu.
Çalma listesi hasadından 45.899 parça kimliği çıkarıldı — TEK API ÇAĞRISI
YAPILMADAN, yerel önbellekten.

Yol boyunca bir şey bulundu: **Deezer önizleme URL'leri kısa ömürlü imzalı.**
Ölçüldü — hasattan saatler sonra 10 URL'nin 10'u da 403 döndü. Kalıcı olan
parça kimliği; taze URL gömme anında `track/{id}` ile alınıyor. Bu yüzden
`liste_parca.parca_id` eklendi.

**Tekilleştirme gerekti:** aynı parça farklı listelerde farklı kimlikle
gömülebiliyor, «Green Onions» iki kez çıkmıştı. Sanatçı+ad ile tekilleştirilip
en yüksek skorlusu tutuluyor.

## 2026-08-18 — Ses kümeleri dinlenebilir oldu; havuz büyüdü

**Eksik olan şey dinlemekti.** Ses kümeleri sayfası tablo olarak çıkmıştı ve
ses yoktu — oysa kullanıcının çekirdek eylemi "dinle ve karar ver".

Engel teknikti: çalma listesi parçalarının saklanan önizleme URL'leri ölü
(Deezer kısa ömürlü imzalıyor). Çözüm `/api/onizleme/{parca_id}`: kullanıcı
"dinle"ye bastığında TAZE URL çekiliyor. Kalıcı olan parça kimliği.

Yönlendirme yerine JSON dönüyor ki tarayıcı `<audio src>`'yi kendi ayarlasın —
böylece bir kez alınan URL sayfa açık kaldığı sürece çalışıyor.

**Ses kümelerine isim verilebiliyor** (`ses_kume_adi`). Kullanıcı "j-fusion"
diyebiliyor; altında hesabın verdiği ad («Casiopea · Takanaka · Plini gibi»)
duruyor. K4'ün gerekçesi: gösterilen şey hesabın verdiği karar olmalı, ama
kimliklendirme kullanıcının.

**Havuz büyümesi kaliteyi ölçülebilir biçimde artırdı.** 469 → 2.163 gömü.
Küme 11 (j-fusion) önerileri:

    469 gömüyle:   Booker T., Jobim, Azymuth, Brad Mehldau
    2.163 gömüyle: Miles Davis (Concierto de Aranjuez, Summertime),
                   Jiro Inagaki and His Soul Media (70'ler Japon jazz-funk),
                   Young Gun Silver Fox (modern yacht rock)

Jiro Inagaki, Casiopea–Takanaka dinleyen biri için tam isabet ve hiçbir tür
etiketi kullanılmadan bulundu. Havuz arka planda büyümeye devam ediyor.

## 2026-09-01 — Değerlendirme düzeneği: motor artık bir sayı veriyor

Bugüne kadar "öneri iyi mi?" sorusu kulakla cevaplandı. `python/degerlendirme.py`
her erişim yoluna bir sayı veriyor.

**Ölçüt kullanıcının seçimi:** başarı = HİÇ DUYMADIĞIN SANATÇI, "zaten
biliyorum" bir başarısızlık. Bu seçim düzeneğin biçimini belirledi.

**Neden albüm değil, SANATÇI gizleniyor.** Klasik leave-one-out bir albümü
gizler. Burada o ölçüt yanlış olurdu: sanatçının diğer albümleri kütüphanede
kalır, motor onu kredi bağından bulur, kullanıcı "zaten biliyorum" der.
Ölçtüğümüz şey tam olarak kaçındığımız şey olurdu. Bu yüzden sanatçının TÜM
albümleri gizleniyor; kalan kütüphane, o sanatçıyı hiç tanımayan birinin
kütüphanesi.

**Kurarken üç şey ölçüldü, üçü de tasarımı değiştirdi:**

1. *Saklanmış PMI tablosu kendi kendini değerlendiremez.* `liste_birlikteligi`
   hesaplanırken kütüphane sanatçıları aday havuzundan çıkarılıyor — ölçüldü,
   1.615 aday anahtarının 0'ı kütüphanede. O tablo kullanılsaydı recall
   yapısal olarak 0 çıkar ve "motor kötü" diye okunurdu. PMI yeniden
   hesaplanıyor.
2. *`adaylar.ses_benzerligi` açık havuzda arama yapmıyor.* `adaylar` tablosunu
   (621 satır) yeniden sıralıyor. Gizlenen sanatçı orada olmadığı için asla
   bulunamaz. Değerlendirilen şey `ses_kume`'nin açık havuz erişimi — Jiro
   Inagaki'yi bulan yol da buydu. **Bu, ürünün kendisinde de bir eksik:**
   öneri sayfasının ses stratejisi kapalı havuzda çalışıyor.
3. *Tavan ayrı raporlanmalı.* 147 kütüphane sanatçısının 132'si çalma
   listelerinde geçiyor, 103'ünün CLAP gömüsü var. Erişilemeyen sanatçı
   sıralama hatası değil kapsama boşluğudur.

**İlk sonuçlar (147 sanatçı, eksen kapsamı):**

    erişim                  tavan  bulunan    @10    @50     MRR  medyan
    liste_birlikteligi    109/147       95   0.00   0.07   0.006     249
    ses_benzerligi        102/147      102   0.01   0.08   0.008     490

**Eksen kümelemesi ölçülebilir biçimde kazandırıyor.** Aynı sınama sorguyu tüm
kütüphaneye karşı yapınca:

    liste_birlikteligi (tüm kütüphane)   @50 0.01   medyan  982
    liste_birlikteligi (eksen)           @50 0.07   medyan  249

K3'ün bulanık kümelemesi bugüne kadar yalnız kuramsal olarak savunuluyordu;
artık 7 kat recall farkı ile ölçülmüş durumda.

**Düzeneğin ilk kazancı: npmi.** Ham PMI'nın nadir-öğe yanlılığı ölçüldü — iki
listede geçip ikisinde de tohumla yan yana olan sanatçı, yüz listede geçip elli
kez yan yana gelenden yüksek skor alıyordu.

    ölçüt   @10    @50     MRR  medyan
    pmi    0.00   0.07   0.006     249
    npmi   0.03   0.14   0.024     159

Üretime alındı (`calma_listesi.birliktelik`, varsayılan `olcut="npmi"`).
Popülerlik/nadirlik yanlılığının bu projede altıncı kez ölçülüp düzeltilişi ve
yine aynı desenle: sönümleme çarpanı değil, ölçütün kendisinin değişmesi.
Skor ölçeği değişti (−1…+1), gerekçe metni ve sözlük buna göre güncellendi.

**Sayıların dürüst okunuşu.** recall@10 ≈ 0,03 iyi bir sonuç değil. Ama bu
sayı bir ALT SINIR: gerçek etiketimiz yalnızca 147 sanatçı için var, gizlenen
sanatçıyı geçen adayların çoğu da iyi öneri olabilir ve bunu ölçemiyoruz
(recsys yazınında missing-not-at-random). Düzeneğin asıl değeri mutlak
seviye değil, yöntemler arası KIYAS — npmi kararı tam olarak bunun örneği.

**Havuz eşiği 3'ten 2'ye indirildi.** Kullanıcının ölçütü "hiç duymadığım
sanatçı" olunca uzun kuyruk değerli hâle geliyor: çok listede geçen sanatçı
zaten popüler, yani muhtemelen biliniyor. ≥2 listede geçen 2.714 sanatçı
gömülüyor (469 → 2.163 → 3.018 ve artıyor).

## 2026-09-02 — Ses stratejisi açık havuza taşındı; iki ölçüm dersi

**Öneri sayfasının ses stratejisi kapalı havuzda çalışıyordu.** `benzer_adaylar`
yalnızca `stem_profili`'ndeki 125 aday albümü yeniden sıralıyordu. Ses kümeleri
sayfası ise 4.183 gömülük açık havuzda arıyordu — Jiro Inagaki'yi bulan yol.
İki sayfa aynı motoru kullanmıyordu ve bunu düzenek görünür kıldı.

`acik_havuz_adaylari` yazıldı, `ses_benzerligi` ona bağlandı. Sonuç: strateji
30 sanatçıdan **87 sanatçıya** çıktı, hepsi çalınabilir. Eksen 0 (metal) artık
Primordial, Thy Catafalque, Whitechapel, Orbit Culture getiriyor.

**HATA DÜZELTMESİ — "taze önizleme" taze değildi.** Geçen oturumda çalışıyor
diye raporlanan `/api/onizleme/{parca_id}` ucu bozuktu: K5 gereği her dış
çağrı önbellekleniyor, dolayısıyla önbellekli çağrı URL'nin ESKİ hâlini
döndürüyordu. Ölçüldü — dönen URL'nin imzası 1.053 saniye önce dolmuştu, ses
dosyası 403 veriyordu. Deezer imzası 900 saniye yaşıyor; yani önbellek 15
dakikadan sonra her zaman ölü URL veriyordu.

Düzeltme `yenile=True`. Genel kural: **kısa ömürlü imzalı URL önbelleklenmez.**
Regresyon testi eklendi — sessizce geri gelirse uygulamanın çekirdek eylemi
("dinle ve karar ver") çalışmaz.

**ÖLÇÜM DERSİ — recall@k farklı havuz boyları arasında kıyaslanamaz.**
Havuz 2.163'ten 4.183 gömüye çıkarıldı (≥2 listede geçen sanatçılar; iş
tamamlandı: 3.050 denendi, 2.020 gömüldü, 1.030'unda önizleme yoktu). Ses
erişiminin recall@50'si 0,08'den 0,03'e DÜŞTÜ.

Bu "erişim kötüleşti" diye okunabilirdi ve yanlış olurdu: havuz iki katına
çıkınca rakip sayısı da iki katına çıkıyor, sabit k'lı ölçüt bunu ceza olarak
yazıyor. Aynı ölçümde yüzdelik (sıra / havuz) 0,349'dan 0,311'e İYİLEŞTİ.
`medyan_yuzdelik` eklendi; farklı havuz boyları arasında yalnız o kıyaslanır.

**ASIL BULGU — çalma listesi sinyali CLAP'ten çok daha güçlü.**

    erişim                 havuz  yüzdelik   rastgeleye göre
    liste_birlikteligi     1.724     0,092         5,4 kat iyi
    ses_benzerligi         2.416     0,347         1,4 kat iyi

Bu şaşırtıcı değil ve CLAP'in kötü olduğu anlamına GELMİYOR. Çalma listesi
birlikteliği örtük bir ortak filtreleme sinyali: listeyi yapan insan zaten
"bunları seven aynı kişi" bilgisini taşıyor, yani sınamanın hedefiyle
(sahiplik) doğrudan aynı hizada. CLAP yalnızca tınıyı kodluyor.

Yani düzenek "sahip olacağın sanatçı" sorusunu ölçüyor; CLAP'in cevapladığı
soru "sende olana BENZEYEN sanatçı" ve ikisi aynı değil. Vekilin sınırı burada
görünüyor. Bir sonraki ölçülebilir adım melez sıralama: hem akustik olarak
yakın hem liste komşusu olan adaylar.

## 2026-09-02 (2) — Melez sıralama: iki sinyalin kaynaşması

Ölçüm melez sıralamayı işaret etmişti; kuruldu, süpürüldü, üretime alındı.

**Kaynaşma yöntemi: sıra toplamı, skor toplamı DEĞİL.** İki sinyalin ölçekleri
kıyaslanamaz — npmi [-1, +1], hubness düzeltmeli CLAP kabaca [-0,35, 0]. Ham
toplamda ölçeği büyük olan kararı verirdi. Karşılıklı sıra kaynaşması (RRF,
k=60) ölçekten bağımsız:

    skor(x) = Σ_i  a_i / (k + sıra_i(x))

Listede olmamak cezalandırılıyor ama sıfırlamıyor: bir listede birinci ama
diğerinde hiç olmayan aday 1/(k+1) alır; iki listede de ellinci olan 2/(k+50)
alır ve ikincisi kazanır. **Kesişim yine bir sönümleme çarpanı olarak değil,
sıralama ölçütü olarak kullanılıyor** — projede bu desenin yedinci uygulaması.

**Ağırlık süpürüldü** (147 sanatçı, eksen kapsamı, npmi):

    ağırlık liste:ses  tavan   @5    @10    @50    MRR   medyan
    1:1                  123  0.02  0.05  0.12  0.022      356
    2:1                  123  0.03  0.04  0.16  0.025      288   ← seçildi
    3:1                  123  0.02  0.04  0.16  0.022      262
    5:1                  123  0.01  0.05  0.14  0.025      238
    yalnız npmi          109  0.01  0.03  0.14  0.024      159
    yalnız ses           104  0.00  0.01  0.03  0.004      840

**Asıl kazanç sıralama değil ERİŞİM ve bunu abartmamak gerek.** Tavan 109'dan
123'e çıkıyor: 14 sanatçı yalnız ses tarafından erişilebilir durumda, çalma
listesi onları hiç göremiyor. recall@50 de 0,14'ten 0,16'ya çıkıyor. Ama
n=147'de bir sanatçı 0,7 puan demek; @5 ve @10'daki 0,01'lik farklar bir-iki
sanatçıdır ve gürültüdür. Güvenilir olan iki bulgu: **tavan farkı (14 sanatçı)
ve recall@50 farkı.**

`melez` altıncı strateji olarak eklendi. Üretilen 108 adayın **19'unda iki
sinyal de var** — en yüksek güvenli olanlar bunlar: Night Verses, Pelican,
Car Bomb, Coheed and Cambria. Bu kartlarda gerekçe ikisini birden yazıyor.

**K19'a uyum:** RRF işlevi `python/discover/adaylar.py` içinde yaşıyor,
`degerlendirme` onu oradan alıyor. Tersi olsaydı değerlendirme kendi
uydurduğu bir sıralamayı ölçerdi.

## 2026-09-02 (3) — Beş stratejinin tam tablosu; üçü ölçüldü ve çöktü

Kalan üç strateji (`kredi_sicramasi`, `sahne_komsulugu`, `bilincli_uzaklik`)
ağ istiyordu; `cevrimdisi=True` istemcilerle ÖNBELLEKTEN ölçüldü. Kütüphanenin
bellekteki kopyası alınıp gizlenen sanatçının albümleri siliniyor; `albums`
üzerindeki ON DELETE CASCADE `credits`/`memberships`/`stem_profili`'yi de
temizliyor. Böylece ölçülen şey üretim kodunun kendisi (K19), kopyası değil.

**Ölçümün geçerliliği önce doğrulandı:** 147 gizlemenin hiçbirinde önbellek
yetersizliği olmadı (ölçülemedi = 0/147, her üç strateji için). Yani aşağıdaki
sıfırlar "veri yoktu" değil, "strateji bulamadı" demek.

    erişim                  tavan  havuz     @10    @50     MRR  yüzdelik
    melez                 123/147   2637   0.04   0.16   0.025     0.105
    liste_birlikteligi    109/147   1724   0.03   0.14   0.024     0.092
    ses_benzerligi        104/147   2416   0.01   0.03   0.004     0.347
    kredi_sicramasi         1/147     81   0.01   0.01   0.001     0.062
    sahne_komsulugu         0/147     61   0.00   0.00   0.000         —
    bilincli_uzaklik        0/147     55   0.00   0.00   0.000         —

**Sorun sıralama değil ERİŞİM.** Üç strateji 147 gizlemenin TAMAMINDA topu
topu 55–81 tekil sanatçı görüyor. Havuzda 10.396 sanatçı var; bu üçü
%1'inden azına bakıyor. Eksen başına ~10 aday üretiyorlar ve o kadar.

**Dar AYARLANDIKLARI için mi başarısızlar?** Ölçüldü: hayır.
Geniş ayarla (tohum 6→20, komşu 15→60) `sahne_komsulugu` 61→58,
`bilincli_uzaklik` 55→29 sanatçı; ikisi de yine 0/147. Genişletmek yardım
etmiyor, hatta daraltıyor — çünkü ek tohumların komşuları da aynı dar
kalabalığa çıkıyor. (`kredi_sicramasi`'nın geniş ölçümü SONUÇSUZ: önbellek dar
ayarla kurulmuştu, geniş tohum kümesi için Discogs verisi yok. Dar ölçümü
zaten yeterince açık.)

**Yorumun sınırı yazılmalı.** Bu ölçüt "sahip olduğun sanatçıyı bulabiliyor
mu" diye soruyor. `kredi_sicramasi` "kütüphanendeki müzisyenin BAŞKA işi"ni
buluyor — oturum davulcusunun öbür grubu gibi — ve o şeyler tanım gereği
sahip olmadığın şeyler. Yani vekil bu stratejiyi bir miktar haksız
cezalandırıyor. Ama 81 sanatçılık evren, vekilden bağımsız bir gerçek.

Geri bildirim de aynı yöne işaret ediyordu: `sahne_komsulugu`'nun 11 kararının
9'u "zaten biliyorum". Tutarlı — sahip olduğuna sıkı bağlı şeyler getiriyor,
onlar da bildiğin şeyler.

**Karar kullanıcıya bırakıldı** (emekliye ayırma / niş bölüm / olduğu gibi
bırakma), çünkü bu üçü projenin özgün fikriydi ve ölçüt onları tam olarak
ölçmüyor.

**Karar: niş bölüme alındı** (kullanıcı, 2026-09-02). Üçü de silinmedi ama
ana akıştan çıktı:

- «Nereden» menüsü iki gruba ayrıldı: *ölçüldü ve tuttu* (melez, çalma
  listesi, ses) ve *niş — kadro grafiği*.
- «Ana yolların hepsi» seçiliyken niş stratejiler LİSTEYE GİRMİYOR; açıkça
  seçilmeleri gerekiyor. Regresyon testiyle korunuyor.
- Niş bir yol seçilince sayfada ne olduğu yazılı: kaç sanatçı görebildiği,
  havuzda kaç sanatçı olduğu ve ölçütün bu yolu neden tam ölçmediği.

Silinmemelerinin sebebi ölçütün sınırı: «müzisyen paylaşan başka kayıt» tanım
gereği sahip OLMADIĞIN bir şey, yani gizleme sınaması onu göremiyor. Sayı
yanlış değil ama bu üç yolun işini ölçmüyor; bunu bilerek karar verildi.

Sözlüğe dört terim eklendi (32 oldu): gizleme sınaması, tavan, yüzdelik,
melez sıralama. Her birinde ölçülmüş çıpalar ve uyarı satırı var.

## 2026-09-02 (4) — Kanıt gücü; ve ölçütün hedefle çeliştiği yer

**Etiketleme dört stem'e dengelendi** (kullanıcı: "hep davulla etiketleme
yapmışsın"). Haklıydı: 20 etiketin 9'u davuldu, bas TEK etiketle geçiyordu ve
gitar/klavye tarafı hiç adlandırılmamıştı — «distorsiyonlu», «parlak», «kesik»
hangi enstrümandan geldiğini söylemiyordu. Yeni küme 40 etiket: davul 14
(4'ü parça düzeyi), gitar/klavye 10, vokal 9, bas 7.

Kullanılmayan ölçümler açıldı: `enerji_payi` (stem'in mikste kapladığı yer —
hiç kullanılmamıştı), `vibrato_hizi`, `trampet_payi`, perdeli stem'lerde
`nota_vurus`. Sonuçlar müzikal olarak tutuyor: Meshuggah'ta *serbest ritim*,
Eminem'de *programlanmış ritim* + *hızlı söyleyiş*, Rush'ta *kuru davul*.

**İki hata çıktı, ikisi de düzeltildi:**
1. Öznitelik denetimi ÇÖKÜYORDU: sonradan göçle eklenen `tur` sütununu
   `SELECT *` öznitelik sanıyordu. Sayısal sütun süzgeci eklendi; kara liste
   tek başına yetmezdi, bir sonraki metin sütunu yine sızardı.
2. «yoğun davul» etiketi `nota_vurus`'a dayanıyordu ama o ölçüt davul için
   denetimde ELENMİŞTİ (artık payı 0,296). Kullanıcıya bağımsız bilgi gibi
   gösterilen şey başka etiketlerin kopyasıydı. Artık her etiketin denetimden
   geçmiş bir (sütun, stem) çiftine dayandığı testle korunuyor.

**KANIT GÜCÜ — sayısal olarak projenin en büyük kazancı.** npmi'nin tavanı +1
ve iki liste onu doldurmaya yetiyordu; «2 listede birlikte» ile «16 listede
birlikte» aynı skoru alabiliyordu. `n/(n+k)` çarpanı eklendi.

**Ve burada projenin merkezindeki gerilim ortaya çıktı.** İlk süpürmede k=4
seçilmişti çünkü recall en yüksek orada. Sonra ikinci bir ölçüt eklendi:
önerilen sanatçıların medyan çalma listesi görünürlüğü — popülerlik vekili.

    k   @10   @50    MRR   görünürlük
    0  0.03  0.14  0.024        2
    1  0.13  0.27  0.063        7   ← seçilen
    2  0.18  0.27  0.093       16
    4  0.18  0.27  0.099       20
    8  0.17  0.27  0.095       22
                                     (kütüphanenin kendi medyanı: 6)

k büyüdükçe erişim ölçütü DOYUYOR (recall@50 zaten 0,27) ama popülerlik
tırmanmaya devam ediyor. k=4, fazladan 0,05 recall@10 için popülerliği üçe
katlıyor — ve ölçüldü, öneriler kullanıcının kendi kütüphanesinden popüler
hâle gelmişti (medyan 8–9'a karşı 6).

Sebep yapısal: gizleme sınaması "SAHİP OLDUĞUN sanatçıyı bulabildin mi" diye
soruyor, sahip olunanlar popülere kayıyor, dolayısıyla **ölçütü kovalamak
kullanıcının asıl istediğinden ("hiç duymadığım sanatçı") uzaklaştırıyor.**
Tek sayıya bakılsaydı k=4 seçilir ve yanlış olurdu. k=1'e düzeltildi;
öneriler şimdi medyan 5 listede görünüyor, kütüphanenin 6'sının altında.

Ders K19'a ek olarak: **tek ölçüt yeterli değil.** Erişim ölçütünün yanında
her zaman belirsizlik ölçütü raporlanacak.

## 2026-09-06 — Kalan işler kapandı: MBID, takma adlar, geri bildirim döngüsü

### MBID eşleştirme: 249 → 277 (302 albümün %92'si)

Altı sistematik kusur bulundu, hepsi ölçülerek:

1. **Apostrof arama sorgusunu bozuyordu.** `normalize_esleme` apostrofu boşluğa
   çeviriyor («we're» → «we re») ve MusicBrainz bölünmüş sözcükle bulamıyordu.
   Aramaya özel `arama_basligi()` yazıldı — baskı süsünü atıyor, apostrofu
   koruyor. Kimlik normalizasyonu dondurulmuş olduğu için ona dokunulmadı.
2. **Kadro adı ≠ lider adı.** «Jeff Beck — Truth» MusicBrainz'de skor 100 ve
   başlık birebir tutarken şüpheli kalıyordu, çünkü kayıt «Jeff Beck Group»
   adına. `_kadro_uyumu()`: kısa adın her sözcüğü uzun adda geçiyorsa ve kısa
   ad en az iki sözcükse kabul. «Beck» ⊄ «Jeff Beck» — tek sözcük asla.
3. **Yeniden basım yılı.** «Pantera — Cowboys From Hell» etikette 2010,
   MusicBrainz'de 1990 ve 1994. Etiket yılı adayların hepsinden sonraysa
   etiket bir reissue'dur; en eski yayın grubu doğru olandır.
4. **Alt başlık.** «Periphery II» ↔ «Periphery II: This Time It's Personal».
   Önek kuralı dar: kalan kısım ayraçla başlamalı, yoksa «Truth» ile
   «Truthful» eşleşirdi.
5. **Sanatçı süzgeci sorguyu öldürüyordu.** `artist:"THE SQUARE / T-SQUARE"`
   sıfır sonuç (eğik çizgi Lucene'i bozuyor); `artist:"Yngwie Malmsteen"` de
   sıfır (MB'de «Yngwie J. Malmsteen's Rising Force»). Çözüm tırnaksız TEK
   SÖZCÜK: `artist:malmsteen`. Yalnız başlıkla aramak yetmiyor — «Odyssey»
   gibi yaygın başlıklarda doğru sanatçı ilk ona girmiyor (ölçüldü).
6. **Tipografik tire.** MusicBrainz «T‐SQUARE» (U+2010) yazıyor. Ayrıca
   `normalize_esleme` «the»yi attığı için iki ad AYNI sözcük kümesine iniyordu
   ve «eşitse reddet» koruyucusu onları reddediyordu — eşitlik artık kabul.

Kalan 24 albümün çoğu yapısal olarak eşleşemez: tek-parçalık kırpıntılar
(Pink Floyd «Wish You Were Here» 1 parça), backing-track yayıncıları
(Jam Track Central), MusicBrainz'de olmayan derlemeler. Otomatiği zorlamak
YANLIŞ eşleşme üretir ve o, eşleşmemekten kötüdür.

### Takma ad birleştirme: 65 → 106 eşleme

Casiopea kadrosu tek profilde toplandı: 野呂一生 → Issei Noro, 櫻井哲夫 →
Tetsuo Sakurai, 向谷実 → Minoru Mukaiya, 東原力哉 → Rikiya Higashihara,
伊藤八十八 → Yasohachi Itoh, フレネシ → Frenesi.

`_latin_mi` düzeltildi: noktalama Latin sayılmıyordu, dolayısıyla «Brendan
O'Brien» (U+2019) ve «Jean‐Marie Horvat» (U+2010) Latin dışı görünüyordu —
57 addan 49'u yanlış sınıflanmıştı. Etkisi kozmetikti (kanonik ad seçimi) ama
yanlıştı.

**Ölçülüp geri alınan bir kaygı:** tipografi 56 adı "bölünmüş" gösteriyordu,
ama `normalize_esleme` hepsini zaten aynı anahtara indiriyor — gerçek bir
profil bölünmesi YOK. Ölçmeden düzeltmeye kalkılsaydı var olmayan bir sorun
için kod yazılacaktı.

Dört Japonca ad hâlâ eşleşmiyor (清水興, 青柳誠, 岩見和彦, 佐々木隆) ve bu
DOĞRU davranış: Latin yazımları kütüphanede hiç geçmiyor, MusicBrainz'in
tanımadığımız bir kişiye dair iddiası veritabanına sızmamalı.

### Geri bildirim döngüsü kapandı

Kararlar şimdiye kadar yalnız kaydediliyordu; sıralamaya tek etkisi
"bildiklerimi geri at" kutusuydu. `yakinlik_etkisi()`: beğendiğine CLAP
uzayında yakın adaylar yukarı, tutmadığına yakın olanlar aşağı.

Çalma listesi sinyali BURADA KULLANILAMAZ ve sebebi yapısal:
`liste_birlikteligi` yalnız kütüphane↔aday bağı taşıyor, iki adayın birbirine
yakınlığını söylemiyor. Beğendiğin sanatçı da bir aday.

**Etki bilerek küçük: en fazla 0,5 σ.** n=2 beğendim, n=3 tutmadı — bu, etkiyi
ölçmeye yetmez. K19 "ölçülmeden üretime girmez" diyor; buradaki istisna
bilinçli ve bedeli tavanla sınırlandı: kararlar sıralamayı DEVİRMİYOR,
kaydırıyor. Ölçülebilir hâle gelince katsayı süpürülecek.

**Etki görünür.** Kart üzerinde «👍 dediğin «Issei Noro» ile aynı sesten»
yazıyor. Kullanıcı bir şeyin neden yukarı çıktığını göremezse sistemin
öğrendiğine güvenemez.

## 2026-09-15 — Çok kiracılık ve oturum katmanı

Kullanıcı isteği: "Kullanıcılar Spotify hesapları ile bağlanıp bu uygulamayı
kullanabilsin. 5 kullanıcıya izin verebiliyordun galiba." Ve ayrıca: "uygulama
tam son formuna ulaşmış gibi hissettirmiyordu, güzelce cilala."

**Spotify kısıtları yeniden doğrulandı (Şubat 2026 kuralları bugün geçerli):**
ihtiyacımız olan uçların hepsi açık — `/me`, `/me/top/artists`, `/me/top/tracks`,
`/me/albums`, `/me/tracks`, `/me/player/recently-played`, `/me/playlists`,
`/me/following`. Kapalı olanlar başkasının profili/listesi, toplu getirme ve
browse; hiçbiri bize lazım değil. Tavan beş kullanıcı, uygulama sahibinin
aktif Premium'u zorunlu, geliştirici başına tek Client ID.

### Şema ikiye ayrıldı — ve 262 sorgu yerinin hiçbiri değişmedi

Etki alanı önce ölçüldü: kütüphaneyi okuyan 145, paylaşımlı tabloları okuyan
117 sorgu yeri. `kullanici_id` sütunu eklemek de, sorguları elle niteleme de
yüzlerce dokunuş demekti.

Üçüncü yol SQLite'ın ad çözümlemesi: niteliksiz tablo adı önce `main`de,
bulunamazsa ATTACH edilmiş veritabanında aranıyor. Bir tablo yalnız birinde
varsa mevcut sorgular DEĞİŞMEDEN doğru yere gidiyor. Kurmadan önce ölçüldü —
okuma, yazma ve iki veritabanı arası JOIN çalışıyor.

    data/db/kullanici/<id>.sqlite   albums, clusters, memberships, temsilciler,
                                    adaylar, feedback, album_etiket, ses_kumesi,
                                    ses_kume_adi, liste_birlikteligi, plays, dosyalar
    data/db/ortak.sqlite            credits, tags, audio_features, stem_profili,
                                    davul_profili, kisi_eslesme, calma_listesi,
                                    liste_parca, kullanici, oturum

Ayrım ölçütü: kayıt ALBÜMÜ ya da KİŞİYİ tarif ediyorsa paylaşımlı (bir kez
hesaplanır, herkes yararlanır); KULLANICININ kütüphanesini ya da tercihini
tarif ediyorsa ona özel. `liste_birlikteligi` ve `album_etiket` paylaşımlı
DEĞİL — ikisi de kütüphaneye görelidir (PMI kütüphane sanatçısı × dışarıdaki
bağıdır, etiket eşikleri kütüphanenin kendi dağılımının kuyruğundan gelir).

**Üç kusur kurulum sırasında yakalandı, üçü de sessizce bozacaktı:**
1. Veritabanları arası yabancı anahtar yok sayılmıyor, PATLIYOR
   ("no such table: ortak.albums"). Paylaşımlı DDL'lerden `REFERENCES albums`
   otomatik sökülüyor. Kaybedilen CASCADE semantik olarak zaten yanlış olurdu:
   bir kullanıcının albümü silinince krediler silinmemeli, başkası ona sahip olabilir.
2. `CREATE UNIQUE INDEX` ve `CREATE INDEX ... ON tablo` sınıflandırılamıyordu;
   indeksler iki tarafa da yazılmaya çalışılıp olmayan tabloda patlıyordu.
3. `ortak_yolu` varsayılan argümanı TANIMLAMA ANINDA bağlanıyordu, dolayısıyla
   test gerçek paylaşımlı veritabanına yazdı. Artık çağrı anında okunuyor.

98.894 satır göç etti (`python -m python.goc_cokkullanici`); özgün
`kesif.sqlite` yerinde bırakıldı, geri dönüş onu kullanmaktan ibaret.

### Oturum katmanı

`python/hesap.py`: scrypt parola özeti (standart kütüphane, yeni bağımlılık
yok), sabit zamanlı karşılaştırma, `secrets` jetonu, 30 günlük çerez.

Parola ZORUNLU DEĞİL: Spotify ile bağlanan hesabın parolası olmaz
(`parola_ozeti` NULL) ve o hesaba yalnız Spotify'la girilir. `parola_tutuyor_mu`
None gördüğünde False döner — aksi hâlde boş parolayla girilebilirdi.

Giriş başarısızlığında TEK MESAJ dönüyor: "kullanıcı yok" ile "parola yanlış"
ayrımı hangi e-postaların kayıtlı olduğunu ele verir. Kullanıcı bulunamadığında
da kukla bir özet hesaplanıyor, çünkü yanıt süresi farkı aynı bilgiyi sızdırır.

**Yetki denetimi ARA KATMANDA, rota bazında değil.** Rota bazında olsaydı bir
gün biri unutulur ve o sayfa sessizce herkese açık kalırdı. Kapalı olmak
varsayılan, açık olmak istisna (`ACIK_YOLLAR`). Regresyon testi sekiz sayfanın
oturumsuz erişimde girişe yönlendiğini doğruluyor.

**Aktif kullanıcı bağlam değişkeninde.** `_baglanti()` on ayrı yerden
argümansız çağrılıyordu; imzasını değiştirmek her çağrı yerine istek nesnesi
taşımak demekti. `ContextVar` Starlette'in görev bağlamında doğru çalışıyor:
her istek kendi kopyasını görür.

Beş kullanıcı sınırı üyelik akışında da uygulanıyor — panele eklenmeyen hesap
Spotify tarafında zaten giremez; sınırı burada uygulamak anlaşılmaz bir hata
yerine anlaşılır bir mesaj vermeyi sağlıyor.

Uçtan uca doğrulandı: üyelik → çerez → korumalı sayfa → **yeni kullanıcının
kütüphanesi boş** (yalıtım kanıtı) → çıkış → erişim kapanıyor. 197 test geçiyor.

## 2026-09-15 (2) — Telefon: PWA yolu

Kullanıcı sorusu: "Bu uygulamayı büyütüp bir telefon uygulaması haline
getirebilir miyiz? Android-iOS için."

**Cevabı belirleyen gerçek: motor telefona sığmaz.** `.venv` 1,5 GB (torch,
demucs, transformers), gömü havuzu 1,4 GB, CLAP çıkarımı gerçek işlemci
istiyor. Her yol aynı yere çıkıyor — telefon bir İSTEMCİ, hesap bir sunucuda.
Soru "uygulama yapılabilir mi" değil, "sunucu nerede duracak".

Doğrulanan maliyetler: Apple Developer Program 99 $/yıl (yinelenen, üyelik
biterse uygulama mağazadan iniyor); Google Play 25 $ bir kez — ama Eylül
2026'dan itibaren sertifikalı cihazlara yükleme için de kimlik doğrulama +
25 $ isteniyor, yani ücretsiz APK dağıtımı da kapanıyor.

**Mağaza şu an anlamsız ve sebebi Spotify:** Development Mode tavanı BEŞ
kullanıcı. App Store'a 99 $/yıl ödeyip beş kişinin kullanabildiği bir uygulama
dağıtmak, kullanılamayacak bir dağıtıma para vermek olur.

**Seçilen yol: PWA.** Gerekçesi yalnız ucuzluk değil — bu uygulama bir ÇALAR
değil, bir KEŞİF ALETİ. Çekirdek eylem "30 saniye dinle, karar ver" ve bunu
tarayıcı zaten yapıyor. Yerel uygulamanın kazandırdıkları (tam şarkı çalma,
arka planda ses) ancak Spotify'ın yerini almaya kalkarsan değerli.

### Yapılanlar

**Telefon alt şeridi.** Ölçüldü (375px): yan menü ilk ekranın ~%60'ını yiyor,
ilk kart katlamanın altında kalıyordu. Gezinti parmağın olduğu yere indi; dört
sık sayfa + "Daha". Sekizini birden sığdırmak dokunma hedeflerini 30px'in
altına düşürürdü, o yüzden bölündü.

**Manifest + ikonlar + iOS meta'ları.** `display: standalone`, maskeli ikon
(Android köşeleri kırpıyor), `apple-touch-icon` ve `apple-mobile-web-app-*`
(Apple `beforeinstallprompt` desteklemiyor, kurulum elle).

**Servis çalışanı — ama yalnız KABUK önbellekleniyor, sayfa asla.** Sayfalar
kullanıcıya özel; bir yanıtı önbelleğe koymak, aynı cihazda başka biri giriş
yaptığında ona başkasının kütüphanesini göstermek olurdu — bugün düzeltilen
`lru_cache` sızıntısının tarayıcı tarafındaki eşi. Strateji "önce ağ", ve bunu
bir test koruyor. Kökten sunuluyor (`/sw.js` + `Service-Worker-Allowed: /`),
çünkü servis çalışanının kapsamı bulunduğu dizinle sınırlı.

### İki hata ölçümle bulundu

1. **`backdrop-filter` kapsayıcı blok yaratıyor.** "Daha" paneli `position:
   fixed` idi ama üstteki şeritte `backdrop-filter` var ve o özellik —
   `filter`/`transform` gibi — sabit konumlu torunlar için kapsayıcı blok
   kuruyor. Panel 16px'lik bir kutuya hapsolup bağlantıları 571px'e taşıyordu
   (görünüm alanı 375). `absolute`e çevrildi; taşma sıfırlandı.
2. **Kendi ölçümüm yanlıştı ve düzeltildi.** "Arayüz telefonda bozuk" demiştim;
   headless Chrome'un `--window-size` bayrağı CSS görünüm alanını taklit
   etmiyormuş. Tarayıcıda gerçekten ölçünce taşma yoktu. Ekran görüntüsüyle
   ölçmek yerine `getBoundingClientRect` ile ölçmek gerekiyor.

**Doğrulanamayan:** servis çalışanı kaydı bu gömülü tarayıcı panelinde
başarısız oluyor ("unknown error when fetching the script"). Sunucu tarafı
doğru — sayfadan `fetch('/sw.js')` 200 ve doğru MIME dönüyor, kapsam başlığı
yerinde. Panelin kısıtı olduğu kanısındayım ama GERÇEK CİHAZDA sınanmadan
"çalışıyor" denemez.

201 test geçiyor.

## 2026-09-15 (3) — Profil odakları: uygulama "davulcu uygulaması" gibi hissettiriyordu

Kullanıcı geri bildirimi, iki aşamada: önce "çok davulcu özel bir uygulama
olmuş gibi hissettiriyor", sonra asıl mesele: **"ben dinleyici profiline
girince sadece davul görüyorum; ancak X bir kullanıcı da mı bunu görecek?
Belki adam gitar, vokal istiyor ya da hiçbirini istemiyor, düz bir dinleyici
profili görmek istiyor."**

**Sebep ölçüldü ve sanıldığından derindi.** Profil sayfasının 8 ekseninden 4'ü
davuldu — ama asıl sorun oydu değil: **ÇAPALARIN %75'i davuldaydı, bas ve
vokalde hiç yoktu.** K13 gereği çapası olmayan eksende konum cümlesi
kurulmuyor, dolayısıyla o eksenler SESSİZ kalıyordu. Kullanıcı gerçekten
yalnız davul hakkında cümle görüyordu. Üstüne sayfada sabit bir "Davul
haritası" vardı.

### Çapalar ölçüldü, uydurulmadı

Dört stem'in tamamı için gerçek uç değerler `stem_profili`'nden çıkarıldı
(uçtan ÜÇÜNCÜ albüm — tek bir aykırıya yaslanmamak için). Müzikal olarak
tutuyorlar: gitarda en geniş gezinen **Joe Satriani** (42,4) ↔ en sabit riff
**TOOL** (5,2); vokalde en yoğun heceli **MF DOOM** (2,66) ↔ en seyrek; vokal
dokusunda en gürültülü **Eminem** (0,12, rap) ↔ en temiz **Joji** (0,98);
en enstrümantal **Takanaka** ↔ vokal en önde **Françoise Hardy**.

Eksen sayısı 8 → 18 ve dengeli: davul 5, bas 3, gitar/klavye 5, vokal 5.
**Her eksenin ölçülmüş çapası var** — bir test bunu koruyor, çünkü çapası
unutulan yeni bir eksen aynı sessizliği geri getirir.

### Asıl çözüm: odak seçimi

Denge tek başına yetmezdi; kullanıcının dediği gibi biri hiçbirini
istemeyebilir. `ODAKLAR`: **genel** (varsayılan), davul, bas, gitar, vokal,
hepsi.

**Varsayılan «genel» ve teknik terim İÇERMİYOR** — tempo, dinamik aralık, ton
dokusu, nota uzunluğu, vokal ağırlığı. «Zil payı» bilmek gerekmiyor. Saçılım
haritası da odağa göre değişiyor; sabit "Davul haritası" kalktı.

Test yazarken kendi ölçütüm fazla sıkı çıktı: «genel» odakta enstrüman ADI
yasaklanmıştı ve "vokal ağırlığı" takılıyordu. Ama "vokal önde mi" gündelik
bir ifade, düz bir dinleyici profiline ait. Yasak listesi teknik terimlere
daraltıldı (zil, tekme, ızgara, perde, register, entropi).

### İki cilalama

**Sayı biçimi.** «medyanın 117.454» hem okunmuyor hem olmayan bir kesinlik
iddia ediyordu — ölçüm tek bir 30 sn klipten geliyor. Büyüklüğe göre basamak:
tempo 117, oran 0,88.

**Türkçe ek.** «Skepta'e», «TOOL'e» bozuktu. Ünlü uyumuyla düzeltmeyi denedim
ama yabancı adlarda ek YAZILIŞA değil OKUNUŞA göre alınıyor: «Death» yazılışta
son ünlüsü «a», okunuşu «Deth», doğrusu «Death'e». Her grup adının okunuşunu
tahmin etmek kaçınılmaz olarak yanlış üretir — ek yerine «... tarafında»
kurgusuna geçildi, ad ek almıyor ve sonuç hep doğru.

203 test geçiyor.

## 2026-09-15 (4) — Kümeleme gücü ölçüldü; ve vekil ölçüt ters çıktı

Kullanıcı: "kümeleme yöntemimizin gücü nasıl, iyi dönütler veriyor muyuz."

### Kümeleme gerçekten işe yarıyor — ve bu ölçüldü

Veritabanında farklı küme sayılarıyla yapılmış çalışmalar duruyordu; aynı
havuz ve aynı sınamayla kıyaslandı (`degerlendirme --calisma`). Böylece "c kaç
olmalı" sorusu içsel geçerlilik indeksiyle değil ÖNERİ KALİTESİYLE cevaplandı:

    c    melez @50   medyan   yüzdelik
    2         0.18      503      0.191   ← kümeleme neredeyse yok
    6         0.29      194      0.074
    9         0.27      246      0.093
    12        0.29      263      0.100

c=2 her ölçütte açık ara kötü: **kümeleme hakkını veriyor.** c≥6'da öneri
kalitesi PLATOYA giriyor; 6, 9 ve 12 arasındaki farklar n=147'de gürültü
(bir sanatçı 0,7 puan).

### Üretim boru hattı c=9 seçiyor, oysa aktif çalışma c=12

Gerçek c taraması (blok ağırlıklı matris, 40 bootstrap):

    c    Xie-Beni   PE     stabil
    5      1.017   0.586    5/5
    9      0.717   0.472    9/9    ← seçilen: tüm kümeler stabil, XB minimum
    12     1.127   0.473   10/12
    20     0.869   0.437   12/20

c=9 hem Xie-Beni'yi minimize ediyor hem TEK tam stabil aday. Aktif çalışma
c=12 ve 12 kümenin 10'u stabil.

**Uyarı, kendi ölçümüme karşı:** ilk denememde ham parquet'ten kendi PCA'mı
alıp taradım ve her c'de 2 albümlük dejenere küme çıktı; üretimde en küçük
küme 13. Yani o sayılar üretimin kümelemesi DEĞİLDİ ve rapor edilmedi.
Boru hattının kendisi çalıştırıldı.

### ASIL BULGU: vekil ölçüt gerçek zevkle ters düştü

Kullanıcının kararları 15'ten 32'ye çıkınca "Ne öğrendik" sayfası
çevrimdışı ölçümle ÇELİŞEN bir şey söyledi:

    erişim yolu          zevk isabeti   %90 Wilson   keşif oranı
    ses_benzerligi              %80      [44–95]          %83
    liste_birlikteligi          %10      [ 2–35]          %71

**Wilson aralıkları çakışmıyor.** Oysa leave-one-artist-out çalma listesini
rastgeleden 5,4 kat, sesi 1,4 kat iyi bulmuştu — sıralama TERS.

Çelişki değil, vekilin sınırı ve tam olarak daha önce yazılı olan risk: gizleme
sınaması "SAHİP OLDUĞUN sanatçıyı bulabildin mi" diye soruyor, çalma listesi
birlikteliği de buna yakın bir şey ölçüyor (senin sanatçılarının yanında
duranlar — çoğu zaten bildiğin komşular). Kullanıcının asıl sorusu "beğeneceğim,
HİÇ DUYMADIĞIM sanatçı" ve ses benzerliği onu buluyor. Ses her iki GERÇEK
ölçütte de önde: hem zevk hem keşif.

`MELEZ_AGIRLIK` (2,1)'den **(1,2)'ye çevrildi** — artık ses ağırlıklı. Melez
listesi Rammstein/Megadeth yerine Primordial, Thy Catafalque, Whitechapel,
Orbit Culture ile açılıyor. n küçük (ses 5, liste 10 zevk kararı); kararlar
biriktikçe yeniden bakılacak.

### Yol boyunca iki sessiz hata bulundu

**1. Kullanıcı veritabanında GÖLGE TABLOLAR.** `--db data/db/kullanici/1.sqlite`
ile çalıştırılan bir komut `baglan()`a düşüyor, o da TAM şemayı kuruyordu.
Sonuç: paylaşımlı tabloların boş kopyaları. SQLite niteliksiz adı önce
`main`de aradığı için bütün sorgular 45.899 satırlık `liste_parca` yerine boş
olanı okumaya başladı. Hata vermiyor, sadece her şey boş dönüyor.
`baglan()` artık kullanıcı yolunu `baglan_kullanici`ya yönlendiriyor.

**2. CLI ile web AYRI veritabanlarına bakıyordu.** `VARSAYILAN_DB` çok
kiracılığa geçişte eski tek dosyayı göstermeye devam etti: komutlar oraya
yazıyor, web uygulaması kullanıcı dosyasını okuyordu. Ölçüldü — geri bildirim
eski dosyada 15, kullanıcı dosyasında 32. Varsayılan kullanıcı veritabanına
çevrildi; eski dosya `ESKI_TEK_DB` olarak yalnız göç kaynağı.

İkisi için de regresyon testi var. 205 test geçiyor.

## 2026-09-15 (5) — Yayın öncesi güvenlik turu

Kullanıcı yayınlamak ve mobil erişim için link istedi. Kimlik doğrulama
katmanını bu oturumda ben yazdım; internete açılmadan denetlenmesi gerekiyordu.

**Temiz çıkanlar:** değer taşıyan tüm sorgular parametreli (SQL enjeksiyonu
yok — f-string yalnız tablo/sütun adı ve yer tutucu üretiminde), hata ayıklama
modu kapalı, hata yanıtları iz sızdırmıyor, girişte YENİ jeton üretiliyor
(oturum sabitleme yok), `samesite=lax` çapraz site POST'ta çerezi göndermiyor
(CSRF için yeterli).

**İki eksik bulundu ve kapatıldı:**

1. **Hız sınırı yoktu.** Ölçüldü: saniyede ~23 yanlış giriş denenebiliyordu.
   `AZAMI_DENEME=8`, `PENCERE_SN=900`. Sayaç HEM IP HEM HESAP için tutuluyor —
   yalnız IP sayılsa dağıtık deneme kaçar, yalnız hesap sayılsa saldırgan
   hesapları sırayla deneyip her birinde sınırın altında kalır.

   Bellekte tutuluyor, veritabanında değil: beş kullanıcılık tek süreçli bir
   uygulamada kalıcılık gereksiz ve her denemede disk yazmak saldırgana ucuz
   bir G/Ç yükü kapısı açardı. Süreç yeniden başlarsa sayaç sıfırlanır —
   kabul edilen bedel, karşılığı basitlik.

2. **Çerezde `secure` yoktu.** `KESIF_HTTPS` ortam değişkeniyle açılıyor.
   VARSAYILAN KAPALI olmak zorunda: yerelde http kullanılıyor ve açık olsaydı
   çerez hiç gönderilmez, giriş sessizce çalışmaz hâlde kalırdı.

   Aynı değişken `X-Forwarded-For`u da denetliyor: o başlık ancak GÜVENİLİR bir
   vekil arkasındayken anlamlı, doğrudan açık bir sunucuda istemci onu uydurup
   hız sınırını atlar.

Test ederken kullanıcının kendi hesabı kilitlendi; sınır bellekte olduğu için
sunucu yeniden başlatılarak temizlendi ve doğrulandı.

207 test geçiyor.

---

## 2026-09-15 — Dağıtım ayak izi: 1,4 GB değil, 47 MB

Oracle Cloud'a geçiş "bir oturumdan fazla sürer" diye anlatılmıştı; gerekçe
1,4 GB'lık gömü havuzunu taşımak ve ARM'de torch kurmaktı. **İkisi de
yanlıştı.** Ölçüldü:

| Klasör | Boyut | Sunumda gerekli mi |
|---|---|---|
| `data/cache/stemler` | 1,1 GB | hayır — demucs çıktısı, çevrimdışı hat |
| `data/dis/fma_metadata` | 1,5 GB | hayır — çevrimdışı |
| `ortak.sqlite` + `kullanici/` | 29 MB | evet |
| `data/cache/clap` + `clap_parca` | 18 MB | evet |

`sys.modules["torch"] = None` konup `web.sunucu` içe aktarıldı: sorunsuz
geçti. `etiket_clap.py`'de torch içe aktarmaları işlev gövdelerinin içinde,
yalnız gömü ÜRETİLİRKEN çalışıyor. Sunucuda yüklenen üçüncü parti: starlette,
jinja2, numpy, pandas, pyarrow. İçe aktarma sonrası tepe bellek **108 MB**.

Ders: "hangi veri üretim için, hangisi sunum için" ayrımı yapılmadan dağıtım
maliyeti tahmin edilemiyor. Tahmin, gerçeğin ~30 katıydı.

**Streamlit Cloud neden hâlâ olmaz** (soruldu, ölçüldü): (1) yalnız
`streamlit run` çalıştırır, Starlette/uvicorn barındıramaz — dönmek arayüzü
baştan yazmak ve çalan önizlemenin kesilmesi demek, ki Streamlit'i bırakma
sebebi buydu; (2) dağıtım herkese açık depodan, veritabanları git'e girmiyor;
(3) kalıcı disk yok, her yeniden başlatmada geri bildirimler uçar.

**Asıl kısıt boyut değil, diskin kalıcılığı.** Ücretsiz konteyner
platformlarının (Render free, HF Spaces free, Streamlit Cloud) diski geçici.
Her 👍/👎 SQLite'a yazılıyor; kalıcı disk yoksa öğrenilen zevk sıfırlanır.
Turso gibi barındırılan SQLite ise çok kiracılığın belkemiğini kırar: 262
sorgu noktasının değişmeden çalışmasının sebebi `ATTACH` ile isim
çözümlemesiydi.

Karar: yayınlama ertelendi, motor geliştirmeye devam.

---

## 2026-09-15 — Spotify OAuth: verilen söz tutuldu

`giris.html` ve `basla.html` "Spotify ile bağlan" düğmesi gösteriyordu ve
`_spotify_hazir()` anahtarlar dolu olduğu için True dönüyordu. Düğme
`/giris/spotify`'a gidiyordu — **o rota yoktu, 404** (ölçüldü). Şema
(`kullanici.spotify_id`, `spotify_yenile`) ve `hesap.spotify_bagla` zaten
hazırdı; eksik olan tek şey akıştı.

### `onbellek.ApiIstemci` neden kullanılmadı

`ApiIstemci._dosya()` önbellek adını **yol + parametre** özetinden üretiyor;
`Authorization` başlığı anahtara girmiyor. Spotify'da her istek kullanıcıya
özel: iki kullanıcının `/v1/me` çağrısı aynı dosyaya düşer ve biri ötekinin
kütüphanesini görürdü. Bu, çok kullanıcılığa geçerken dört `lru_cache`
işlevinde yakalanan sızıntının tıpatıp aynısı — aynı hata iki katmanda.
`python/spotify.py` önbelleksiz, doğrudan `requests` kullanıyor; bir test
kaynak koda bakıp `ApiIstemci`nin geri sızmadığını denetliyor.

### PKCE değil klasik akış

Sunucu gizli anahtarı saklayabiliyor, yani "confidential client"; klasik
Authorization Code + kriptografik `state` bu durumda yeterli ve Spotify'ın en
iyi belgelenmiş yolu. PKCE OAuth 2.1 ruhuna daha uygun olurdu ama **gerçek bir
Spotify girişini sınayamıyorum** (kullanıcı adına parola giremem); belgelenmemiş
bir bileşimin sınanmamış hâlde kalması, kazandıracağından fazlasını riske atar.

`state` tek kullanımlık: `durum_gecerli_mi()` sözlükten `pop` ediyor. Aksi
hâlde yeniden oynatma (replay) mümkün olurdu.

### Kapsamlar

`user-read-email`, `user-library-read`, `user-top-read`,
`user-read-recently-played`. Yazma kapsamı yok ve bir test bunu kilitliyor —
kapsam genişlemesi sessizce olur, `playlist-modify` gibi bir istek onay
ekranında kullanıcıyı haklı olarak duraklatır.

E-posta şunun için: kullanıcı önce e-postayla hesap açıp sonra Spotify'a
bağlanırsa iki hesabı **ikizlemek yerine** aynı hesaba bağlamak gerekiyor.
İkizlenirse kütüphane ve geri bildirimler ikiye bölünür — sessiz ve geri
dönüşü zahmetli bir kayıp. Varsayım: Spotify e-postayı doğrulamış oluyor.
Açık uçlu bir serviste bu varsayım kabul edilemezdi; beş kullanıcılık kişisel
bir uygulamada kabul edilen risk.

### Dürüstlük düzeltmesi

`basla.html` "Kütüphaneni okuyorum. Bu birkaç dakika sürebilir" diyordu —
aktarım hattı henüz yazılmadığı için **doğru değildi**. Metin, hesabın
bağlandığını ve aktarımın henüz hazır olmadığını söyleyecek şekilde
değiştirildi. Tutulamayacak söz verilmemeli; 404 veren düğme de aynı kuralın
ihlaliydi.

216 test geçiyor (9 yeni).

## 2026-09-21 — Yeni kullanıcı aktarım hattı: Spotify → ses → eksen → öneri

`python/aktarim.py`. Seto dışındaki kullanıcı bugüne kadar öneri alamıyordu:
yerel yol (tarama → krediler → stem → metadata matrisi) dosya istiyor.
Hat altı aşama: Spotify (kayıtlı albümler + son çalınanların albümleri +
albümsüz en çok dinlenen sanatçılar için Deezer'daki en popüler albüm) →
doğrulanmış Deezer önizlemesi → CLAP gömüsü → çalma listesi hasadı + kullanıcıya
göre npmi → yalnız-ses FCM → üç ana strateji (melez, liste, ses). Web ayrı
SÜREÇ başlatıyor (torch ~2 GB sunucuya yüklenmesin); ilerleme
`kullanici/{id}.aktarim.json`, `/basla` 4 sn'de bir yokluyor.

Gerçek veriyle uçtan uca denendi (52 albümlük elle liste, `--json`): 3,5 dk,
51/52 gömü, 121 yeni liste, 3 stabil eksen, 150 aday. Spotify girişinin
kendisi SINANAMADI — kullanıcı adına parola girilmez.

### Yalnız-ses kümeleme ölçüldü: metadata kadar iyi

Seto'nun 288 gömülü albümü, leave-one-artist-out, npmi + büzülme 1, melez 1:2,
aynı havuz:

    kümeleme                  melez @50   MRR    yüzdelik   liste @50
    metadata FCM, c=12          0.10     0.011    0.096       0.29
    CLAP FCM, c=2 (XB seçimi)   0.03     0.011    0.157       0.15
    CLAP FCM, c=5               0.08     0.019    0.116       0.23
    CLAP FCM, c=9  (seçilen)    0.09     0.010    0.099       0.25
    CLAP FCM, c=12              0.10     0.017    0.097       0.24

### c seçimi: XB düz uzayda yapı söylemiyor → `en_ince_stabil_c`

CLAP uzayında XB eğrisi düz (0,63–0,87) ve minimumu c=2 — ölçülen en kötü
sonuç. Yalnız stabiliteye bakmak da yetmedi: yapısı bilinen sentetik veride
(3 sıkı küme) bootstrap c=5'in gürültü bölünmesini de kararlı buldu. Kural:
**bütün kümeleri stabil, en küçük kümesi ≥5 ve XB'si en iyinin 1,5 katını
aşmayan en büyük c.** Üç veride de doğru: sentetik c=3, seto c=9, 52 albüm c=3
(XB orada da c=2 verip cazı metalle, hip-hop'u folkla birleştiriyordu).
Metadata yolu `c_secimi="xb"`de kaldı — orada XB çalışıyor, dokunulmadı.

### Denenip çıkarılan: komşu gömüsü

Yeni kullanıcının en güçlü 300 liste komşusunun yarısının ses gömüsü yoktu;
447 parça gömüldü (~6 dk). Ölçüm tutarlı kazanç göstermedi (deneme melez MRR
0,028→0,014; seto ses yüzdelik 0,347→0,330, melez 0,096→0,101) ve öneriler
gözle de neredeyse aynıydı → hattan çıkarıldı. Asıl sorun kapsam değil:
küçük kütüphanede ses benzerliğinde iki eksende birden çıkan «her şeye
benzeyen» kayıtlar (hubness). Açık iş.

### Yol boyunca bulunan sessiz hatalar

- `calma_listesi.hasat` `parca_id` YAZMIYORDU. İlk hasat kimliği sonradan
  doldurmuştu; bundan sonraki her hasat öneri havuzunda görünmez kalırdı.
- `etiket_clap.parca_gomule` önizleme URL'sini önbellekten okuyordu — imzası
  dolmuş URL, `taze_onizleme`'de 2026-09-02'de düzeltilen hatanın ikizi.
- Paylaşımlı havuz büyüyünce seto'nun liste recall@50'si 0,27→0,29: bir
  kullanıcının hasadı herkese yarıyor.

## 2026-09-21 (2) — MBID: 24 → 14 eksik; barkod hatası

Altıncı deneme `katalog_yolu`: sanatçıyı TAKMA ADIYLA bul («Masayoshi
Takanaka» ↔ «高中正義»), kataloğunu tara. Birebir olmayan başlıkta örtüşme
iki yönlü ≥%60 VE yıl ±1 şart — yıl şartı olmasa «Seychelles» (1976)
«Ukulele SEYCHELLES»a (2011), ters yön olmasa «Passion & Warfare (25th)»
«Modern Primitive / Passion and Warfare»a bağlanırdı. 10 kesin (hepsi elle
denetlendi), 13'ü gerçek belirsizlik — `/eslestirme`de insan kararı bekliyor.
`mbid_yok=1` albümler artık aranmıyor (makine kararı insanınkini ezmesin).

İki albümün `mbid`inde BARKOD vardı (elle CSV'ye yapıştırılmış); kredi turu
400 alıp tümden düşüyordu. `mbid_coz`: UUID olduğu gibi, barkod MB'de tek yayın
grubuna çözülerek, ikisi de değilse ret — `/api/eslestir` ve `--uygula` dahil.
Kredi turu yeniden: +476 MB kredisi (9.679 → 10.155), +144 etiket.
Yedekler: `kullanici/1.sqlite.mbid-oncesi`, `ortak.sqlite.mbid-oncesi`.
Seto'nun kümelemesi YENİDEN ÇALIŞTIRILMADI: yeni çalışma kimliği küme adlarını
eski çalışmada bırakır; kullanıcının kararı.

## 2026-09-21 (3) — Servis çalışanı: telefon güncelleme almıyordu

Gerçek telefon denetimi yapılamadı (gömülü tarayıcı SW kaydına izin
vermiyor — betik 200 dönüyor, kayıt "unknown error"). Onun yerine sw.js sahte
bir SW ortamında sayfa içinde çalıştırıldı ve iki hata bulundu:

1. Statik dosyalar ÖNCE ÖNBELLEKTEN, tazelenmeden veriliyordu ve `SURUM`
   sabitti: SW'yi bir kez kurmuş telefon eski JS/CSS'te sonsuza dek kalırdı.
   → önce ağ, çevrimdışıysa önbellek; `kesif-v2`.
2. SW'siz de bayat: Starlette yalnız ETag/Last-Modified veriyor, tarayıcı
   sezgisel tazelik süresince sormuyor (CSS düzeltmesinden sonra sayfa eski
   stil.css ile açıldı — ölçüldü). → şablonlarda `statik()` = `?v=<mtime>`.
   Çevrimdışı eşleşme önce birebir, sonra `ignoreSearch` (tersi kurulumdaki
   eski kabuğu döndürüyordu).

Ayrıca: `/basla` 375 px'de 155 px taşıyordu (grid öğesi uzun `<pre>` kadar
büyüyordu) → `minmax(0, 1fr)`.

**Telefonda hâlâ doğrulanması gereken ve kod değil ortam meselesi olan:**
SW yalnız güvenli bağlamda (https ya da localhost) kaydolur. Telefon
`http://192.168.x.x:8800` ile bağlanırsa SW ve «ana ekrana ekle» ÇALIŞMAZ.

Telefonda denetim listesi (https ardında, `KESIF_HTTPS=1`):
1. Sayfayı aç → «Ana ekrana ekle» çıkıyor mu, ikon doğru mu.
2. Ana ekrandan aç → tam ekran (tarayıcı çubuğu yok), alt şerit görünüyor mu.
3. Uçak modu → bir sayfaya git: «Bağlantı yok» sayfası gelmeli, eski bir
   kütüphane sayfası GELMEMELİ (kullanıcı verisi önbelleğe girmiyor).
4. Uçak modu kapalı → stil.css'e görünür bir değişiklik yap, sayfayı yenile:
   değişiklik ilk yenilemede görünmeli (v1'de hiç görünmüyordu).
5. Bir öneride «dinle» → 30 sn önizleme çalıyor, ekran kilitlenince sürüyor mu.

230 test geçiyor (14 yeni).

## 2026-09-21 (4) — Açık işler kapatıldı: yinelenme, yeniden kümeleme, jeton şifreleme

### Ses önerisi iki eksende birden çıkıyordu — iki ayrı sebep

1. **Üye tanımı tutarsızdı.** `acik_havuz_adaylari` eksen üyelerini
   `uyelik >= 0.25` ile alıyordu; değerlendirme (`eksen_haritasi`) ve liste
   stratejisi keskin atamayla. Ölçülen şey üretimin yaptığı şey değildi (K19)
   ve bulanık albüm iki eksenin üyesi oluyordu. Keskin atamaya geçince
   52 albümlük kütüphanede yinelenme %28 → %0, seto'da %34 → %32.
2. **Gerçek hubness.** Seto'da kalan %32 birçok eksene yakın kayıtlardı. Kural:
   kayıt yalnız kütüphanedeki EN YAKIN albümü bu eksendeyse önerilir — kartın
   "senin X albümüne benziyor" gerekçesiyle de örtüşüyor. Değerlendirmeye aynı
   kural eklendi (`--ses-kural`). Adil ölçütlerle (payda sabit: recall@k, MRR):

       seto    ses    @50 0.03→0.04  MRR 0.005→0.005
       seto    melez  @50 0.10→0.09  MRR 0.012→0.017
       52 alb. melez  @50 0.10→0.10  MRR 0.014→0.014

   Yinelenme %34 → %4 (kalan: aynı sanatçının farklı parçaları), eksenler
   toplamında tekil sanatçı 88 → 106. DİKKAT: bu kıyasta `yüzdelik` YANILTICI —
   medyan yalnız bulunanlar üzerinden, kural bazı gizlenenleri eliyor ve
   yüzdelik yapay biçimde iyileşiyor (0,330 → 0,125). Raporlanmadı.

### Seto yeniden kümelendi — adlar ve kararlar taşınarak

Önce ölçüldü: `audio_features` kaynağa göre anahtarlandıktan sonra matris
kurucu yerel + AcousticBrainz satırlarını birlikte okuyup "duplicate labels"
ile düşüyordu (19 albüm) — yani matris BU HATA yüzünden yeniden kurulamıyordu.
Yalnız `kaynak='yerel'` (K11). Yeni matris 1.308 öznitelik (1.234'tü); c=12
yeni kümeleme eskiyle ARI 0,646 ve ölçülerek daha iyi:

    çalışma            liste @10  MRR    melez @10  @50    MRR
    2026-08-11 c=12      0.12    0.068     0.02    0.09   0.017
    2026-09-21 c=12      0.16    0.080     0.04    0.11   0.020

Not: varsayılan tarama (XB) yeni matriste c=5 seçiyor; kullanıcı kaba bölme
istemediği ve eski çalışma da c=12 olduğu için c=12 sabitlendi.

`python/kumeleme/tasi.py`: eski ↔ yeni eksenler keskin üyelerin Jaccard'ıyla
bire bir eşleniyor; ad J ≥ 0,5 ise taşınıyor, kararlar her durumda. Beş adın
beşi taşındı (istemiyen 0,78 · grunge 0,93 · metal 0,77 · jazz işi 0,56 · rush
1,00), 32 karar taşındı. Eski çalışma yerinde; `?calisma=` ile açılabilir.
Yedek: `kullanici/1.sqlite.yeniden-kume-oncesi`, `data/ozellikler.parquet.onceki`.

### Spotify jetonu şifreli (`python/sifre.py`)

Fernet (`cryptography`, yeni bağımlılık, ücretsiz). Anahtar veritabanında
değil `.env`'de (`KESIF_JETON_ANAHTARI`) — yayında taşınan DB kopyası jetonu
açmasın diye. Yoksa ilk ihtiyaçta üretilir, değeri yazdırılmaz. Eski düz metin
okunur; `python -m python.hesap jetonlari-sifrele` göçü yapar. Anahtar
kaybolursa jeton None → kullanıcı yeniden bağlanır.

### Test altyapısında sessiz bir hata

On bir test dosyasının sonunda modül düzeyinde "betik olarak çalıştır"
döngüsü vardı: pytest dosyayı TOPLARKEN tüm testleri fixture'sız bir kez daha
koşuyordu. Şifreleme eklenince bu, testlerin GERÇEK `.env`'ye anahtar yazması
olarak ortaya çıktı (değer yazdırılmadı; satır geri alındı). Döngüler
`if __name__ == "__main__":` altına alındı; `tests/conftest.py` anahtarı her
test için geçici dosyaya yönlendiriyor. Yan kazanç: testler artık iki kez
koşmuyor.

235 test geçiyor.

## 2026-09-23 — Keşfet destesi, Listem, Neon, iki dil; öneri kalitesi denetimi

Kullanıcının isteği: "müzik keşfet desek, sağa sola kaydırma olsa, ekrana
grupla/müzikle ilgili bir görsel çıksa; sağa kaydırınca bir listeye atsa,
o listeyi sonra görüp analiz edebilsek, oradan indirme yapabilse… ayakta
olan, aktif kullanılabilecek bir uygulama."

### Önce bulunan kusurlar (hepsi düzeltildi)

| kusur | kanıt | düzeltme |
|---|---|---|
| "Tam Şarkı" düğmesi çalışmıyordu | YouTube arama gömmesi `listType=search` → "Error 153"; oynatıcı `display:none` olan telefon şeridinin içindeydi (`</nav>` silinmişti) | gömülü oynatıcı kaldırıldı; Spotify/YT Music/Deezer/Bandcamp bağlantıları |
| Spotify gizlilik testi hiçbir şey denetlemiyordu | gövdesi commit edilmemiş bir düzenlemede başka testle ezilmişti | geri getirildi |
| M3U dışa aktarımı ölü adres yazıyordu | Deezer önizleme imzası ~15 dk; DAP'ta hiçbir satır çalmaz; bağlantı da kapatılmıyordu | kaldırıldı; Listem CSV/TXT/JSON |
| `/oneriler` 1,7–3,4 sn | profilleme: müzisyen profilleri aday başına 40× yeniden (4,5 sn), bağlam 2,1 sn, CLAP havuzu her istekte ~2.600 dosya | kullanıcı anahtarlı süreli önbellek (K20), sync uç (iş parçacığı): sıcakta ~0,2 sn |
| her istek (statik dahil) ortak DB'ye yazıyordu | `oturum_coz` her çağrıda `son_gorulme` UPDATE | 10 dk'da bir; statikte oturum çözülmüyor |
| tanımsız CSS değişkenleri | `--yuzey`, `--yuzey-2` hiç tanımlı değildi (giriş/başla ekranları) | tasarım sistemi baştan |
| profil saçılımının eksen başlıkları sabitti | vokal odağında bile "tekme payı / zil payı" | odağa göre |

### KENDİ HATAM: gölge tablolar ikinci kez

Değerlendirmeyi kum havuzunda koştururken `KULLANICI_KOK`'u yönlendirdim ama
`--db` vermedim. `degerlendirme.py` varsayılan GERÇEK
`data/db/kullanici/1.sqlite`'ı açtı; `baglan()`ın koruması klasörü yalnız
`KULLANICI_KOK` değişkeniyle tanıdığı için dosyayı "kullanıcı dosyası değil"
sandı ve TAM şemayı kurdu: 11 boş gölge tablo (2026-09-15'teki hatanın
aynısı). Kullanıcı verisi sağlamdı (302 albüm, 2.074 aday, 129 karar).
Yedek alındı (`1.sqlite.golge-oncesi-20260923`), yalnız satır sayısı 0 olan
11 tablo silindi, ortak tabloların yeniden doğru yerden okunduğu doğrulandı.

Koruma YAPISAL hâle getirildi: `kullanici/` adlı bir klasördeki dosyaya tam
şema artık asla kurulmuyor; etkin köke yönlendirilir ya da `ValueError`
(test: `test_baglan_kullanici_klasorunu_kok_disinda_reddeder`).

### Sezen Aksu neden «grunge» ekseninde çıktı — ölçüldü

Kullanıcının sorusu: "Sezen Aksu bu listeye nereden girdi? kümeleme ve öneri
sistemi doğru çalışmıyor olabilir."

İz: `melez`, eksen 1 («grunge»). İki sinyal:
1. Çalma listesi: Duman ile **yalnız 3** ortak liste, npmi +0,53. Listeler:
   «1. Çalma Listem» (135 sanatçı), «Depresif Bişiler 😪» (250 sanatçı),
   «türkçe» (22), «Eksibirband» (27) — hepsi 0 takipçili kişisel liste,
   içlerinde Tarkan, İbrahim Tatlıses, Müslüm Gürses. Sinyal "aynı tarz"
   değil "aynı dil".
2. CLAP: en yakın kütüphane albümü «Şebnem Ferah — 10 Mart 2007» (Türkçe
   kadın vokal). Bu da dil/vokal tınısı.

Gerekçe metni "İKİ SİNYAL DE işaret ediyor, tek başına hiçbir sinyal bu
kadarını söylemiyordu" diyordu: iki sinyal bağımsız DEĞİLDİ.

**Havuzun yapısı**: 100'den fazla sanatçılı listeler havuzun %10'u ama
birliktelik çiftlerinin **%74**'ü; en büyük 30 liste (%5) tek başına %56.

**Denenen düzeltme — liste boyutuyla ağırlıklandırma** (`liste_agirligi`:
eşit / log / ters). Leave-one-artist-out (147 sanatçı, npmi, k=1, melez 1:2):

    ağırlık  liste @10  @50   MRR    melez @50   görünür
    eşit        0,17   0,29  0,075     0,12        8
    log         0,16   0,28  0,074     0,12        8
    ters        0,17   0,27  0,063     0,10        8

Kullanıcının GERÇEK kararlarına karşı (liste/melez yolundan 12 sanatçı
kararı, 3 beğendim 9 tutmadı): bağ gücünün beğeniyi ayırması AUC 0,30 —
eşit, log, ters üçünde de aynı. Duman→Sezen Aksu: +0,51 / +0,50 / +0,46.
Karışıklık liste BOYUTU değil DİL: küçük «türkçe» listesi de bağı taşıyor.
**Üretime alınmadı** (K19). `LISTE_AGIRLIGI = "esit"`; seçenek ileride
ölçmek için duruyor.

**Asıl bulgu — kaynakların gerçek isabeti** (sanatçı düzeyinde, tüm
çalışmalar):

    kaynak               beğ  tut  bil  zevk isabeti [%90 Wilson]  keşif
    melez                  3    9    6  %25 [10–49]                %67
    liste_birlikteligi     1    8    4  %11 [ 3–38]                %69
    ses_benzerligi         2    1    1  %67 [25–92]                %75

Varsayılan akışın başındaki `melez` arayüzde "en isabetli" diye
etiketliydi; gerçek tercihte değil. Vekil ölçüt (sahip olunanı geri
bulmak) dil karışıklığını ÖDÜLLENDİRİYOR — Duman gizlenince onu Türkçe
listeler üzerinden Şebnem Ferah geri buluyor.

**Uygulanan iki değişiklik:**
1. **Destede kaynaklar arası pay gerçek kararlardan** (Thompson örneklemesi,
   Beta(1+beğendim, 1+tutmadı), sanatçı düzeyinde). Kaynak İÇİNDEKİ sıra
   ölçülmüş skorda kalıyor. Az veride her kaynaktan örnek gelir (ölçüm
   birikir), veri biriktikçe tutana kayar. Rastgelelik çalışma + karar
   sayısıyla tohumlanır (K2, tekrarlanabilir). Test:
   `test_thompson_tutan_kaynagi_one_alir`.
2. **Gerekçe kanıtın gücünü söylüyor**: ≤3 ortak listeye dayanan bağ
   "Zayıf kanıt: yalnız N listeye dayanıyor ve bu tür bağlar dil ya da ruh
   hâli listelerinden de gelebiliyor" diye işaretleniyor; "iki bağımsız
   sinyal" iddiası kaldırıldı. `/oneriler`deki "(en isabetli)" etiketi
   kaldırıldı.

"Ne öğrendik" sayfası da SANATÇI düzeyine geçti (eskiden satır: dört
albümlük sanatçının tek kararı dört sayılıyordu).

**Kümeleme gözlemi (düzeltilmedi, not)**: eksenlerin bir kısmı tutarlı
(metal, grunge, TOOL/prog, Rush, 80'ler hard rock), bir kısmı karma
(eksen 3: Eminem + Kendrick + MF DOOM ile Dave Weckl + Holdsworth +
Casiopea; eksen 6: Plini ile Françoise Hardy). Dört eksen kararsız. Rush
tek başına bir eksen (13 albüm, üyelik 0,98). Yeniden kümeleme bir yöntem
kararı; ölçülmeden yapılmadı.

### Keşfet destesi (`python/kesif.py`, `web/statik/kesfet.js`)

Tek hareketle karar: sağ = listeye (beğendim), sol = geç (tutmadı), yukarı =
zaten biliyorum; klavye ←→↑, boşluk, Z (geri al), M (ses). Kart sesle gelir
(ilk dokunuştan sonra otomatik), arka plan çalan kapağın bulanık hâli, kilit
ekranında kapak (Media Session). Karar SANATÇI düzeyinde yazılır (sanatçının
bu çalışmadaki tüm aday satırları); herhangi bir çalışmada karar verilmiş
sanatçı bir daha gelmez. Önce ekranda uygulanır, sunucu reddederse kart GERİ
GELİR ve söylenir. Deste biterse "daha derinden getir": üç ana strateji
+20 sıra (tavan 50 = ölçülmüş ufuk), yerel veriyle ~7 sn (ölçüldü: 10 → 30
derinlikte melez tekil sanatçı 80 → 227).

Neden: README'nin kendi tespiti "en yüksek getirili adım daha fazla geri
bildirim" ve 23 günde 129 karar vardı. Deste ölçüm düzeneğinin yakıtı.

### Listem (`liste` tablosu)

`feedback`ten AYRI: feedback "zevkime uydu mu" (ölçüm), liste "edinmek
istiyorum" (iş). Listeden silmek beğeniyi geri almaz. Durum: yeni /
dinlendi / edinildi. Kütüphane taraması albümü okuyunca "kütüphanende"
rozeti kendiliğinden çıkar (durumu otomatik değiştirmez). "Nereden edinirim":
önce Bandcamp ve Qobuz (kayıpsız dosya satışı; DAP kullanıcısı için edinmenin
asıl yolu), sonra akış servisleri. Dışa aktarım: CSV (UTF-8 BOM, Excel
Türkçe karakterleri bozmasın), alışveriş listesi TXT, JSON.

**Bilinçli olarak YAPILMAYAN**: listeden otomatik indirme. Ana dizinde bir
Qobuz toplu indirici var; belgelenmemiş uçlardan akış dosyası indirmek
K10'un "onaysız uç nokta kullanılmaz" ilkesine ve servis koşullarına aykırı.
Dışa aktarılan düz liste her yere yapıştırılabilir; ne yapılacağı
kullanıcının kararı.

### Görsel: `python/medya.py` + üretken yer tutucu

Deezer anahtarsız API: parça adayında `track/{id}`, albüm adayında
`search/album` (sanatçı + albüm `onizleme.py` kurallarıyla DOĞRULANIR) ve
albümün en popüler parçası (`rank`; ilk parça çoğu zaman intro). Kapak
kalıcı, önizleme imzalı → kapak saklanır, önizleme her seferinde taze.
Önizlemesi olmayan parçada (lisans) sanatçının en popüler çalınabilir parçası
konur ve `yedek=1` ile "yerine bu çalıyor" diye YAZILIR. Sonuç paylaşımlı
`medya` tablosunda.

Görsel bulunamazsa gri kutu değil, sanatçı adından türeyen bir kapak
(`web/yer_tutucu.py`: dalga formu + plak halkaları + baş harfler), tema
renklerinden; aynı sanatçı her yerde aynı kapağı alır.

### Tasarım: Neon, tek tema, üç sekme

Altı preset gösterildi (Neon, Krom, Aurora, Synthwave, Kâğıt, Klasik);
kullanıcı Neon'u seçti ve "kullanıcı preset seçmesin, uygulama o yapıya göre
kurulsun" dedi. Tek tema; token disiplini korunuyor (bileşende sabit renk
yok). Anlam korunuyor: macenta eylem, camgöbeği ölçüm.

Gezinti: yan menüdeki on bir düz bağlantı → üç sekme (Keşfet · Listem ·
Kütüphane), altında seçenekler. Sistem menüsü: çalışma, veri durumu, dil,
çıkış. Telefonda üç sekme alt şeritte. Sayfalar arası geçiş View
Transitions ile (desteklemeyen tarayıcıda normal gezinti). Kart girişi CSS
animasyonu: ilk sürüm rAF'e bağlıydı ve arka plan sekmesinde deste görünmez
kalıyordu (ölçüldü).

### İki dil (`python/dil.py`)

"Kulağa senin X albümüne benziyor" doğal Türkçe değil ("sounds like"ın
kelime kelime çevirisi). Anahtar kataloğu yerine satır içi `t("tr", "en")`:
iki cümle yan yana durur. Etkin dil bağlam değişkeninde (kullanıcı gibi);
çerez, yoksa `Accept-Language`. Sayılar dile göre (0,53 / 0.53; %25 / 25%),
Türkçe büyük harf (i→İ). Önbelleğe dile bağlı METİN girmiyor, yalnız sayı
ve ham ad (dil hâli K20 önbellek hatası sınıfının). Gerekçeler gösterim
anında `dayanak`tan kuruluyor (`python/gerekce.py`), etiket/bağlam/rol/
profil/sözlük İngilizceleri ayrı modüllerde (`ceviri.py`, `sozluk_en.py`,
`profil.py:*_EN`). Veritabanında Türkçe ad KİMLİK olarak kalıyor.

### Müzisyenler

Rol çipleri (yalnız ayrılmış kanalı olan roller), aranabilir kişi listesi,
kişinin ölçüleri kütüphanedeki müzisyenlerin p5–p95 aralığında (K13), benzer
çalanlar ve yeni: **"X gibi çalan, sende olmayan albümler"**
(`muzisyene_benzeyen_adaylar`; `adaya_benzeyen_icracilar`ın tersi, aynı
ortak standartlaştırma). Havuz küçük (~175 ölçülmüş aday) ve her aday tek
30 sn klipten; sayfa bunu yazıyor. Neil Peart için Travis Scott'ın çıkması
bu sınırın bir örneği — süzgeç uydurulmadı (K19), kart dinlenebilir.

### Güvenlik ve işletim

İçerik güvenlik politikası (betik yalnız kendi kökenden; görsel/ses yalnız
Deezer, iTunes, Cover Art Archive), `nosniff`, `frame-ancestors 'none'`,
izin politikası. `/api/*` oturumsuzken 401 (fetch giriş HTML'ini JSON
sanmasın). `/saglik` veritabanını da denetliyor (503). Dil dönüş adresi
yalnız yerel yol (açık yönlendirme yok). Açılışta kullanıcı önbellekleri
arka planda ısıtılıyor: ilk deste isteği 1,9 sn → 0,17 sn.

271 test geçiyor (237'den; biri hiçbir şey denetlemiyordu).

## 2026-09-28 — v0.1.0: yayın kıvamı

Kullanıcının isteği: "Yayınlanacak bir kıvama getir. Basit de olsa bir sürüm
yayınlayalım ve insanlar kullanmaya başlasın." 2026-09-15'teki "yayınlama
ertelendi" kararı bununla kalktı.

### Asıl engel giriş kapısıydı, sunucu değil

Yeni kullanıcı öneri alabilmek için Spotify'a bağlanmak ZORUNDAYDI ve
Spotify Development Mode beş davetli hesap taşıyor. Yani uygulamayı
yayınlamak, altıncı kişiye "burada yapacak bir şey yok" demekti.

**Çözüm: sanatçı listesiyle başlama** (`aktarim.liste_ayristir`,
`/api/aktar/liste`). Satır başına bir sanatçı ya da «Sanatçı — Albüm».
Albümsüz sanatçı Deezer'daki en popüler parçalarından İKİ ayrı albümle
temsil ediliyor (`LISTE_SANATCI_ALBUM`): bir albüm sanatçıyı tek döneme
bağlıyor, üç ve fazlası kümeleri sanatçı sınırına kilitliyor ve aktarımı
uzatıyor. Hattın geri kalanı değişmedi (K19: kümeleme ve aday üretimi
Spotify yolunda ölçülmüş olanla aynı). Kümelemeye yetmeyecek kısa liste
(< 20 albüm) süreç açılmadan, yazılan metin korunarak geri çevriliyor.

**Ölçülmedi:** liste yolunun öneri kalitesi. Gizleme sınaması yalnız
seto'nun kütüphanesinde var ve oradaki ses-yalnız sonuç (2026-09-21) bu yola
da uygulanıyor; ama "iki popüler albüm" ile "kullanıcının kaydettiği albüm"
aynı sinyal değil. İlk kullanıcıların kararlarıyla ölçülecek (K21 destesi).

### Hesap tavanı ortam değişkeni oldu

`AZAMI_KULLANICI = 5` Spotify'ın sınırıydı; liste yolu Spotify istemediği
için artık uygulamanın sınırı değil. `KESIF_AZAMI_KULLANICI` (varsayılan
5 — yerelde davranış değişmedi; yayın örneğinde 25). Asıl kaynak kısıtı
bellek: her aktarım CLAP için ~2 GB. `KESIF_ES_ZAMANLI_AKTARIM` (2) dolunca
yeni aktarım "sunucu meşgul" der ve liste korunur.

### KVKK asgarisi (ürün yolu, madde 8.3)

`/gizlilik` oturumsuz açık: ne saklanıyor, neyin paylaşıldığı (albümü tarif
eden gömü ve havuz — kişiyi değil), dışarı ne gidiyor (Deezer araması;
önizlemeyi tarayıcı doğrudan Deezer'dan aldığı için Deezer IP'yi görür).
`hesap.hesap_sil`: satırlar + kullanıcı klasöründeki bütün dosyalar
(veritabanı, WAL, aktarım durumu/günlüğü, liste, CLAP matrisi); süren
aktarım önce durduruluyor, yoksa süreç silinen dosyayı yeniden yaratırdı.
Paylaşımlı havuza dokunulmuyor ve test bunu koruyor. `AUTOINCREMENT`
sayesinde silinen kimlik yeniden verilmiyor: kullanıcı anahtarlı
önbellekler (K20) yeni hesaba sızamaz.

### Dağıtım: tek imaj, Caddy, kalıcı klasör

2026-09-15'teki asıl kısıt "kalıcı disk"ti. Seçilen: Oracle Always Free ARM
(24 GB, kalıcı disk) üzerinde `docker compose` — kesif + Caddy. Caddy
sertifikayı kendisi alıyor; alan adı yoksa `IP.sslip.io`. Caddy gelen
`X-Forwarded-For`u güvenilmeyen istemciden kabul etmediği için
`KESIF_HTTPS=1`in vekil başlığına güvenmesi doğru kalıyor.

Tek imaj, çünkü web aktarımı AYNI konteynerde alt süreç olarak başlatıyor.
torch CPU tekerleğiyle (~200 MB). CLAP modeli `HF_HOME=/app/data/hf`:
yeniden derlemede tekrar inmesin.

**Doğrulanan:** imajın içeriğiyle aynı düzen (yalnız `python/` + `web/`,
yalnız `requirements-sunucu.txt`) temiz bir sanal ortamda kalktı; `/saglik`,
giriş/üyelik/gizlilik 200, `secure` çerez `KESIF_HTTPS=1` ile geliyor; liste
aktarımı süreci başladı. **Doğrulanamayan:** imaj derlemesi ve gerçek bir
aktarım — bu ortamda Docker servisi yok, Deezer/HuggingFace/PyTorch
adreslerine çıkış kapalı. Yayından sonra denetim listesi `docs/yayin.md`.

### Yol boyunca bulunan

- Temiz kurulumda test paketi düşüyordu: `python-multipart` ve `httpx`
  bağımlılıklarda yoktu (geliştiricinin makinesinde başka yoldan kuruluydu).
- `test_temsilci_ayni_sanatciyi_cezalandirir` FCM küme numarasının 0 olmasına
  bağlıydı; numpy 2.4'te tek sanatçılık küme 0 çıktı ve test imkânsız hâle
  geldi. Küme ölçülerek seçiliyor; ceza artık "cezasızdan daha çeşitli"
  diye sınanıyor (önceki hâli cezayı kaldırsan da geçerdi).
- Ağ yokken aktarım sanatçı başına ~30 sn yeniden deniyordu (4 deneme,
  artan bekleme); 12 sanatçılık liste dakikalarca "çalışıyor" gösterdi.
  Art arda üç hatada `AktarimHatasi` — ölçüldü: ~100 sn'de açık mesaj.
- **Zombi süreç "çalışıyor" sayılıyordu.** Hesap silmede durdurulan aktarım
  `ps`te `<defunct>` kaldı: sunucu çocuğunu biçmiyor, `kill(pid, 0)` zombiyi
  yaşıyor sayıyor. Aynı şey bellek yetmezliğinde ölen bir aktarımda kullanıcıyı
  sonsuza dek "çalışıyor"da ve eşzamanlılık yuvasını dolu tutardı (yuva dolunca
  yeni `Popen` de çağrılmadığı için `subprocess`in kendi temizliği de hiç
  çalışmazdı). `calisiyor_mu` önce `waitpid(WNOHANG)` deniyor. Test düzeltmesiz
  kodda düşüyor.
- Aktarımı başlatan taraf durumu hemen yazıyor (`baslangic_yaz`): alt süreç
  kendi dosyasını ~1 sn sonra yazdığı için `/basla`ya dönen kullanıcı ilerleme
  yerine formu görüyordu ve ikinci tıklama ikinci süreç açabiliyordu.

285 test geçiyor (271'den).

## 2026-09-28 (2) — Yayın yeri: Hugging Face Spaces

Kullanıcı: "Mac'e yük binmesin; kullanıcı direkt bir linke bassın." Streamlit
Cloud ve shinyapps.io elendi (yalnız kendi çatılarını çalıştırıyorlar, kalıcı
disk yok, bellek ~1 GB — CLAP ~2 GB istiyor). Spaces (Docker, ücretsiz
2 vCPU / 16 GB) mevcut Dockerfile'ı değiştirmeden çalıştırıyor.

Geçici disk sorunu: `python/hf_yedek.py` — veri kullanıcının ÖZEL veri
deposunda; açılışta boş diske geri yüklenir, 5 dk'da bir yalnız değişen
dosyalar (SQLite `backup` anlık kopyasıyla) gönderilir, yerelde silinen dosya
depodan da silinir (hesap silme yedekte geri gelmesin). Kayıp riski: son
yedekten sonraki birkaç dakika.

Google Drive da düşünüldü (kullanıcının boş alanı var): sunucuya ayrıca Google
kimlik bilgisi (hizmet hesabı ya da OAuth) kurmak gerekiyor; HF deposu Space'le
aynı jetonla çalışıyor ve veri ~50 MB. Drive gerekirse elle ek yedek olarak kalır.

Yayın: `.github/workflows/hf-space.yml`, main'e her gönderimde Space'i günceller
(`HF_SPACE` değişkeni tanımlı değilse çalışmaz). Space `KESIF_HTTPS=1`i
imajdan alır.

## 2026-09-28 (3) — Yayın yeri: Mac + Tailscale Funnel, depolama Drive

Hugging Face ücretsiz Docker barındırmayı kapattı (402: "Docker Spaces on free
cpu-basic requires a PRO subscription"). Kullanıcının kararı: iş Mac'te,
depolama Drive'da, 0 TL.

- `scripts/servis.sh yayinla`: launchd + `caffeinate -s` (şarjda uyumaz),
  Tailscale Funnel ile sabit HTTPS bağlantı, 6 saatte bir Drive'a yedek.
- **Canlı SQLite Drive'a konmaz**: Drive yazılan dosyayı eşitlerse bozabilir.
  Sunum verisi ~50 MB Mac'te; anlık kopyalar Drive'da (en yeni 28).
- `drivea-tasi`: sunumda okunmayan arşivler (stemler 1,1 GB, FMA 1,5 GB, eski
  yedekler) Drive'a taşınır, yerine kısayol konur.
- Bulunan hata: Türkçe Drive klasörü «Drive'ım»daki kesme işareti sqlite3
  `.backup '…'` tırnağını bozuyordu → kopya önce geçici klasörde alınıyor.
- Tünel ardında her istek 127.0.0.1'den gelebildiği için giriş hız sınırında
  döngü adresi IP sayacına girmiyor (herkesi tek kişi sayıp kilitlerdi);
  hesap sayacı yerinde.

`python/hf_yedek.py` ve iş akışı duruyor (PRO alınırsa hazır); `HF_SPACE`
tanımlı olmadıkça iş akışı çalışmaz.

## 2026-09-28 (4) — Tasarım: Neon → ÇİZİM; görseller; menü

Kullanıcının isteği: "cyberpunk vari tasarımdan ziyade daha basit, çizim tarzı,
sıcak bir tema; her şey elle çizilmiş gibi". Referans olarak siyah-beyaz mürekkep
çizimli, tek turuncu vurgu renkli sayfalar gösterdi. K23'ün "Neon, tek tema" kararı
bununla değişti; "tek tema, token disiplini" kısmı aynen duruyor.

- Tokenlar: krem kâğıt, mürekkep siyahı, TEK vurgu turuncu (#e2572b); ölçüm rengi
  soluk mürekkep mavisi. Parıltı → kaymış mürekkep gölgesi; titrek köşe
  (`--cizim-kose`); HUD köşeleri ve tarama çizgileri kapatıldı.
- Yazı: Kalam (başlık) + Patrick Hand (gövde), OFL, KENDİ sunucumuzdan — dış yazı
  servisi gizlilik notuyla çelişirdi.
- `web/statik/cizim/plak.svg`: tohumlu, elle çizilmiş görünen plak çizimi.
- SVG paleti (`web/grafik.py`) tokenlarla eşitlendi.

Ekran görüntüsünden bulunan iki kusur: eğitimdeki yukarı ok `ust` sınıfını
taşıyordu ve üst çubuğun stilini alıp elipse dönüşüyordu (→ `yukari`); arkadaki
kartlar 28 px taşıp karar düğmelerinin altına giriyordu (→ destede pay, arka
kartların yazısı gizli). Ölçüldü: düğme üstü kart altının 10 px (masa) / 6 px
(telefon) altında.

Görseller: kapak yoksa sanatçı fotoğrafı ana görsel; kapak varken fotoğraf köşede
yuvarlak. Albüm Deezer'da bulunamazsa `sanatcidan`: fotoğraf + çalınabilir parça
(kapak BİLEREK boş). Deezer'ın fotoğrafsız siluetleri görsel sayılmıyor.
"Bulunamadı" kayıtları 7 günde bir yeniden deneniyor. 6 saatlik zamanlanmış iş
her kullanıcının son çalışmasının görsellerini önceden çözüyor.

Menü: dil, Listem, Profil, Gizlilik, Çıkış; kümeleme çalışması ve sayaçlar
"Ayrıntılar"da katlı.

## 2026-09-28 (5) — Keşfet'te «X gibi çalanlar» destesi

Kullanıcı: "Benzer sanatçı önerme de keşfette olmalı, kaydırarak. Mario
Duplantier benzeri davulcular. Belirli bir benzerliğin altına düşünce 'daha
fazla benzer davulcu yok' uyarısı gitsin."

`kesif.muzisyen_destesi`: `muzisyen.muzisyene_benzeyen_adaylar` (ayrılmış
kanaldan icra profili, kütüphane + adaylar BİRLİKTE standartlaştırılmış
kosinüs) ana destenin kart biçimine çevriliyor. Kaydırma, karar, Listem,
geri al aynı. Karar verilmiş ve kütüphanedeki sanatçılar gelmez.

- Kart KENDİ çalışma kimliğini taşır: stem profili olan aday eski bir
  çalışmadan olabilir; karar o çalışmaya yazılır (yoksa `karar_kaydet`
  adayı bulamıyordu).
- Eşik `MUZISYEN_ESIGI = 0.5`. **Ölçülmedi** — başlangıç değeri. Altına
  düşülünce deste "X gibi çalan başka kimse yok" diyerek biter; daha
  uzaktakileri göstermek benzemeyeni benziyor diye sunmak olurdu.
- Sınır (yazılı): ölçülmüş aday havuzu küçük (~175) ve her aday tek 30 sn
  klipten; deste kısa olabilir.

Giriş: Keşfet çiplerinde «🥁 Müzisyene göre» → Müzisyenler sayfası → «Bu
müzisyen gibi çalanları kaydır».

## 2026-09-28 (6) — Spotify'lı kullanıcıya liste sorulmaz

Kullanıcı: "Spotify ile bağlanan kullanıcıya artist sormanın mantığı ne?"
Haklı: `/basla` liste formunu en üstte gösteriyor, Spotify aktarımı ayrı bir
düğme bekliyordu. Artık Spotify bağlanınca (giriş ya da sonradan bağlama)
önerisi olmayan hesapta aktarım KENDİLİĞİNDEN başlıyor; liste formu Spotify'lı
kullanıcıda katlı, isteğe bağlı bir ek. Giriş sonrası hedef `/kesfet`.

Yol boyunca bulunan iki hata:
- Testte GERÇEK aktarım süreci açılıyordu (alt süreç KULLANICI_KOK
  yönlendirmesini miras almaz) ve depo kökünde `data/` yarattı. `conftest`
  artık `python.aktarim` süreçlerini testte açtırmıyor.
- Adayı olup kümeleme çalışması olmayan hesap `/basla` ↔ `/kesfet` arasında
  yönlendirme döngüsüne giriyordu; `/basla` artık çalışma da arıyor.

## 2026-09-28 (7) — «Sen»: düz dille portre

Kullanıcı: "Daha güçlü bir etiket sekmesi; kullanıcıya sen şöyle böylesin
diyebilelim. Grafik ve terimden kaçın, anlaşılır yaz, gereksiz yazı yok."

`/sen` (Kütüphane sekmesinin ilk sayfası, `python/sen.py`): tek cümlelik
özet, el yazısı etiket çipleri, beş kısa kart (damarların, dönemin,
türlerin, en çok albümün olanlar, keşif tarzın). Grafik yok.

Neyin söylenmediği kadar önemli:
- Ölçüm etiketleri ("hızlı", "ride ağırlıklı") portreye girmez: eşikleri
  kütüphanenin kendi %20'lik kuyruğu, yani her kütüphane %20 "hızlı".
- Sesten sıfırdan tür tahmini kullanılmaz: 2026-08-18'de tüm kütüphanede
  çöktüğü ölçülmüştü (istem yanlılığı). Tür yalnız MusicBrainz etiketinden
  ve albümlerin ≥%40'ında etiket varsa; liste/Spotify kullanıcısında tür
  cümlesi hiç kurulmaz.
- Türkçe ekler sayıya göre değiştiği için sayıya ek getiren kuruluşlardan
  kaçınıldı; on yıl eki okunuşa göre tablodan ("1990'lar", "1980'ler").

## 2026-09-28 (8) — Gezinti: üç sekme, gelişmiş sayfalar menüde

Kullanıcı: "Menüyü azaltalım, daha kullanıcı dostu." Önce: 3 sekme altında 13
sayfa + menü. Şimdi: Keşfet (Kaydır · Müzisyene göre) · Listem · Sen. Menü:
dil, gizlilik, çıkış; «Gelişmiş» katlı: öneriler listesi, ses aileleri,
etiketler, ölçümler, zevk eksenleri, ne öğrendik, veri seti, eşleştirme,
sözlük, kümeleme çalışması ve sayaçlar. Hiçbir sayfa silinmedi; gelişmiş
sayfalar ait oldukları sekmeyi işaretlemeye devam ediyor.

## 2026-09-28 (9) — Tasarım: Çizim → İKİ AY (Murakami kitap kapağı)

Kullanıcı: "Murakami kitapları tarzında bir tasarım istiyorum. Sakin, ilgi
çekici, sıkıcı olmayan. Görseldeki [mürekkep çizimli, turuncu noktalı şablon]
güzel ama ondan daha güzel bir şey yapabiliriz." K23'ün "tek tema, token
disiplini" kısmı aynen duruyor; değişen dil.

- **Kart = kitap kapağı.** Destedeki her kart düz bir renk alanı; renk
  sanatçıdan (`kapak_sirasi`, 9 soluk renk: gece, kiremit, hardal, adaçayı,
  gül kurusu, gök, mürekkep, çam, kum). Albüm kapağı alanın ortasında gölgeli
  bir nesne. Kart içinde metin tokenları kapağın yazı rengine göre yeniden
  tanımlanıyor; içerideki bileşenler ayrıca boyanmadı. Bir dizinin kapakları
  gibi: her kart farklı, hepsi aynı aileden.
- **Yer tutucu kapak** artık dalga formu değil; aynı kitap dili: düz alan ve
  tek nesne (ay ve ufuk, ufuktan doğan plak, kuyu, tarlada kapı). Rengi
  kartın KARŞIT parlaklığından seçiliyor — aynı gruptan seçilince kapak kartın
  içinde kayboluyordu. Test: `test_yer_tutucu_kartin_karsit_parlakliginda`.
- **Yazı:** Newsreader (serif, gövde ve başlık) + Jost (aralıklı büyük harf
  etiket — kapaktaki yazar satırı). Japon kitap havası için Shippori Mincho ve
  Zen Old Mincho denendi: ikisinde de ğ, ş, İ yok (fontTools ile ölçüldü),
  karışık yazı çıkardı. Kalam ve Patrick Hand kaldırıldı.
- **Renk:** kâğıt #f3efe7, baskı mürekkebi #20232c, kiremit eylem #bb4628,
  gece mavisi ölçüm #2e3a66. `--ay` / `--ay-2` (iki ay) yalnız süs ve çalma
  düğmesi; metin rengi olarak kullanılmıyor (kontrast yetmiyor).
- **Çalma düğmesi ay:** sarı disk, mürekkep üçgen, ilerleme halkası.
- **Çizim:** `cizim/iki-ay.svg` — gece, iki ay, duvarda ayın önünde oturan
  kedi, ufuktan doğan plak. Giriş kartının üst levhası, eğitim, boş deste,
  «Sen». İkon aynı sahneden (`scripts/ikon_uret.py`, Neon'da kalmıştı).
- Köşedeki iki soluk ay yalnız dar sütunlu sayfalarda (Keşfet, giriş): geniş
  sayfalarda yarı saydam kutuların ardından görünüyordu.

Yol boyunca bulunan: `.dk-gorsel > img` kuralı sanatçı fotoğrafına
(`.dk-avatar`) da uyuyordu ve daha özgül olduğu için onu tüm görsel alanına
yayıyordu; avatar artık açıkça konumlanıyor. Nesnenin gölgesi görsel alanın
`overflow: hidden`ında kesilip çizgi bırakıyordu (ekran görüntüsünde görüldü).

Gerçek albüm kapaklarıyla görünüm bu ortamda denenemedi (Deezer'a çıkış
kapalı); ekran görüntüleri yer tutucu kapaklarla.

## 2026-09-28 (10) — Tarzlar ana akışta: adlandır, sonra besle

Kullanıcı: "Kullanıcı hangi aşamada kümelerine isim verecek? Sistemin en büyük
olayı bu değil miydi." Haklı: adlandırma `/kumeler`de (teknik sayfa) kalmış,
son sadeleştirmede «Gelişmiş»e gömülmüştü; yeni kullanıcı aktarımdan doğrudan
desteye düşüyordu. Ayrıca kullanıcıya dönük üç sözcük vardı (küme, eksen,
damar) → tek sözcük: **tarz**.

- `/tarzlar` (Sen sekmesi, «Tarzların»): her stabil tarz temsilci albümleriyle
  bir kart, ad kutusu (yazmayı bırakınca kaydeder), «Bu tarzı besle →».
- Aktarım bitince hiç ad yoksa önce buraya; Keşfet'te «Hangi tarzını
  besleyelim?» + «✎ adlandır».
- Otomatik ad (`python/tarz_adi.py`), kullanıcı isteğiyle, "ama ilgili ad":
  tarzda sık (≥%30) VE kütüphaneye göre belirgin (kaldıraç ≥1,3) MusicBrainz
  etiketi — skor pay × kaldıraç, yoksa "Casiopea · Plini tarzı". Sesten tür
  tahmini yok (2026-08-18). Kullanıcının verdiği ada dokunulmaz. Eşikler
  ölçülmedi; test kümesinde "rock" yerine "progressive metal"/"turkish rock"
  seçiyor.

## 2026-09-28 (11) — «Sayılarla sen», gelişmiş sayfalar sekmelere, müzisyen fotoğrafı

**İstek:** gelişmiş sayfaları kullanışlı hâle getirip ana menüye yedir; kullanıcı
kendini anlatan grafik ve istatistik görsün. Güçlü terim olabilir ama herkes
anlasın; ham terim (CLAP, `tekme_araligi`) ekrana çıkmasın. Müzisyenlerin
resmi gelsin.

**Gezinti.** Keşfet: Kaydır · Müzisyene göre · Sese göre · Liste hâlinde.
Listem: Listem · Ne tuttu?. Sen: Portren · Tarzların · Sayılarla · Çalış
tarzı · Etiketler. «Gelişmiş»te yalnız bakım kaldı (kümeleme ayrıntısı, veri
seti, eşleştirme, sözlük).

**`/istatistik` (`python/istatistik.py`).** Her kart: soru, büyük cevap, tek
grafik, katlanmış «Nasıl ölçtük?» (yöntemin adı burada: bulanık kümeleme,
bootstrap/Jaccard, Shannon/Hill sayısı, vuruş takibi, Wilson aralığı).
Tek seri grafikler, efsane yok; tepe değer turuncu, gerisi mürekkep mavisi;
değer üzerine gelince. Ses kartı TEK kaynaktan (K11). Türkçe ek sayıya göre
değiştiği için cümleler eksiz kuruldu («Her 10 albümünden 7 tanesi…»).

**Ham terim temizliği.** Ölçüt adları `ceviri.OLCUT_ADI` («Tekme Payı»),
roller `roller_adi`; kart gerekçelerinden «(CLAP)» ve «eksen» çıktı;
boş sayfalarda geliştirici komutu yerine düz açıklama.

**Müzisyen fotoğrafı (`python/kisi_gorsel.py`).** Önce MusicBrainz MBID →
Wikidata P18 → Wikimedia Commons (kimlikle eşleşir, açık lisans); yoksa
Deezer, yalnız TAM ad eşitliğinde. Ağ hatası «yok» diye yazılmaz. Sayfa
`/kisi-gorsel/<anahtar>` adresini tembel yükler; bulunamazsa yer tutucu
kalır. Bulut oturumunda dış ağ kapalıydı: yol sahte istemcilerle sınandı,
gerçek isabet oranı ÖLÇÜLMEDİ.

## 2026-09-28 (12) — Pano, anlaşılır profil grafikleri, tarz sağlığı, çevrimdışı sayfası

**Geri bildirim:** istatistik sayfası pano gibi olsun; davul haritası «PCA'ya
benziyor, neredeyse hiçbir şey anlatmıyor»; kümeleme gelişsin, bazı önerilerden
emin değil; telefonda «bağlantı yok».

- **Pano** (`/istatistik`): KPI şeridi (albüm, tarz/sağlam, ayrışma, yıl, beğeni),
  iki sütunlu kartlar. Tarzlar yığılmış çubukla (net ait / arada), köprü çiftleri,
  keşif kararları tek yığında. Tek renk ailesi (sıralı tonlar) + yazılı efsane.
- **Profil:** saçılım haritası ve sapma ısı haritası kaldırıldı. Yerine eksen
  başına «konum şeridi» (`profil.tarz_konumlari`, `grafik.konum_seridi`): her
  tarzın ortanca albümü, kütüphanedeki YÜZDELİK sırasıyla, iki anlamlı uç
  arasında; soluk bant çeyrekler arası. Birimsiz, eksenler arası aynı ölçek, K13.
- **Tarz sağlığı** (`istatistik.saglik`): sağlam / karışık (stabil ama ortalama
  en yüksek üyelik < 0,6) / oynak (bootstrap'ta dağılıyor). Pano ve Tarzlar
  sayfası uyarır. «Ayrışma» = ortalama en yüksek üyeliğin 1/c–1 arasına
  ölçeklenmişi (bölüntü katsayısının okunur hâli). Kümeleme YÖNTEMİ
  değişmedi: yeniden kümeleme gerçek veride ölçülmeden yapılmaz (K19) —
  kullanıcıyla konuşulacak.
- **Çevrimdışı sayfası** (SW v5): telefon internetsiz mi, sunucu mu kapalı
  ayırt ediyor, 15 sn'de bir yeniden deniyor. Mac pilde de boşta uyumasın diye
  `caffeinate -i -s`; `servis.sh durum` genel linki de denetliyor.

## 2026-09-28 (13) — Kümeleme araması, tema paleti, etkileşimli pano

**İstek:** «Yeniden güçlü bir kümeleme; grafik renkleri uygulamaya uysun;
alt alta/yan yana değil, gerçek bir pano.»

- **Kümeleme araması** (`python/kumeleme/arama.py`): bileşen (5,6,8,10,12) ×
  m (1,3–1,6) × c (2–12) = 220 aday. Geçerlilik: her küme bootstrap'ta sağlam
  VE en küçük küme ≥ max(5, %2·n). Sıralama: bulanık siluet (Campello &
  Hruschka 2006), ORTAK referans uzayında (ağırlıklı, indirgenmemiş matris,
  kosinüs) — her aday kendi PCA uzayında ölçülse kıyaslanamazdı. Dış ölçüt:
  kalabalık uyumu (PMI > 0 sanatçı çiftlerinin aynı tarzda olma oranı / Σp_k²).
  Seçim: en iyi siluetin 0,02 içindekilerden kalabalık uyumu en yüksek; yoksa
  en büyük c. Yapay veride (7 küme, 302 × 400) doğru c ~100 sn'de bulundu.
  GERÇEK VERİDE ÇALIŞTIRILMADI (bulut oturumunda data/ yok). `--yaz` olmadan
  yalnız rapor; yazınca `tasi` ile adlar/kararlar taşınır; sonra K19
  değerlendirmesiyle eski/yeni kıyaslanmalı.
- **Tema paleti** (`grafik.TARZ_RENKLERI`): İKİ AY kapak tonlarının 8 renklik,
  dataviz doğrulayıcısından geçen hâli (CVD ΔE ≥ 8,1; normal ΔE ≥ 22,9).
  Renk tarzın büyüklük sırasından, çalışma boyunca sabit; 9. tarz ve sonrası
  gri. Döngüsel renk (eski 12'li KATEGORIK) kaldırıldı: iki tarz aynı rengi
  alıyordu.
- **Etkileşimli pano** (`/istatistik`): tarz şeridi + tarz haritası
  (birlikte-üyelikten klasik MDS, kabarcık = albüm, çizgi = köprü) + seçili
  tarz paneli; seçim bütün grafiklerde (`data-tarz`) öbür tarzları soldurur,
  `#tarz-N` ile paylaşılır. Her grafik iki genişlikte çizilir (masa 620/480,
  telefon 360): SVG yazısı viewBox'la ölçeklendiği için tek çizim telefonda
  okunmuyordu.
- **Yöntem notu** hocalara danışmak için ayrı bir sayfa olarak hazırlandı
  (matris, hat, consensus yapılmadığı, açık sorular).

## 2026-09-28 (14) — Grafikler tarayıcıda: Chart.js (K15'in grafik kısmı değişti)

**Geri bildirim:** «Grafikler daha uyumlu görünmeli; daha güçlü, modern bir pano.»

**Teşhis:** sunucuda üretilen SVG viewBox'la ölçekleniyordu; aynı 12 px yazı
bir kartta ~9, ötekinde ~17 px çıkıyor, çizgi kalınlıkları grafikten grafiğe
değişiyordu. İki genişlikte çizmek (masa/telefon) yamaydı, kök sebebi çözmüyordu.

**Karar (kullanıcı seçti):** Chart.js 4.4.4, `web/statik/vendor/`e gömülü
(MIT, ~200 KB, dış sunucuya bağlanmaz; CSP `script-src 'self'` değişmedi).
K15'te Vega'yı eleyen iki gerekçe burada geçerli değil: tipografi ve renkler
`grafikler.js`te doğrudan stil.css tokenlarından okunuyor, boyut kabul edildi.
Seçenek olarak «kendi küçük çizicimiz» de sunuldu.

- Sunucu yalnız JSON TANIMI üretir (`{tur: harita|yigin_sutun|netlik|aralik|
  cubuk|halka|radar|kivilcim, ...}`), `_grafik.html` makrosu gömer; metinler
  sunucuda `t()` ile (K22). `tojson` `</script>`i kaçırıyor (test var).
- `web/grafik.py` yalnız palete indi; SVG çiziciler ve testleri kaldırıldı.
- Pano yeni kartlar: ses imzası (radar; tarzın ortanca albümünün kütüphane
  yüzdeliği, 50 = orta — K13), beğeni oranı seyri (kıvılcım, tarih değil karar
  sırası), kararlar halkası. Profil şeritleri ve «Ne tuttu?» aralıkları aynı
  çiziciye taşındı.

## 2026-09-28 (15) — Aramaya iki alternatif yöntem: spektral gömme ve konsensüs

**İstek:** arama Mac'te çalıştı; «bir de böyle deneyelim» → yöntem notundaki
alternatiflerden eklemek (kullanıcı seçti).

- **spektral:** PCA yerine kosinüs kNN (k=10) benzerlik grafının normalleştirilmiş
  Laplace'ından Ng–Jordan–Weiss gömmesi (`boyut_indirgeme.spektral_gomme`).
- **konsensus:** aynı c için bütün PCA koşularının (5 boyut × 4 m) keskin
  atamalarından ortak-atama matrisi, onun spektral gömmesinde FCM. Sağlamlığı
  iyimser (gömme tüm veriden).
- Üçü aynı ölçütler ve aynı seçim kuralıyla yarışıyor; `--yontemler` ile
  daraltılabilir. `--yaz` artık seçileni kendi uzayında yazıyor
  (`secileni_yaz`, üretimin yazma işlevlerini çağırır); calisma_id sonunda
  yöntem adı (ör. `-spektral12`, `-konsensus`).

**Seçim kuralında hata bulundu ve düzeltildi.** Siluet toleransı mutlak 0,02
idi. Seyrek veride siluetler ~0,07 olduğundan bu %30'luk bir pay demekti:
yapay veride (6 gizli grup) kural c=9 seçti. Tolerans göreli yapıldı (%5).

**Yapay sınama** (302 albüm, ~900 «müzisyen» sütunu, %2 dolu, ikili; albümün
kredilerinin belli bir payı kendi grubunun havuzundan):

| gerçek c | kendi-grup payı | seçilen | ARI | en iyi siluetli (c, ARI): PCA / spektral / konsensüs |
|---:|---:|---|---:|---|
| 6 | 0,8 | PCA 12, m 1,4, c 6 | 1,00 | (6, 1,00) / (6, 0,98) / (6, 1,00) |
| 9 | 0,7 | PCA 12, m 1,3, c 10 | 0,89 | (9, 0,83) / (9, 0,92) / (9, 0,85) |
| 4 | 0,6 | PCA 12, m 1,4, c 4 | 0,97 | (4, 0,97) / (4, 0,93) / (4, 0,97) |

Okuma: üç yöntem de gerçek c'yi en iyi siluetle buluyor; hiçbiri öbürlerine
açıkça üstün değil. Kalabalık verisi olmadan eşitlik bozucu «en büyük c»
9 grupluk senaryoda bir fazla (c=10) seçti — gerçek veride kalabalık uyumu
bu kararı veriyor. Yapay veri gerçek kütüphanenin yerini tutmaz: asıl karar
Mac'teki rapor + K19 değerlendirmesiyle.

## 2026-09-28 (16) — Gerçek veride arama: spektral kazandı, eski çalışma geçersizdi

Mac'te, Seto'nun kütüphanesinde (302 albüm × 1319 öznitelik, 935 kalabalık çifti):

| yöntem | en iyi geçerli | bulanık siluet | kalabalık uyumu | geçerli aday |
|---|---|---:|---:|---:|
| PCA | 10 boyut, m 1,3, c 10 | 0,136 | 1,72 | 79/220 |
| spektral | 12 boyut, m 1,4, c 12 | **0,142** | **2,05** | 129/220 |
| konsensüs | m 1,5, c 11 | 0,107 | 1,77 | 40/44 |

- **Etkin çalışma (PCA 8, m 1,4, c 12) GEÇERSİZDİ:** tarzların %33'ü bootstrap'ta
  oynak, en zayıf Jaccard 0,37 (siluet 0,135, kalabalık 1,84). Kullanıcının
  «bazı önerilerden emin değilim» gözleminin muhtemel kaynağı.
- Seçilen yazıldı: `20260928T190536-c12-m1.4-spektral12`, 50 bootstrap'ta
  12/12 tarz stabil. `tasi`: 4 ad taşındı, 4 ad taşınamadı (Jaccard < 0,5),
  100 karar taşındı.
- Eski çalışmanın K19 ölçümü (`--eksen` kapsamı): melez @50 0,08, yüzdelik
  0,118; liste @50 0,07; ses @50 0,05. YENİ çalışmanın ölçümü henüz yok —
  ilk deneme yer tutucu kimlikle koşuldu ve boş eksen haritasıyla rastgeleye
  yakın sonuç verdi (eksen kapsamı 0/147). `degerlendirme` artık bilinmeyen
  kimlikte duruyor.

## 2026-09-28 (17) — K19 kıyası: eski PCA çalışması ↔ yeni spektral çalışma

Aynı havuzlar (liste 2276, ses 2540, melez 3063), aynı 147 gizleme, eksen kapsamı
146/147 her ikisinde de.

| erişim | @50 eski → yeni | MRR eski → yeni | yüzdelik eski → yeni (küçük iyi) |
|---|---|---|---|
| liste birlikteliği | 0,07 → **0,15** | 0,008 → **0,013** | 0,121 → **0,094** |
| ses benzerliği | **0,05** → 0,02 | **0,005** → 0,003 | **0,076** → 0,094 |
| melez | 0,08 → 0,08 | **0,019** → 0,017 | 0,118 → **0,105** |

Okuma: liste yolu belirgin iyileşti (@50'de ~10 → ~22 sanatçı); ses yolu
kötüleşti (~7 → ~3); melez @50'de aynı, medyan sırada daha iyi. Beklenen bir
takas: spektral tarzlar kalabalıkla (kalabalık uyumu 2,05) daha çok, sesle
daha az örtüşüyor. n = 147 küçük; farklar yön göstergesi, kesin değil.

**Karar: spektral çalışma etkin kalır.** Gerekçe: liste yolu destedeki en
güçlü kaynak ve kazanç büyük; melezin medyan sırası iyileşti; ses kaybı mutlak
olarak küçük. Destede kaynak payını zaten gerçek kararlar belirliyor (K21,
Thompson) — ses yolu kötüleştiyse daha az kart alacak.

## 2026-09-28 (18) — Çok sesli ses kuralı, müzisyen bağlam süzgeci, pull kancası

**Geri bildirim:** (1) Joe Duplantier gibi çalanlara Lana Del Rey — Born to Die;
(2) progresif metal tarzında Gabi Hartmann, gerekçe tek albüm (Haken — The
Mountain); (3) «birkaç farklı ses üzerinden öner, tek şarkı değil»;
(4) «Sayılarla» ve «Çalış tarzı» açılmıyor.

- **Çok sesli kural** (`etiket_clap.komsu_cogunlugu`, `sanatci_sirala`,
  `SES_KURALI = "cok_sesli"`): parçanın en yakın 3 kütüphane albümünden ≥ 2'si
  eksende olmalı; skor eksendeki en yakınların ortalaması. Sanatçı ≥ 2 geçen
  parçayla önerilir (tek parçası olan ancak 3/3 ile); skor en iyi 3 parçanın
  ortalaması. Kart birden çok albümü sayar. **K19 notu:** kullanıcının açık
  isteğiyle ölçümden ÖNCE varsayılan yapıldı; `degerlendirme` artık varsayılan
  olarak bu kuralı ölçüyor (`--ses-kural en_yakin_eksen` eskisi). Kıyas bekliyor.
  Mevcut adaylar eski kuralla üretildi; yeniden üretim gerekir.
- **Müzisyen bağlam süzgeci** (`muzisyen.baglam_benzerligi`, `BAGLAM_ESIGI`):
  icra profili ~10 sayı; aday ayrıca SESİ bakımından müzisyenin albümlerine
  adaylar arasında üst yarıda olmalı (CLAP, çalma listesi parçaları). Gömüsü
  olmayan aday elenmez, sona gider. Müzisyen destesinin ölçüm düzeni yok —
  ÖLÇÜLMEDİ.
- **Sayfalar açılmıyordu:** bulutta aynı kod ve gerçeğe benzer veriyle iki
  sayfa da 200 döndü. En olası sebep: `git pull` sonrası sunucu yeniden
  başlatılmadı (şablonlar taze, Python kodu eski). `servis.sh yeniden` ve
  `servis.sh kanca` (git post-merge kancası) eklendi; `yayinla` kancayı kurar.

### 2026-09-28 (19) — Çok sesli kural ölçüldü ve kalıyor

Spektral çalışmada (K19), aynı havuzla, yalnız ses kuralı değişerek:

| erişim | kural | @50 | MRR | medyan sıra | yüzdelik |
|---|---|---|---|---|---|
| ses | en yakın eksen (eski) | 0.02 | 0.003 | 238 | 0.094 |
| ses | çok sesli (yeni) | 0.03 | 0.004 | 114 | **0.045** |
| melez | en yakın eksen (eski) | 0.08 | 0.016 | 322 | 0.105 |
| melez | çok sesli (yeni) | 0.08 | 0.014 | 234 | **0.076** |

Liste yolu değişmedi (0.096) — kıyas temiz. Yeni kural gizlenen sanatçıyı
ortalamada iki kat yukarı taşıyor; ilk 10'da fark yok (n küçük). Karar: kalır.
Komut satırı çıktısı artık arayüzle aynı cümleyi (`gerekce.py`) basıyor.

### 2026-09-29 (20) — Spotify aktarımında zaman penceresi

**Geri bildirim:** «Buradaki bazı şarkıları en son 2 yıl önce dinledim.»
Kaydedilmiş ama artık dinlenmeyen albüm bugünkü zevki temsil etmiyor (K17'nin
sınırı: sahiplik tercihtir, ama tarihi vardır).

- Aktarım ikiye bölündü: `--onizle` Spotify'ı okuyup her sinyali «kaç gün
  önce» ile `{id}.spotify.json`a yazar ve `secim` durumunda durur; kullanıcı
  `/basla`da sürgüyle pencereyi seçer (1, 3, 6 ay; 1, 2, 3, 5 yıl; hepsi);
  `--ay N` hattı yalnız pencere içiyle sürdürür (`zamana_gore`).
- Tarihler: kayıtlı albüm → kaydetme; son çalınan → çalma anı; KENDİ çalma
  listesi → parçanın eklenme tarihi (yeni kapsam `playlist-read-private`,
  `-collaborative`; takip edilen editör listeleri alınmaz — tarih küratörün).
  En çok dinlenenler için Spotify tarih vermiyor: kısa/orta/uzun ≈ 28/182/365
  gün (yaklaşık, arayüzde yazılı). Tarihsiz sinyal yalnız «hepsi»nde girer.
- Liste parçaları sanatçı başına TEK albüme iner (en çok parçası olan),
  tavan 250 albüm: her albüm gömü ister.
- Daha dar pencereyle yeniden aktarımda pencere dışına düşen `spotify*`
  kaynaklı albümler kütüphaneden çıkar; elle liste ve yerel taramaya dokunulmaz.
- Eski bağlantının yetkisinde liste kapsamı yok: listeler atlanır, sayfa
  yeniden bağlanmayı önerir. Etkisi ÖLÇÜLMEDİ (Spotify'lı kullanıcı verisi yok).

### 2026-10-20 (21) — Destede kaynak uzlaşması; geri bildirim ölçeği aykırı değere dayanıklı

**İstek:** «Öneriler çok tutarlı ve güçlü olsun; daha stabil, daha iyi seçim.»

- **Uzlaşma ödülü** (`kesif.UZLASMA_AGIRLIGI`, `sanatci_aileleri`): bir sanatçıya
  birbirinden habersiz kanıt aileleri (liste, ses, kredi, sahne, uzaklık) varıyorsa
  strateji içi sırada her ek aile için +0,5 σ, en çok 2 aile (tavan 1 σ). Satırın
  KENDİ ailesi sayılmaz: melez zaten liste+sesi kaynaştırıyor, iki kez ödüllenmez.
  σ = 0 iken uzlaşma eşitlik bozucu. Kart gerekçesi ek aileleri söylüyor
  (`gerekce.uzlasma_cumlesi`).
- **ÖLÇÜLMEDİ** — kullanıcının açık isteğiyle varsayılan (2026-09-28 (18) ile aynı
  istisna). Ölçümü gerçek kararlardan: `kesif.uzlasma_isabeti` «tek yol» ↔
  «birden çok yol» zevk isabeti, Wilson aralığıyla; Sayılarla sayfasında yollar
  grafiğine ekleniyor (grup başına ≥ 4 karar). Birden çok yolun isabeti tek
  yolunkinden yüksek değilse ödül kaldırılır.
- **Geri bildirim ölçeği** (`geri_bildirim.yakinlik_etkisi`): [-1, +1] ölçeği en büyük
  |fark| yerine 90. yüzdelikten, kırpılarak. Tek aykırı aday eskiden tüm kaymaları
  sıfıra eziyordu; her yeni kararla sıra sıçrıyordu.

### 2026-10-20 (22) — Araştırma, sınama sızıntısı, motor

**İstek:** «Bütün öneri sistemleri makalelerini oku, forumları oku, güçlü bir
motor inşa et, o motor üzerinden ilerleyelim.» Altı araştırma ajanı
(`docs/arastirma/`), ~210 arama. Tam metin okunamadı (WebFetch DNS, ağ
politikası); bulgular özet düzeyinde ve raporlarda işaretli.

- **Sınama SIZINTISI (iki ajan bağımsız buldu, kodda doğrulandı).** Listeler
  kütüphane sanatçılarının adıyla aranarak toplandı; gizlenen sanatçının
  aramasıyla bulunmuş listeler katmanda kalıyordu. `sizinti_listeleri`:
  liste ancak gizlenen DIŞINDA bir sanatçının araması da bulduysa kalır
  (önbellekteki arama yanıtlarından; yoksa `tohum_sanatci`). Ses havuzunda
  yalnız o listelerden gelen parçalar da düşer. **Varsayılan açık.** Bu tarihten
  önceki bütün K19 sayıları eski protokolle; kıyas için `--eski-protokol`.
- **Motor** (`python/motor.py`).
  - Erişim yolları: RP3β (α liste boyutu cezası, β popülerlik cezası) ve EASE
    (Woodbury formu, 482×482 ters alma). Dil ve ruh hâli listelerinin ağırlığı
    kısılıyor; başlıkta tarz sözcüğü varsa liste bağlam sayılmaz.
  - Füzyon: koşullu logit. Öznitelikler dört yolun sıra puanı, ortak liste
    sayısı, bağlı tohum payı ve popülerlik.
  - Öncül şimdiki melez (liste 1 : ses 2) ve λ iç CV'yle seçiliyor. λ → ∞
    iken motor melezle aynı.
  - Popülerlik öznitelik değil. PDA (eğitimde kullan, puanlamada kapat) yapılı
    yapay veride motoru çökertti (MRR 0,031 → 0,003): ortak liste sayısı
    popülerlikle ilişkili, biri kapatılınca öteki popüler sanatçıyı öne itti.
    Popülerlik cezası RP3β'nın β'sında.
  - Bütün ayarlar (α, β, bağlam ağırlığı, λ, θ) 10 katlı dış CV'nin her katında
    yalnız eğitim sorgularında seçiliyor; rapor edilen sayılar dışarıdaki sorgularda.
  - Kıyas eşli: işaret çevirmeli permütasyon ve eşli bootstrap.
- **ÖLÇÜLMEDİ** (bulutta veri yok). Destede `motor` kaynağı eklendi; payını
  Thompson gerçek kararlardan belirliyor. Mac'te sırayla:
  1. `python -m python.degerlendirme --motor --olcut npmi --buzulme 1 --melez-agirlik 1,2`
  2. `python -m python.motor --egit` (ayar `data/cache/motor.json`'a yazılır)
  3. `python -m python.discover.adaylar --tum-eksenler --strateji motor`
- **CLAP tekrarlanabilir değildi.** HF `ClapFeatureExtractor` 10 sn'den uzun
  girdiyi tohumsuz `np.random` ile kesiyor (kaynak kodda doğrulandı). Artık sabit
  10 sn pencereler alınıp ortalanıyor. Kütüphane ve havuz BİRLİKTE yeniden
  gömülmeli (`--gomu --yeniden`, `--parca-gomu --yeniden`). Ardından ses yolu
  yeniden ölçülmeli.
- **Kaynak notları (doğrulanmadı, `docs/arastirma/5-*`):**
  - Discogs API koşulları saklama süresini sınırlıyor olabilir; K5 bununla çelişebilir.
    CC0 aylık dökümler bu soruyu ortadan kaldırıyor.
  - ListenBrainz popülerlik ve radyo uçlarının bir kısmı artık jeton istiyor.
  - AcousticBrainz API'si «şimdilik» açık; döküm yedeklenmeli.

### 2026-11-06 (23) — Motor kod incelemesi, insan çifti sınama kümesi

**Kod incelemesi.** Motor kodu dört boyutta (matematik, ölçüm geçerliliği, üretim,
proje kuralları) incelendi; 31 bulgu çıktı. Çürütme turu harcama sınırına takıldı,
yalnız biri üç bağımsız sınamadan geçti. Kalanlar elle, kodda tek tek doğrulandı.
Gerçek olanlar düzeltildi:

- **Ölçüm.**
  - Ses yolunda sızan listeden gelen parça NaN yapılıp sanatçının parça sayısında
    kalıyordu; tek parça kuralı gizlenene hiç uygulanamıyordu (üç sınamadan geçen).
    Düşen parça artık hiç verilmiyor.
  - CLAP havuzuna girme eşiği (≥ 3 liste, `PARCA_ASGARI_LISTE`) katmanda yeniden
    uygulanıyor.
  - Adında gizlenenin adı geçen aramalar («Allan Holdsworth & Gordon Beck») da
    gizlenenin araması sayılıyor.
  - RP3β/EASE'de sıra, tavan ve yüzdelik kesilmemiş skor desteğinden
    (`motor.tam_sira`) ve sıranın geldiği katın ızgarasıyla hesaplanıyor.
  - Permütasyon p-değeri Phipson & Smyth'e göre hiç 0 olmuyor; boş kıyas p=1.
  - Raporun iç içe CV iddiası daraltıldı: öncülün yönü ve liste ayarları önceki
    çalışmalarda tüm sorgularda seçilmişti.
- **Öğrenme.**
  - Öncül cezası ‖θ−μ‖² ölçeği yönle karıştırıyordu: yön doğru olsa bile CV
    μ'yü seçmiyordu. Ceza artık yalnız μ'ya dik bileşende.
  - λ iç katlarda MRR ile seçiliyor; eşitlikte büyük λ, yani öncüle yakın olan.
- **Üretim.**
  - EASE artık kendi ölçülen bağlam ağırlığıyla koşuyor.
  - Bir yol ancak ilk 48 sırada (melezin derinliği) ve liste grafiği yolları için
    en az 2 ayrı ortak listeyle karta «kaynak» sayılıyor. Önceden 1000 derinlikteki
    tek liste sahte uzlaşma üretiyordu; Sezen Aksu vakası tekrar ediyordu.
  - Kanıtı olmayan aday kart olmuyor.
  - Çalınabilirlik süzgeci adet kesiminden önce uygulanıyor.
  - **Ayar kullanıcıya özgü** (`{id}.motor.json`, K20).
  - **Motor ancak o kütüphanede ölçülüp ayarlandıktan sonra aday yazıyor (K19).**
    Önceden aktarım ve «büyüt» onu ölçülmeden üretime sokuyordu.
- **Deste.**
  - Uzlaşma ödülü σ yerine sıra uzayında: aile başına 2 basamak, en çok 4.
    σ'lı ödül 1/basamak skorlarında 12. kartı 3. sıraya sıçratıyordu.
  - `uzlasma_isabeti` artık ödülün uygulandığı grubu ölçüyor.
  - Satırın kendi kanıt ailesi bir kez ayrıştırılıyor.
- **Metin (K22).**
  - «2,00 listede» düzeltildi.
  - Zayıf kanıt eşiği AYRI ortak liste sayısıyla (`tekil_ortak_liste`).
  - Uzlaşma cümlesi: da/de ünlü uyumu, ve/and, points/point.
  - Sayıya dayanmayan popülerlik cümlesi kaldırıldı.
  - Tohum adları kütüphanedeki yazımla.
- **CLAP.** Pencereler sona hizalı kuyruk penceresi alıyor (kalan ≥ 2 sn).

Düzeltilmeyen: yoğun matris belleği (ortak havuz 5 kullanıcıda ~3000 liste ×
50 bin sanatçıya çıkarsa EASE ~3 GB). Şimdilik m = 482; büyüyünce seyrek matrise geçilir.

**İnsan çifti sınama kümesi** (`docs/arastirma/insan-ciftleri.csv`,
`degerlendirme --ciftler`).
- Kaynak: forumlardaki «X'i seven Y'yi dener» önerileri. 41 iplik (Metal-Archives,
  Ultimate-Guitar, DonanımHaber, MusicBanter, Physics Forums) tam okundu. Reddit
  giriş duvarı yüzünden okunamadı; aşılmaya çalışılmadı.
- 306 çift ayrıştırıldı. 130 çekirdek çiftin her biri kaynak ipliği yeniden okuyan
  ayrı bir ajanla, çürütmeye yönelik doğrulandı:

  | sonuç | çift |
  |---|---:|
  | doğrulandı | 86 |
  | onay sayısı daha az | 20 |
  | OP kararı farklı | 21 |
  | bulunamadı | 3 |

- Bir tohum hatası düzeltildi: t=990479'da Shawn Lane öneri, tohum değil.
- Sınamaya 127 çift giriyor (21 olumsuz).
- Ölçüt kütüphaneden bağımsız: sorgu çiftin tohumları, ölçülen yöntemin benzerlik
  bilgisi. Olumsuzlar için «olumsuz @50» kullanılıyor (küçük iyi, havuz boyundan
  bağımsız).
- Sınır: metal ağırlıklı, 2009–2018 forumları; J-füzyon (5) ve hip-hop (2) çok az.

### 2026-11-07 (24) — Dış komşuluk yolları; iki sınamada en iyi yapı

**Yeni yollar** (`python/discover/komsuluk.py`). Üçü de motorun özniteliği oldu:
- Deezer `artist/{id}/related` (sıralı benzer sanatçılar), kanıt ailesi «sahne».
- ListenBrainz labs similar-artists, «sahne».
- MusicBrainz kadro grafiği (`member of band` 1,0; `supporting musician` 0,5), «kredi».
  İlişkiler CC0.
- Tohumlar arası birleşim RRF (k = 60). Hata veren kaynak o sanatçı için boş geçer;
  MusicBrainz'in yük altında verdiği 503 «search-shed» önbelleğe yazılmaz.
- User-Agent'ta e-posta yok: `onbellek.ajan()` ortam değişkeni ya da depo adresi.

**Sınama 1 — insan çiftleri** (gerçek açık veri, kütüphaneden bağımsız).
- 127 çiftin 106'sı ölçülebildi; kalanının önerisi hiçbir grafikte yok.
- Birleşim her tohum grubu dışarıda bırakılarak öğrenildi (iç içe).

| yol | tavan | @10 | @50 | NDCG | olumsuz @50 |
|---|---:|---:|---:|---:|---:|
| çalma listesi (npmi) | 6 | %6 | %6 | 0,038 | %0 |
| RP3β | 16 | %5 | %13 | 0,053 | %10 |
| EASE | 20 | %7 | %13 | 0,063 | %10 |
| Deezer benzerleri | 26 | %13 | %25 | 0,091 | %19 |
| ListenBrainz | 55 | %11 | %34 | 0,138 | %33 |
| MusicBrainz kadrosu | 13 | %5 | %10 | 0,035 | %10 |
| eşit ağırlıklı RRF | 66 | %13 | %37 | 0,151 | %24 |
| **öğrenilmiş birleşim** | **66** | **%14** | **%40** | **0,159** | %33 |

- Birleşim − liste: MRR +0,030, %95 [−0,006, +0,066], p = 0,10. Yön tutarlı,
  n = 106'da anlamlı değil.
- Ağırlıklar: ListenBrainz 2,18 · Deezer 1,43 · kadro 1,17 · RP3β 0,78 · liste 0,74 · EASE 0,50.
- Bedel: kalabalık yolları forumun reddettiği önerileri de yukarı taşıyor
  (olumsuz @50 %33). Kalabalık «benzer» ile «popüler komşu»yu ayırmıyor.

**Sınama 2 — kütüphane gizleme sınaması, Drive klasör adlarından** (103 sanatçı,
yalnız adlar: ses yolu YOK, melez = liste). `scripts/kutuphane_kiyasi.py`.

| yol | tavan | @10 | @50 | MRR | yüzdelik |
|---|---:|---:|---:|---:|---:|
| çalma listesi (npmi) | 48 | %14 | %24 | 0,056 | 0,032 |
| RP3β | 61 | %17 | %26 | 0,054 | 0,039 |
| EASE | 63 | %17 | %27 | 0,065 | 0,021 |
| Deezer benzerleri | 49 | %13 | %34 | 0,061 | 0,168 |
| ListenBrainz | 68 | %19 | %35 | 0,058 | 0,084 |
| MusicBrainz kadrosu | 18 | %4 | %9 | 0,016 | 0,137 |
| **motor** | **76** | **%22** | **%42** | **0,079** | 0,023 |

- motor − melez: MRR +0,024, %95 [−0,009, +0,059], p = 0,19.
- motor − RP3β: +0,025 [+0,004, +0,051], p = 0,03.
- kadro − liste: −0,039 [−0,077, −0,005], p = 0,03. Kadro tek başına zayıf; motorda
  küçük ağırlıkla kalıyor (0,61).
- Ağırlıklar: ListenBrainz 2,46 · Deezer 1,67 · liste 0,97 · kadro 0,61 · RP3β 0,36 ·
  EASE 0,03. Ses ağırlığı (2,00) öncülde kaldı, çünkü bu sınamada ses verisi yok.

**Sınama 3 — gerçek kütüphane, gizleme sınaması** (Drive'daki 2026-10-02 veri kopyası:
147 sanatçı, 302 albüm, 793 çalma listesi, CLAP gömüleri dahil; bulutta).

| yol | tavan | @10 | @50 | MRR | yüzdelik |
|---|---:|---:|---:|---:|---:|
| çalma listesi (npmi) | 100 | %14 | %29 | 0,075 | 0,029 |
| ses benzerliği | 69 | %0 | %1 | 0,001 | 0,104 |
| melez (eski ana yol) | 101 | %3 | %15 | 0,012 | 0,036 |
| RP3β | 111 | %24 | %35 | 0,144 | 0,012 |
| EASE | 108 | %22 | %39 | 0,140 | 0,007 |
| Deezer benzerleri | 90 | %21 | %41 | 0,126 | 0,136 |
| ListenBrainz | 106 | %18 | %37 | 0,089 | 0,085 |
| MusicBrainz kadrosu | 40 | %7 | %14 | 0,044 | 0,125 |
| **motor** | **121** | **%25** | **%51** | **0,152** | 0,010 |

- motor − melez: MRR +0,140 [+0,097, +0,187], p < 0,001. motor − RP3β: +0,008 (belirsiz).
- Ağırlıklar: ListenBrainz 2,65 · Deezer 2,59 · EASE 2,06 · kadro 1,94 · RP3β 0,89 ·
  liste −0,76 · ses −1,20. Ses yolu erişimde işe yaramıyor; eski CLAP gömüleri
  rastgele kesimle üretilmişti (K24), Mac'te `--yeniden` ile tazelenmeli.

**Sınama 4 — gerçek kararlar** (`degerlendirme.karar_sinamasi`; 23 sorgu, 61 beğendim,
86 tutmadı; aynı sorguda beğenileni geçilenin üstüne koyma AUC'si).
- Bütün yollar 0,5'in altında: RP3β 0,356 · EASE 0,345 · liste 0,363 · ses 0,429 ·
  Deezer 0,451 · melez 0,396 · motor 0,387. Gösterilmiş kartlar arasında daha güçlü
  bağlı (daha popüler) sanatçı daha sık geçiliyor.
- Popülerlik tek başına (az bilinen önde): **AUC 0,706 [0,579, 0,808]**. Liste sayısı
  medyanı: beğendim 2 · tutmadı 4 · zaten biliyorum 25.
- Kaynak başına beğeni (sanatçı düzeyi): ses %49 [38–60] · melez %40 [31–50] · liste
  %33 [21–48]. Uzlaşma ödülü: tek %38, çok %39 (n = 31), fark yok; yeni aileler
  (sahne, kredi) karar biriktikçe yeniden ölçülecek.

**Karar: keşif cezası.** Motor skoru − γ·log(1 + liste sayısı) (`motor.populerlik`;
grafikte olmayan aday havuz medyanını alır). γ küçükten büyüğe sınanıyor, beğeni
kazancının aralığının sıfırı ilk dışladığı değer üretime giriyor (en küçük etkili doz;
çoklu sınama düzeltmesi yok, bu yüzden örnek dışı yön de raporlanıyor).

| γ | beğeni AUC | kazanç [%95] | gizleme MRR | gizleme @50 |
|---|---:|---:|---:|---:|
| 0 | 0,387 | — | 0,152 | %51 |
| 0,25 | 0,401 | +0,015 [−0,011, +0,044] | 0,153 | %52 |
| **0,5** | **0,420** | **+0,033 [+0,003, +0,067]** | 0,140 | %53 |
| 1 | 0,423 | +0,036 [−0,014, +0,082] | 0,103 | %50 |
| 4 | 0,471 | +0,084 [+0,000, +0,158] | 0,028 | %14 |

- Üretimde γ = 0,5: beğeni kazancı anlamlı, erişim bedeli küçük (MRR −0,012, @50 +2 puan).
- Sorgu dışarıda bırakılarak seçilen γ 23 sorgunun 23'ünde 4 (yön sağlam; büyüklük
  erişim bedeli yüzünden küçük tutuldu).
- Sınır: kartlar o günün stratejilerinden geldi (seçim yanlılığı). Motorun kendi
  kartları kaydırıldıkça yeniden ölçülecek.

**Seçilen yapı:** motor (7 yolun öğrenilmiş birleşimi) + keşif cezası. Üç erişim
sınamasında da en iyi ya da en iyiyle aynı (gerçek kütüphane MRR 0,152 vs melez 0,012;
Drive adları 0,079 vs 0,056; insan çiftlerinde öğrenilmiş birleşim NDCG 0,159).
Beğeni tarafını deste yönetiyor: kaynaklar arası Thompson örneklemesi gerçek
kararlardan (K21), motor bir kaynak olarak yarışıyor.

### 2026-11-08 (25) — Kümeleme girdisi ölçüldü, üretime girmedi; keşif cezasına erişim tavanı

Kullanıcının sorusu: «Kümeleme bazlı öneri kalktı mı? O verileri modele girdi yapsak?»
Kümeleme kalkmadı, sistemin iskeleti: eksenler (Keşfet'teki tarz çipleri) ve her
eksenin sorgusu (tohum sanatçılar) ondan geliyor. Motor yalnız eksen içi sıralamayı yapıyor.

**Denenen girdi: eksen uyumu** (`motor.uyum_vektoru`, K3). Aday, kütüphanedeki
çalma listesi komşularının bulanık eksen üyeliklerini (ortak liste sayısı ağırlıklı)
devralıyor; bunun tohumların ortalama üyeliğiyle kosinüsü öznitelik. Beklenti: her
eksenin listesinde geçen popüler ama yayvan sanatçı geri düşer.

Gerçek veride, aynı koşuda eşli (iç içe CV):
- Gizleme: girdili MRR 0,135, girdisiz 0,155; fark −0,021 [−0,039, −0,005], p = 0,015
  (son koşu; ilk denemede −0,024, p = 0,008). @50 ikisinde de %51; kayıp üst
  sıralarda (@1: 0,05'e karşı 0,10).
- Kararlar: AUC 0,401'e karşı 0,387; +0,015 [−0,013, +0,053], anlamlı değil.
- **Karar: üretime girmedi** (K19). `--egit` onu her seferinde «motor_uyumlu» adıyla
  yeniden ölçer; Mac'te taze veriyle (yeni CLAP gömüleri) kazandırırsa yeniden bakılır.

**Yan bulgu ve düzeltme.** İlk denemede girdili model üretimdeydi ve «en küçük etkili
doz» kuralı γ = 2'yi seçti; gizleme MRR'si 0,131 → 0,050'ye, @50 %51 → %33'e düştü. Beğeni kazancı sıralamayı
popülerliğe teslim ederek alınıyordu. Kural: erişimi (gizleme MRR'si) %10'dan fazla
düşüren γ aday olamaz (`motor.ERISIM_BEDELI_TAVANI`). Girdisiz modelde seçim değişmiyor
(γ = 0,5: MRR 0,152 → 0,140, %8).

**Test hijyeni.** İki web testi oturum ara katmanı üzerinden depo kökünde
`data/db/ortak.sqlite` yaratıyordu (Mac'te gerçek ortak veritabanı). `tests/conftest.py`
ortak ve kullanıcı yollarını her testte geçici dizine yönlendiriyor.
### 2026-11-13 (26) — Plak katmanı: derinlik, yeni tema değil

**İstek:** «Tasarım tarafını güncellemek istiyorum… müzikle alakalı olsun,
güzel olsun, 3D bile olabilir.»

- **Tema değiştirilmedi.** İKİ AY altı hafta önce seçildi, token disiplini
  sağlam; dördüncü kez sıfırdan boyamak yerine temanın «ortada tek nesne»
  kuralı müziğe bağlandı: nesne artık plak kılıfı.
- **Keşfet:** kapağın arkasında plak; çalarken dışarı kayar, göbek etiketi
  (kapağın kendisi) 1,8 sn'de bir tur döner. Kart `perspective` içinde;
  fareyle eğilir, sürüklenirken `rotateY` alır, üstünde ışık gezer.
  `.caliyor` yalnız `<audio>` olaylarının yansıması (K23: süs durum taşımaz).
- **Sen → Müzik evrenin:** `sen.evren` üyelik matrisini (K3) SVD ile üç
  boyuta indirir; işaret sabit (aynı veri aynı harita), açıklanan değişim payı
  arayüzde yazılı. En az 4 tarz ve 8 albüm ister (c tarz → en çok c−1 boyut).
  Renkler `TARZ_RENKLERI`; kâğıt zeminde, çünkü palet kâğıtta doğrulandı.
- **Elenenler:** three.js/WebGL (≈600 KB, birkaç yüz nokta için gereksiz);
  ses analizörüyle tepki veren görsel (önizlemeler çapraz kökten, CORS'suz
  `AnalyserNode` sıfır okur — sahte hareket «tutulamayacak söz» olurdu).
- **Sınanmayan:** gerçek 302 albümlük kütüphanede evrenin okunurluğu (bulutta
  sentetik 43 albümle bakıldı) ve gerçek cihazda çalarken dönüş (başsız
  tarayıcı önizlemeyi çalmadı; sınıf elle verilerek görüntülendi).

### 2026-11-13 (27) — Tek komut, bağlam listesi ölçümü, bulut için veri paketi

- **`./calistir.sh`**: sanal ortamı gerekirse kurar, sunucuyu kullanıcının
  kendi `data/`sıyla açar, hazır olunca tarayıcıyı açar. Örnek verili bir demo
  modu yazılıp aynı gün SİLİNDİ (kullanıcı: «zaten verimiz var»); ayrıca
  sunucu demo sırasında depo kökünde `data/cache` açıyordu.
- **Bağlam listeleri** (`calma_listesi.baglam_turu`, `sanatci_kumeleri`):
  başlığı dil ya da ruh hâli/etkinlik söyleyen listeler sınıflanıyor;
  `degerlendirme --baglam-disi dil|ruh|hepsi` onları saymadan ölçer.
  VARSAYILAN DEĞİŞMEDİ (K19) — «Sıradaki işler» 2'nin ölçüm aracı. Üretim
  (`birliktelik`) aynı parametreyi alıyor ama kimse geçirmiyor. Yan kazanç:
  `pmi_tablosu` listeleri artık üretimin işleviyle okuyor (kopya azaldı).
  **ÖLÇÜLMEDİ:** bulut oturumunda gerçek veri yok.
- **Neden ölçülemedi:** `data/db` Drive'da duruyor ama bağlayıcı dosya başına
  10 MB'ı geçirmiyor (ortak.sqlite 28 MB, 1.sqlite 12 MB). `scripts/bulut_paketi.sh`
  yayın paketini 9 MB'lık parçalara bölüp Drive'a koyar; sonraki oturum
  parçaları indirip birleştirir ve K19 ölçümlerini gerçek veride koşar.
- **Listem:** kapağın arkasında plak ucu; boş raf çizimli ve tek eylemli.

### 2026-11-28 (28) — Liste yolu: bağlar toplanıyor, ölçüm sızıntısız ve üretimle aynı

**İstek:** «En güçlü, en sağlam öneri motoru, en ilgi çekici tasarımla.»
Gerçek veri bulut oturumuna gelmedi (Drive bağlayıcısı 10 MB sınırı); ölçüm
herkese açık bir sınama yatağında yapıldı ve kullanıcının Mac'inde aynı komutla
doğrulanacak.

**Sınama yatağı** (`scripts/acik_sinama.py`): iki uydurma dinleyici — A, proje
sahibinin türlerine yakın (124 sanatçı, 10 eksen); B bambaşka (120 sanatçı,
10 eksen) — ve projenin kendi hasat koduyla Deezer listeleri (423 + 393 liste).
Eksenler elle seçilmiş tür gruplarıdır, FCM değil; ses yolu ölçülmez (gömü yok).

**Bulunanlar, üçü de ölçüm düzeneğinde:**
1. *Sızıntı.* Listeler kütüphane sanatçılarının ADIYLA aranıyor; gizlenen
   sanatçının kendi aramasıyla gelmiş liste derlemde kalıyordu. Gerçekte hiç
   duymadığın sanatçı için öyle liste olmaz. Sıkı protokol (varsayılan) bu
   listeleri gizleme başına çıkarır — hem liste hem ses havuzundan. Etkisi
   (MRR, sıkı − gevşek): A −0,017 [−0,045 +0,013], B −0,043 [−0,072 −0,014].
   Sızıntı yalnız seviyeyi değil KARARI da bozuyordu: gevşek protokolde
   B'de `norm2`nin kazancı anlamsız görünüyordu (+0,032 [−0,018 +0,082]).
   Tutucu: listeyi ilk bulan arama kayıtlı, sayılar alt sınır.
2. *Varsayılanlar üretimde değildi.* `python -m python.degerlendirme`
   bayraksız ham PMI'yı, büzülmesiz ve 1:1 melezle ölçüyordu; üretim npmi,
   k=1 ve 1:2 kullanıyor. Artık varsayılanlar üretimin sabitleri; liste yolu
   üretimin `birliktelik` + `birliktelik_sirala` işlevlerini çağırıyor (K19).
3. *Tohum farkı.* Üretim eksenin en çok albümü olan 8 sanatçısını tohum
   alıyordu, ölçüm eksenin tamamını. Üretim artık tamamını alıyor.

**Yöntem: bağların toplanışı** (`calma_listesi.LISTE_TOPLAMA`). Eskiden en
güçlü TEK bağ (MAX). Sıkı protokol, eşli bootstrap (birim: gizlenen sanatçı, %90):

| | A: MRR | A: @10 | B: MRR | B: @10 | ilk 10 görünürlük (A / B) |
|---|---|---|---|---|---|
| max (eski) | 0,219 | 0,47 | 0,167 | 0,37 | 4 / 6 |
| **norm2** | **0,301** | 0,52 | **0,226** | 0,46 | 5 / 6 |
| toplam | 0,290 | 0,54 | 0,238 | 0,44 | 6 / 6 |
| norm2 − max | +0,082 [+0,047 +0,118] | +0,056 [0 +0,113] | +0,059 [+0,016 +0,104] | +0,092 [+0,033 +0,150] | |

`toplam` ile `norm2` ayrılamıyor (A −0,011 [−0,033 +0,011], B +0,012
[−0,005 +0,030]). `norm2` seçildi: sanatçı başına görünürlük artışı yarı
yarıya (A +0,95 [+0,65 +1,26] vs +1,77; B +0,55 vs +0,73) — ölçüt «hiç
duymadığım sanatçı», popülerlik bir bedel. İkisi de kütüphanenin kendi
medyanının (8) altında. Denenip ELENENLER (iki kişilikte de tutarlı kazanç
yok ya da kayıp): bağlam listelerini dışlamak (dil/ruh hâli), liste ağırlığı
(`log`, `ters`), asgari liste 1 ya da 3, LSA gömüsü (çok kötü), yeniden
başlatmalı rastgele yürüyüş (A'da anlamsız, B'de iyi — tutarsız), gömüyle RRF.

**Kart dürüstlüğü (K7).** «N ayrı listede birlikte» çift sayılarının
toplamıydı: iki eksen sanatçısını birden içeren liste iki kez sayılıyordu ve
«≤3 liste = zayıf kanıt» uyarısını gizleyebiliyordu. Artık gerçekten AYRI
liste sayısı. Gerekçe, birden çok bağı olan adayda «tarzının k sanatçısına
bağlı; en güçlü bağ» diyor.

**Doğrulama (kullanıcının Mac'inde):**
`python -m python.degerlendirme --liste-toplama max,norm2` — iki ayarı aynı
gizlemelerde koşar, eşli farkı yazar. Gerçek veride `norm2` kaybederse
`LISTE_TOPLAMA = "max"` geri alınır. Mevcut adaylar eski kuralla üretildi:
`python -m python.discover.adaylar --tum-eksenler`.

**Tasarım (K23'ün devamı):** Keşfet kartı iki yüzlü — gerekçeye ya da
«Neden?» etiketine dokununca (ya da N) kart döner, arkada «iç kapak»:
gerekçenin tamamı ve dayandığı sayılar künye satırlarında (`gerekce.kanit`;
cümleyle AYNI dayanaktan, yeni iddia yok; çapasız CLAP skoru bilerek
gösterilmez, K13). «Müzik evrenin»: tarz adları merkezlerinde, dokunulan
albüm yan panelde kapağı ve 30 sn önizlemesiyle kılıftan çıkan plak olarak;
lejant bir tarzı süzer. Deste yüklenirken pikapta plak döner; az hareket
tercihinde dönen plaklar durur.

### 2026-11-29 (29) — Gerçek veride ölçüldü: melez norm2, tek başına liste yolu max

Kullanıcı (28)'teki kapıyı kendi Mac'inde koştu
(`python -m python.degerlendirme --liste-toplama max,norm2`; 147 sanatçı,
793 liste, 288 kütüphane + 4.534 havuz gömüsü; sıkı protokol):

| yol | toplama | tavan | @10 | @50 | MRR | ilk 10 görünürlük |
|---|---|---|---|---|---|---|
| liste | max | 99/147 | 0,14 | 0,29 | 0,074 | 10 |
| liste | norm2 | 99/147 | 0,21 | 0,32 | 0,113 | **20** |
| melez | max | 102/147 | 0,03 | 0,12 | 0,013 | 4 |
| melez | norm2 | 102/147 | 0,05 | 0,18 | 0,023 | 5 |
| ses | — | 78/147 | 0,00 | 0,01 | 0,001 | 4 |

Eşli fark (norm2 − max, %90): liste MRR +0,039 [+0,016 +0,062], @10 +0,075
[+0,034 +0,116]; melez MRR +0,010 [+0,005 +0,017], @10 +0,020 [+0,007 +0,041],
@50 +0,054 [+0,020 +0,095]. Açık sınamayla aynı yönde: isabet iki yolda da arttı.

**Ama tek başına liste yolunun ilk 10'u iki kat «görünür» oldu (10 → 20).**
Birden çok bağı olan aday sahnenin merkezindeki sanatçı; büyük olasılıkla
zaten bilinen. Ölçüt «hiç duymadığım sanatçı» ve proje aynı bedeli daha önce
reddetti (k=4 büzülme, popülerlik üç katı). Melezde aynı kazanç neredeyse
bedelsiz (4 → 5) — ses ağırlığı (1:2) ilk 10'u ses adaylarında tutuyor.

**Karar — aynı kural iki yola:** isabet kazancı ancak popülerlik bedeli küçükse
alınır. Tek başına liste yolu `max` (`calma_listesi.LISTE_TOPLAMA`), melezin
liste girdisi `norm2` (`adaylar.MELEZ_LISTE_TOPLAMA`). İki ayar da bu ölçümde
var; yeni koşu gerekmedi. `degerlendirme` bayraksız üretimi ölçüyor (liste max,
melez norm2); `--liste-toplama a,b` yöntem kıyasında iki yolu birlikte değiştirir.
Rapor artık kütüphanenin KENDİ görünürlük medyanını yazıyor (eskiden sabit «6»)
ve eşli kıyas popülerlik farkını aralığıyla veriyor.

**Açık kalanlar:**
- Melez ölçümü kesmesiz sıraları kaynaştırıyor; üretim her kaynağı `4 × adet`
  sanatçıda kesiyor (RRF k=60 düz, derindeki aday da puan alır). Ölçülecek.
- Ses yolu sıkı protokolde zayıf: tavan 78/147, ilk 50'de %1; yüzdelik 0,083
  (rastgele 0,5) — sıralama rastgele değil ama havuz büyük. Gerçek kararlarda
  ise en çok beğenilen yol buydu (K21). Vekil ölçütün sınırı; karar biriktikçe
  Thompson payı bunu zaten tartıyor.


### 2026-11-29 (30) — Plak köşesi: pikap, çalar şeridi, sıcak oda

**İstek:** «Siteyi daha da güzelleştir. Plak kısmı daha ilgi çekici ve rahat
kontrol edilebilir gözüksün… cozy bir müzik dükkânına, bir müzik köşesine
girilmiş gibi hissettirmeli.» Örnek verilen ai-website-cloner-template'in
yığını (Next.js) alınmadı (K15); yöntemi alındı: masaüstü/telefon önce-sonra
görüntüsü, konsol hatası ve yatay taşma denetimi, etkileşim sınaması.

**Denetimin kendisi bozuktu (ölçüldü, başsız Chromium):**
1. İlk basış çalıp hemen durduruyordu: `ilk()` sesi yakalama evresinde
   başlatıyor, aynı hareketin işleyicisi `calDurdur()` ile durduruyordu (çal
   düğmesi, plak, «Başla», boşluk). (26)'deki «başsız tarayıcı önizlemeyi
   çalmadı» notunun sebebi buydu. Artık hareket kendisi çal/durdur ise `ilk()`
   başlatmıyor.
2. Plağa dokunmak hiç çalmıyordu: `setPointerCapture`tan sonra pointerup'ın
   hedefi kart, `closest('.dk-gorsel')` hep boştu. Yer pointerdown'da saklanıyor.
3. Kart değişince eski sesin geç gelen olayları yeni kartı boyayabiliyordu.
   `sesSahibi`: olaylar yalnız sesin ait olduğu karta yazılır.

**Pikap:** kılıf + plak + ton kolu. Dururken plak kılıfta, çalarken dışarı
kayar, göbek döner, kol plağa iner; kolun açısı önizlemenin ilerleyişi (18° dış
oluk → 34,6° iç oluk, geometriden). Kaynak `<audio>`; `--ilerleme` yalnız
yansıma (K23). Çalar şeridi: büyük çal düğmesi, çalan parça, sarılabilir
ilerleme (yerel `<input type="range">`, klavyeyle de), süre; önizleme yoksa
kapalı ve «önizleme yok».

**Yerleşim:** masaüstünde (≥1000 px) kart yatay: solda pikap, sağda ad,
gerekçenin tamamı, bağlantılar. Dikey kartta plak sıkışıyor ve 1440×900'de
karar düğmeleri katlamanın altında kalıyordu. Telefonda kart kısaysa (kendi
yüksekliği ≤560 px, container query) rozetler ve bağlantılar yalnız iç
kapakta; kısa telefonda günlük sayaç gizli (bugünkü karar ve seri Listem'de).
Kılıf: 1440×900'de 200 → 275 px, 390×664'te 97 → 111 px; düğmeler 1280×720'de
de görünür.

**Oda:** sıcak krem kâğıt (#f3efe7 → #f2e9da), kahve-siyah mürekkep; ikincil
metin kontrastı 4,2 → 4,7. Lamba ışığı + kâğıt dokusu sabit bir katmanda
(iOS `background-attachment: fixed` tanımıyor). Tarz çipleri kraft kasa
ayracı, deste ve Listem ceviz rafta, karar düğmeleri amfi tuşu. Renk anlamı
aynı. Eşlenen: `grafik.PALET`, `theme-color`, manifest, çevrimdışı sayfası;
`sw.js` v10.

**Sınama:** 16 etkileşim iddiası (demo veri, geçici dizin) geçti; pytest 343.
**Sınanmayan:** gerçek iPhone'da ilerleme tutamağının parmakla kullanımı.

### 2026-11-29 (31) — Sade dil, renkli sayı kutuları, kaydırınca beliren kartlar

**İstek:** «Daha basit ve anlaşılabilir bir dil kullan; "Meshuggah benzerliği
0,05" gibi sayılar kimsenin umrunda değil. Sayı kutuları hep beyaz kutuda
siyah yazı; daha renkli ya da farklı olabilir. Animasyon, illüstrasyon
kullanabilirsin. Apple'ın ve güçlü tasarımlı sitelerin dilini incele.»

**Gerekçe dili (K7'nin gösterimi değişti, ilkesi değil):** cümle sayı
yazmıyor; kanıtın gücü sözcükle («sık sık», «birkaç listede · zayıf bağ»).
Sözcük ortak liste sayısından eşikle seçiliyor (≤3 zayıf, ≥8 «pek çok»), sayı
`dayanak`ta duruyor — doğrulanabilir, uydurma yok. Künyeden bağ gücü (PMI) ve
eşleşen parça sayısı çıktı; «skor düzeltildi» gibi uygulama ayrıntısı da.
Ada ek getirmeyen kalıp («TOOL dinleyenlerin…»): ünlü uyumu ada göre değişmez.

**Sayı kutuları:** Listem, Sayılarla sen ve Sen'deki kutular kapak paletinden
düz renk alanı (gece, kiremit, hardal, çam, gül kurusu; sırayla), büyük serif
sayı, köşeden taşan çizim (tek sırada plak, çiftte iki ay), üstüne gelince
çizim döner. Apple'dan alınan: büyük sayı + altında tek kısa satır, düz renkli
karo, cömert köşe. Renk sıradan gelir, anlam taşımaz; yazılı etiket hep yanında.

**Hareket:** sayılar görünür olunca sıfırdan sayarak gelir (`uygulama.js`;
yalnız tamsayı/yüzde, gerçek değer HTML'de — betik çalışmazsa sayı yine
doğru). Kutular ve kartlar kaydırınca belirir: yerel CSS view timeline,
kütüphane yok; desteklemeyen tarayıcı bir şey kaybetmez, az hareket
tercihinde ikisi de kapalı.

### 2026-12-09 (32) — İki dal birleşti: motor dalı + plak dalı

Motor dalı (`serene-bohr`, 8 Kasım: RP3β + EASE + füzyon, insan çiftleri, karar
sınaması, keşif cezası) ile plak dalı (`compassionate-faraday`, 29 Kasım: plak
katmanı, liste yolunda bağ toplama, sade dil) ayrı ayrı `main`'den çıkmıştı ve
hiç birleşmemişti. `main` 29 Eylül'de kalmıştı. Önce `main` plak dalına ileri
sarıldı, sonra motor dalı onunla birleştirildi. Plak dalının günlük kayıtları
(21)–(26) çakışmasın diye (26)–(31) oldu; kod ve belgelerdeki göndermeler de.

**Tek yöntem gerektiren yer: ölçüm sızıntısı.** İki dal aynı sızıntıyı
(gizlenenin ADIYLA bulunmuş listeler) bağımsız olarak düzeltmişti:
- Plak dalı: listeyi İLK bulan aramaya (`tohum_sanatci`) bakıyordu. Kendi
  belgesinde «tutucu, sayılar alt sınır» diye yazılıydı.
- Motor dalı (`sizinti_listeleri`): önbellekteki BÜTÜN arama yanıtlarına bakıyor;
  liste ancak gizlenen dışındaki bir aramayla da bulunduysa kalıyor. Ses
  havuzunda `PARCA_ASGARI_LISTE` eşiğinin altına düşen sanatçıyı da çıkarıyor.

Seçilen: motor dalının kuralı, plak dalının liste yolu hesabıyla (üretimin
`birliktelik` + `birliktelik_sirala` işlevleri, üretim varsayılanları; K19).
Gerekçe: kural daha doğru ve motor sayıları onunla ölçülmüştü. Önbellek yoksa
iki kural aynı sonucu veriyor (plak dalının sınaması değişmeden geçti).
`--gevsek` ile `--eski-protokol` artık aynı bayrak. İnsan çifti sınamasının
liste yolu da üretim işlevine geçti (ayar aynı: npmi, büzülme 1, en güçlü bağ).

**Ölçülmedi:** Gerçek veri bu oturumda yok. Motor sayıları (MRR 0,152 ve
diğerleri) birleşik kodla Mac'te yeniden koşulup doğrulanmalı. Testler: 368,
hepsi geçiyor; Python 3.9 ortamında da denendi (kullanıcının `.venv`'i).

# Müzik Keşif Motoru — Proje Anayasası

Bu dosya projenin kalıcı bağlamıdır. Her oturumun başında oku, sonunda gerekiyorsa güncelle.

## Amaç

Kişisel FLAC kütüphanesi ve dinleme geçmişinden hareketle, kullanıcının zevk eksenlerini
çıkaran ve o eksenleri bilinçli olarak besleyen albüm önerileri üreten bir sistem.

Sıradan bir öneri motorundan farkı: **neden** önerdiğini ve albümde **neye dikkat edilmesi
gerektiğini** açıklar. Öneri, kullanıcının seçtiği eksene göre yapılır — sistem karar vermez,
kullanıcıya "hangi tarafını beslemek istiyorsun?" diye sorar.

## Çözülmesi gereken asıl problem

Tür etiketleri yetersiz. "İyi davulcu dinleyen adam" bilgisi tür etiketinde değil,
**kredilerde** yatar. Bu yüzden sistemin çekirdeği kredi grafiğidir (kim çalmış, kim
prodüktör, hangi label, hangi sahne).

## Mimari kararlar

### K1 — Uygulama, sohbet botu değil
Deterministik kısım (metadata alımı, kredi zenginleştirme, kümeleme, aday üretimi,
önbellek) tamamen koddur. Sohbet arayüzü birincil arayüz DEĞİLDİR.
Gerekçe: önizleme çalma, kalıcı profil, tekrarlanabilir kümeleme, önbellek ekonomisi.

### K2 — Sistem LLM'e bağımlı DEĞİLDİR (bütçe: 0 TL)
Projenin geliştirme ve çalıştırma maliyeti sıfır olmak zorundadır. Faz 1 ve Faz 2'de
hiçbir LLM çağrısı yoktur. Kullanılan tüm veri kaynakları ücretsizdir
(MusicBrainz, Discogs token, Reddit ücretsiz katman, iTunes Search).

LLM'in değer kattığı tek nokta Faz 3'teki "neye dikkat et" sentezidir ve bu bile
zorunlu değildir. Bu yüzden LLM çekirdeğe gömülmez, arkasına arayüz konur:

```
ozetle(metinler, mod) -> str
  mod="cikarimsal"  (VARSAYILAN, 0 TL) en çok oy almış yorumları filtreleyip ham gösterir
  mod="yerel"       Ollama, M1 Mac'te 7-8B model — elektrik dışında maliyet yok
  mod="api"         Anthropic API — opsiyonel, kullanıcı isterse
```

Varsayılan `cikarimsal`. Sistem hiçbir kod yolunda LLM'in varlığını varsaymaz.

**Elenen kullanımlar:**
- Küme isimlendirme önerisi LLM'le — gereksiz, isimleri kullanıcı verir.
  (2026-09-28: kullanıcı isteğiyle İSTATİSTİKSEL öneri eklendi —
  `python/tarz_adi.py`: ayırt eden MusicBrainz etiketi, yoksa merkezdeki
  sanatçılar. Yalnız boş adlar doldurulur; kullanıcı her adı değiştirebilir.)
- "Neden bu albüm" gerekçesi — LLM'e gerek yok. Sebep kredi grafiğinde yapısal olarak
  duruyor ve şablonla üretilir; sayısal dayanağı olduğu için modelin yazacağından
  daha güvenilir. Bkz. K7.

Kümeleme ve aday üretimi her koşulda istatistikseldir; sonuç tekrarlanabilir olmak zorundadır.

### K3 — Bulanık kümeleme (FCM)
Bir albüm aynı anda birden fazla eksene ait olabilir. Keskin kümeleme bilgi kaybettirir.
Üyelik dereceleri (u_ij) doğrudan öneri motorunun eksen ağırlıkları olarak kullanılır.

Uygulama detayları:
- Yüksek boyutta FCM üyelikleri 1/c'ye yakınsar → önce boyut indirgeme (UMAP/PCA)
- Bulanıklık parametresi m = 1.3–1.6 (m=2 kullanma)
- Küme sayısı: Xie-Beni + partition entropy, ARTI bootstrap stabilite kontrolü (Jaccard)
- Kullanıcıya sadece stabil kümeler isimlendirme için sunulur

### K4 — Temsilci albüm seçimi
En yüksek üyelikli 5 albümü almak yanlış: aynı sanatçının 5 albümü çıkar, küme kimliği
anlaşılmaz. Üst üyelikten başlayıp aralarında maksimum çeşitlilik olanları seç
(max-min mesafe).

**Havuz kümenin KENDİ üyelerinden kurulur** (2026-08-11 düzeltmesi). Yüzdelik tüm
kütüphaneden hesaplanırsa max-min çeşitlilik kümenin kenarını seçiyor: ölçüldü, ilk
temsilcinin üyeliği 0.98 iken diğer dördününki 0.22 idi — yani kümeye zar zor ait
albümler temsilci oluyordu. Düzeltmeden sonra 0.68.

### K5 — Her şey önbelleklenir
Discogs/MusicBrainz/Reddit çağrıları pahalı ve rate-limitli. Aynı sorgu iki kez yapılmaz.
Önbellek `data/cache/` altında, kalıcı veri `data/db/` altında SQLite.

### K6 — Artımlı çalışma
Kütüphane büyüdükçe sıfırdan başlanmaz. Her aşama "hangi kayıtlar yeni?" sorusunu
cevaplayabilmeli.

### K7 — "Neden bu albüm" şablonla üretilir
Öneri gerekçesi, aday üretiminde kullanılan yolun kendisidir. Kredi grafiğinden
gelen bir öneri kendi açıklamasını taşır:

> Davulda Marco Minnemann var. Kütüphanende onun çaldığı 4 albüm var ve üçü en çok
> dinlediğin %10'da. Bu albümü hiç dinlememişsin.

Her aday üretim stratejisinin (kredi sıçraması, sahne komşuluğu, bilinçli uzaklık)
kendi şablonu vardır ve şablonun boşlukları sorgudan gelen gerçek sayılarla dolar.
Uydurma yok, doğrulanabilir.
**Gösterim (2026-11-29, kullanıcı kararı):** kullanıcıya sayı yazılmaz — «bağ gücü
+0,67» yerine «sık sık», «birkaç listede · zayıf bağ». Sözcük aynı sayıdan eşikle
seçilir, sayı `dayanak`ta kalır (`python/gerekce.py`). Karar günlüğü (31).

### K9 — Label kullanılmaz (kullanıcı kararı, 2026-08-11)
Plak şirketi sahne bloğundan çıkarıldı. Gerekçe: aynı label'dan çıkan iki albümün
ortak yanı dağıtım anlaşmasıdır, müzikal yakınlık değil. `albums.label` alanı
veritabanında durmaya devam ediyor (bilgi olarak), matrise girmiyor.

### K10 — Söylem/kalabalık katmanı projenin ayırt edici parçasıdır
Kullanıcının ifadesiyle: "bizi diğer uygulamalardan ayıran kısım bu tarz
forumlardan da öneri çekebiliyor olmamız." Kredi grafiğinin söyleyemediği şeyleri
(bkz. "benzer kalibrede davulcu" sorusu) yalnızca bu katman söyleyebilir.

**Reddit kapısı kapalı:** API başvurusu 2026-08-11'de reddedildi ("not in compliance
with Responsible Builder Policy"). Onaysız/belgelenmemiş uç nokta kullanmak
RateYourMusic için zaten reddedilen kategoriye girer — yapılmaz.

**Yerine ListenBrainz:** anahtarsız `labs.api.listenbrainz.org/similar-artists`
"bunu dinleyen şunu da dinliyor" veriyor (test edildi: Rush → Led Zeppelin, Pink
Floyd, Queen, Black Sabbath, Van Halen). Bu, forum metninin yerine geçmez ama aynı
işlevi görür: kalabalığın bilgisi. Metin gerekirse Wikipedia/Wikidata açık ve
lisanslıdır.

### K11 — Sende olmayan parçanın ses profili AcousticBrainz'den gelir
Öneri motorunun aday albümü kullanıcının diskinde olmadığı için librosa çalışamaz.
İki yol test edildi ve ikisi de işe yarıyor:
1. **AcousticBrainz** — kayıt MBID'siyle hazır analiz (BPM, dinamik, spektral,
   yüksek düzey sınıflandırıcılar). Örneklemde %92 kapsama. 2022'de donduruldu,
   yani 2022 sonrası yeni çıkanlar eksik.
2. **30 sn önizleme** — iTunes/Deezer'dan çekilip `parca_analiz(--sure 30)` ile
   analiz edilir. Kapsama boşluğunu kapatır ve zaten çalınacak dosyadır.

Kullanıcının önerdiği "kullanıcılar arası bulut havuzu" ELENDİ: sunucu, başka
kullanıcılar ve gizlilik yönetimi gerektiriyor; bu proje tek kişilik ve 0 TL (K2).
(Not 2026-09-15: proje artık en çok 5 kullanıcılı — bkz. K20. Ama ses profilleri
hâlâ kullanıcılar arası paylaşılan bir "havuz" olarak değil, ortak aday verisi olarak tutuluyor.)

**Kaynaklar karışmamalı:** `audio_features.kaynak` sütunu (yerel / acousticbrainz /
onizleme). Önizlemeler AAC'ye sıkıştırılmış ve seviye normalize edilmiş olduğu için
`dinamik_aralik` kaynaklar arası kıyaslanamaz — karşılaştırma kaynak içinde
standartlaştırılır.

### K12 — İcra karakteri MİKSTEN değil, AYRILMIŞ STEM'DEN ölçülür
"Benzer kalibrede davulcu" sorusunun cevabı tüm mikse bakan özniteliklerde YOK.
İki ölçüt tasarlanıp ölçülerek ELENDİ:

1. **Tempogram entropisi** — sekiz sanatçıda 0.878–0.891. Eminem'le Meshuggah aynı.
2. **HPSS + senkop fazı** — Françoise Hardy (0.682) Meshuggah'tan (0.600) yüksek
   çıktı. HPSS yoğun mikste davulu ayıramıyor, onset dedektörü gitar atağını da
   davul sanıyor.

**Çalışan yol: Demucs ile davul stem'ini ayırmak.** Aynı sekiz sanatçıda sonuç
müzikal olarak doğru:

| | nota/vuruş | ızgara-ent | tekme | trampet | zil |
|---|---|---|---|---|---|
| Meshuggah | 2.88 | 0.992 | 21% | **17%** | **62%** |
| Eminem | 1.51 | **0.755** | 39% | 45% | 17% |
| TOOL | 1.96 | 0.901 | **41%** | 37% | 22% |
| Casiopea | 2.73 | 0.989 | 17% | 32% | **52%** |

Haake'nin ride ağırlıklı/trampet cimri stili, Carey'nin tom-tekme ağırlığı ve
Eminem'in programlanmış beat'i (ızgara entropisi 0.755 — makine ızgaraya kilitli,
insan yayılır) doğrudan ölçülüyor.

**Dört enstrümana genellendi (2026-08-16).** Kullanıcının isteği: "sadece davul
için gitmiyorsun değil mi? gitarist ve vocalleri de ekliyorsun." Demucs zaten tek
geçişte dört kaynak üretiyor — davulu alıp diğer üçünü çöpe atmak bedava veriyi
atmaktı. Artık dördü de `stem_profili`'ne yazılıyor.

Ölçüt kümesi role göre değişir (`python/muzisyen.py:ROL_SUTUNLARI`); davulda perde
aranmaz, vokalde tekme payı aranmaz:

| Rol | Stem | Ayırt eden ölçütler |
|---|---|---|
| drums, percussion | `drums` | nota/vuruş, ızgara entropisi, tekme/trampet/zil payı |
| bass | `bass` | perde medyanı, perde aralığı, sustain, parlaklık |
| guitar, keyboards, piano, organ, synthesizer, saxophone | `other` | parlaklık, düzlük (distorsiyon), sustain, perde aralığı |
| vocals, backing_vocals | `vocals` | perde medyanı, perde aralığı, vibrato hızı |

**Bilinen sınır:** Demucs gitarla klavyeyi ayırmaz, ikisi de `other`. Bu roller
aynı ölçütleri paylaşır ve profil enstrümana değil o albümün melodik katmanına
aittir. Ayrı bir gitar modeli yok (htdemucs_6s piyano+gitar ekliyor ama kalitesi
dört-kaynak modelinin altında). Sınır gizlenmiyor, arayüzde yazılı.

**Perde takibinde `pyin` değil `yin`:** pyin'in Viterbi kod çözücüsü albüm başına
43 sn CPU götürüyordu, yin ~7 sn. Fark, perdesiz kareleri ayıklamak için RMS
maskesi eklenerek kapatıldı — pyin'in voicing olasılığı zaten bunu yapıyordu.

**Ölçüt kümesi ELLE SEÇİLMEDİ (2026-08-16).** `python/enrich/olcut_denetimi.py`
her özniteliği diğerlerine regresyon edip artık varyans payına bakıyor; 0.30'un
altı "başkasının kopyası" sayılıp geriye doğru ADIMSAL elemeyle atılıyor
(n≈270). Eleme sırayla yapılmalı: ilk turda `zil_payi` de elenecek görünüyordu,
oysa artıklığını `parlaklik` ile paylaşıyordu ve o zaten eleniyordu — parlaklık
gidince zil_payi eşiğin üstüne döndü. Sonuç: davulda `parlaklik` ve `nota_vurus`
(0.296, sınırda) elendi; diğer üç stem'de yalnız `zcr`. `harmonik_pay` dördünde
de ayakta — gitarda parlaklığın yerini aldı.

**Adaylar da profilleniyor.** `stem_profili.tur = 'aday'`. Kredi grafiği
"kadroda ortak isim var" diyebiliyor ama "bu davulcu senin dinlediğin gibi
çalıyor" diyemiyordu; icra eşleşmesi bunu kapatıyor ve öneri kartında görünüyor.

**Bedel:** demucs + torch ≈ 2 GB, MPS'te klip başına ~12 sn. Bu yüzden ALBÜM
düzeyinde stem ölçülür, MÜZİSYEN düzeyine `credits` üzerinden medyanla çıkılır —
soru "bu icracı nasıl çalıyor", "bu albüm nasıl" değil.

**Kalite koruması:** vuruş başına 0.5 notadan az düşen klip atılır. Ölçüldü —
Ian Paice 0.18 çıkmıştı; klip sessiz bir pasaja denk gelmiş ve medyanı zehirliyordu.

### K8 — Tek dil: her şey Python
Kümeleme dahil tüm boru hattı Python. FCM, Xie-Beni, partition entropy ve bootstrap
Jaccard stabilitesi numpy ile açıkça yazıldı (`python/kumeleme/`), hazır paket
kullanılmadı.

Gerekçe: boru hattının geri kalanı (alım, zenginleştirme, Faz 2 aday üretimi, Faz 3
araştırma) zaten Python; kümeleme ortada tek başına duran bir R adası olacaktı.
İki çalışma zamanı = iki bağımlılık ağacı, dosya tabanlı köprü, iki kez kurulum.

Performans gerekçe DEĞİL: 2000 albüm × ~30 boyutta c taraması + 50 bootstrap iki
dilde de saniyeler sürer. Bu projenin pahalı yeri API zenginleştirmesiydi.

Bedeli kabul edildi: `fclust`/`fpc`'nin test edilmiş geçerlilik indeksleri ve
stabilite yordamı yerine kendi kodumuz. Karşılığında algoritmalar görünür ve
`tests/test_kumeleme.py` ile bilinen yapıyı geri bulmaları doğrulanıyor.

## Teknoloji yığını

| Katman | Araç | Gerekçe |
|---|---|---|
| Metadata & API istemcileri | Python (mutagen, requests + `python/onbellek.py`) | Tek önbellek/rate-limit katmanı |
| Ses analizi | Python (librosa) | Standart |
| Davul ayrıştırma | Python (demucs htdemucs, MPS) | K12 — davulcu karakteri yalnız stem'den ölçülebiliyor |
| Kümeleme | Python (numpy — FCM, Xie-Beni, PE, bootstrap Jaccard elde yazılı) | K8 — tek çalışma zamanı |
| Boyut indirgeme | Python (numpy SVD/PCA; `umap-learn` opsiyonel) | Aynı |
| Arayüz | Starlette + Jinja2 + vanilla JS (deste) + Chart.js (gömülü, `web/statik/vendor/`) | K15, K23 — İki Ay teması (kitap kapağı), üç sekme; iki dil (K22) |
| Dağıtım | Docker (tek imaj, torch CPU) + Caddy (otomatik HTTPS) | Kalıcı disk şart (her karar SQLite'a yazılır) — `docs/yayin.md` |
| Kalıcılık | SQLite | Tek dosya, taşınabilir |
| Özetleme | Çıkarımsal (varsayılan) / Ollama / Anthropic API | K2 — takılıp çıkarılabilir, varsayılan 0 TL |

Tek dil, tek çalışma zamanı (K8). Ara çıktı `data/ozellikler.parquet`, kalıcı veri
SQLite. Aşamalar arası sınır dosya düzeyinde: her adım tek başına çalıştırılabilir.

### K15 — Arayüz: sunucuda çizilen HTML, Streamlit değil (2026-08-18)
Streamlit üç somut sorun çıkardı: (1) her etkileşim tüm betiği yeniden
çalıştırıyor ve ÇALAN ÖNİZLEMEYİ KESİYOR — oysa çekirdek eylem "dinle ve karar
ver"; (2) durum URL'de yok, bağlantı verilemiyor, geri tuşu çalışmıyor;
(3) görünüm ancak Streamlit'in CSS'ini geri döndürerek denetlenebiliyor.

Yerine Starlette + Jinja2 + uvicorn — üçü de zaten kuruluydu, **yeni bağımlılık
yok**. Grafikler elle SVG (`web/grafik.py`): Vega ~350 KB JS ve kendi tipografi
varsayımlarını getiriyordu, sunucuda PNG yakınlaştırınca bulanıklaşıyordu.
**Değişti (2026-09-28):** SVG viewBox ölçeklemesi yazı boyutlarını kartlar arası
tutarsız yaptı; grafikler artık Chart.js ile tarayıcıda (`statik/grafikler.js`),
sunucu yalnız JSON tanımı verir. Karar günlüğü 2026-09-28 (14).

Taşıma yalnız görüntü katmanını ilgilendirdi; `python/` altındaki hesap modülleri
hiç değişmedi. Yan kazanç: görüntü katmanı artık test edilebilir.

Çalıştırma: `.venv/bin/python -m web.sunucu`

## Faz planı

### Faz 1 — Ayna (LLM YOK) — TAMAMLANDI
Kütüphaneyi oku → kredilerle zenginleştir → kümele → kullanıcıya kümeleri isimlendirt.
Çıktı: "sen busun" raporu. Öneri yok.
Bu faz bittiğinde uygulama iskeleti de kurulmuş olur.

### Faz 2 — Aday üretimi
Eksen seçimi + eksene özgü aday stratejileri:
- Kredi ekseni → kredi grafiğinde sıçrama (aynı müzisyenin dinlenmemiş projeleri)
- Sahne/coğrafya ekseni → label/dönem/sahne komşuluğu
- Çalma listesi birlikteliği → PMI ile popülerlik sönümlenmiş, PARÇA düzeyinde
  (`python/discover/calma_listesi.py`). Kullanıcı kaydı olmadan ortak
  filtremenin klasik vekili; havuzu 116 sanatçıdan 10.360'a çıkardı.
- "Yepyeni bir şey" → kümelere uzak ama komşuların sevdiği alanlar (bilinçli uzaklık)
  — YAZILDI. Kalabalık grafiğinde iki adım; sıralama ölçütü EKSEN-ÖZGÜLLÜĞÜ
  (kaç ayrı eksenin havuzunda görünüyor), köprü sayısı değil. Köprü sayısıyla
  sıralamak ölçüldü ve mainstream'e düşürdü — Coldplay metal kümesinde çıktı.

### Faz 3 — Gerekçe ve önizleme
Derin araştırma katmanı (Reddit API, incelemeler) + `ozetle()` (varsayılan çıkarımsal)
+ 30 sn önizleme (iTunes Search API — anahtar gerektirmez; alternatif Deezer açık API).
"Neden bu albüm" kısmı K7'ye göre şablonla üretilir, özetlemeden bağımsızdır.
Geri bildirim döngüsü: beğendim / tutmadı / zaten biliyorum — YAZILDI
(`python/geri_bildirim.py`). Eksen ağırlığı güncellenmiyor: kullanıcı ekseni
zaten kendi seçiyor. Bunun yerine İKİ AYRI oran ölçülüyor — zevk isabeti
(«zaten biliyorum» paydaya girmez) ve keşif oranı (girer). Küçük n'de Wilson
skor aralığı; dörtten az kararla strateji hakkında cümle kurulmuyor.
Somut etki: «zaten biliyorum» denen sanatçıların diğer albümleri öneri
listesinde geri plana iniyor.

## Veri kaynakları ve sınırları

| Kaynak | Kullanım | Sınır |
|---|---|---|
| MusicBrainz | Kanonik ID, temel krediler; **kadro grafiği** (`member of band`, `supporting musician` — `discover/komsuluk.py`, 2026-11-07) | Rate limit: 1 istek/sn, user-agent zorunlu (iletişim URL'si, e-posta değil — `onbellek.ajan()`). İlişkiler CC0, kalıcı önbellek serbest. Arama servisi yükte 503 «search-shed» verebiliyor: o sanatçı boş geçer, önbelleğe yazılmaz |
| Discogs | Detaylı krediler, label, ülke | Token gerekli; metal/prog/jazz'da zengin, elektronikte zayıf. **API koşulu (2026-10-20 okundu): 6 saatten eski içerik gösterilmez, gerekenden uzun saklanmaz, «Data provided by Discogs» atfı ister — K5 ile çelişiyor.** Aylık dökümler CC0 |
| iTunes Search | 30 sn önizleme + katalog | Anahtarsız, ücretsiz — TEST EDİLDİ |
| Deezer | 30 sn önizleme (yedek); **«benzer sanatçılar»** (`artist/{id}/related`, kalabalık sinyali — 2026-11-07) | Anahtarsız, ücretsiz — TEST EDİLDİ. Koşul: ses verisinin yerel saklanması yasak, aile içi özel kullanım (2026-10-20 okundu). Benzerler listesi METİN (ad, sıra) — saklanabilir. 0,35 sn aralık |
| AcousticBrainz | Sende OLMAYAN parçanın ses profili | Anahtarsız. Kayıt MBID'siyle. Yeni veri almıyor (2022'de donduruldu) ama arşiv okunabiliyor — örneklemde %92 kapsama |
| ListenBrainz | "Bunu dinleyen şunu da dinliyor" | Anahtarsız (labs uç noktası). Kalabalık sinyali. Koşul: saniyede EN ÇOK 1 istek, iletişimli UA (2026-10-20 okundu; `onbellek.ajan()`). Popülerlik/radyo uçlarının bir kısmı jeton istiyor |
| Deezer çalma listeleri | Ortak filtreleme vekili — 482 liste, 45.899 parça, 10.360 sanatçı | Anahtarsız, belgelenmiş uçlar (`search/playlist`, `playlist/{id}`). Sinyal müzikal benzerlik kadar BAĞLAM da taşıyor; PMI ile popülerlik sönümleniyor |
| Reddit | **ŞİMDİLİK KULLANILAMIYOR** | API başvurusu REDDEDİLDİ (2026-08-11). Onaysız uç nokta kullanılmaz — RateYourMusic ile aynı gerekçe |
| RateYourMusic | **KULLANILMAZ** | API yok, scraping ToS'a aykırı |
| Apple Music API | **KULLANILMAZ** | Ücretli geliştirici hesabı ($99/yıl) — K2'ye aykırı. iTunes Search zaten anahtarsız |
| Tidal | Beklemede | Kayıt/onay gerektiriyor (401 döndü) |
| Spotify | **Yalnız giriş + kütüphane okuma** (`python/spotify.py`) | `preview_url` 2024 sonunda kapatıldı — önizleme için KULLANILMAZ. OAuth (Authorization Code, salt-okuma kapsamı) ile kimlik, kayıtlı albümler ve KENDİ çalma listeleri (parça eklenme tarihiyle) okunur; aktarım önce «ne kadar geriye gidelim?» sürgüsünü sorar (`aktarim.zamana_gore`). Geliştirme modunda en çok 5 kullanıcı, panelde e-postayla eklenmeli. Kütüphane `python/aktarim.py` ile öneriye dönüşür. `onbellek.ApiIstemci` KULLANILMAZ: önbellek anahtarı Authorization başlığını içermiyor, kullanıcılar birbirinin verisini görür |
| CritiqueBrainz | CC lisanslı kullanıcı yorumları | Anahtarsız. Kapsama İNCE — 6 albümde 2 yorum (ölçüldü). Yardımcı sinyal, ana sinyal değil |

### K14 — Dış kaynak iddiası, kendi verimizde karşılığı yoksa yazılmaz
MusicBrainz alias verisiyle aynı kişinin farklı yazımları birleştiriliyor
(`kisi_eslesme`). Ama alias listesi geniş ve bazen yanlış. Kural: bir eşleme
ancak İKİ TARAFI DA kendi kredilerimizde varsa yazılır. "Bu iki ad bende ayrı
ayrı duruyordu, MusicBrainz aynı kişi diyor" durumu birleşir; "MusicBrainz
tanımadığım bir adı da bu kişiye bağlıyor" durumu birleşmez.

Aynı ilke `rol_eslemesi` ve MBID eşleştirmesinde de geçerli: dış kaynak bizim
verimizi zenginleştirir, yerine geçmez.

## Çalışma kuralları

- Her yeni mimari karar `docs/karar-gunlugu.md` dosyasına eklenir (tarih + gerekçe).
- Şema değişikliği `docs/veri-sozlesmesi.md` dosyasına yansıtılır.
- `data/` altındaki hiçbir şey git'e girmez.
- Yeni bir API kaynağı eklenmeden önce rate limit ve ToS durumu bu dosyaya not edilir.
- Faz atlanmaz. Faz 1 bitmeden Faz 2 kodu yazılmaz.

### K13 — Profil ekranı uydurma norm kullanmaz
"Kütüphanene göre sen böyle birisin" demek bir referans gerektirir. Elimizde
"ortalama dinleyici" verisi YOK ve uydurulmuyor. Konum yalnız iki şeye göre
veriliyor: (a) bu kütüphanede gerçekten ölçülmüş uçlar (`profil.CAPALAR`),
(b) kullanıcının kendi isimlendirdiği kümeler. Çapası olmayan eksende konum
cümlesi kurulmaz.

Ölçüm albüm başına tek 30 sn klipten geldiği için her uç değerin yanında o klip
ÇALINABİLİR duruyor — sayıyı doğrulanabilir kılmanın tek dürüst yolu bu.

### K16 — Kullanıcı kaydı yoksa vekil: çalma listeleri
Sektörün ana silahı ortak filtreleme ve yakıtı çok kullanıcının dinleme kaydı.
Bizde tek kullanıcı var, `plays` boş. Klasik vekil çalma listeleri: bir listede
iki sanatçının yan yana durması, insan eliyle verilmiş bir "bunu dinleyen şunu
da dinliyor" işareti.

İKİ TUZAK, ikisi de ölçüldü:
- Tek sanatçılık derlemeler («100% Meshuggah») her aramada başa geliyor ve
  sıfır sinyal taşıyor → bir sanatçı listenin yarısından fazlasını kaplıyorsa
  liste atılır.
- Ham birliktelik popüleri öne çıkarıyor. 22 listelik ilk örneklemde Van Halen
  ↔ Madonna/Haddaway çıktı — 80'ler PARTİ listeleri, sinyal "ikisi de 80'ler".
  → PMI. 482 listede sonuç müzikal olarak doğru.

**Çalma listesi sinyali müzikal benzerlik kadar BAĞLAM da taşır** (spor, chill,
parti). Bu bir kusur değil ayrı bir bilgi; liste başlıkları saklanıyor ve
"dinleyici tipi" etiketlerinin kaynağı olacak.

### K17 — Sahiplik zaten tercih sinyalidir
Kullanıcının düzeltmesi (2026-08-18): "sahip olduğumu seviyorum, bu yüzden
kümeliyoruz." Kütüphane kürasyonla kurulmuş; 302 albümün her biri bir "evet".
`plays` tablosunun boş olması TEMEL BİR EKSİK DEĞİL, bir zenginleştirme
fırsatı. Sistem sahiplikle çalışacak şekilde kurulur; dinleme geçmişi gelirse
gerekçeler zenginleşir, gelmezse hiçbir şey bozulmaz.

Asıl iş bundan sonra basit: "şu eksende BENDE OLMAYAN bir şey ver."

### K18 — Tür etiketi zorunlu değil: ses kendi türünü söyler
"Müzik genrelerine takılı kalmayalım, gerekirse tüm müzikleri analiz edip yeni
genreler keşfedelim." `python/ses_kume.py` CLAP gömüsünü kümeleyip türü SESTEN
çıkarıyor — hiçbir etiket, kredi ya da metadata kullanmadan.

Bu, `memberships`'in yerine geçmiyor; onunla uyumu ARI 0.073, yani başka bir
şey görüyor. İkisi yan yana duruyor: biri "kim çalmış", diğeri "kulağa nasıl
geliyor".

Küme adları UYDURULMUYOR, merkeze en yakın sanatçılarla anlatılıyor
("Casiopea · Takanaka · Plini gibi").

## Kullanıcı bağlamı

**Projenin çıkış noktası (kullanıcının kendi ifadesi):** "Ben hep DAP'tan yerel
kütüphanemi dinliyorum, ancak bu böyle olunca yeni müzikler keşfedemiyorum."

**Ve işin özeti, yine kendi ifadesiyle:** "j-fusion önerisi istediğimde elimde
olmayan bir öneri gelsin. bu kadar basit."
Sistem bu kapalı döngüyü kırmak için var. Kullanıcı bunu kendisi için yapıyor;
akademik bir teslim değil, günlük kullanacağı bir alet.

Çalışma tarzı: **düzenli ve ayrıntı seven**. Kaba/özet çıktı yerine ince taneli,
gerekçeli çıktı bekler. "6 küme" gibi kaba bölmeler yetmez; ayrımın nerede
olduğunu görmek ister. Emin olunmayan yerde sorulmasını ister; gerektiğinde
hocasına danışıp geri bildirim getirebilir.

İstatistik yüksek lisans öğrencisi; R ve Python'da rahat, kümeleme metodolojisine hakim.
Kümeleme tercihlerinde teknik gerekçe bekler, basitleştirilmiş açıklama istemez.
Dinleme profili: teknik/prog metal, jazz-fusion, gitar virtüözleri, Türk rock, hip-hop.
Enstrümantal derinlik ve performans kalitesi önceliklidir — bu, kredi ekseninin neden
merkezde olduğunu açıklar.

### K19 — Her değişiklik ölçülür: leave-one-artist-out (2026-09-01)
"Öneri iyi mi?" sorusu kulakla cevaplanmaz. `python/degerlendirme.py` her
erişim yoluna sayı verir; bundan sonraki hiçbir yöntem değişikliği ölçülmeden
üretime girmez.

Sınama: kütüphanedeki bir sanatçının TÜM albümleri gizlenir, motor onu geri
getirebiliyor mu diye bakılır. Albüm değil sanatçı gizlenir — çünkü kullanıcının
ölçütü "hiç duymadığım sanatçı" ve albüm gizlemek sanatçıyı kütüphanede
bırakacağı için tam olarak kaçınılan şeyi ("zaten biliyorum") ölçerdi.

Raporlanması ZORUNLU olanlar:
- **tavan** — gizlenen sanatçı ilgili havuzda var mı? Erişilemeyen sanatçı
  sıralama hatası değil, kapsama boşluğudur; karıştırılırsa yanlış işe
  yatırım yapılır.
- **iki payda** — recall(tüm gizlenenler) ve recall(havuzda olanlar).
- **kıyas** — tek bir sayı anlamsız; her ölçüm bir alternatifle birlikte.

Sayının sınırı da yazılır: gerçek etiket yalnızca sahip olunan 147 sanatçı için
var, gizleneni geçen adayların çoğu da iyi öneri olabilir (missing-not-at-random).
Bu yüzden mutlak seviye değil, yöntemler arası KIYAS güvenilirdir.

**Sıkı protokol ve üretim varsayılanları (2026-11-28).** Listeler kütüphane
sanatçılarının ADIYLA aranarak toplandığı için gizlenenin kendi aramasıyla gelmiş
liste derlemden çıkarılır (sızıntı; `--gevsek` eski protokol). Komut satırı
varsayılanları üretimin sabitleridir. Açık sınama yatağı: `scripts/acik_sinama.py`
(iki uydurma dinleyici, kişisel veri yok). Bayraksız koşu ÜRETİMİ ölçer; kıyas:
`--liste-toplama max,norm2` eşli bootstrap aralığı ve popülerlik farkı yazar.
Karar günlüğü (28), (29).

Değerlendirme kodu üretim kodunu ÇAĞIRIR ama kopyalamaz; kopyalarsa üretimdeki
hatayı ölçemez. Kopyalanması gereken tek yer üretimin değerlendirmeyi imkânsız
kılan kısıtları (kütüphaneyi aday havuzundan çıkarmak gibi) ve o zaman sebebi
yazılır.

### K20 — Çok kiracılık: en çok 5 kullanıcı (2026-09-15)
Ortak veri (albümler, krediler, adaylar, gömüler) `data/db/ortak.sqlite`; kişisel
veri (kütüphane sahipliği, geri bildirim, küme adları) `data/db/kullanici/{id}.sqlite`.
İkincisi bağlantıya ATTACH edilir; SQLite nitelenmemiş adı önce `main`'de sonra
ATTACH sırasıyla çözdüğü için sorgular değişmeden kalır. Aktif kullanıcı
`AKTIF_KULLANICI` ContextVar'ında. Oturum ara katmanı `ACIK_YOLLAR` dışındaki her
yolu girişe zorlar (önek eşleşmesi: `/giris/*` açıktır).

**Tekrarlayan hata sınıfı:** kullanıcı kimliğini anahtarına katmayan her önbellek
(`lru_cache`, dosya önbelleği) veri sızdırır. Yeni önbellek eklerken önce bunu sor.

**Tavan artık ortam değişkeni (2026-09-28):** `KESIF_AZAMI_KULLANICI` (varsayılan 5).
Beş, Spotify Development Mode'un sınırıydı; sanatçı listesiyle başlama yolu Spotify
istemediği için yayında yükseltilebilir. Asıl kısıt bellek (aktarım başına ~2 GB):
`KESIF_ES_ZAMANLI_AKTARIM`. Hesap silme `hesap.hesap_sil` — kullanıcı klasöründeki
her dosya; paylaşımlı veriye dokunulmaz.

Ayrıntı: `docs/karar-gunlugu.md` 2026-09-15 ve 2026-09-28 bölümleri.

### K21 — Keşfet destesi ölçümün yakıtıdır; kaynaklar arası pay gerçek kararlardan (2026-09-23)
Kaydırmalı deste (`python/kesif.py`, `/kesfet`) kararı tek harekete indiriyor:
sağ = listeye (beğendim), sol = geç (tutmadı), yukarı = zaten biliyorum.
Karar SANATÇI düzeyinde; bir kez karar verilen sanatçı bir daha gelmez.

Sıralama: kaynak İÇİNDE ölçülmüş skor (+ geri bildirim kayması, ETKI_TAVANI);
kaynaklar ARASINDA Thompson örneklemesi, Beta(1+beğendim, 1+tutmadı), sanatçı
düzeyinde, gerçek kararlardan. Sebep ölçüldü: vekil ölçütün "en iyisi" melez,
gerçek tercihte %25 [10–49]; ses %67 [25–92] (n küçük). Tohum çalışma + karar
sayısı: aynı durum aynı deste (K2). Deste derinliği tavanı 50 (ölçülmüş ufuk).
Uzlaşma (2026-10-20, 11-06 düzeltmesi): kendi ailesi dışında bağımsız bir
kanıt ailesinin de gösterdiği sanatçı strateji içinde aile başına 2 basamak öne
alınır (en çok 4, sıra uzayında); ÖLÇÜLMEDİ, `kesif.uzlasma_isabeti` ölçer.

**Listem** (`liste` tablosu) feedback'ten ayrıdır: biri ölçüm, öteki iş listesi.
Listeden otomatik indirme YAPILMAZ (belgelenmemiş uçlar, K10); dışa aktarım +
satın alma bağlantıları (Bandcamp, Qobuz önce).

### K24 — Motor: RP3β + EASE + öğrenilmiş füzyon; sınama sızıntısız (2026-10-20)
Literatür taraması (`docs/arastirma/`) üç şey söyledi: iyi ayarlanmış basit
doğrusal yöntemler (RP3β, EASE) sinir ağlarını geçiyor (Dacrema 2019);
elle süpürdüğümüz düğmeler RP3β ailesinin noktaları; füzyon ağırlığı aynı
sorgularda seçilmişti. `python/motor.py` dört yolu (RP3β, EASE, npmi, ses)
koşullu logitle birleştiriyor.
- Öncül bugünkü melez; λ iç CV'yle seçiliyor, λ → ∞ iken motor melezle aynı.
- Popülerlik öznitelik değil (PDA yapay veride motoru çökertti); ceza RP3β'nın β'sında.
- Dil ve ruh hâli listelerinin ağırlığı kısılıyor.
- Ayarlar iç içe CV'de yalnız eğitim sorgularında seçiliyor (öncülün yönü ve
  liste ayarları hariç; rapor bunu yazar). λ iç katlarda NDCG ile seçiliyor.
- **Ölçülüp ayarlanmadan aday yazmaz** (`{id}.motor.json`, kullanıcıya özgü,
  `python -m python.motor --egit`). Kart «kaynak»ı yalnız ilk 48 sıra ve ≥ 2
  ayrı ortak liste (Sezen Aksu vakası).
- İkinci ölçüt: forumdan doğrulanmış 127 insan çifti
  (`degerlendirme --ciftler docs/arastirma/insan-ciftleri.csv`).
- **Dış komşuluk yolları (2026-11-07):** Deezer benzerleri, ListenBrainz kalabalığı,
  MusicBrainz kadrosu (`discover/komsuluk.py`) motorun öznitelikleri; kanıt
  aileleri «sahne» ve «kredi». İnsan çiftlerinde (bulut, gerçek açık veri) en güçlü
  tek yol ListenBrainz, en iyisi öğrenilmiş birleşim (karar günlüğü (24)).
- **Üçüncü ölçüt: gerçek kararlar (2026-11-07).** `degerlendirme.karar_sinamasi`:
  aynı sorguda beğenileni geçilenin üstüne koyma AUC'si, üretimin kendi yollarıyla
  (`eksen_sirasi(ham=True)`). Gerçek veride bütün yollar 0,5'in altında; popülerlik
  tek başına 0,71 (beğendim medyanı 2 liste, tutmadı 4, zaten biliyorum 25).
- **Keşif cezası (2026-11-07):** motor skoru − γ·log(1 + liste sayısı). γ kararlardan:
  küçükten büyüğe, erişimi en çok %10 düşürenler (`ERISIM_BEDELI_TAVANI`) arasında
  beğeni kazancının ilk anlamlı olduğu değer (gerçek veride 0,5; gizleme MRR'si
  0,152 → 0,140). Erişim bedeli `kesif_loao`'da. Karar günlüğü (24), (25).
- **Kümeleme girdisi (eksen uyumu) ölçüldü, üretimde YOK (2026-11-08):** gizleme MRR'sini
  düşürdü (0,155 → 0,135, eşli aralık sıfırın altında), kararlarda kazancı anlamsız.
  `--egit` «motor_uyumlu» olarak her seferinde yeniden ölçer. Kümeleme yine iskelet:
  eksenler ve tohumlar ondan.
- Sonuçlar uygulamada: `/olcumler` (`{id}.olcum.json`, `--egit` yazar): gizleme,
  insan çiftleri, gerçek kararlar, keşif cezası eğrisi.

**Sınama sızıntısı düzeltildi:** gizlenen sanatçının ADIYLA bulunmuş listeler o
katmanda çıkarılıyor (`degerlendirme.sizinti_listeleri`, varsayılan). Bu tarihten
önceki K19 sayıları şişik; `--eski-protokol` eskiyi üretir.
**CLAP** artık sabit 10 sn pencerelerle gömülüyor: HF işlemcisi rastgele
kesiyordu (K2). Gömüler `--yeniden` ile tazelenmeli.

### K22 — İki dil: satır içi `t("tr", "en")` (2026-09-23)
Etkin dil `AKTIF_DIL` bağlam değişkeninde (çerez, yoksa Accept-Language).
Her kullanıcı metni iki dilde, ikisi de DOĞAL yazılır — çeviri değil
("Kulağa senin X albümüne benziyor" kalıbı yasak: "Sesi, kütüphanendeki X
albümünü andırıyor" / "Its sound is close to X from your library").
Gerekçe saklanan metinden değil `dayanak`tan gösterimde kurulur
(`python/gerekce.py`) ve kanıtın gücünü söyler (≤3 liste = zayıf kanıt).
Sayı dile göre (`sayi`, `yuzde`). **Önbelleğe dile bağlı metin girmez** —
yalnız sayı ve ham ad (K20 hatasının dil hâli). Veritabanındaki Türkçe
etiket/ad bir KİMLİK; İngilizcesi gösterimde (`ceviri.py`, `sozluk_en.py`).

### K23 — Tasarım: İKİ AY (2026-09-28; önce Çizim, Neon), tek tema, üç sekme
Kullanıcının isteği: "Murakami kitapları tarzında; sakin, ilgi çekici, sıkıcı
olmayan." Dil kitap kapağı: kâğıt zemin, düz renk alanı, ortada tek nesne, bol
boşluk. Destedeki her kart sanatçıdan bir kapak rengi alır
(`yer_tutucu.kapak_sirasi` → `data-kapak` → `--kapak-N`); albüm kapağı o alanın
ortasında nesne. Motifler gece, iki ay, plak, kedi (`web/statik/cizim/iki-ay.svg`).
Yazı: Newsreader (serif gövde/başlık) + Jost (aralıklı etiket), OFL, kendi
sunucumuzdan; Mincho yazıları ğ/ş/İ taşımadığı için elendi. Önce: Neon, sonra
el çizimi (Kalam + Patrick Hand). Tek tema; `stil.css` token disiplini:
bileşende sabit renk yok, kiremit eylem / gece mavisi ölçüm anlamı korunur,
`--ay` yalnız süs ve çalma düğmesi. SVG paleti (`web/grafik.py:PALET`, tarz renkleri `TARZ_RENKLERI` — 8 renk, doğrulayıcıdan geçti, fazlası gri) ve ikon
(`scripts/ikon_uret.py`) tokenlarla aynı tutulur. Gezinti: Keşfet · Listem ·
Sen; teknik sayfalar menüde «Gelişmiş»; telefonda alt şerit. Görsel yoksa
`web/yer_tutucu.py` (sanatçıdan türeyen kapak, kartın karşıt parlaklığında).
Animasyon DURUMU taşımaz: kart girişi CSS, durum `data-sira`da (rAF'e bağlı
sürüm arka plan sekmesinde desteyi görünmez bırakıyordu).
**Plak köşesi (2026-11-29, `stil.css` «5. PLAK KÖŞESİ»):** aynı dil, dükkân
malzemesiyle — sıcak krem kâğıt, lamba ışığı + doku, kraft tarz ayraçları,
ceviz raf. Keşfet kartı pikap: kılıf + plak + ton kolu + çalar şeridi; kolun
açısı ve çubuk `<audio>`nun yansıması. Masaüstünde kart yatay. Karar günlüğü (30).
Sayı kutuları kapak paletinden renkli + çizimli, sayılar sayarak gelir, kartlar
kaydırınca belirir (CSS view timeline); az hareket tercihinde kapalı. Günlük (31).

**Plak katmanı (2026-11-13):** kullanıcının isteği «müzikle alakalı olsun, 3D
bile olabilir». Tema değişmedi, derinlik eklendi (`stil.css` «4. PLAK»): Keşfet
kartındaki nesne plak kılıfı — plak kapağın arkasında bekler, önizleme çalınca
dışarı kayıp 33⅓ devirle döner; kart perspektifte fareyle eğilir. «Sen»de
«Müzik evrenin»: üyelik matrisinin ilk üç ana bileşeni, dönen nokta bulutu
(`python/sen.py:evren`, `statik/evren.js`), taşınan değişim payı yazılı. Hepsi
CSS 3D + 2B tuval; yeni bağımlılık yok. **2026-11-28:** kart iki yüzlü — arkada
«iç kapak» (gerekçe + `gerekce.kanit` künyesi, N tuşu); evrende tarz adları,
dokunulan albüm yan panelde kılıftan çıkan plak + önizleme, tarz süzgeci;
yüklenirken dönen plak. Az hareket tercihinde plaklar durur. Sese tepki veren görsel YOK (önizleme
başka kökten, örnekler okunamıyor — okuyormuş gibi kıpırdayan çubuk uydurma olur).

## Güncel durum (son güncelleme 2026-12-09)

- **Sürüm 0.2.0** (`python/__init__.py`, `CHANGELOG.md`). Yeni kullanıcı Spotify'sız
  başlayabiliyor (`/basla` → sanatçı listesi), `/gizlilik` + hesap silme var, dağıtım
  paketi hazır (`Dockerfile`, `docker-compose.yml` + Caddy, `docs/yayin.md`).
- **Çalıştırma:** `./calistir.sh` (ortamı kurar, sunucuyu açar, tarayıcıyı getirir).
- **Kullanıcının Mac'i:** proje `Masaüstü/Müzik/Müzik keşif/muzik-kesif-motoru`; `.venv`
  macOS Command Line Tools Python 3.9 (LibreSSL 2.8.3). OpenSSL'e özgü stdlib
  özelliklerine güvenme: `hashlib.scrypt` YOK (2026-11-29 giriş 500'ü; `hesap._scrypt`
  `cryptography`ye düşüyor). 3.10+ sözdizimi de yok (`match`, `X | Y` çalışma anında).
- **Dallar birleşti (2026-12-09, karar günlüğü (32)):** motor dalı (`serene-bohr`, 8 Kasım)
  ile plak dalı (`compassionate-faraday`, 29 Kasım) `main`'de. Kullanıcının Mac'i `main`'i izler.
- **Testler:** `.venv/bin/python -m pytest` — 368 test, hepsi geçiyor (3.13 ve 3.9'da
  denendi). Temiz kurulumda
  `python-multipart` ve `httpx` gerekiyor (requirements'ta). Test gerçek
  `data/`ya YAZMAMALI; yeni testler (`tests/test_kesif.py`) geçici dizin ve
  ağsız sahte Deezer istemcisi kullanıyor.
- **Sunucu:** `.venv/bin/python -m web.sunucu --port 8800`. Kök `/kesfet`e
  gider. Sağlık: `/saglik` (veritabanını da denetler). Açılışta önbellekler
  arka planda ısıtılır.
- **Performans (ölçüldü):** `/oneriler` 1,7–3,4 sn → ~0,2 sn (sıcak); deste
  partisi 0,14 sn; açılıştan sonraki ilk deste 0,17 sn.
- **Seto'nun etkin çalışması `20260928T190536-c12-m1.4-spektral12`** (arama
  seçti; önceki `20260923T103819-c12-m1.4-pca` geçersizdi — karar günlüğü (16)).
  Yeniden kümelemede HER ZAMAN adlar taşınır (`arama --yaz` bunu kendi yapar;
  elle: `python -m python.kumeleme.tasi`).
- **2026-09-23 olayı:** kum havuzunda koşan bir değerlendirme gerçek
  `1.sqlite`'a 11 boş gölge tablo kurdu; onarıldı, yedek
  `data/db/kullanici/1.sqlite.golge-oncesi-20260923`. `baglan()` artık
  `kullanici/` klasöründeki dosyaya tam şema kurmuyor.
- **Yararlanılabilecek kaynak (2026-10-12, kullanıcı notu):** https://github.com/morluto/rea reposundan projemiz için yararlanabiliriz (yayın değil, yararlanma). Henüz incelenmedi; kullanıcı "şu an iş yok, kaydet" dedi.
- **Yayın (güncel, 2026-09-28):** Mac + Tailscale Funnel, yedek Drive (`scripts/servis.sh yayinla`). HF Spaces PRO istediği için bırakıldı; yedek kodu (`python/hf_yedek.py`, `.github/workflows/hf-space.yml`). Eski not: kod ve paket hazır, sunucu henüz
  açılmadı (hesap kullanıcının işi). Yol: Oracle Always Free ARM + `docker compose`
  (`docs/yayin.md`). Veri: `scripts/yayin_paketi.sh` (~50 MB, kişisel veri içerir).
  İmaj derlemesi ve gerçek aktarım bulut oturumunda SINANAMADI (Docker servisi yok,
  Deezer/HF çıkışı kapalı) — yayından sonra `docs/yayin.md` §6 denetim listesi.
- **Deneme sunucusu kapatırken:** `pkill -f "web.sunucu"` kendi kabuğunu da
  öldürüyor (komut satırı eşleşiyor); süreç kimliğiyle kapat.

### Kullanıcının yapması gereken (Claude YAPAMAZ — hesap/parola/cihaz)
- Sunucu aç (Oracle Always Free ARM, 80/443 açık) ve `docs/yayin.md` adımlarını
  izle; Mac'te `scripts/yayin_paketi.sh` ile veriyi taşı.
- Spotify panelinde Redirect URI: `http://127.0.0.1:8800/giris/spotify/donus`;
  en çok 5 kullanıcıyı e-postayla ekle; «Kütüphanemi aktar»ı uçtan uca dene.
- Telefonda SW yalnız https ya da localhost'ta kaydolur (`scripts/tunnel.sh`).
- 13 albümün MBID'si `/eslestirme`'de karar bekliyor.
- **Koşul çelişkileri (karar senin, `docs/arastirma/README.md`):** Discogs API kalıcı
  önbelleği (öneri: CC0 döküme geç), Deezer önizlemesinden üretilen stem'lerin diskte
  tutulması (ses saklama yasağı), Last.fm eklenmeden önce yazılı onay.
- `~/.qobuz_gui_config.json` parolayı DÜZ METİN tutuyor (başka bir araç);
  parolayı değiştir, dosyanın iznini daralt.

### Sıradaki işler (öncelik sırasıyla)
-6. **Birleşik kodu Mac'te yeniden ölç (karar günlüğü (32)):** motor sayıları (MRR 0,152)
   birleşmeden önce, motor dalının kendi liste yoluyla ölçülmüştü. Birleşik kodla
   `degerlendirme --motor` ve `--ciftler` bir kez daha koşulup sayılar doğrulanmalı.
-5. **Gerçek veri ölçüldü (bulutta, 2026-11-08; Drive'daki 2026-10-02 kopyasıyla):**
   motor + keşif cezası seçildi (karar günlüğü (24)). Mac'te güncel veriyle tekrarla:
   `python -m python.etiket_clap --gomu --yeniden` ve `--parca-gomu --yeniden`
   (eski CLAP gömüleri rastgele kesimliydi; ses yolu erişimde ~0), sonra
   `python -m python.motor --egit` ve `python -m python.discover.adaylar --tum-eksenler --strateji motor`.
-4. **Motoru gerçek veride ölç ve ayarla** (K24, karar günlüğü (22)):
   `degerlendirme --motor --olcut npmi --buzulme 1 --melez-agirlik 1,2`, sonra
   `python -m python.motor --egit` ve `adaylar --tum-eksenler --strateji motor`;
   ardından `degerlendirme --ciftler docs/arastirma/insan-ciftleri.csv`.
   Önce CLAP gömülerini `--yeniden` ile tazele. Araştırmanın sıradaki adımları:
   `docs/arastirma/README.md` (Mutual Proximity, çok klip, vokalsiz CLAP).
-3. Gerçek veride ölçüldü (karar günlüğü (29)): melezin liste girdisi `norm2`,
   tek başına liste yolu `max` (norm2 orada popülerliği 10 → 20 yaptı). Adayları
   yeniden üret: `python -m python.discover.adaylar --tum-eksenler`. Açık: melez
   ölçümü kesmesiz, üretim `4 × adet`'te kesiyor — ölçülecek.
-2. Bulut oturumunda gerçek veri: kullanıcı `scripts/bulut_paketi.sh` çalıştırınca Drive'daki
   `Kesif-bulut/kesif-veri-parca-*` parçalarını indir, birleştir, sonra `degerlendirme
   --baglam-disi dil|ruh|hepsi` ile temel ölçümü kıyasla (karar günlüğü 2026-11-13 (27)).
-1. Spektral çalışma ölçüldü ve etkin (karar günlüğü (17)): liste yolu belirgin
   iyi, ses yolu kötü, melez karışık. Açık soru: ses yolunun kaybı eksen
   tanımından mı (tarzlar artık kalabalığa yakın) — gerekirse melez ağırlığını
   (`--melez-agirlik`) yeni çalışmada yeniden ölç.
0. Yayını aç ve §6 denetim listesini gerçek cihazda yürüt. Sonra liste yolunun
   isabetini ilk kullanıcıların kararlarıyla ölç (ölçülmedi — karar günlüğü 2026-09-28).
1. Kaydırarak karar biriktir: kaynak payı (K21) ve geri bildirim tavanı
   (ETKI_TAVANI) ancak n büyüyünce ölçülebilir. Hedef: kaynak başına ≥30
   sanatçı kararı, sonra Thompson'ın getirdiği payı gizleme sınamasıyla kıyasla.
2. Dil karışıklığı (Sezen Aksu vakası): çalma listesi ve CLAP aynı dil
   sinyalini taşıyabiliyor. Ölçülecek aday düzeltme: bağın, dil/ruh hâli
   başlıklı listeler DIŞINDA da var olup olmadığı. Önce ölçüm, sonra karar.
3. Karma eksenler (3 ve 6) ve kararsız dört eksen: yeniden kümeleme bir
   yöntem kararı; önce kullanıcıyla konuşulur.
4. `python -m python.medya` ile etkin çalışmanın kapaklarını önceden ısıt
   (şu an kart açıldıkça çözülüyor).

### Değişmez kısıtlar
- `.env` değerleri asla yazdırılmaz; yalnız "tanımlı/değil" söylenir.
- Reddit onaysız uç nokta yok; RYM kazıma yok; Apple Music API yok; FMA'dan ses
  indirilmez; akış servislerinden dosya indirilmez.
- Kullanıcı adına hesap açılmaz, parola girilmez (Spotify, Oracle, gh, Discogs).
- Arayüz tutulamayacak söz vermez (404 veren düğme, çalışmayan oynatıcı,
  ölçülmemiş "en isabetli" etiketi).
- Spotify yenileme jetonları ŞİFRELİ saklanır (`python/sifre.py`).
- Kum havuzu ya da deneme betiği gerçek `data/` yoluna VARSAYILANLA gitmez:
  `--db` ve kökler açıkça verilir.
- Kullanıcıya görünen her metin iki dilde (`t()`); tema seçimi kullanıcıya
  sunulmaz (K23).

# Değişiklik günlüğü

Sürüm numarası `python/__init__.py:__version__` ile aynı tutulur.

## Yayımlanmadı

- Sade dil: öneri gerekçeleri artık teknik sayı yazmıyor («TOOL dinleyenlerin çalma listelerinde sık sık geçiyor»); kanıtın gücü sözcükle. Sayı kutuları renkli ve çizimli; sayılar sayarak gelir, kartlar kaydırınca belirir.
- Plak köşesi: Keşfet kartı artık bir pikap — plağa dokun ya da büyük düğmeye bas, ton kolu plağa iner ve ilerledikçe içe kayar; çubuğu çekip istediğin yere sar. Masaüstünde kart yatay (gerekçenin tamamı görünür). Sıcak krem palet, lamba ışığı, kraft tarz ayraçları, ceviz raf. Düzeltme: ilk basış sesi başlatıp hemen durduruyordu; plağa dokunmak hiç çalmıyordu.
- Düzeltme: macOS'un hazır Python 3.9'unda (LibreSSL) e-postayla giriş «Internal Server Error» veriyordu (`hashlib.scrypt` yok). Aynı algoritma artık gerekirse `cryptography`den; eski parolalar aynen geçerli. Beklenmeyen hatada çıplak metin yerine günlüğe yönlendiren sayfa.
- Öneri motoru: melez artık adayın tarzındaki TÜM liste bağlarını topluyor (norm2). Gerçek veride melez isabeti anlamlı arttı (MRR +0,010, ilk 50'de +0,054) ve öneriler popülerleşmedi; tek başına liste yolunda aynı yöntem popülerliği ikiye katladığı için orada eski kural kaldı. Tohum olarak eksenin tamamı kullanılıyor.
- Ölçüm sızıntısız ve üretimle aynı: gizlenen sanatçının kendi aramasıyla bulunmuş listeler sayılmıyor; varsayılanlar üretimin sabitleri; `--liste-toplama max,norm2` eşli bootstrap aralığıyla kıyaslar. Açık sınama yatağı: `scripts/acik_sinama.py`.
- Kartta «N ayrı listede» artık gerçekten ayrı liste sayısı (önceden aynı liste birden çok sayılabiliyordu).
- Keşfet kartı dönüyor: arkasında gerekçe ve dayandığı sayılar («iç kapak», N tuşu). Müzik evreninde tarz adları, dokunulan albümün kapağı ve önizlemesi, tarz süzgeci. Yüklenirken dönen plak.
- `./calistir.sh`: tek komutla kur ve aç. Listem'de kapakların arkasında plak; boş raf çizimli.
- Ölçüm: `degerlendirme --baglam-disi` dil/ruh hâli başlıklı çalma listelerini saymadan kıyaslar (varsayılan değişmedi).
- Plak katmanı: Keşfet kartında kapağın arkasından çıkan, çalarken dönen plak; kart üç boyutta eğiliyor. «Sen»de «Müzik evrenin»: albümlerinin döndürülebilir üç boyutlu haritası.
- Spotify aktarımı önce «Ne kadar geriye gidelim?» diye soruyor: sürgü çekildikçe pencere dışındaki sanatçılar söner, çalma listeleri kaybolur; yalnız pencere içi zevke sayılır. Kendi çalma listelerin de artık okunuyor (yeniden bağlanma gerekebilir). Menüde «Kütüphaneni yeniden aktar».
- Telefon: Keşfet ekrana tam oturuyor (karar düğmeleri alt şeridin arkasında kalmıyor); üst çubuk aşağı kaydırınca çekiliyor; alt sekmeler etkin olanı gösteriyor ve taşınca kenarı soluyor; basılma geri bildirimi; boş sayfalar çizimli.

## 0.2.0 — 2026-09-28 · güçlü kümeleme, pano, çok sesli öneri

- Etkin kümeleme spektral gömmeyle yeniden kuruldu (12 tarz, hepsi bootstrap'ta sağlam); eski PCA çalışması geçersizdi.
- Ses önerisi artık birkaç farklı parçaya dayanıyor (çok sesli kural); ölçümde gizlenen sanatçı iki kat yukarıda.
- Müzisyen önerilerinde ses bağlamı süzgeci (ör. metal davulcuya pop albüm gelmez).
- `scripts/servis.sh yeniden` ve `kanca`: her `git pull`dan sonra sunucu kendiliğinden yenilenir.
- «Senin müziğin» yeniden tasarlandı: kapak mozaiği, renkli tarz kartları, dönem histogramı, rafın yıldızları.
- Kümeleme araması üç yöntemi yarıştırıyor: PCA, spektral gömme, konsensüs; seçim kuralında göreli tolerans.
- Bütün grafikler tek dilde: tarayıcıda, kartın gerçek genişliğinde (Chart.js); yazı ve çizgi her yerde aynı.
- Pano: ses imzası (radar), beğeni oranı seyri, kararlar halkası, tablo görünümü.
- Etkileşimli pano: tarz haritası, tarz seçince bütün grafikler süzülür, tarz paneli.
- Grafikler uygulamanın renkleriyle: her tarzın her yerde aynı rengi var.
- Kümeleme araması (`python -m python.kumeleme.arama`): 220 ayarı ölçüyle kıyaslar.
- «Sayılarla sen» artık bir pano: özet şeridi, tarz netliği, köprüler, keşif karnesi.
- Profilde okunmayan saçılım/ısı haritası yerine «tarzın iki uç arasında nerede» şeritleri.
- Tarz sağlığı: sağlam / karışık / oynak — panoda ve Tarzlar sayfasında uyarı.
- Çevrimdışı sayfası sunucu kapalı mı telefon mu ayırt ediyor, kendiliğinden yeniden deniyor.
- **Sayılarla sen** (`/istatistik`): tarzların netliği ve köprü albümler,
  on yıllar, çeşitlilik, tempo dağılımı, keşif karnesi — her kartta yöntemin adı.
- Gelişmiş sayfalar sekmelerin altına taşındı; menüde yalnız bakım kaldı.
- Müzisyen fotoğrafları (Wikidata/Commons, yoksa Deezer tam ad eşleşmesi).
- Ekranda ham terim kalmadı: «Tekme Payı», Türkçe rol adları, «CLAP» yok.

## 0.1.0 — 2026-09-28 · ilk yayın sürümü

Herkesin kullanabileceği ilk sürüm: hesap aç, sevdiğin sanatçıları yaz,
kaydırarak keşfet.

**Yeni**
- **Spotify'sız başlangıç.** `/basla`da satır başına bir sanatçı (ya da
  «Sanatçı — Albüm»); her sanatçının en bilinen iki albümü sesten dinlenir.
  Spotify Development Mode'un beş hesap sınırı artık giriş kapısı değil.
- **Gizlilik sayfası** (`/gizlilik`, oturumsuz açık): ne saklanıyor, ne
  dışarı gidiyor. Kullanıcı hesabını ve kişisel verisini tek adımda siler.
- **Dağıtım paketi:** `Dockerfile`, `docker-compose.yml` + Caddy (otomatik
  HTTPS), `scripts/yayin_paketi.sh`, rehber `docs/yayin.md`.
- Hesap tavanı ve eşzamanlı aktarım sayısı ortam değişkeniyle
  (`KESIF_AZAMI_KULLANICI`, `KESIF_ES_ZAMANLI_AKTARIM`).
- Sürüm `/saglik` yanıtında ve sistem menüsünde.

**Düzeltmeler**
- Temiz kurulumda testler düşüyordu: `python-multipart` (form ayrıştırma) ve
  `httpx` (test istemcisi) bağımlılıklarda yoktu.
- Deezer'a ulaşılamazken aktarım her sanatçıda ~30 sn sessizce bekliyordu;
  art arda üç hatada açık bir mesajla duruyor.
- Ölen aktarım süreci zombi kalıp "çalışıyor" sayılıyordu (bellek yetmezliğinde
  kullanıcı sonsuza dek bekler, eşzamanlılık yuvası dolu kalırdı); artık biçiliyor.
- Aktarım başlatıldığı an durum yazılıyor: dönüşte form değil ilerleme görünüyor,
  çift tıklama ikinci süreç açmıyor.
- Temsilci seçimi testi FCM küme numarasına bağlıydı (numpy sürümüne göre
  düşüyordu); küme artık ölçülerek seçiliyor.

**Sınırlar (bilinen)**
- Liste ya da Spotify ile gelen kütüphanede eksenler yalnız sesten çıkar;
  kredi grafiği ve icra ölçümü yerel FLAC kütüphanesi ister.
- Aktarım mesajları yalnız Türkçe.

285 test geçiyor.

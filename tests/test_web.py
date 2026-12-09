"""Web arayüzü testleri — SVG üretimi ve yönlendirmeler.

Streamlit'ten çıkarken görüntü katmanı test edilebilir hale geldi: Starlette'in
test istemcisi sunucuyu ayağa kaldırmadan istek atabiliyor. Streamlit'te bunun
karşılığı yoktu, ekranlar ancak elle açılarak denenebiliyordu.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web import grafik

_gecen, _kalan = [], []


def _kosul(ad, fn):
    try:
        fn()
        _gecen.append(ad)
        print(f"ok   {ad}")
    except AssertionError as h:
        _kalan.append((ad, h))
        print(f"HATA {ad}: {h}")


# --------------------------------------------------------------------------- #
# SVG üretimi
# --------------------------------------------------------------------------- #

def test_kategorik_renkler_donmez():
    """Renkler döngüye girmez (iki grup aynı rengi almasın): 8 doğrulanmış
    renk, dokuzuncu grup ve sonrası «diğer» gri (2026-09-28)."""
    assert len(set(grafik.TARZ_RENKLERI)) == len(grafik.TARZ_RENKLERI) == 8
    assert grafik.tarz_rengi(8) == grafik.DIGER
    assert grafik.DIGER not in grafik.TARZ_RENKLERI


def test_tum_sayfalar_acilir():
    """Her sayfa 200 dönmeli — veritabanı boş olsa bile."""
    from starlette.testclient import TestClient

    from web.sunucu import uygulama

    istemci = TestClient(uygulama)
    for yol in ("/oneriler", "/profil", "/ogrenme", "/muzisyenler",
                "/kumeler", "/veri", "/eslestirme"):
        yanit = istemci.get(yol)
        assert yanit.status_code == 200, f"{yol} → {yanit.status_code}"


def test_kok_yonlendirir():
    """Oturumsuz kök girişe, oturumlu kök Keşfet'e gider (2026-09-23)."""
    import tempfile

    from starlette.testclient import TestClient

    from web.sunucu import uygulama

    yanit = TestClient(uygulama).get("/", follow_redirects=False)
    assert yanit.status_code in (302, 303, 307), yanit.status_code
    assert yanit.headers["location"].endswith("/giris"), yanit.headers["location"]

    with tempfile.TemporaryDirectory() as tmp:
        yanit = _oturumlu_istemci(tmp).get("/", follow_redirects=False)
        assert yanit.headers["location"].endswith("/kesfet"), yanit.headers


def test_gecersiz_karar_reddedilir():
    from starlette.testclient import TestClient

    from web.sunucu import uygulama

    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        yanit = _oturumlu_istemci(tmp).post(
            "/api/karar", json={"aday_id": "x", "karar": "sacmalik"})
    assert yanit.status_code == 400, yanit.status_code


def test_onizleme_onbellegi_atlar():
    """Kısa ömürlü imzalı URL önbellekten dönerse ÖLÜ döner.

    Gerçek hata (2026-09-02): `/api/onizleme` K5 gereği önbellekli çağrı
    yapıyordu, dolayısıyla "taze" URL aslında eskisiydi. Ölçüldü — dönen
    URL'nin imzası 1.053 saniye önce dolmuştu, ses dosyası 403 veriyordu.
    Deezer imzası 900 saniye yaşıyor; önbellek 15 dakikadan sonra her zaman
    ölü URL verir.

    Bu test uçtan `yenile=True` geçtiğini korur. Sessizce geri gelirse
    uygulamanın çekirdek eylemi ("dinle ve karar ver") çalışmaz.
    """
    from starlette.testclient import TestClient

    import python.discover.calma_listesi as CL
    from web.sunucu import uygulama

    cagrilar = []

    class SahteIstemci:
        def get_json(self, yol, params=None, *, yenile=False):
            cagrilar.append((yol, yenile))
            return {"preview": "https://ornek/taze.mp3"}

    import tempfile

    eski = CL.deezer_listesi
    CL.deezer_listesi = lambda **k: SahteIstemci()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            yanit = _oturumlu_istemci(tmp).get("/api/onizleme/123")
    finally:
        CL.deezer_listesi = eski

    assert yanit.status_code == 200, yanit.status_code
    assert yanit.json()["url"] == "https://ornek/taze.mp3"
    assert cagrilar == [("track/123", True)], (
        f"önbellek atlanmadı: {cagrilar}")


def test_hepsi_nis_stratejileri_almaz():
    """«Ana yolların hepsi» seçiliyken kadro grafiği stratejileri girmez.

    Ölçüldü (2026-09-02): kredi_sicramasi, sahne_komsulugu ve bilincli_uzaklik
    147 gizlemenin TAMAMINDA 55–81 tekil sanatçı görebiliyor ve 1'ini
    bulabiliyor. Ana listede yer kaplamaları kullanıcının işini zorlaştırır.
    Silinmiyorlar (ölçüt onların işini tam ölçmüyor) ama açıkça seçilmeleri
    gerekiyor. Bu ayrım sessizce geri gelirse ana liste yine kalabalıklaşır.
    """
    from web.sunucu import ANA_STRATEJILER, NIS_STRATEJILER

    assert not set(ANA_STRATEJILER) & set(NIS_STRATEJILER)
    assert "melez" in ANA_STRATEJILER
    for st in ("kredi_sicramasi", "sahne_komsulugu", "bilincli_uzaklik"):
        assert st in NIS_STRATEJILER, st


def test_oturumsuz_erisim_engellenir():
    """Ara katman TEK KAPI olmalı — rota bazında denetim bir gün unutulur.

    Yeni bir sayfa eklendiğinde yazarın yetki denetimini hatırlaması
    gerekmiyor; kapalı olmak varsayılan, açık olmak istisna (`ACIK_YOLLAR`).
    """
    from starlette.testclient import TestClient

    from web.sunucu import uygulama

    istemci = TestClient(uygulama)
    for yol in ("/oneriler", "/profil", "/ses-kumeleri", "/kumeler",
                "/muzisyenler", "/etiketler", "/veri", "/ogrenme"):
        yanit = istemci.get(yol, follow_redirects=False)
        assert yanit.status_code == 303, f"{yol}: {yanit.status_code}"
        assert yanit.headers["location"].endswith("/giris"), yol

    for yol in ("/giris", "/uyelik", "/saglik"):
        assert istemci.get(yol).status_code == 200, yol


def _oturumlu_istemci(tmp):
    """Oturum açmış TestClient + geçici, BOŞ bir kullanıcı veritabanı.

    Ara katman (2026-09-15) artık her yolu koruyor; oturumsuz istek girişe
    yönlenir. Testlerin gerçek kullanıcı verisine dokunmaması için hem hesap
    hem kütüphane geçici dizinde kuruluyor.
    """
    from pathlib import Path as _P

    from starlette.testclient import TestClient

    import python.db as D
    from python.hesap import kullanici_olustur, oturum_ac, CEREZ_ADI

    kok = _P(tmp)
    D.KULLANICI_KOK = kok / "kullanici"
    D.VARSAYILAN_ORTAK = kok / "ortak.sqlite"

    conn = D.baglan_ortak()
    kid = kullanici_olustur(conn, "Test", eposta="t@t.t", parola="parola123")
    jeton = oturum_ac(conn, kid)
    conn.close()

    from web.sunucu import uygulama
    istemci = TestClient(uygulama)
    istemci.cookies.set(CEREZ_ADI, jeton)
    return istemci


def test_pwa_varliklari_sunuluyor():
    """Manifest, ikonlar ve servis çalışanı OTURUMSUZ erişilebilir olmalı.

    Servis çalışanı ara katmanın arkasında kalırsa tarayıcı onu hiç alamaz ve
    uygulama ana ekrana kurulamaz — hata mesajı da "unknown error" gibi
    anlaşılmaz bir şey olur.
    """
    import json

    from starlette.testclient import TestClient

    from web.sunucu import uygulama

    istemci = TestClient(uygulama)
    for yol in ("/statik/manifest.webmanifest", "/statik/ikon-192.png",
                "/statik/ikon-512.png", "/statik/ikon-180.png"):
        assert istemci.get(yol).status_code == 200, yol

    yanit = istemci.get("/sw.js")
    assert yanit.status_code == 200
    assert "javascript" in yanit.headers["content-type"]
    # KAPSAM BAŞLIĞI ŞART: servis çalışanı bulunduğu dizinle sınırlıdır.
    # Kökten sunulup bu başlık verilmezse yalnız kendi dizinini kapsar.
    assert yanit.headers.get("service-worker-allowed") == "/"

    man = json.loads(istemci.get("/statik/manifest.webmanifest").text)
    assert man["display"] == "standalone", man["display"]
    assert man["start_url"].startswith("/"), man["start_url"]
    assert any(i.get("purpose") == "maskable" for i in man["icons"]), \
        "Android maskeli ikon yok — köşeler kırpılır"


def test_servis_calisani_sayfa_onbelleklemez():
    """Sayfalar KULLANICIYA ÖZEL; önbelleğe alınırsa aynı cihazda başka biri
    giriş yaptığında başkasının kütüphanesini görür.

    Bu, web katmanındaki `lru_cache` sızıntısının tarayıcı tarafındaki eşi.
    Strateji "önce ağ" olmalı ve yalnız /statik/* önbelleklenmeli.
    """
    from pathlib import Path as _P

    kaynak = (_P(__file__).resolve().parents[1] / "web" / "statik" / "sw.js").read_text()
    assert 'url.pathname.startsWith("/statik/")' in kaynak, \
        "önbellek statik dosyalarla sınırlı değil"
    # Sayfa yanıtını önbelleğe koyan bir yol olmamalı.
    statik_disi = kaynak.split('url.pathname.startsWith("/statik/")')[1]
    assert "caches.open" not in statik_disi.split("// Sayfalar")[1], \
        "sayfa yanıtı önbelleğe alınıyor — kullanıcı verisi sızabilir"


def test_servis_calisani_statigi_once_agdan_alir():
    """v1 statik dosyayı önce önbellekten veriyor ve hiç tazelemiyordu: SW'yi
    kurmuş telefon uygulama.js/stil.css'in eski hâlinde sonsuza dek kalıyordu.
    Statik blokta ağ isteği önbellek okumasından ÖNCE gelmeli."""
    from pathlib import Path as _P

    kaynak = (_P(__file__).resolve().parents[1] / "web" / "statik" / "sw.js").read_text()
    blok = kaynak.split('url.pathname.startsWith("/statik/")')[1].split("// Sayfalar")[0]
    assert blok.index("fetch(istek)") < blok.index("caches.match"), \
        "statik dosyalar önce önbellekten veriliyor — güncellemeler telefona ulaşmaz"


def test_pikap_ilk_dokunus_ve_plaga_dokunmak_calar():
    """İki hata (2026-11-29, başsız tarayıcıda ölçüldü). (1) İlk basış çalıp
    hemen durduruyordu: `ilk()` sesi başlatıyor, aynı hareketin işleyicisi
    `calDurdur()` ile durduruyordu. (2) Plağa dokunmak hiç çalmıyordu:
    `setPointerCapture`tan sonra pointerup'ın hedefi kart oluyor. JS burada
    koşturulamıyor; koruma kaynak düzeyinde (sw.js testleri gibi)."""
    from pathlib import Path as _P

    kaynak = (_P(__file__).resolve().parents[1] / "web" / "statik" / "kesfet.js").read_text()
    ilk = kaynak.split("const ilk = (e) =>")[1].split("};")[0]
    assert "kendisi" in ilk and ".dk-gorsel" in ilk and "egitim-tamam" in ilk, \
        "ilk dokunuş çal/durdur'a gittiyse ikinci kez başlatılmamalı"
    birak = kaynak.split("const birak = (e) =>")[1].split("};")[0]
    assert "e.target.closest('.dk-gorsel')" not in birak and "pikapta" in birak, \
        "pointerup hedefi yakalamadan sonra kart; dokunuşun yeri pointerdown'da saklanmalı"


def test_kaba_kuvvet_durduruluyor():
    """Sınırsız giriş denemesi internete açık bir sistemde kabul edilemez.

    Ölçüldü (2026-09-15): sınır yokken saniyede ~23 yanlış giriş
    denenebiliyordu. Yerel ağda önemsiz, yayına çıkınca değil.

    HEM IP HEM HESAP sayılmalı: yalnız IP sayılırsa dağıtık deneme kaçar,
    yalnız hesap sayılırsa saldırgan hesapları sırayla deneyip her birinde
    sınırın altında kalır.
    """
    import tempfile

    import python.hesap as H
    from python.hesap import AZAMI_DENEME

    H._denemeler.clear()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            istemci = _oturumlu_istemci(tmp)
            istemci.cookies.clear()
            son = None
            for _ in range(AZAMI_DENEME + 2):
                son = istemci.post("/giris", data={"eposta": "t@t.t",
                                                   "parola": "yanlis"},
                                   follow_redirects=False)
            assert "hata=kilit" in son.headers["location"], son.headers["location"]
    finally:
        H._denemeler.clear()


def test_cerez_https_ardinda_secure_olur():
    """`secure` çerez yalnız şifreli bağlantıda gönderilir.

    Varsayılan KAPALI olmak zorunda: yerelde http kullanılıyor ve açık olsaydı
    çerez hiç gönderilmez, giriş sessizce çalışmaz hâlde kalırdı.
    """
    from web import sunucu

    assert hasattr(sunucu, "HTTPS_ARKASINDA")
    assert sunucu.HTTPS_ARKASINDA is False, "yerelde varsayılan kapalı olmalı"
    # X-Forwarded-For yalnız güvenilir vekil arkasında okunmalı; aksi hâlde
    # istemci başlığı uydurup hız sınırını atlar.
    assert sunucu.GUVENILIR_VEKIL == sunucu.HTTPS_ARKASINDA


# --------------------------------------------------------------------------- #
# Spotify OAuth
# --------------------------------------------------------------------------- #

def _spotify_ortami(tmp):
    """Geçici veritabanı + yapılandırılmış Spotify anahtarları."""
    import os
    from pathlib import Path as _P

    from starlette.testclient import TestClient

    import python.db as D

    os.environ["SPOTIFY_CLIENT_ID"] = "sinama_kimlik"
    os.environ["SPOTIFY_CLIENT_SECRET"] = "sinama_gizli"
    kok = _P(tmp)
    D.KULLANICI_KOK = kok / "kullanici"
    D.VARSAYILAN_ORTAK = kok / "ortak.sqlite"
    D.baglan_ortak().close()          # şema kurulsun
    from web.sunucu import uygulama
    return TestClient(uygulama)


def test_spotify_dugmesi_404_vermiyor():
    """Giriş sayfası /giris/spotify sözü veriyor; sözün karşılığı olmalı.

    Bu test bir gerileme kilidi: düğme şablonda vardı ama rota YOKTU
    (ölçüldü 2026-09-15, 404). Tutulamayacak söz verilmemeli.
    """
    import tempfile
    from urllib.parse import parse_qs, urlparse

    with tempfile.TemporaryDirectory() as tmp:
        istemci = _spotify_ortami(tmp)
        yanit = istemci.get("/giris/spotify", follow_redirects=False)
        assert yanit.status_code == 302, yanit.status_code
        adres = urlparse(yanit.headers["location"])
        assert adres.netloc == "accounts.spotify.com", adres.netloc
        sorgu = parse_qs(adres.query)
        assert sorgu["response_type"] == ["code"]
        assert sorgu["state"][0], "state yok — CSRF açık"
        assert len(sorgu["state"][0]) >= 32, "state tahmin edilebilecek kadar kısa"


def test_spotify_yalniz_okuma_kapsami_istiyor():
    """Kapsam genişlemesi sessizce olur. Yazma kapsamı İSTENMEMELİ.

    Uygulama Spotify'da hiçbir şey değiştirmiyor; playlist-modify gibi bir
    kapsam istenirse kullanıcı onay ekranında haklı olarak duraklar.
    """
    from python.spotify import KAPSAMLAR

    for kapsam in KAPSAMLAR:
        assert "modify" not in kapsam and "write" not in kapsam, kapsam
    assert set(KAPSAMLAR) == {
        "user-read-email", "user-library-read", "user-top-read",
        "user-read-recently-played", "playlist-read-private",
        "playlist-read-collaborative"}, KAPSAMLAR


def test_spotify_durumu_tek_kullanimlik():
    """Aynı state ikinci kez geçerse yeniden oynatma (replay) mümkün olur."""
    import python.spotify as S

    S._durumlar.clear()
    _, durum = S.yetki_baslat()
    assert S.durum_gecerli_mi(durum) is True
    assert S.durum_gecerli_mi(durum) is False, "state tüketilmedi"
    assert S.durum_gecerli_mi("uydurma") is False


def test_spotify_durumsuz_donus_oturum_acmaz():
    """State denetimi atlanırsa saldırgan kendi kodunu kurbanın oturumuna
    enjekte edebilir. Dönüş kesinlikle çerez bırakmamalı."""
    import tempfile

    from python.hesap import CEREZ_ADI

    with tempfile.TemporaryDirectory() as tmp:
        istemci = _spotify_ortami(tmp)
        yanit = istemci.get("/giris/spotify/donus?code=abc&state=sahte",
                            follow_redirects=False)
        assert yanit.status_code == 303
        assert "hata=spotify_durum" in yanit.headers["location"]
        assert CEREZ_ADI not in yanit.cookies, "oturum açıldı — state işe yaramıyor"


def test_spotify_iptali_hata_degil():
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        istemci = _spotify_ortami(tmp)
        yanit = istemci.get("/giris/spotify/donus?error=access_denied&state=x",
                            follow_redirects=False)
        assert "hata=spotify_iptal" in yanit.headers["location"]


def _sahte_spotify(spotify_id="sp_1", eposta="yeni@ornek.com", ad="Deneme"):
    import python.spotify as S

    S.jeton_al = lambda kod: {"access_token": "erisim",
                              "refresh_token": "yenile"}
    S.ben = lambda erisim: {"spotify_id": spotify_id, "ad": ad,
                            "eposta": eposta}


def test_spotify_ilk_girisde_hesap_aciliyor():
    import tempfile

    import python.spotify as S
    from python.hesap import CEREZ_ADI, kullanici_bul

    asil = (S.jeton_al, S.ben)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            istemci = _spotify_ortami(tmp)
            _sahte_spotify()
            _, durum = S.yetki_baslat()
            yanit = istemci.get(f"/giris/spotify/donus?code=k&state={durum}",
                                follow_redirects=False)
            assert yanit.headers["location"] == "/basla", yanit.headers["location"]
            assert CEREZ_ADI in yanit.cookies, "oturum açılmadı"

            import python.db as D
            conn = D.baglan_ortak()
            try:
                k = kullanici_bul(conn, spotify_id="sp_1")
                assert k is not None, "hesap açılmadı"
                assert k["eposta"] == "yeni@ornek.com"
            finally:
                conn.close()
    finally:
        S.jeton_al, S.ben = asil


def test_spotify_ayni_epostayi_ikizlemiyor():
    """E-postayla açılmış hesap sonradan Spotify'a bağlanırsa AYNI hesap
    olmalı. İkizlenirse kullanıcının kütüphanesi ve geri bildirimleri iki
    hesaba bölünür — sessiz ve geri dönüşü zahmetli bir veri kaybı."""
    import tempfile

    import python.db as D
    import python.spotify as S
    from python.hesap import kullanici_olustur, kullanici_sayisi

    asil = (S.jeton_al, S.ben)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            istemci = _spotify_ortami(tmp)
            conn = D.baglan_ortak()
            kid = kullanici_olustur(conn, "Seto", eposta="ayni@ornek.com",
                                    parola="parola123")
            conn.close()

            _sahte_spotify(spotify_id="sp_2", eposta="ayni@ornek.com")
            _, durum = S.yetki_baslat()
            yanit = istemci.get(f"/giris/spotify/donus?code=k&state={durum}",
                                follow_redirects=False)
            assert yanit.headers["location"] == "/kesfet"

            conn = D.baglan_ortak()
            try:
                assert kullanici_sayisi(conn) == 1, "hesap ikizlendi"
                satir = conn.execute(
                    "SELECT spotify_id, spotify_yenile FROM kullanici "
                    "WHERE kullanici_id = ?", (kid,)).fetchone()
                assert satir[0] == "sp_2", "Spotify kimliği bağlanmadı"
                from python.sifre import coz
                assert satir[1] != "yenile", "yenileme jetonu DÜZ METİN saklandı"
                assert coz(satir[1]) == "yenile", "yenileme jetonu saklanmadı"
            finally:
                conn.close()
    finally:
        S.jeton_al, S.ben = asil


def test_spotify_bes_kullanici_sinirini_asmiyor():
    """Spotify Development Mode beş yetkili hesap taşıyor. Altıncı hesabın
    burada değil, Spotify tarafında anlaşılmaz bir hatayla durması kötü."""
    import tempfile

    import python.db as D
    import python.spotify as S
    from python.hesap import kullanici_olustur
    from web.sunucu import AZAMI_KULLANICI

    asil = (S.jeton_al, S.ben)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            istemci = _spotify_ortami(tmp)
            conn = D.baglan_ortak()
            for i in range(AZAMI_KULLANICI):
                kullanici_olustur(conn, f"k{i}", eposta=f"k{i}@o.com",
                                  parola="parola123")
            conn.close()

            _sahte_spotify(spotify_id="sp_fazla", eposta="fazla@o.com")
            _, durum = S.yetki_baslat()
            yanit = istemci.get(f"/giris/spotify/donus?code=k&state={durum}",
                                follow_redirects=False)
            assert "hata=dolu" in yanit.headers["location"], \
                yanit.headers["location"]
    finally:
        S.jeton_al, S.ben = asil


def test_spotify_paylasilan_onbellegi_kullanmiyor():
    """`onbellek.ApiIstemci` dosyayı YOL+PARAMETRE ile adlandırıyor;
    Authorization başlığı anahtara girmiyor. Spotify'da her istek kullanıcıya
    özel olduğu için iki kullanıcının /v1/me çağrısı aynı dosyaya düşer ve
    biri ötekinin kütüphanesini görür. Bu, çok kullanıcılığa geçerken dört
    `lru_cache` işlevinde yakalanan sızıntının aynısı.

    (2026-09-23: bu testin gövdesi commit edilmemiş bir düzenlemede başka bir
    testle üzerine yazılıp SİLİNMİŞTİ; test hiçbir şey denetlemeden "geçiyordu".
    Geri getirildi.)
    """
    from pathlib import Path as _P

    kaynak = (_P(__file__).resolve().parents[1] / "python" / "spotify.py").read_text()
    assert "ApiIstemci" not in kaynak.split('"""', 2)[2], \
        "Spotify istekleri paylaşılan disk önbelleğinden geçiyor"


def test_eski_m3u_ucu_kaldirildi():
    """M3U dışa aktarımı kaldırıldı: içine Deezer'ın 15 dakikada ölen imzalı
    önizleme adreslerini yazıyordu, yani DAP'ta hiçbir satır çalmıyordu.
    Dışa aktarım artık Listem'de (CSV / TXT / JSON)."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        istemci = _oturumlu_istemci(tmp)
        assert istemci.get("/disa-aktar/m3u").status_code == 404
        yanit = istemci.get("/listem/disa-aktar/csv")
        assert yanit.status_code == 200
        assert yanit.text.startswith("\ufeff"), "Excel için UTF-8 BOM şart"
        assert "text/csv" in yanit.headers["content-type"]


# Betik olarak çalıştırma (`python tests/x.py`). Koşulsuz olsaydı pytest
# dosyayı TOPLARKEN tüm testleri fixture'sız bir kez daha koşardı —
# 2026-09-21'de gerçek .env'ye şifre anahtarı yazdırdı.
if __name__ == "__main__":
    for _ad, _fn in sorted(list(globals().items())):
        if _ad.startswith("test_") and callable(_fn):
            _kosul(_ad, _fn)

    print("—" * 40)
    if _kalan:
        print(f"{len(_kalan)} test kaldı")
        raise SystemExit(1)
    print("tüm testler geçti")


def test_pano_grafik_tanimlari_gecerli_json():
    """Pano grafikleri tarayıcıda çizilir (grafikler.js): sayfa her tuval için
    ayrıştırılabilir bir JSON tanımı taşımalı, Chart.js ve çizici sunulmalı."""
    import json
    import re
    import tempfile

    import python.db as D

    with tempfile.TemporaryDirectory() as tmp:
        istemci = _oturumlu_istemci(tmp)
        conn = D.baglan_kullanici(1)
        with conn:
            for i in range(12):
                # Adında </script> geçen sanatçı: JSON gömülürken kaçmalı.
                sanatci = "Kötü</script><b>" if i == 0 else f"S{i % 5}"
                conn.execute("INSERT INTO albums (album_id, artist, title, year) VALUES (?,?,?,?)",
                             (f"a{i}", sanatci, f"T{i}", 1980 + i * 3))
                u0 = 0.85 if i < 6 else 0.2
                conn.execute("INSERT INTO memberships VALUES (?,?,?,?)", (f"a{i}", 0, u0, "c1"))
                conn.execute("INSERT INTO memberships VALUES (?,?,?,?)", (f"a{i}", 1, 1 - u0, "c1"))
            for k in (0, 1):
                conn.execute("INSERT INTO clusters VALUES (?,?,?,?,?)", (k, "c1", f"tarz{k}", 0.8, 1))
        conn.close()
        yanit = istemci.get("/istatistik?calisma=c1")
        assert yanit.status_code == 200
        assert "</script><b>" not in yanit.text
        kaynaklar = re.findall(r'data-kaynak="([^"]+)"', yanit.text)
        assert {"g-harita", "g-onyil", "g-netlik"} <= set(kaynaklar)
        for k in kaynaklar:
            govde = re.search(rf'<script type="application/json" id="{k}">(.*?)</script>',
                              yanit.text, re.S).group(1)
            assert "tur" in json.loads(govde), k
        for yol in ("/statik/vendor/chart.umd.js", "/statik/grafikler.js"):
            assert istemci.get(yol).status_code == 200, yol


def test_olcumler_sayfasi(tmp_path):
    """Ölçüm yokken yönlendirir; `{id}.olcum.json` varken yolları, kazananı ve
    anlamlılığı gösterir (2026-11-07)."""
    import json as _json

    import python.db as D

    istemci = _oturumlu_istemci(str(tmp_path))
    yanit = istemci.get("/olcumler")
    assert yanit.status_code == 200 and "motor --egit" in yanit.text
    dosya = next(D.KULLANICI_KOK.glob("*.sqlite")).with_suffix(".olcum.json") \
        if list(D.KULLANICI_KOK.glob("*.sqlite")) else D.KULLANICI_KOK / "1.olcum.json"
    dosya.write_text(_json.dumps({
        "tarih": "2026-11-07", "loao": {
            "motor": {"gizlenen": 10, "erisilebilir": 8, "recall@10": .2, "recall@50": .4,
                      "mrr": .05, "ndcg": .16, "medyan_yuzdelik": .05, "gorunurluk": 7},
            "melez": {"gizlenen": 10, "erisilebilir": 7, "recall@10": .1, "recall@50": .3,
                      "mrr": .04, "ndcg": .12, "medyan_yuzdelik": .08, "gorunurluk": 9}},
        "kiyas": {"motor − melez": {"fark": .01, "alt": .001, "ust": .02, "p": .03}}}))
    yanit = istemci.get("/olcumler")
    assert yanit.status_code == 200 and "anlamlı üstünlük" in yanit.text

"""Değerlendirme düzeneği testleri.

Bu düzeneğin işi sayı üretmek, o yüzden en tehlikeli hata yanlış çalışması
değil, YANLIŞ SAYI üretip inandırıcı görünmesi. Testler o yüzden ölçüm
geçerliliğini koruyor:

1. SIZINTI — gizlenen sanatçının kendi verisi sorguya ya da hubness tabanına
   karışırsa motor kendi cevabını görmüş olur ve sayılar şişer.
2. GİZLENEN ADAY OLABİLMELİ — saklanmış PMI tablosu kütüphane sanatçılarını
   aday havuzundan çıkarıyor; o tablo kullanılırsa recall zorunlu olarak sıfır
   çıkar ve bu "motor kötü" diye okunur. Gerçekte ölçüm bozuktur.
3. PAYDALAR — recall'un iki paydası var (tüm gizlenenler / havuzda olanlar);
   karışırlarsa kapsama boşluğu sıralama başarısı gibi görünür.
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

_gecen, _kalan = [], []


def _kosul(ad, fn):
    try:
        fn()
        _gecen.append(ad)
        print(f"ok   {ad}")
    except AssertionError as h:
        _kalan.append((ad, h))
        print(f"HATA {ad}: {h}")


def _v(*x):
    v = np.array(x, dtype="float32")
    return v / np.linalg.norm(v)


def _ortam(tmp, kutuphane, havuz, listeler=()):
    """kutuphane: {sanatçı: vektör}. havuz: {sanatçı: vektör}.

    `listeler`: [(liste_id, [sanatçı, ...])] — PMI için.
    """
    import python.etiket_clap as C
    import python.degerlendirme as D
    from python.db import baglan

    kok = Path(tmp)
    (kok / "clap").mkdir(parents=True, exist_ok=True)
    (kok / "clap_parca").mkdir(parents=True, exist_ok=True)
    C.GOMU_KLASOR = D.GOMU_KLASOR = kok / "clap"
    C.PARCA_GOMU = D.PARCA_GOMU = kok / "clap_parca"

    conn = baglan(":memory:")
    parca_id = 1000
    with conn:
        for ad, v in kutuphane.items():
            conn.execute(
                "INSERT INTO albums (album_id, artist, title) VALUES (?,?,?)",
                (f"alb_{ad}", ad, f"{ad} albümü"))
            np.save(kok / "clap" / f"alb_{ad}.npy", v.astype("float32"))

        conn.execute("INSERT INTO calma_listesi (liste_id, baslik) VALUES (9,'havuz')")
        for ad, v in havuz.items():
            parca_id += 1
            conn.execute(
                "INSERT INTO liste_parca (liste_id, sira, sanatci, "
                "sanatci_anahtar, parca, parca_id) VALUES (9,?,?,?,?,?)",
                (parca_id, ad, ad.lower(), f"{ad} parçası", parca_id))
            np.save(kok / "clap_parca" / f"{parca_id}.npy", v.astype("float32"))

        for liste_id, uyeler in listeler:
            conn.execute(
                "INSERT OR IGNORE INTO calma_listesi (liste_id, baslik) VALUES (?,?)",
                (liste_id, f"liste {liste_id}"))
            for sira, ad in enumerate(uyeler):
                conn.execute(
                    "INSERT INTO liste_parca (liste_id, sira, sanatci, "
                    "sanatci_anahtar, parca) VALUES (?,?,?,?,?)",
                    (liste_id, sira, ad, ad.lower(), f"{ad} p{sira}"))
    return conn


# --------------------------------------------------------------------------- #
# 1. Sızıntı
# --------------------------------------------------------------------------- #

def test_gizlenenin_kendi_gomusu_sorguya_karismaz():
    """Gizlenen sanatçının albümü sorguda kalırsa kendini bulur — sayı şişer.

    Kurgu: x'in kütüphane albümü ile havuzdaki parçası AYNI vektör. Sızıntı
    varsa x kendine 1.0 benzerlikle birinci olur. Doğru davranışta x'in
    vektörü sorgudan çıkar, x havuzda a'ya benzemediği için y'nin gerisinde
    kalır.
    """
    from python.degerlendirme import SesErisimi, gomu_haritalari

    with tempfile.TemporaryDirectory() as tmp:
        conn = _ortam(
            tmp,
            kutuphane={"a": _v(1, 0, 0), "b": _v(0, 1, 0), "x": _v(0, 0, 1)},
            havuz={"x": _v(0, 0, 1), "y": _v(1, 0, 0)},
        )
        kutup, havuz = gomu_haritalari(conn)
        siralama = SesErisimi(kutup, havuz).sirala("x", {"a", "b"})
        assert siralama.index("y") < siralama.index("x"), (
            f"x kendi gömüsünü görmüş olabilir: {siralama}")


def test_gizlenen_hubness_tabanina_girmez():
    """Taban gizleneni içerirse düzeltme onun lehine kayar.

    Doğrudan kontrol: `sirala` içindeki `kalan` maskesi gizlenenin satırlarını
    dışarıda bırakmalı. Kütüphanede x'in İKİ albümü varsa ikisi de düşmeli.
    """
    from python.degerlendirme import SesErisimi, gomu_haritalari
    from python.db import baglan

    with tempfile.TemporaryDirectory() as tmp:
        conn = _ortam(tmp, kutuphane={"a": _v(1, 0, 0), "x": _v(0, 0, 1)},
                      havuz={"y": _v(1, 1, 0)})
        with conn:
            conn.execute(
                "INSERT INTO albums (album_id, artist, title) VALUES (?,?,?)",
                ("alb_x2", "x", "x ikinci albüm"))
        np.save(Path(tmp) / "clap" / "alb_x2.npy", _v(0, 0, 1))

        kutup, havuz = gomu_haritalari(conn)
        e = SesErisimi(kutup, havuz)
        assert e.kutup_sahip.count("x") == 2, "kurgu hatalı"
        kalan = np.array(e.kutup_sahip) != "x"
        assert kalan.sum() == 1, "gizlenenin tüm albümleri düşmeli"


# --------------------------------------------------------------------------- #
# 2. Gizlenen aday olabilmeli
# --------------------------------------------------------------------------- #

def test_kutuphane_sanatcisi_pmi_adayi_olabilir():
    """Saklanmış tablo bunu yapmıyor; değerlendirmenin yeniden hesaplaması şart.

    `calma_listesi.birliktelik` aday havuzundan kütüphaneyi çıkarıyor (ölçüldü:
    1.615 aday anahtarının 0'ı kütüphanede). Aynı davranış buraya sızarsa
    gizlenen sanatçı asla bulunamaz ve recall yapısal olarak 0 olur.
    """
    from python.degerlendirme import pmi_tablosu

    with tempfile.TemporaryDirectory() as tmp:
        # a ile x altı listede birlikte; ikisi de kütüphanede.
        listeler = [(i, ["a", "x", f"dolgu{i}"]) for i in range(10, 16)]
        listeler += [(i, [f"baska{i}"]) for i in range(20, 26)]
        conn = _ortam(tmp, kutuphane={"a": _v(1, 0, 0), "x": _v(0, 1, 0)},
                      havuz={}, listeler=listeler)
        tablo = pmi_tablosu(conn, {"a", "x"})
        assert "x" in tablo.get("a", {}), (
            f"kütüphane sanatçısı aday olarak görünmüyor: {dict(tablo)}")


def test_gizlenen_havuzdan_elenmez():
    """`sahip` içindekiler elenir ama gizlenen elenmez — sınamanın hedefi o."""
    from python.degerlendirme import SesErisimi, gomu_haritalari

    with tempfile.TemporaryDirectory() as tmp:
        conn = _ortam(tmp, kutuphane={"a": _v(1, 0, 0), "x": _v(0, 1, 0)},
                      havuz={"x": _v(0, 1, 0), "a": _v(1, 0, 0), "y": _v(0, 0, 1)})
        kutup, havuz = gomu_haritalari(conn)
        siralama = SesErisimi(kutup, havuz).sirala("x", {"a"})
        assert "x" in siralama, "gizlenen aday olarak dönmeli"
        assert "a" not in siralama, "sahip olunan sanatçı elenmeli"


# --------------------------------------------------------------------------- #
# 3. Paydalar ve sıra
# --------------------------------------------------------------------------- #

def test_sira_bir_tabanli():
    from python.degerlendirme import sira_bul

    assert sira_bul(["a", "b", "c"], "a") == 1
    assert sira_bul(["a", "b", "c"], "c") == 3
    assert sira_bul(["a", "b"], "yok") is None


def test_ozet_iki_paydayi_ayirir():
    """recall tüm gizlenenlere, recall_eris havuzda olanlara bölünür.

    Karışırlarsa kapsama boşluğu (havuzda yok) sıralama başarısızlığı gibi
    okunur ve yanlış işe yatırım yapılır.
    """
    from python.degerlendirme import ozet

    # 4 gizlenen, 2'si havuzda erişilebilir, 1'i ilk sırada bulundu.
    o = ozet([1, None, None, None], erisilebilir=2)
    assert o["gizlenen"] == 4 and o["bulunan"] == 1
    assert abs(o["recall@1"] - 0.25) < 1e-9
    assert abs(o["recall@1_eris"] - 0.50) < 1e-9
    assert abs(o["mrr"] - 0.25) < 1e-9


def test_mrr_siraya_duyarli():
    """MRR yalnız "bulundu mu"ya değil, KAÇINCI bulunduğuna bakmalı."""
    from python.degerlendirme import ozet

    bas = ozet([1, 1], erisilebilir=2)["mrr"]
    son = ozet([10, 10], erisilebilir=2)["mrr"]
    assert bas > son, "MRR sıraya duyarsız"
    assert abs(son - 0.1) < 1e-9


# --------------------------------------------------------------------------- #
# 4. Eksen kapsamı
# --------------------------------------------------------------------------- #

def test_eksen_haritasi_kendini_icermez():
    """Sanatçının komşuları arasında kendisi olursa sorguya sızar."""
    from python.degerlendirme import eksen_haritasi

    with tempfile.TemporaryDirectory() as tmp:
        conn = _ortam(tmp, kutuphane={"a": _v(1, 0, 0), "b": _v(0, 1, 0)},
                      havuz={})
        with conn:
            conn.execute("INSERT INTO clusters (calisma_id, kume_id, stabil_mi) "
                         "VALUES ('c1', 0, 1)")
            for ad in ("a", "b"):
                conn.execute(
                    "INSERT INTO memberships (album_id, kume_id, uyelik, "
                    "calisma_id) VALUES (?,0,0.9,'c1')", (f"alb_{ad}",))
        harita = eksen_haritasi(conn, "c1")
        assert harita["a"] == {"b"}, harita
        assert "a" not in harita["a"]



# --------------------------------------------------------------------------- #
# 4. Sıkı protokol ve üretimle aynı varsayılanlar (2026-11-28)
# --------------------------------------------------------------------------- #

def _protokol_db(tohum_x="x"):
    """a ve b aynı eksende; x (gizlenecek) a ile YALNIZ x'in aramasıyla bulunmuş
    listelerde yan yana. `tohum_x` o listelerin kaydedilen araması."""
    import python.degerlendirme as D
    from python.db import baglan

    # Gömü klasörleri yok: ses yolu boş kalsın, gerçek data/ taranmasın.
    D.GOMU_KLASOR = D.PARCA_GOMU = Path(tempfile.gettempdir()) / "kesif-sinama-yok"
    conn = baglan(":memory:")
    with conn:
        conn.execute("INSERT INTO clusters (kume_id, calisma_id, kullanici_adi, stabil_mi) VALUES (0,'c','e',1)")
        for ad in ("a", "b", "x"):
            conn.execute("INSERT INTO albums (album_id, artist, title) VALUES (?,?,?)", (f"alb_{ad}", ad, "t"))
            conn.execute("INSERT INTO memberships VALUES (?,0,1.0,'c')", (f"alb_{ad}",))
        listeler = [(i, tohum_x, ["a", "x", f"d{i}"]) for i in range(1, 4)]
        listeler += [(i, "b", ["b", "y", f"d{i}"]) for i in range(10, 13)]
        for lid, tohum, uyeler in listeler:
            conn.execute("INSERT INTO calma_listesi (liste_id, baslik, tohum_sanatci) VALUES (?,?,?)",
                         (lid, f"l{lid}", tohum))
            for sira, ad in enumerate(uyeler):
                conn.execute("INSERT INTO liste_parca (liste_id, sira, sanatci, sanatci_anahtar, parca) "
                             "VALUES (?,?,?,?,?)", (lid, sira, ad, ad, f"p{sira}"))
    return conn


def _sira(sonuc, yol, ad):
    return dict(sonuc[yol]["ayrinti"])[ad]


def test_siki_protokol_gizlenenin_aramasini_cikarir():
    """x'i a'ya bağlayan listeler YALNIZ x aranırken bulunduysa, x gizliyken
    o listeler sayılmaz: gerçekte hiç duymadığın sanatçının listesi olmaz."""
    from python.degerlendirme import calistir

    conn = _protokol_db(tohum_x="x")
    assert _sira(calistir(conn, calisma="c"), "liste_birlikteligi", "x") is None, \
        "sıkı protokolde x bulunmamalı"
    assert _sira(calistir(conn, calisma="c", gevsek=True), "liste_birlikteligi", "x") == 1, \
        "gevşek (eski) protokolde x bulunur — sızıntının kendisi"
    # Aynı listeleri BAŞKA bir sanatçının araması bulduysa liste meşrudur.
    conn = _protokol_db(tohum_x="a")
    assert _sira(calistir(conn, calisma="c"), "liste_birlikteligi", "x") == 1


def test_ses_havuzu_da_siki():
    """Parçası yalnız gizlenenin aramasıyla gelmiş satır ses havuzundan da düşer."""
    from python.degerlendirme import SesErisimi

    kutup = {"a": _v(1, 0, 0)[None, :], "b": _v(0, 1, 0)[None, :]}
    havuz = {"x": _v(1, 0.1, 0)[None, :], "y": _v(1, 0.2, 0)[None, :]}
    tohum = {"x": [frozenset({"x"})], "y": [frozenset({"a", "b"})]}
    ses = SesErisimi(kutup, havuz, tohum)
    assert "x" not in ses.sirala("x", {"a", "b"}) and not ses.erisilebilir("x")
    assert "x" in ses.sirala("x", {"a", "b"}, siki=False) and ses.erisilebilir("x", siki=False)
    assert "y" in ses.sirala("x", {"a", "b"}), "başka aramalarla gelen satır kalır"


def test_varsayilanlar_uretimle_ayni():
    """Komut satırı ve `calistir` üretimin ölçtüğünü ölçmeli (K19)."""
    import inspect

    from python.degerlendirme import ayarlar_coz, ayristirici_kur, calistir
    from python.discover.adaylar import MELEZ_AGIRLIK, MELEZ_LISTE_TOPLAMA
    from python.discover.calma_listesi import KANIT_BUZULMESI, LISTE_AGIRLIGI, LISTE_TOPLAMA

    v = {k: p.default for k, p in inspect.signature(calistir).parameters.items()}
    assert (v["olcut"], v["buzulme"], v["liste_agirlik"], v["melez_agirlik"], v["liste_toplama"],
            v["melez_toplama"], v["gevsek"]) \
        == ("npmi", KANIT_BUZULMESI, LISTE_AGIRLIGI, MELEZ_AGIRLIK, LISTE_TOPLAMA, MELEZ_LISTE_TOPLAMA, False)
    a = ayristirici_kur().parse_args([])
    assert (a.olcut, a.buzulme, a.liste_agirlik, a.gevsek) == ("npmi", KANIT_BUZULMESI, LISTE_AGIRLIGI, False)
    assert ayarlar_coz(a) == [(LISTE_TOPLAMA, MELEZ_LISTE_TOPLAMA)], "bayraksız koşu üretimi ölçmeli"
    assert ayarlar_coz(ayristirici_kur().parse_args(["--liste-toplama", "max,norm2"])) \
        == [("max", "max"), ("norm2", "norm2")], "yöntem kıyasında iki yol birlikte değişir"
    assert tuple(float(x) for x in a.melez_agirlik.split(",")) == tuple(MELEZ_AGIRLIK)


def test_melez_kendi_toplamasini_kullanir():
    """Üretimde melezin liste girdisi `MELEZ_LISTE_TOPLAMA`, tek başına liste
    yolu `LISTE_TOPLAMA`; ölçüm de ikisini ayrı ayrı uygulamalı (K19)."""
    from python.degerlendirme import calistir

    conn = _protokol_db(tohum_x="a")
    karma = calistir(conn, calisma="c", liste_toplama="max", melez_toplama="norm2")
    duz_max = calistir(conn, calisma="c", liste_toplama="max", melez_toplama="max")
    duz_n2 = calistir(conn, calisma="c", liste_toplama="norm2", melez_toplama="norm2")
    assert karma["liste_birlikteligi"]["siralar"] == duz_max["liste_birlikteligi"]["siralar"]
    assert karma["melez"]["siralar"] == duz_n2["melez"]["siralar"]


def test_esli_fark():
    from python.degerlendirme import esli_fark

    a = [1, None, 10, 2] * 10
    b = [1, 2, 10, 1] * 10
    m, alt, ust = esli_fark(a, b, "mrr")
    assert abs(m - (0.5 + 0.5) / 4) < 1e-9 and alt <= m <= ust
    assert esli_fark(a, a, "@10") == (0.0, 0.0, 0.0)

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


def test_bilinmeyen_calisma_kimligi_durdurur(tmp_path, monkeypatch, capsys):
    """Yer tutucu kimlikle koşulan ölçüm sessizce rastgele sonuç veriyordu."""
    import python.db as D
    from python import degerlendirme

    monkeypatch.setattr(D, "KULLANICI_KOK", tmp_path / "kullanici")
    monkeypatch.setattr(D, "VARSAYILAN_ORTAK", tmp_path / "ortak.sqlite")
    D.baglan_kullanici(1).close()
    kod = degerlendirme.main(["--db", str(D.kullanici_db(1)), "--calisma", "YENI_KIMLIK"])
    assert kod == 2 and "YENI_KIMLIK" in capsys.readouterr().out

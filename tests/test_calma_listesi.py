"""Çalma listesi hasadı ve PMI testleri.

İki şey ölçülerek bulundu ve ikisi de sessizce geri gelebilir:
1. Tek sanatçılık derlemeler («100% Meshuggah») birliktelik sinyali taşımıyor.
2. Ham birliktelik popüleri öne çıkarıyor — 22 listelik ilk örneklemde
   Van Halen ↔ Madonna/Haddaway çıkmıştı (80'ler parti listeleri).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from python.db import baglan
from python.discover import calma_listesi as C

_gecen, _kalan = [], []


def _kosul(ad, fn):
    try:
        fn()
        _gecen.append(ad)
        print(f"ok   {ad}")
    except AssertionError as h:
        _kalan.append((ad, h))
        print(f"HATA {ad}: {h}")


def _parcalar(*adlar):
    return [{"artist": {"name": a}, "title": f"p{i}"} for i, a in enumerate(adlar)]


def test_tek_sanatcilik_derleme_elenir():
    """«100% Meshuggah» — 50 parçanın 50'si aynı gruptan, sinyal sıfır."""
    assert not C._karisik_mi(_parcalar(*["Meshuggah"] * 12))


def test_karisik_liste_gecer():
    assert C._karisik_mi(_parcalar(
        "Meshuggah", "Gojira", "Opeth", "TOOL", "Car Bomb",
        "Haken", "Devin Townsend", "Klone", "Leprous"))


def test_esik_yarisindan_fazlasi():
    """Kural "yarısından FAZLASI" — tam yarı geçer, bir fazlası elenir.

    Sınırın hangi tarafta olduğu keyfi değil: yarısı bir sanatçı, yarısı
    başkaları olan bir liste hâlâ birliktelik taşıyor. Bir fazlası artık
    o sanatçının derlemesi.
    """
    tam_yari = ["A"] * 6 + ["B", "C", "D", "E", "F", "G"]
    bir_fazla = ["A"] * 7 + ["B", "C", "D", "E", "F"]
    assert C._karisik_mi(_parcalar(*tam_yari)), "tam yarı geçmeli"
    assert not C._karisik_mi(_parcalar(*bir_fazla)), "yarıdan fazlası elenmeli"


def test_kisa_liste_degerlendirilmez():
    assert not C._karisik_mi(_parcalar("A", "B", "C"))


def _db(listeler):
    """listeler: {liste_id: [sanatçı, ...]}  — biri kütüphanede olacak."""
    conn = baglan(":memory:")
    with conn:
        conn.execute("INSERT INTO albums (album_id, artist, title) "
                     "VALUES ('a1','Sahip','T')")
        for liste_id, sanatcilar in listeler.items():
            conn.execute(
                "INSERT INTO calma_listesi (liste_id, baslik, parca_sayisi) "
                "VALUES (?,?,?)", (liste_id, f"L{liste_id}", len(sanatcilar)))
            conn.executemany(
                "INSERT INTO liste_parca "
                "(liste_id, sira, sanatci, sanatci_anahtar, parca, onizleme) "
                "VALUES (?,?,?,?,?,?)",
                [(liste_id, i, a, a.lower(), f"parca{i}", "http://x")
                 for i, a in enumerate(sanatcilar)])
    return conn


def test_pmi_populeri_sonumler():
    """Her listede olan sanatçı, yalnız bizimkiyle görüleni GEÇMEMELİ.

    Ölçülen hata buydu: ham sayıda Metallica hep önde çıkıyordu.
    """
    listeler = {i: ["Sahip", "Populer"] for i in range(1, 9)}
    # Nis yalnız iki listede, ama o iki listenin ikisinde de Sahip var.
    listeler[1] = ["Sahip", "Populer", "Nis"]
    listeler[2] = ["Sahip", "Populer", "Nis"]
    # Populer ayrıca bizimle ilgisiz listelerde de var → P(b) büyür.
    for i in range(9, 15):
        listeler[i] = ["Populer", f"Baska{i}"]

    conn = _db(listeler)
    sonuc = {b: pmi for a, b, adet, pmi in C.birliktelik(conn) if a == "sahip"}
    assert "nis" in sonuc and "populer" in sonuc, sonuc
    assert sonuc["nis"] > sonuc["populer"], (
        f"niş {sonuc['nis']:.2f} popülerden {sonuc['populer']:.2f} yüksek olmalı")


def test_tek_listede_gorulen_elenir():
    """Bir kez yan yana gelmek tesadüf; iki ayrı liste iki ayrı insan demek."""
    conn = _db({i: ["Sahip", "Ortak"] for i in range(1, 7)} | {7: ["Sahip", "Tek"]})
    adaylar = {b for a, b, _, _ in C.birliktelik(conn) if a == "sahip"}
    assert "ortak" in adaylar
    assert "tek" not in adaylar, "tek listelik birliktelik yazılmamalı"


def test_sahip_olunan_aday_olmaz():
    conn = _db({i: ["Sahip", "Yeni"] for i in range(1, 6)})
    adaylar = {b for _, b, _, _ in C.birliktelik(conn)}
    assert "sahip" not in adaylar


def test_az_veride_sonuc_uretilmez():
    """Beş listenin altında PMI kararsız — hiç sonuç verme."""
    assert C.birliktelik(_db({1: ["Sahip", "X"], 2: ["Sahip", "X"]})) == []


def test_aday_parcalar_onizlemesiz_getirmez():
    conn = _db({i: ["Sahip", "Yeni"] for i in range(1, 8)})
    C.birliktelik_yaz(conn, C.birliktelik(conn))
    with conn:
        conn.execute("UPDATE liste_parca SET onizleme = NULL "
                     "WHERE sanatci_anahtar = 'yeni' AND sira % 2 = 0")
    for p in C.aday_parcalar(conn, ["Sahip"]):
        assert p["onizleme"], "önizlemesiz parça aday olmamalı"



def test_toplama_birden_cok_bagi_odullendirir():
    """MAX'ta tek güçlü bağ kazanır; norm2 ve toplamda birden çok orta bağ."""
    satirlar = [("s1", "x", 3, .5), ("s2", "x", 3, .5), ("s3", "x", 3, .5), ("s1", "y", 3, .7)]
    assert C.birliktelik_sirala(satirlar, toplama="max")[0][0] == "y"
    assert C.birliktelik_sirala(satirlar, toplama="norm2")[0][0] == "x"
    assert C.birliktelik_sirala(satirlar, toplama="toplam")[0][0] == "x"
    assert C.birliktelik_sirala(satirlar, tohumlar={"s1"}, toplama="norm2")[0][0] == "y"
    assert abs(C.baglari_topla([.6, -.4], "norm2") - .6) < 1e-12, "negatif bağ sayılmaz"


def test_aday_parcalar_ayri_listeleri_sayar():
    """İki eksen sanatçısını birden içeren liste İKİ kez sayılmamalı (K7)."""
    conn = _db({i: ["Sahip", "Ikinci", "Yeni", f"D{i}"] for i in range(1, 4)}
               | {i: [f"Baska{i}", f"E{i}"] for i in range(10, 14)})
    with conn:
        conn.execute("INSERT INTO albums (album_id, artist, title) VALUES ('a2','Ikinci','T')")
        conn.execute("UPDATE liste_parca SET parca_id = liste_id * 100 + sira")
    C.birliktelik_yaz(conn, C.birliktelik(conn))
    p = C.aday_parcalar(conn, ["Sahip", "Ikinci"])[0]
    assert p["sanatci"] == "Yeni"
    assert p["birlikte"] == 3, f"3 ayrı liste var, {p['birlikte']} sayıldı"
    assert p["bag_sayisi"] == 2 and set(p["kaynaklar"]) == {"sahip", "ikinci"}
    assert p["skor"] == p["pmi"], "tek başına liste yolu MAX: skor en güçlü bağ"
    n2 = C.aday_parcalar(conn, ["Sahip", "Ikinci"], toplama="norm2")[0]
    assert n2["skor"] > n2["pmi"], "melezin girdisinde iki bağ norm2 ile birikmeli"


def test_birliktelik_hazir_listelerle():
    """Ölçüm üretimin işlevini hazır (süzülmüş) derlemle çağırabilmeli (K19)."""
    conn = _db({i: ["Sahip", "Yeni"] for i in range(1, 8)})
    tum = {lid: {"sahip", "yeni"} for lid in range(1, 8)}
    assert C.birliktelik(conn, listeler=tum)
    assert C.birliktelik(conn, listeler={1: {"sahip", "yeni"}}) == [], "5 listenin altı"
    ham = C.birliktelik(conn, sahip=set(), tohumlar={"sahip"})
    assert all(a != b for a, b, _, _ in ham), "kendisiyle bağ yazılmaz"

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


def test_baglam_listeleri_yalniz_istenirse_atilir():
    """Başlığı dil/ruh hâli söyleyen liste sınıflanır; varsayılan davranış değişmez."""
    assert C.baglam_turu("TÜRKÇE Rock") == "dil" and C.baglam_turu("Gym Workout 2024") == "ruh"
    assert C.baglam_turu("Progressive Metal Essentials") is None
    assert C.baglam_turu("Turkuaz") is None and C.baglam_turu("Yazılım") is None   # sözcük sınırı
    conn = _db({i: ["Sahip", "Yabanci", f"X{i}"] for i in range(1, 7)})
    with conn:
        conn.execute("UPDATE calma_listesi SET baslik = 'türkçe' WHERE liste_id <= 4")
    assert len(C.sanatci_kumeleri(conn)) == 6
    assert set(C.sanatci_kumeleri(conn, "dil")) == {5, 6} == set(C.sanatci_kumeleri(conn, "hepsi"))
    assert len(C.sanatci_kumeleri(conn, "ruh")) == 6
    assert C.birliktelik(conn) and C.birliktelik(conn, baglam_disi="dil") == []   # 5 listenin altı

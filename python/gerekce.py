"""Öneri gerekçesi — gösterim anında, iki dilde, KANITIN GÜCÜYLE (2026-09-23).

## Neden saklanan metin değil

Gerekçe aday üretilirken Türkçe cümle olarak `adaylar.gerekce`ye yazılıyordu.
Üç sorun çıktı:

1. İki dil: saklanmış Türkçe cümle İngilizce arayüzde gösterilemez.
2. Doğal olmayan dil: "Kulağa senin X albümüne benziyor" — "sounds like"ın
   kelime kelime çevirisi. Türkçede "kulağa ... gibi gelir" ya da "... andırır".
3. Fazla iddia: melez gerekçesi "İKİ SİNYAL DE işaret ediyor. Tek başına hiçbir
   sinyal bu kadarını söylemiyordu" diyordu. Ölçüldü: Sezen Aksu'yu «grunge»
   eksenine taşıyan iki sinyal BAĞIMSIZ DEĞİLDİ — ikisi de dil sinyaliydi
   (Duman ile yalnız 3 ortak liste, ikisi "her şey karışık" kişisel listeler,
   biri "türkçe" adlı; ve Şebnem Ferah'ın sesine yakınlık). "İki sinyal"
   ifadesi kanıtı olduğundan güçlü gösteriyordu.

Sayılar `adaylar.dayanak`ta (JSON) zaten duruyor (K7). Burada o sayılardan
cümle kuruluyor: aynı veri, iki dil, ve kanıtın gücü AÇIKÇA — "yalnız 3
listeye dayanıyor" gibi. Kullanıcı sayıyı görüp kendi yargısını verebilir.

## Sayı değil sözcük (2026-11-29)

Kullanıcı: «Daha basit ve anlaşılabilir bir dil kullan; "bağ gücü +0,67"
gibi sayılar kimsenin umrunda değil.» Cümle artık sayı yazmıyor; kanıtın
gücünü SÖZCÜKLE söylüyor («sık sık», «birkaç listede · zayıf bağ»). Sözcük
aynı sayıdan eşikle seçiliyor ve sayı `dayanak`ta duruyor — doğrulanabilirlik
(K7) korunuyor, uydurma yok; yalnız gösterim değişti.

Dayanağı yetmeyen eski satırlarda (kadro grafiği stratejileri) Türkçede
saklanan metin kullanılır; İngilizcede dayanaktaki alanlardan genel bir cümle.
"""

from __future__ import annotations

import json
import re

from python.dil import dil, t

#: Bu sayıdan az ortak listeye dayanan bağ "zayıf" olarak söylenir.
#: 3: `asgari_liste=2` eşiğinin hemen üstü; Sezen Aksu bağı 3 listeydi.
ZAYIF_LISTE = 3
#: Bu kadar ve fazlası «pek çok listede». Arası «birçok listede».
COK_LISTE = 8

_BENZEDIGI = re.compile(r"senin «(.+?)» albüm")


def _dayanak(ham) -> dict:
    if isinstance(ham, dict):
        return ham
    try:
        return json.loads(ham or "{}")
    except (TypeError, ValueError):
        return {}


def _kaynak_adlari(anahtarlar: list[str], adlar: dict[str, str], *, devami: bool = False) -> str:
    """Normalize anahtarları ("duman") okunur adlara ("Duman") çevir.

    `devami`: gösterilenlerden fazlası var — «A, B ve başkaları»."""
    okunur = [adlar.get(a, a.title()) for a in anahtarlar if a][:3]
    if not okunur:
        return ""
    if devami:
        return ", ".join(okunur) + t(" ve başkaları", " and others")
    if len(okunur) == 1:
        return okunur[0]
    ve = t(" ve ", " and ")
    return ", ".join(okunur[:-1]) + ve + okunur[-1]


def _siklik(n: int) -> str:
    """Ortak liste sayısını sözcüğe çevir (sayının kendisi künyede de yazmaz)."""
    if n <= ZAYIF_LISTE:
        return t("birkaç listede · zayıf bağ", "a few playlists · light link")
    if n >= COK_LISTE:
        return t("pek çok listede", "lots of playlists")
    return t("birçok listede", "quite a few playlists")


def _liste_cumlesi(d: dict, eksen: str, adlar: dict[str, str]) -> str:
    n = int(d.get("birlikte_liste") or 0)
    k = int(d.get("bag_sayisi") or 0)
    kaynak = _kaynak_adlari(d.get("kaynak_sanatcilar") or [], adlar)
    # Ada ek getirmeyen kalıp («X dinleyenlerin»): ünlü uyumu ada göre değişmez.
    kimler_tr = f"{kaynak} dinleyenlerin" if kaynak else f"«{eksen}» tarzını dinleyenlerin"
    kimler_en = f"people who play {kaynak}" if kaynak else f"people into your «{eksen}» style"
    if 0 < n <= ZAYIF_LISTE:
        cumle = t(f"{kimler_tr} birkaç çalma listesinde geçiyor; bağ henüz zayıf.",
                  f"It turns up in a few playlists made by {kimler_en}, so the link is still light.")
    else:
        cumle = t(f"{kimler_tr} çalma listelerinde sık sık geçiyor.",
                  f"It keeps turning up in playlists made by {kimler_en}.")
    if k > 1:
        # Sıralama birden çok bağı topluyor (`calma_listesi.LISTE_TOPLAMA`);
        # cümle de bunu söylemeli — gerekçe, adayı getiren yolun kendisi (K7).
        cumle += " " + t("Bu tarzdaki başka sanatçılarınla da aynı listelerde.",
                         "It shares playlists with other artists from this style too.")
    return cumle


def _ses_cumlesi(benzedigi: str, d: dict | None = None) -> str:
    """Tek albüm yerine birden çok albüm kanıtı varsa onu söyler."""
    d = d or {}
    albumler = [a for a in (d.get("benzedikleri") or []) if a][:3]
    if len(albumler) >= 2:
        liste = ", ".join(f"«{a}»" for a in albumler)
        return t(f"Sesi kütüphanendeki birkaç albümü andırıyor: {liste}.",
                 f"It sounds like several albums you own: {liste}.")
    return t(f"Sesi, kütüphanendeki «{benzedigi}» albümünü andırıyor.",
             f"It sounds a lot like «{benzedigi}» from your library.")


def gerekce(strateji: str, dayanak, *, eksen: str, saklanan: str = "",
            adlar: dict[str, str] | None = None) -> str:
    """Adayın gerekçesi, etkin dilde.

    `adlar`: {normalize_esleme(ad): okunur ad} — kütüphane sanatçıları.
    `saklanan`: `adaylar.gerekce` (Türkçe) — yedek olarak ve melez satırlarında
    benzediği albümün adını çıkarmak için.
    """
    d = _dayanak(dayanak)
    adlar = adlar or {}
    benzedigi = d.get("benzedigi")
    if not benzedigi and saklanan:
        m = _BENZEDIGI.search(saklanan)
        benzedigi = m.group(1) if m else None

    if strateji == "liste_birlikteligi" and "pmi" in d:
        return _liste_cumlesi(d, eksen, adlar)
    if strateji == "ses_benzerligi" and benzedigi:
        return _ses_cumlesi(benzedigi, d)
    if strateji == "melez":
        parcalar = []
        if "pmi" in d:
            parcalar.append(_liste_cumlesi(d, eksen, adlar))
        if benzedigi:
            parcalar.append(_ses_cumlesi(benzedigi, d))
        if parcalar:
            return " ".join(parcalar)
    # Kadro grafiği stratejileri ve eski satırlar.
    if dil() == "tr" and saklanan:
        return saklanan
    return _genel(strateji, d, eksen, saklanan)


def kanit(strateji: str, dayanak, *, adlar: dict[str, str] | None = None) -> list[tuple[str, str]]:
    """Gerekçenin dayanağı, (etiket, değer) satırları olarak.

    Kartın arka yüzünde («iç kapak») künye gibi dizilir. Cümle ile AYNI
    dayanaktan okunur (K7); yeni iddia yok. 2026-11-29'dan beri sayı yazmaz:
    liste sayısı sözcüğe çevrilir (`_siklik`), bağ gücü (PMI) ve ham ses skoru
    hiç gösterilmez — kullanıcı için bilgi değil gürültüydü.
    """
    d = _dayanak(dayanak)
    adlar = adlar or {}
    satirlar: list[tuple[str, str]] = []
    if "pmi" in d and strateji in ("liste_birlikteligi", "melez"):
        n = int(d.get("birlikte_liste") or 0)
        kaynaklar = [a for a in (d.get("kaynak_sanatcilar") or []) if a]
        k = int(d.get("bag_sayisi") or 0)
        kaynak = _kaynak_adlari(kaynaklar, adlar, devami=k > len(kaynaklar[:3]) > 0)
        if kaynak:
            satirlar.append((t("Kimlerle aynı listede", "Shares playlists with"), kaynak))
        if n:
            satirlar.append((t("Ne sıklıkla", "How often"), _siklik(n)))
    benzedikleri = [a for a in (d.get("benzedikleri") or []) if a][:3] or (
        [d["benzedigi"]] if d.get("benzedigi") else [])
    if benzedikleri and strateji in ("ses_benzerligi", "melez"):
        satirlar.append((t("Sesi andırıyor", "Sounds like"),
                         ", ".join(f"«{a}»" for a in benzedikleri)))
    return satirlar


def _genel(strateji: str, d: dict, eksen: str, saklanan: str) -> str:
    """Dayanağı yapılandırılmış olmayan satırlar için genel cümle."""
    if strateji == "kredi_sicramasi":
        kisi = d.get("kisi") or d.get("muzisyen") or d.get("kisiler")
        if isinstance(kisi, list):
            kisi = ", ".join(map(str, kisi[:3]))
        if kisi:
            return t(f"Kadrosunda {kisi} var; aynı müzisyen senin «{eksen}» tarzındaki albümlerde de çalıyor.",
                     f"{kisi} plays on it, who also plays on records in your «{eksen}» style.")
        return t(f"«{eksen}» tarzındaki müzisyenlerin başka bir kaydı.",
                 f"Another record by musicians from your «{eksen}» style.")
    if strateji == "sahne_komsulugu":
        return t(f"«{eksen}» tarzındaki sanatçıları dinleyenlerin sık açtığı bir isim.",
                 f"An artist often played by people who listen to your «{eksen}» artists.")
    if strateji == "bilincli_uzaklik":
        return t(f"Bilerek biraz uzağa: «{eksen}» tarzının komşularının komşusu.",
                 f"A deliberate step away: a neighbour of your «{eksen}» neighbours.")
    return saklanan or t("Gerekçe kaydı yok.", "No recorded reason.")


def geri_bildirim_cumlesi(yon: str, sanatci: str) -> str:
    """Kararların sıralamaya etkisi — "aynı sesten" değil: benzerlik göreli."""
    if yon == "arti":
        return t(f"👍 dediğin «{sanatci}» ile benzer bir sesi var",
                 f"Sounds closer to «{sanatci}», which you liked")
    return t(f"👎 dediğin «{sanatci}» ile benzer bir sesi var",
             f"Sounds closer to «{sanatci}», which you passed on")


STRATEJI_ADI = {
    "melez": ("liste + ses", "playlists + sound"),
    "liste_birlikteligi": ("çalma listelerinden", "from playlists"),
    "ses_benzerligi": ("sesi benziyor", "similar sound"),
    "kredi_sicramasi": ("kadrondaki müzisyenler", "musicians you know"),
    "sahne_komsulugu": ("1 adım: komşular", "1 step: neighbours"),
    "bilincli_uzaklik": ("2 adım: bilinçli uzaklık", "2 steps: deliberate distance"),
}


def strateji_adi(strateji: str) -> str:
    tr, en = STRATEJI_ADI.get(strateji, (strateji, strateji))
    return t(tr, en)

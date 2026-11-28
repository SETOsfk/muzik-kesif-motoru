"""Açık sınama yatağı — öneri motorunu KİŞİSEL VERİ OLMADAN ölçmek için.

    python scripts/acik_sinama.py --kok /tmp/sinama --kisilik A
    python -m python.degerlendirme --db /tmp/sinama/kisilik-A.sqlite --liste-toplama max,norm2

Neden: K19 her yöntem değişikliğinin ölçülmesini istiyor ama gerçek kütüphane
yalnız kullanıcının Mac'inde. Bu betik iki UYDURMA dinleyici kurar ve
çalma listelerini projenin KENDİ hasat koduyla (`calma_listesi.hasat`, Deezer'ın
belgelenmiş, anahtarsız uçları) toplar. Böylece liste yolundaki bir değişiklik
herkesin erişebileceği veride, gerçek sınamayla ölçülebilir.

Sınırları (karar günlüğü 2026-11-28 (23)):
- Eksenler FCM çıktısı değil, elle seçilmiş tür gruplarıdır; kişilik başına
  bir «album» = bir sanatçı. Ses yolu (CLAP) ölçülmez: gömü yok.
- A, proje sahibinin tarif ettiği zevke yakın türlerden; B bilerek bambaşka.
  Bir değişiklik İKİSİNDE de aynı yönde anlamlıysa genellenebilir sayılır,
  sonra kullanıcının kendi verisinde aynı komutla doğrulanır.
- Deezer listeleri zamanla değişir: sayılar birebir tekrarlanmaz, yöntem tekrarlanır.

Gerçek `data/` yoluna YAZMAZ (`--kok` zorunlu; önbellek de onun altında).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

A = {
 "teknik-prog metal": ["Meshuggah", "Gojira", "Opeth", "Tool", "Haken", "Periphery", "Animals as Leaders",
    "Between the Buried and Me", "Dream Theater", "Leprous", "Mastodon", "TesseracT", "Devin Townsend", "Car Bomb"],
 "j-fusion": ["Casiopea", "T-Square", "Masayoshi Takanaka", "Naniwa Express", "Kazumi Watanabe", "Hiromi",
    "Jiro Inagaki", "Himiko Kikuchi", "Sadao Watanabe", "Ryo Fukui", "Terumasa Hino", "Shigeo Sekito"],
 "gitar virtüözleri": ["Joe Satriani", "Steve Vai", "Guthrie Govan", "Eric Johnson", "Jeff Beck", "Yngwie Malmsteen",
    "Paul Gilbert", "John Petrucci", "Plini", "Polyphia", "Andy Timmons", "Marty Friedman", "Greg Howe"],
 "türk rock": ["Duman", "Mor ve Ötesi", "Şebnem Ferah", "Pentagram", "Teoman", "Kurban", "Vega",
    "Yüksek Sadakat", "Bulutsuzluk Özlemi", "Athena", "maNga", "Pinhani", "Redd"],
 "hip-hop": ["Eminem", "Kendrick Lamar", "Nas", "MF DOOM", "A Tribe Called Quest", "Wu-Tang Clan", "Mobb Deep",
    "J. Cole", "Freddie Gibbs", "Run The Jewels", "Ceza", "Sagopa Kajmer"],
 "klasik prog rock": ["Rush", "Yes", "King Crimson", "Genesis", "Pink Floyd", "Camel", "Jethro Tull",
    "Emerson, Lake & Palmer", "Gentle Giant", "Van der Graaf Generator", "Porcupine Tree", "Steven Wilson"],
 "caz füzyon": ["Weather Report", "Mahavishnu Orchestra", "Return to Forever", "Herbie Hancock", "Pat Metheny",
    "Allan Holdsworth", "Snarky Puppy", "Chick Corea", "John McLaughlin", "Jaco Pastorius", "Tigran Hamasyan", "Billy Cobham"],
 "hard rock-heavy": ["Deep Purple", "Led Zeppelin", "Black Sabbath", "Van Halen", "Iron Maiden", "Judas Priest",
    "Rainbow", "Ozzy Osbourne", "Dio", "Whitesnake", "Scorpions", "UFO"],
 "grunge-alternatif": ["Soundgarden", "Alice in Chains", "Pearl Jam", "Nirvana", "Stone Temple Pilots", "Audioslave",
    "Silverchair", "Foo Fighters", "The Smashing Pumpkins", "Queens of the Stone Age", "Deftones", "A Perfect Circle"],
 "city pop": ["Tatsuro Yamashita", "Mariya Takeuchi", "Anri", "Toshiki Kadomatsu", "Miki Matsubara", "Taeko Onuki",
    "Junko Ohashi", "Hiroshi Sato", "Kingo Hamada", "Yellow Magic Orchestra", "Haruomi Hosono", "Makoto Matsushita"],
}
B = {
 "indie folk": ["Bon Iver", "Fleet Foxes", "Sufjan Stevens", "Iron & Wine", "Phoebe Bridgers", "Big Thief", "Nick Drake",
    "Elliott Smith", "José González", "Gregory Alan Isakov", "The Tallest Man on Earth", "Angel Olsen"],
 "elektronik": ["Aphex Twin", "Boards of Canada", "Four Tet", "Bonobo", "Jon Hopkins", "Burial", "Caribou",
    "Floating Points", "Daft Punk", "Justice", "The Chemical Brothers", "Underworld"],
 "soul-funk": ["Stevie Wonder", "Marvin Gaye", "Curtis Mayfield", "Al Green", "Aretha Franklin", "Earth, Wind & Fire",
    "Parliament", "Funkadelic", "James Brown", "Sly & The Family Stone", "Bill Withers", "Donny Hathaway"],
 "punk-post punk": ["The Clash", "Ramones", "Sex Pistols", "Dead Kennedys", "Black Flag", "Joy Division", "The Cure",
    "Siouxsie and the Banshees", "Gang of Four", "Wire", "Buzzcocks", "Bad Brains"],
 "blues": ["B.B. King", "Muddy Waters", "Howlin' Wolf", "John Lee Hooker", "Stevie Ray Vaughan", "Buddy Guy",
    "Albert King", "Freddie King", "Robert Johnson", "Joe Bonamassa", "Gary Moore", "Rory Gallagher"],
 "reggae-dub": ["Bob Marley & The Wailers", "Peter Tosh", "Burning Spear", "Lee \"Scratch\" Perry", "King Tubby",
    "Toots & The Maytals", "Jimmy Cliff", "Steel Pulse", "Black Uhuru", "Gregory Isaacs", "Dennis Brown", "Augustus Pablo"],
 "bossa-salsa": ["João Gilberto", "Antônio Carlos Jobim", "Astrud Gilberto", "Caetano Veloso", "Gilberto Gil",
    "Jorge Ben Jor", "Buena Vista Social Club", "Celia Cruz", "Tito Puente", "Héctor Lavoe", "Rubén Blades", "Willie Colón"],
 "shoegaze-dream pop": ["My Bloody Valentine", "Slowdive", "Ride", "Cocteau Twins", "Beach House", "Lush", "Mazzy Star",
    "Alvvays", "DIIV", "Cigarettes After Sex", "Low", "Galaxie 500"],
 "klasik caz": ["Miles Davis", "John Coltrane", "Bill Evans", "Thelonious Monk", "Charles Mingus", "Art Blakey",
    "Sonny Rollins", "Wayne Shorter", "Lee Morgan", "Cannonball Adderley", "Dexter Gordon", "Horace Silver"],
 "country-americana": ["Johnny Cash", "Willie Nelson", "Dolly Parton", "Townes Van Zandt", "Emmylou Harris",
    "Waylon Jennings", "Merle Haggard", "Sturgill Simpson", "Jason Isbell", "Chris Stapleton", "Gillian Welch", "John Prine"],
}
KISILIKLER = {"A": A, "B": B}


def kur(kok: Path, ad: str) -> Path:
    from python.db import baglan
    from python.discover import calma_listesi as C

    yol = kok / f"kisilik-{ad}.sqlite"
    conn = baglan(yol)
    try:
        if not conn.execute("SELECT 1 FROM albums LIMIT 1").fetchone():
            with conn:
                n = 0
                for k, (eksen, sanatcilar) in enumerate(KISILIKLER[ad].items()):
                    conn.execute("INSERT INTO clusters (kume_id, calisma_id, kullanici_adi, stabil_mi) "
                                 "VALUES (?,?,?,1)", (k, f"kisilik-{ad}", eksen))
                    for s in sanatcilar:
                        n += 1
                        conn.execute("INSERT INTO albums (album_id, artist, title) VALUES (?,?,?)",
                                     (f"{ad}{n}", s, "—"))
                        conn.execute("INSERT INTO memberships VALUES (?,?,?,?)",
                                     (f"{ad}{n}", k, 1.0, f"kisilik-{ad}"))
        istemci = C.deezer_listesi(onbellek_kok=kok / "cache")
        print(C.hasat(conn, istemci), istemci.sayac.ozet(), flush=True)
    finally:
        conn.close()
    return yol


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--kok", type=Path, required=True, help="çıktı klasörü (gerçek data/ OLAMAZ)")
    a.add_argument("--kisilik", choices=sorted(KISILIKLER), action="append",
                   help="A, B ya da ikisi (varsayılan: ikisi)")
    args = a.parse_args(argv)
    kok = args.kok.resolve()
    if (KOK / "data").resolve() in (kok, *kok.parents):
        print("HATA: sınama yatağı gerçek data/ altına kurulmaz.", file=sys.stderr)
        return 2
    kok.mkdir(parents=True, exist_ok=True)
    for ad in args.kisilik or sorted(KISILIKLER):
        yol = kur(kok, ad)
        print(f"hazır: {yol}\n  ölç: python -m python.degerlendirme --db {yol} --liste-toplama max,norm2")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

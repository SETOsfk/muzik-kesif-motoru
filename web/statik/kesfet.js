/* Keşfet destesi — kaydır, dinle, karar ver.
 *
 * DURUM TEK YERDE: `d` nesnesi. DOM onun bir yansıması; `ciz()` kuyruğun
 * ilk üç kartını ekrana uydurur. Karar önce ekranda uygulanır (kart uçar,
 * sıradaki çalar), sonra sunucuya gider; sunucu reddederse kart GERİ GELİR
 * ve kullanıcıya söylenir — "kaydedildi" sanılan bir kararın sessizce
 * kaybolması, bu projenin "tutulamayacak söz verme" kuralını çiğnerdi.
 *
 * Güvenlik: sunucudan gelen metinler yalnız `textContent` ile basılır.
 * `innerHTML` tek yerde: sunucunun ürettiği (ve kaçırdığı) yer tutucu SVG.
 */
(() => {
  const kok = document.getElementById('kesfet');
  if (!kok) return;

  const deste = document.getElementById('deste');
  const bos = document.getElementById('deste-bos');
  const yukleniyor = document.getElementById('deste-yukleniyor');
  const oynatici = document.getElementById('oynatici');
  const arka = document.getElementById('kesfet-arka');
  const azHareket = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const ESIK_X = 0.26;        // kart genişliğinin oranı — yatay karar eşiği
  const ESIK_Y = 0.18;        // kart yüksekliğinin oranı — yukarı karar eşiği
  const ESIK_HIZ = 0.55;      // px/ms — kısa ama hızlı savuruş da karar sayılır

  let sesAcik = true;
  try { sesAcik = localStorage.getItem('kesif_ses') !== '0'; } catch (_) { /* gizli pencere */ }

  const d = {
    calisma: kok.dataset.calisma,
    eksen: kok.dataset.eksen,
    kaynak: kok.dataset.kaynak || 'ana',
    muzisyen: kok.dataset.muzisyen || '',
    rol: kok.dataset.rol || 'drums',
    bitis: null,
    kuyruk: [],            // sıradaki kartlar; [0] en üstte
    gecmis: [],            // geri alma yığını: {k, eylem}
    getiriliyor: false,
    bitti: false,
    etkilesim: false,      // tarayıcı ilk dokunuştan önce sesi çaldırmaz
    islemde: false,
  };

  /* ------------------------------------------------------------ ağ --- */

  async function api(yol, secenek = {}) {
    const yanit = await fetch(yol, {
      headers: { 'Content-Type': 'application/json' }, cache: 'no-store', ...secenek,
    });
    if (yanit.status === 401) { location.href = '/giris'; throw new Error('oturum'); }
    if (!yanit.ok) throw new Error(String(yanit.status));
    return yanit.json();
  }

  async function partiGetir() {
    if (d.getiriliyor || d.bitti) return;
    d.getiriliyor = true;
    const q = new URLSearchParams({
      calisma: d.calisma, adet: '8', kaynak: d.kaynak,
      haric: d.kuyruk.map((k) => k.aday_id).join(','),
    });
    if (d.eksen !== '') q.set('eksen', d.eksen);
    if (d.muzisyen) { q.set('muzisyen', d.muzisyen); q.set('rol', d.rol); }
    try {
      const v = await api(`/api/kesfet/deste?${q}`);
      const mevcut = new Set(d.kuyruk.map((k) => k.aday_id));
      const yeni = v.kartlar.filter((k) => !mevcut.has(k.aday_id));
      d.kuyruk.push(...yeni);
      if (v.kalan === 0) { d.bitti = true; d.bitis = v.bitis || null; d.bitisBilgi = v; }
    } catch (h) {
      if (h.message !== 'oturum') bildir(t('Kartlar alınamadı. Bağlantını kontrol et.', 'Couldn\'t load cards. Check your connection.'));
    } finally {
      d.getiriliyor = false;
    }
    ciz();
    onYukle();
  }

  /* Kart medyası (kapak + taze önizleme). İlk üç kart için önceden. */
  async function medyaHazirla(k) {
    if (k._medya) return k._medya;
    k._medya = api(`/api/medya/${k.aday_id}`).then((m) => {
      Object.assign(k, {
        kapak: m.kapak || k.kapak, sanatci_gorsel: m.sanatci_gorsel || k.sanatci_gorsel,
        parca_adi: m.parca_adi || k.parca_adi, album_adi: m.album_adi || k.album_adi,
        onizleme: m.onizleme || null, yedek: m.yedek || 0,
        _alinma: Date.now(),
      });
      if (k.kapak) { const i = new Image(); i.decoding = 'async'; i.src = k.kapak; }
      kartGuncelle(k);
      return k;
    }).catch(() => { k._medya = null; return k; });
    return k._medya;
  }

  function onYukle() {
    d.kuyruk.slice(0, 4).forEach((k, i) => {
      medyaHazirla(k).then(() => {
        // Sıradaki kartın sesini ısıt: kart üste çıktığında gecikme olmasın.
        if (i === 1 && k.onizleme) { const a = new Audio(); a.preload = 'auto'; a.src = k.onizleme; }
      });
    });
  }

  /* ---------------------------------------------------------- çizim --- */

  function ogeler(kart) {
    return {
      gorsel: kart.querySelector('.dk-gorsel'),
      cal: kart.querySelector('.dk-cal'),
      ilerleme: kart.querySelector('.dk-ilerleme'),
      sag: kart.querySelector('.dk-damga.sag'),
      sol: kart.querySelector('.dk-damga.sol'),
      ust: kart.querySelector('.dk-damga.ust'),
    };
  }

  function el(etiket, sinif, metin) {
    const e = document.createElement(etiket);
    if (sinif) e.className = sinif;
    if (metin != null) e.textContent = metin;
    return e;
  }

  function disBag(ad, url) {
    const a = el('a', 'dis-link', ad);
    a.href = url; a.target = '_blank'; a.rel = 'noopener';
    return a;
  }

  /* «Tam dinle» satırı. Ön yüzde ve iç kapakta aynı; medya gelince ikisi de
   * yenilenir (parça adı o zaman belli olur). */
  function tamDinle(k) {
    const q = `${k.artist} ${k.parca_adi || k.title}`;
    return [el('span', 'etiket-ust', t('tam dinle', 'full track')),
      disBag('Spotify', `https://open.spotify.com/search/${encodeURIComponent(q)}`),
      disBag('YT Music', `https://music.youtube.com/search?q=${encodeURIComponent(q)}`),
      disBag('Deezer', `https://www.deezer.com/search/${encodeURIComponent(q)}`),
      disBag('Bandcamp', `https://bandcamp.com/search?q=${encodeURIComponent(`${k.artist} ${k.album_adi || k.title}`)}`)];
  }

  /* Ton kolu: pivot (0,0), kol aşağı bakar, iğne ucu ≈ 100 birim aşağıda.
   * Açısı CSS'te: dururken park yerinde, çalarken plağın üstünde ve
   * önizleme ilerledikçe içe doğru (`--ilerleme`, `<audio>`dan). */
  const KOL_SVG = '<svg viewBox="-22 -30 44 138" aria-hidden="true">'
    + '<circle class="kol-taban" r="13"/><circle class="kol-yatak" r="6"/>'
    + '<rect class="kol-agirlik" x="-6" y="-28" width="12" height="11" rx="2"/>'
    + '<path class="kol-boru" d="M0 -18 V84 L-7 96"/>'
    + '<rect class="kol-kafa" x="-12.5" y="92" width="10" height="10" rx="1.5" transform="rotate(30 -7.5 97)"/></svg>';

  /* 0:07 biçimi — önizlemeler 30 sn, saat gerekmez. */
  const dakika = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

  function kartOlustur(k) {
    const kart = el('article', 'deste-kart');
    kart.dataset.aday = k.aday_id;
    // Kapak rengi sanatçıdan (sunucu, `kapak_sirasi`); renkler stil.css'te.
    if (Number.isInteger(k.kapak_renk)) kart.dataset.kapak = String(k.kapak_renk);
    kart.setAttribute('aria-label', `${k.artist} — ${k.title}`);

    // PİKAP: kılıf (kapak) + plak + ton kolu. Plağa ya da kılıfa dokunmak
    // çal/durdur. Süs durum taşımaz: çalma durumu `oynatici`da, buraya
    // `.caliyor` sınıfı ve `--ilerleme` değişkeniyle yansır.
    const gorsel = el('div', 'dk-gorsel');
    gorsel.title = t('Plağa dokun: çal / durdur', 'Tap the record to play / pause');
    gorsel.innerHTML = k.yer_tutucu || '';           // sunucuda kaçırılmış SVG
    const plak = el('div', 'dk-plak');
    plak.setAttribute('aria-hidden', 'true');
    plak.append(el('i'));
    gorsel.prepend(plak);
    const kol = el('div', 'dk-kol');
    kol.innerHTML = KOL_SVG;                         // sabit çizim, sunucu verisi değil
    const ust = el('div', 'dk-ust');
    ust.append(el('span', 'rozet mavi', k.eksen_ad), el('span', 'rozet mor', k.strateji_ad));
    gorsel.append(kol, ust);

    // ÇALAR ŞERİDİ: büyük çal düğmesi, sarılabilir ilerleme, süre. Eskiden
    // tek denetim köşedeki küçük daireydi; konum ne görünüyor ne değişiyordu.
    const calar = el('div', 'dk-calar');
    const cal = el('button', 'dk-cal');
    cal.type = 'button';
    cal.setAttribute('aria-label', t('Önizlemeyi çal', 'Play preview'));
    cal.append(el('span', null, '▶'));
    const ilerleme = el('input', 'dk-ilerleme');
    Object.assign(ilerleme, { type: 'range', min: '0', max: '1000', step: '1', value: '0' });
    ilerleme.setAttribute('aria-label', t('Önizlemede konum', 'Position in the preview'));
    const orta = el('div', 'dk-calar-orta');
    orta.append(el('span', 'dk-calan'), ilerleme);    // üstte çalan parça, altında konum
    calar.append(cal, orta, el('span', 'dk-sure', '0:00'));

    const govde = el('div', 'dk-govde');
    const kim = el('div', 'dk-kim');
    const cevirOn = el('button', 'dk-cevir', t('Neden? ↻', 'Why? ↻'));
    cevirOn.type = 'button';
    cevirOn.title = t('Kartı çevir: gerekçe ve dayanak', 'Flip the card: reasoning and evidence') + ' · N';
    kim.append(el('h2', 'dk-sanatci', k.artist), cevirOn);
    govde.append(kim);
    const eser = el('p', 'dk-eser');
    eser.append(el('b', null, k.title));
    govde.append(eser, el('p', 'dk-parca'), el('p', 'dk-geri-bildirim'));
    const gerekce = el('p', 'dk-gerekce', k.gerekce);
    gerekce.title = t('Dokun: kartı çevir, dayanağı gör', 'Tap to flip the card and see the evidence');
    govde.append(gerekce);
    const etiketler = el('div', 'etiketler');
    (k.olcum || []).forEach((e) => etiketler.append(el('span', 'rozet gri', e)));
    (k.baglam || []).forEach((e) => etiketler.append(el('span', 'rozet mavi', `◑ ${e}`)));
    if (etiketler.childElementCount) govde.append(etiketler);
    govde.append(el('div', 'dk-dis'));

    // İKİ YÜZ. Ön: kapak. Arka: «iç kapak» — gerekçenin tamamı ve dayandığı
    // sayılar, plak kılıfının arkasındaki künye gibi. Damgalar yüzlerin
    // DIŞINDA: kart çevrikken sürüklenirse de görünürler.
    const on = el('div', 'dk-yuz dk-on');
    on.append(gorsel, calar, govde);
    const arka = arkaYuz(k);
    const ic = el('div', 'dk-ic');
    ic.append(on, arka);
    kart.append(ic,
      el('div', 'dk-damga sag', t('Listeye', 'Save')), el('div', 'dk-damga sol', t('Geç', 'Pass')),
      el('div', 'dk-damga ust', t('Biliyorum', 'Know it')));
    kartGuncelle(k, kart);
    surukleBagla(kart);
    return kart;
  }

  function arkaYuz(k) {
    const arka = el('div', 'dk-yuz dk-arka');
    arka.inert = true;                                  // ön yüzdeyken odaklanamaz, okunmaz
    const bas = el('header', 'dk-arka-bas');
    const geri = el('button', 'dk-cevir', t('↺ Kapak', '↺ Cover'));
    geri.type = 'button';
    bas.append(el('p', 'etiket-ust', t('iç kapak', 'liner notes')), el('h3', null, k.artist),
      el('p', 'dk-eser', k.title), geri);
    const not = el('div', 'dk-not');
    not.append(el('p', 'dk-not-metin', k.gerekce));
    if (k.geri_bildirim) not.append(el('p', 'dk-not-ek', k.geri_bildirim));
    const kunye = el('dl', 'dk-kunye');
    [...(k.kanit || []), [t('Tarz', 'Style'), k.eksen_ad], [t('Bulunduğu yol', 'Found via'), k.strateji_ad]]
      .forEach(([etiket, deger]) => {
        if (!deger) return;
        const satir = el('div');
        satir.append(el('dt', null, etiket), el('dd', null, deger));
        kunye.append(satir);
      });
    not.append(kunye, el('div', 'dk-dis'));
    arka.append(bas, not, el('p', 'dk-arka-alt', t('Sayılar bu önerinin üretildiği sorgudan; yorum değil.',
      'These numbers come straight from the query that produced this pick.')));
    return arka;
  }

  /* Kartı çevir. Durum DOM'da tek sınıf (`cevrik`); görünmeyen yüz `inert`. */
  function cevir(kart) {
    if (!kart) return;
    const cevrik = kart.classList.toggle('cevrik');
    kart.querySelector('.dk-on').inert = cevrik;
    kart.querySelector('.dk-arka').inert = !cevrik;
    const not = kart.querySelector('.dk-not');
    not.classList.toggle('tasiyor', not.scrollHeight > not.clientHeight + 1);
  }

  /* Medya geldikçe kartı yerinde güncelle (yeniden kurmadan). */
  function kartGuncelle(k, kart) {
    kart = kart || deste.querySelector(`.deste-kart[data-aday="${k.aday_id}"]:not(.giden)`);
    if (!kart) return;
    const g = kart.querySelector('.dk-gorsel');
    // Ana görsel: albüm kapağı; yoksa sanatçı fotoğrafı. Kapak varken fotoğraf
    // adın yanında yuvarlak durur — kart hem albümü hem sanatçıyı gösterir.
    const ana = k.kapak || k.sanatci_gorsel;
    if (ana && !g.querySelector('img.dk-ana')) {
      const img = new Image();
      img.alt = ''; img.decoding = 'async'; img.draggable = false;
      img.className = 'dk-ana';
      img.onload = () => img.classList.add('yuklendi');
      img.onerror = () => img.remove();          // yer tutucu görünür kalır
      img.src = ana;
      g.insertBefore(img, g.querySelector('.dk-kol'));
    }
    const etiket = kart.querySelector('.dk-plak i');
    if (k.kapak && etiket && !etiket.firstChild) {  // plağın göbek etiketi: kapağın kendisi
      const e = new Image();
      e.alt = ''; e.decoding = 'async'; e.draggable = false;
      e.onerror = () => e.remove();
      e.src = k.kapak;
      etiket.append(e);
    }
    const kim = kart.querySelector('.dk-kim');
    if (k.kapak && k.sanatci_gorsel && !kim.querySelector('img.dk-avatar')) {
      const av = new Image();
      av.alt = ''; av.decoding = 'async'; av.draggable = false;   // ad hemen yanında yazılı
      av.className = 'dk-avatar';
      av.onload = () => av.classList.add('yuklendi');
      av.onerror = () => av.remove();
      av.src = k.sanatci_gorsel;
      kim.prepend(av);
    }
    const eser = kart.querySelector('.dk-eser');
    eser.replaceChildren(el('b', null, k.title));
    const ek = [k.album_adi && k.album_adi !== k.title ? k.album_adi : null, k.year].filter(Boolean);
    if (ek.length) eser.append(document.createTextNode(` · ${ek.join(' · ')}`));

    // Çalan parça şeritte durur («şimdi çalıyor»); gövdede yalnız yedek notu.
    const calan = kart.querySelector('.dk-calan');
    calan.textContent = k.parca_adi ? `▸ ${k.parca_adi}` : '';
    calan.title = k.parca_adi || '';
    const parca = kart.querySelector('.dk-parca');
    parca.replaceChildren();
    if (k.yedek) parca.append(el('span', 'yedek', t('Önerilen parçanın önizlemesi yok, yerine bu çalıyor.', 'The suggested track has no preview, so this one plays instead.')));

    const gb = kart.querySelector('.dk-geri-bildirim');
    gb.textContent = k.geri_bildirim || '';
    gb.className = `dk-geri-bildirim ${k.geri_bildirim_yon === 'eksi' ? 'eksi' : ''}`;

    kart.querySelectorAll('.dk-dis').forEach((dis) => dis.replaceChildren(...tamDinle(k)));

    // Medya çözülene kadar düğme açık; çözüldü ve önizleme yoksa kapalı.
    const cal = kart.querySelector('.dk-cal');
    const yok = 'onizleme' in k && !k.onizleme;
    cal.disabled = yok;
    kart.querySelector('.dk-ilerleme').disabled = yok;
    kart.classList.toggle('sessiz', yok);
    if (yok) kart.querySelector('.dk-sure').textContent = t('önizleme yok', 'no preview');
    if (yok) cal.title = t('Bunun önizlemesi yok. «Tam dinle» bağlantıları kartın arkasında da var.', 'No preview for this one. The «full track» links are on the back of the card too.');
    if (kart.dataset.sira === '0') arkaPlan(k);
  }

  function ciz() {
    const canli = [...deste.querySelectorAll('.deste-kart:not(.giden)')];
    const hedef = d.kuyruk.slice(0, 3);
    // Kuyrukta artık olmayan kartları kaldır.
    canli.forEach((kart) => {
      if (!hedef.some((k) => k.aday_id === kart.dataset.aday)) kart.remove();
    });
    hedef.forEach((k, i) => {
      let kart = deste.querySelector(`.deste-kart[data-aday="${k.aday_id}"]:not(.giden)`);
      if (!kart) {
        // Giriş animasyonu CSS'te (`.giris`), durum ise HEMEN doğru. Eskiden
        // kart görünmez (sira=3) doğup bir rAF ile yerine alınıyordu; sekme
        // arka plandayken rAF çalışmıyor ve deste boş görünüyordu (ölçüldü).
        kart = kartOlustur(k);
        kart.dataset.sira = String(i);
        kart.classList.add('giris');
        deste.prepend(kart);
      } else {
        kart.dataset.sira = String(i);
      }
      kart.style.zIndex = String(10 - i);
    });
    yukleniyor.hidden = d.kuyruk.length > 0 || !d.getiriliyor;
    const bitti = d.kuyruk.length === 0 && !d.getiriliyor;
    bos.hidden = !bitti;
    if (bitti) { oynatici.pause(); arka.classList.remove('acik'); bitisMetni(); }
    const ustte = d.kuyruk[0];
    if (ustte && deste.dataset.calan !== ustte.aday_id) {
      deste.dataset.calan = ustte.aday_id;
      calmayaHazirla(ustte);
    }
  }

  /* Müzisyen destesi bittiğinde NEDEN bittiğini söyle: benzerlik eşiğin
   * altına düştü mü, yoksa bu müzisyenin ölçülmüş profili mi yok. */
  function bitisMetni() {
    if (!d.muzisyen) return;
    const ad = kok.dataset.muzisyenAdi || '';
    const v = d.bitisBilgi || {};
    const esik = Math.round((v.esik || 0.5) * 100);
    const baslik = bos.querySelector('h2');
    const metin = document.getElementById('deste-bos-metin');
    if (d.bitis === 'profil_yok') {
      baslik.textContent = t('Karşılaştıracak profil yok', 'Nothing to compare against');
      metin.textContent = t(`${ad} nasıl çalıyor henüz ölçülmedi ya da karşılaştıracak ölçülmüş aday yok.`,
                            `We haven't measured how ${ad} plays yet, or there are no measured picks to compare.`);
    } else {
      baslik.textContent = t(`${ad} gibi çalan başka kimse yok`, `No one else plays like ${ad}`);
      metin.textContent = t(`Kalan adayların benzerliği %${esik}'in altına düştü. Daha uzaktakileri göstermek, benzemeyenleri benziyor diye sunmak olurdu.`,
                            `Everyone left is under ${esik}% alike. Showing them would mean passing off poor matches as similar.`);
    }
  }

  function ustKart() {
    return deste.querySelector('.deste-kart[data-sira="0"]:not(.giden)');
  }

  function arkaPlan(k) {
    const img = arka.querySelector('img');
    const kaynak = k.kapak || k.sanatci_gorsel;
    if (!kaynak) { arka.classList.remove('acik'); return; }
    if (img.getAttribute('src') !== kaynak) {
      arka.classList.remove('acik');
      img.onload = () => arka.classList.add('acik');
      img.src = kaynak;
    } else {
      arka.classList.add('acik');
    }
  }

  /* ---------------------------------------------------------- ses --- */

  /* `oynatici`daki ses hangi kartın? Kart değişince eski sesin geç gelen
   * olayları (pause, timeupdate) yeni kartın çubuğunu ve düğmesini
   * boyamasın; yeni kartın sesi hazır değilken «çal» eskisini çalmasın. */
  let sesSahibi = '';
  const benim = () => sesSahibi !== '' && sesSahibi === d.kuyruk[0]?.aday_id;
  function sesYukle(k) { oynatici.src = k.onizleme; sesSahibi = k.aday_id; }

  async function calmayaHazirla(k) {
    oynatici.pause();
    sesSahibi = '';
    ilerlemeYaz(0, 0);
    await medyaHazirla(k);
    if (d.kuyruk[0] !== k) return;              // bu arada kaydırıldı
    arkaPlan(k);
    medyaOturumu(k);
    // İmzalı adres ~15 dk yaşıyor; kart uzun süre bekletildiyse tazele.
    if (k.onizleme && Date.now() - (k._alinma || 0) > 12 * 60 * 1000) {
      k._medya = null; await medyaHazirla(k);
    }
    if (!k.onizleme) { calDugmesi(false); return; }
    sesYukle(k);
    if (sesAcik && d.etkilesim) oynatici.play().catch(() => calDugmesi(false));
  }

  function calDugmesi(caliyor) {
    const kart = ustKart();
    if (!kart) return;
    kart.classList.toggle('caliyor', caliyor);
    const s = kart.querySelector('.dk-cal span');
    if (s) s.textContent = caliyor ? '❚❚' : '▶';
    kart.querySelector('.dk-cal')?.setAttribute('aria-label', caliyor ? t('Durdur', 'Pause') : t('Önizlemeyi çal', 'Play preview'));
  }

  /* İlerleme üç yerde görünür: çubuk, süre, ton kolunun açısı (`--ilerleme`).
   * Kaynak tek: `<audio>`. Sürüklenirken çubuğa yazılmaz, parmağın altından
   * kaçmasın. */
  function ilerlemeYaz(an, sure) {
    const kart = ustKart();
    if (!kart) return;
    const oran = sure ? Math.min(1, an / sure) : 0;
    const cubuk = kart.querySelector('.dk-ilerleme');
    if (cubuk && !cubuk.matches(':active')) cubuk.value = String(Math.round(oran * 1000));
    cubuk?.style.setProperty('--dolu', `${(oran * 100).toFixed(2)}%`);
    kart.style.setProperty('--ilerleme', oran.toFixed(4));
    const yazi = kart.querySelector('.dk-sure');
    if (yazi) yazi.textContent = sure ? `${dakika(an)} / ${dakika(sure)}`
      : (kart.classList.contains('sessiz') ? t('önizleme yok', 'no preview') : '0:00');
  }
  const ilerlemeTazele = () => { if (benim()) ilerlemeYaz(oynatici.currentTime, oynatici.duration || 0); };

  function calDurdur() {
    const k = d.kuyruk[0];
    if (!k || !k.onizleme) return;
    d.etkilesim = true;
    if (oynatici.paused) {
      if (!benim()) sesYukle(k);
      oynatici.play().catch(() => bildir(t('Önizleme çalınamadı', 'Couldn\'t play the preview')));
    } else {
      oynatici.pause();
    }
  }

  oynatici.addEventListener('play', () => { if (benim()) calDugmesi(true); });
  oynatici.addEventListener('pause', () => { if (benim()) calDugmesi(false); });
  oynatici.addEventListener('ended', () => { if (benim()) calDugmesi(false); });
  oynatici.addEventListener('timeupdate', ilerlemeTazele);
  oynatici.addEventListener('loadedmetadata', ilerlemeTazele);
  // İmza dolmuşsa (403) bir kez tazele ve yeniden dene.
  oynatici.addEventListener('error', async () => {
    const k = d.kuyruk[0];
    if (!k || k._yenilendi || !benim()) return;
    k._yenilendi = true; k._medya = null;
    await medyaHazirla(k);
    if (d.kuyruk[0] === k && k.onizleme) {
      sesYukle(k);
      if (d.etkilesim && sesAcik) oynatici.play().catch(() => {});
    }
  });

  /* Kilit ekranı / bildirim merkezi: kapak, sanatçı, albüm. */
  function medyaOturumu(k) {
    if (!('mediaSession' in navigator)) return;
    try {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: k.parca_adi || k.title, artist: k.artist, album: k.album_adi || k.title,
        artwork: k.kapak ? [{ src: k.kapak, sizes: '1000x1000', type: 'image/jpeg' }] : [],
      });
      navigator.mediaSession.setActionHandler('play', () => oynatici.play());
      navigator.mediaSession.setActionHandler('pause', () => oynatici.pause());
    } catch (_) { /* eski tarayıcı */ }
  }

  /* -------------------------------------------------------- karar --- */

  async function karar(eylem, surukleme) {
    const kart = ustKart();
    const k = d.kuyruk[0];
    if (!kart || !k || d.islemde) return;
    d.etkilesim = true;
    d.islemde = true;

    const [yx, yy] = { begendim: [1, 0], tutmadi: [-1, 0], zaten_biliyorum: [0, -1] }[eylem];
    const dy = surukleme ? surukleme.dy : 0;
    kart.classList.remove('surukleniyor');
    kart.classList.add('giden');
    kart.style.transform = azHareket ? '' :
      `translate(${yx * innerWidth * 1.05}px, ${yy ? -innerHeight : dy}px) rotate(${yx * 22}deg)`;
    kart.style.opacity = '0';
    setTimeout(() => kart.remove(), 450);
    if (navigator.vibrate) navigator.vibrate(eylem === 'begendim' ? [8, 30, 8] : 8);
    dugmeVurgula(eylem);

    d.kuyruk.shift();
    d.gecmis.push({ k, eylem });
    if (d.gecmis.length > 30) d.gecmis.shift();
    ciz();
    d.islemde = false;
    if (d.kuyruk.length < 4) partiGetir();
    onYukle();

    try {
      const v = await api('/api/kesfet/karar', {
        method: 'POST',
        body: JSON.stringify({ aday_id: k.aday_id, calisma_id: k.calisma_id || d.calisma, karar: eylem }),
      });
      sayaclar(v);
      if (eylem === 'begendim') bildir(t(`♥ ${k.artist} listene eklendi`, `♥ ${k.artist} saved to your list`), t('Geri al', 'Undo'), geriAl);
    } catch (h) {
      // Sunucu kabul etmedi: kartı geri koy. Kaybolmuş sanılan bir karar
      // kaydedilmiş sanılan bir karardan iyidir.
      const i = d.gecmis.findIndex((g) => g.k === k);
      if (i >= 0) d.gecmis.splice(i, 1);
      d.kuyruk.unshift(k);
      ciz();
      if (h.message !== 'oturum') bildir(t('Karar kaydedilemedi, kart geri geldi.', 'Couldn\'t save that, so the card is back.'));
    }
  }

  async function geriAl() {
    const son = d.gecmis.pop();
    if (!son) { bildir(t('Geri alınacak bir karar yok', 'Nothing to undo')); return; }
    try {
      const v = await api('/api/kesfet/geri-al', {
        method: 'POST', body: JSON.stringify({ aday_id: son.k.aday_id, calisma_id: son.k.calisma_id || d.calisma }),
      });
      sayaclar(v);
    } catch (_) {
      d.gecmis.push(son);
      bildir(t('Geri alınamadı', 'Couldn\'t undo'));
      return;
    }
    d.kuyruk.unshift(son.k);
    // Kart gittiği yönden geri gelir: önce oraya koy, sonra bırak.
    deste.dataset.calan = '';
    ciz();
    const kart = ustKart();
    if (kart && !azHareket && kart.animate) {
      // Tek anahtar kare: bitiş, kartın kendi (CSS) konumu. Animasyon bitince
      // hiçbir iz bırakmaz — durum yine yalnız `data-sira`da.
      const [yx, yy] = { begendim: [1, 0], tutmadi: [-1, 0], zaten_biliyorum: [0, -1] }[son.eylem];
      kart.classList.remove('giris');
      kart.animate(
        [{ transform: `translate(${yx * innerWidth}px, ${yy * innerHeight}px) rotate(${yx * 22}deg)`, opacity: 0 }],
        { duration: 480, easing: 'cubic-bezier(.34,1.36,.64,1)' });
    }
    bildir(t(`↺ ${son.k.artist}: karar geri alındı`, `↺ ${son.k.artist}: decision undone`));
  }

  function sayaclar(v) {
    if (typeof v.liste === 'number') {
      document.querySelectorAll('[data-liste-sayac]').forEach((e) => {
        if (e.textContent !== String(v.liste) && e.animate && !azHareket) {
          e.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.5)' }, { transform: 'scale(1)' }],
            { duration: 420, easing: 'cubic-bezier(.34,1.36,.64,1)' });
        }
        e.textContent = v.liste; e.hidden = !v.liste;
      });
    }
    if (v.bugun) {
      for (const [ad, deger] of Object.entries(v.bugun)) {
        const e = document.querySelector(`[data-gunluk="${ad}"]`);
        if (e) e.textContent = deger;
      }
      const seri = document.querySelector('.gunluk .seri');
      if (seri) seri.hidden = !v.bugun.seri;
    }
  }

  function dugmeVurgula(eylem) {
    const b = document.querySelector(`.deste-dugmeler [data-eylem="${eylem}"]`);
    if (!b) return;
    b.animate([{ transform: 'scale(1)' }, { transform: 'scale(.86)' }, { transform: 'scale(1)' }],
      { duration: 220, easing: 'cubic-bezier(.34,1.36,.64,1)' });
  }

  /* ---------------------------------------------------- sürükleme --- */

  function surukleBagla(kart) {
    let s = null;
    const o = ogeler(kart);

    kart.addEventListener('pointerdown', (e) => {
      if (kart.dataset.sira !== '0' || e.button > 0) return;
      // Çalar şeridi denetimdir, kaydırma yüzeyi değil: ıskalanan dokunuş kartı oynatmasın.
      if (e.target.closest('a, button, input, .dk-gerekce, .dk-calar')) return;
      const not = e.target.closest('.dk-not');
      if (not && not.scrollHeight > not.clientHeight + 1) return;   // taşan not kaydırılır, sürüklenmez
      d.etkilesim = true;
      // Dokunuşun pikapta başlayıp başlamadığı BURADA saklanır: yakalamadan
      // (setPointerCapture) sonra pointerup'ın hedefi kartın kendisi oluyor
      // ve `closest('.dk-gorsel')` hep boş dönüyordu — plağa dokunmak hiç
      // çalmıyordu (2026-11-29, başsız tarayıcıda ölçüldü).
      s = { x0: e.clientX, y0: e.clientY, t0: performance.now(), dx: 0, dy: 0,
            pikapta: !!e.target.closest('.dk-gorsel') };
      kart.setPointerCapture(e.pointerId);
      kart.classList.add('surukleniyor');
    });

    kart.addEventListener('pointermove', (e) => {
      if (!s) return;
      s.dx = e.clientX - s.x0;
      s.dy = e.clientY - s.y0;
      kart.style.transform = `translate(${s.dx}px, ${s.dy}px) rotate(${s.dx / 18}deg) rotateY(${s.dx / 24}deg)`;
      const w = kart.offsetWidth, h = kart.offsetHeight;
      const yatay = Math.abs(s.dx) >= Math.abs(s.dy);
      o.sag.style.opacity = yatay ? Math.max(0, Math.min(1, s.dx / (w * ESIK_X))) : 0;
      o.sol.style.opacity = yatay ? Math.max(0, Math.min(1, -s.dx / (w * ESIK_X))) : 0;
      o.ust.style.opacity = yatay ? 0 : Math.max(0, Math.min(1, -s.dy / (h * ESIK_Y)));
    });

    const birak = (e) => {
      if (!s) return;
      const sure = Math.max(1, performance.now() - s.t0);
      const vx = s.dx / sure, vy = s.dy / sure;
      const w = kart.offsetWidth, h = kart.offsetHeight;
      const hareket = Math.hypot(s.dx, s.dy);
      const surukleme = s;
      s = null;
      [o.sag, o.sol, o.ust].forEach((x) => { x.style.opacity = 0; });

      if (hareket < 6) {                           // dokunuş: plağa/kılıfa dokun = çal/durdur
        kart.classList.remove('surukleniyor');
        kart.style.transform = '';
        if (e && surukleme.pikapta) calDurdur();
        return;
      }
      const yatay = Math.abs(surukleme.dx) >= Math.abs(surukleme.dy);
      if (yatay && (surukleme.dx > w * ESIK_X || vx > ESIK_HIZ)) return karar('begendim', surukleme);
      if (yatay && (surukleme.dx < -w * ESIK_X || vx < -ESIK_HIZ)) return karar('tutmadi', surukleme);
      if (!yatay && (surukleme.dy < -h * ESIK_Y || vy < -ESIK_HIZ)) return karar('zaten_biliyorum', surukleme);
      // Eşik aşılmadı: yayla yerine dön.
      kart.classList.remove('surukleniyor');
      kart.style.transform = '';
    };
    kart.addEventListener('pointerup', birak);
    kart.addEventListener('pointercancel', () => birak(null));

    o.cal.addEventListener('click', (e) => { e.stopPropagation(); calDurdur(); });
    // Sarma: çubuk sürüklenince ses o ana atlar. Ses henüz yüklenmediyse
    // (süre bilinmiyor) yüklenir; konum, meta veri gelince uygulanır.
    o.ilerleme.addEventListener('input', () => {
      const k = d.kuyruk[0];
      if (!k || kart.dataset.sira !== '0' || !k.onizleme) return;
      d.etkilesim = true;
      if (!benim()) sesYukle(k);
      const oran = Number(o.ilerleme.value) / 1000;
      o.ilerleme.style.setProperty('--dolu', `${oran * 100}%`);
      const git = () => { oynatici.currentTime = oran * oynatici.duration; ilerlemeTazele(); };
      if (oynatici.duration) git(); else oynatici.addEventListener('loadedmetadata', git, { once: true });
    });
    // Fareyle sarıldıktan sonra odak çubukta kalırsa ←/→ karar yerine sarar.
    o.ilerleme.addEventListener('pointerup', () => o.ilerleme.blur());
    kart.querySelector('.dk-gerekce').addEventListener('click', () => cevir(kart));
    kart.querySelectorAll('.dk-cevir').forEach((b) => b.addEventListener('click', (e) => {
      e.stopPropagation(); cevir(kart);
    }));
  }

  /* Eğim: fare kartın üstünde gezerken kart ışığa döner. Yalnız iki CSS
   * değişkeni yazar (--ex, --ey ∈ [-1, 1]); biçim stil.css'te («4. PLAK»). */
  if (!azHareket) {
    deste.addEventListener('pointermove', (e) => {
      const kart = ustKart();
      if (!kart || e.pointerType !== 'mouse') return;
      const r = kart.getBoundingClientRect();
      kart.style.setProperty('--ex', (((e.clientX - r.left) / r.width) * 2 - 1).toFixed(3));
      kart.style.setProperty('--ey', (((e.clientY - r.top) / r.height) * 2 - 1).toFixed(3));
    });
    deste.addEventListener('pointerleave', () => {
      const kart = ustKart();
      if (kart) { kart.style.removeProperty('--ex'); kart.style.removeProperty('--ey'); }
    });
  }

  /* ------------------------------------------------ düğme / klavye --- */

  const egitimAcik = () => !document.getElementById('egitim')?.hidden;

  document.querySelector('.deste-dugmeler').addEventListener('click', (e) => {
    const b = e.target.closest('[data-eylem]');
    if (!b) return;
    const eylem = b.dataset.eylem;
    if (eylem === 'geri') geriAl();
    else if (eylem === 'ses') sesDegistir();
    else karar(eylem);
  });

  function sesDegistir() {
    sesAcik = !sesAcik;
    try { localStorage.setItem('kesif_ses', sesAcik ? '1' : '0'); } catch (_) { /* yok say */ }
    const b = document.querySelector('.deste-dugmeler [data-eylem="ses"]');
    if (b) b.textContent = sesAcik ? '🔊' : '🔇';
    if (!sesAcik) oynatici.pause();
    else { d.etkilesim = true; calDurdur(); }
    bildir(sesAcik ? t('Otomatik çalma açık', 'Autoplay on') : t('Otomatik çalma kapalı', 'Autoplay off'));
  }
  if (!sesAcik) {
    const b = document.querySelector('.deste-dugmeler [data-eylem="ses"]');
    if (b) b.textContent = '🔇';
  }

  document.addEventListener('keydown', (e) => {
    // Odak ilerleme çubuğundaysa oklar sarar (yerel davranış), boşluk yine çalar.
    const cubukta = e.target.matches?.('.dk-ilerleme');
    if ((e.target.closest('input, select, textarea') && !(cubukta && e.key === ' '))
        || e.metaKey || e.ctrlKey || e.altKey) return;
    if (egitimAcik()) return;
    const tus = { ArrowRight: 'begendim', ArrowLeft: 'tutmadi', ArrowUp: 'zaten_biliyorum' }[e.key];
    if (tus) { e.preventDefault(); karar(tus); return; }
    if (e.key === ' ') { e.preventDefault(); calDurdur(); return; }
    if (e.key === 'z' || e.key === 'Z' || e.key === 'Backspace') { e.preventDefault(); geriAl(); return; }
    if (e.key === 'm' || e.key === 'M') { sesDegistir(); return; }
    if (e.key === 'n' || e.key === 'N') cevir(ustKart());
  });

  // Tarayıcı ilk kullanıcı hareketinden önce ses çaldırmaz. İlk dokunuş
  // otomatik çalmayı açar ve üstteki kartı başlatır — o hareket zaten bir
  // çal/durdur değilse. Değilken de başlatınca iki çağrı üst üste biniyordu:
  // çal düğmesine, plağa, «Başla»ya ya da boşluğa İLK basış sesi başlatıp
  // anında durduruyordu (2026-11-29, başsız tarayıcıda yeniden üretildi).
  const ilk = (e) => {
    if (d.etkilesim) return;
    d.etkilesim = true;
    const kendisi = e.type === 'keydown' ? [' ', 'm', 'M'].includes(e.key)
      : !!e.target.closest?.('.dk-calar, .dk-gorsel, [data-eylem="ses"], [data-eylem="egitim-tamam"]');
    if (!kendisi && !egitimAcik() && sesAcik && benim() && oynatici.paused) oynatici.play().catch(() => {});
  };
  addEventListener('pointerdown', ilk, { once: true, capture: true });
  addEventListener('keydown', ilk, { once: true, capture: true });

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) oynatici.pause();
  });

  /* ------------------------------------------------------ büyütme --- */

  bos.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-eylem="buyut"]');
    if (!b) return;
    b.disabled = true;
    b.textContent = t('Kartlar hazırlanıyor…', 'Finding more cards…');
    bos.hidden = true;
    yukleniyor.hidden = false;
    try {
      const v = await api(`/api/kesfet/buyut?calisma=${encodeURIComponent(d.calisma)}`, { method: 'POST' });
      if (v.durum === 'tavan') {
        document.getElementById('deste-bos-metin').textContent =
          t('Ölçülmüş sınıra (her eksende 50 sıra) ulaştın. Cesur modu dene ya da yeni bir kümeleme çalıştır.',
            'You\'ve reached the measured limit (50 deep per axis). Try bold mode, or run a new clustering.');
        b.remove();
      } else {
        bildir(t(`✦ ${v.yeni} yeni aday hazır`, `✦ ${v.yeni} new candidates ready`));
      }
      d.bitti = false;
      await partiGetir();
    } catch (_) {
      bildir(t('Yeni kart getirilemedi', 'Couldn\'t find more cards'));
      b.disabled = false;
      b.textContent = t('✦ Daha derinden kart getir', '✦ Dig deeper for more cards');
      ciz();
    }
  });

  /* ---------------------------------------------------- ilk ziyaret --- */

  const egitim = document.getElementById('egitim');
  let egitimGoruldu = false;
  try { egitimGoruldu = localStorage.getItem('kesif_egitim') === '1'; } catch (_) { /* yok say */ }
  if (egitim && !egitimGoruldu) egitim.hidden = false;
  egitim?.addEventListener('click', (e) => {
    if (!e.target.closest('[data-eylem="egitim-tamam"]')) return;
    egitim.hidden = true;
    d.etkilesim = true;
    try { localStorage.setItem('kesif_egitim', '1'); } catch (_) { /* yok say */ }
    if (sesAcik && d.kuyruk[0]?.onizleme) calDurdur();
  });

  partiGetir();
})();

/* «Müzik evrenin» — albümlerin üç boyutlu haritası (Sen sayfası).
 *
 * Veri sunucudan hazır gelir (python/sen.py:evren): nokta = [x, y, z, renk
 * sırası, ad, album_id], koordinatlar [-1, 1]. Burada yalnız izdüşüm, çizim
 * ve seçim var; tuval 2B, perspektif elle — birkaç yüz nokta için WebGL
 * gereksiz. Süs durum taşımaz: açı ve seçim yalnız bu sayfada yaşar.
 *
 * Seçilen albümün kapağı ve 30 sn önizlemesi `/api/medya/<album_id>`den
 * (Keşfet ve Listem'in kullandığı uç): sayının yanında dinlenebilir kanıt.
 */
(() => {
  const kok = document.getElementById('evren');
  const veri = JSON.parse(document.getElementById('evren-veri')?.textContent || 'null');
  if (!kok || !veri) return;
  const tuval = kok.querySelector('canvas');
  const yan = kok.querySelector('.evren-yan');
  const kapak = yan.querySelector('.evren-kapak');
  const adEl = yan.querySelector('[data-ad]');
  const tarzEl = yan.querySelector('[data-tarz]');
  const cal = yan.querySelector('.evren-cal');
  const calSimge = cal.querySelector('b');
  const ses = kok.querySelector('audio');
  const c = tuval.getContext('2d');
  const azHareket = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const stil = getComputedStyle(document.documentElement);
  const token = (ad) => stil.getPropertyValue(ad).trim();
  const renk = (i) => (i >= 0 && veri.renkler[i]) || veri.diger;
  const KAMERA = 3.2;                 // kameranın merkeze uzaklığı (birim küre = 1)
  const YAZI = `500 11px ${token('--font-etiket') || 'sans-serif'}`;

  // Tarz merkezleri: o tarza boyanmış noktaların ortalaması — etiketin yeri.
  const merkez = veri.tarzlar.map((z) => {
    const n = veri.noktalar.filter((p) => p[3] === z.renk);
    const ort = (k) => n.reduce((t, p) => t + p[k], 0) / Math.max(n.length, 1);
    return { ad: z.ad, renk: z.renk, x: ort(0), y: ort(1), z: ort(2), n: n.length };
  }).filter((m) => m.n);

  let aciY = 0.6, aciX = -0.35;       // radyan
  let w = 0, h = 0, R = 0;
  let surukle = null, secili = -1, vurgu = null, gorunur = true, donuyor = !azHareket;
  let ekran = [];                     // son çizimdeki [x, y, r, i, z] — isabet sınaması için
  const medya = new Map();            // album_id → Promise<{kapak, onizleme}>

  function olc() {
    const o = devicePixelRatio || 1;
    w = tuval.clientWidth; h = tuval.clientHeight;
    tuval.width = w * o; tuval.height = h * o;
    c.setTransform(o, 0, 0, o, 0, 0);
    R = Math.min(w, h) * 0.44;
  }

  function izdusur(x, y, z) {
    const cy = Math.cos(aciY), sy = Math.sin(aciY), cx = Math.cos(aciX), sx = Math.sin(aciX);
    const x1 = x * cy + z * sy, z1 = z * cy - x * sy;
    const y1 = y * cx - z1 * sx, z2 = z1 * cx + y * sx;
    const f = KAMERA / (KAMERA - z2);
    return [w / 2 + x1 * f * R, h / 2 - y1 * f * R, z2, f];
  }

  function halka(yaricap) {            // yatay düzlemde yörünge: derinlik ipucu
    c.beginPath();
    for (let a = 0; a <= 64; a++) {
      const [x, y] = izdusur(Math.cos(a / 64 * 2 * Math.PI) * yaricap, 0, Math.sin(a / 64 * 2 * Math.PI) * yaricap);
      a ? c.lineTo(x, y) : c.moveTo(x, y);
    }
    c.stroke();
  }

  function ciz() {
    c.clearRect(0, 0, w, h);
    c.strokeStyle = token('--kenar'); c.lineWidth = 1;
    halka(0.5); halka(1);
    ekran = veri.noktalar.map((n, i) => {
      const [x, y, z, f] = izdusur(n[0], n[1], n[2]);
      return [x, y, 2.2 + f * 2.6, i, z];
    }).sort((a, b) => a[4] - b[4]);    // uzaktan yakına
    for (const [x, y, r, i, z] of ekran) {
      const n = veri.noktalar[i];
      const soluk = vurgu !== null && n[3] !== vurgu;
      const [tx, ty] = izdusur(n[0], 0, n[2]);   // düzlemdeki izi: yüksekliği okutan ince sap
      c.strokeStyle = token('--kenar'); c.lineWidth = 1;
      c.globalAlpha = soluk ? 0.15 : 0.5; c.beginPath(); c.moveTo(x, y); c.lineTo(tx, ty); c.stroke();
      c.globalAlpha = soluk ? 0.12 : 0.45 + 0.55 * (z + 1) / 2;
      c.fillStyle = renk(n[3]);
      c.beginPath(); c.arc(x, y, r, 0, 2 * Math.PI); c.fill();
      if (i === secili) {
        c.globalAlpha = 1; c.strokeStyle = token('--metin'); c.lineWidth = 1.5;
        c.beginPath(); c.arc(x, y, r + 4, 0, 2 * Math.PI); c.stroke();
      }
    }
    // Tarz adları, merkezlerinde. Kâğıt renginde hale: noktaların üstünde okunur.
    c.font = YAZI; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
    // Öndeki tarz önce yazılır; onun kutusuna değen arkadaki etiket atlanır
    // (on iki tarzda üst üste binen adlar okunmuyordu).
    const kutular = [];
    const sirali = merkez.filter((m) => vurgu === null || m.renk === vurgu)
      .map((m) => ({ m, p: izdusur(m.x, m.y + 0.16, m.z) })).sort((a, b) => b.p[2] - a.p[2]);
    for (const { m, p: [x, y, z] } of sirali) {
      const ad = m.ad.toUpperCase();
      const yari = c.measureText(ad).width / 2 + 6;
      if (kutular.some(([kx, ky, ky2]) => Math.abs(kx - x) < ky2 + yari && Math.abs(ky - y) < 16)) continue;
      kutular.push([x, y, yari]);
      c.globalAlpha = 0.55 + 0.45 * (z + 1) / 2;
      c.lineWidth = 4; c.strokeStyle = token('--kart'); c.strokeText(ad, x, y);
      c.fillStyle = token('--metin-2'); c.fillText(ad, x, y);
    }
    c.globalAlpha = 1;
  }

  function kare() {
    if (gorunur && donuyor && !surukle) { aciY += 0.0022; ciz(); }
    requestAnimationFrame(kare);
  }

  function medyaGetir(albumId) {
    if (!medya.has(albumId)) {
      medya.set(albumId, fetch(`/api/medya/${encodeURIComponent(albumId)}`)
        .then((y) => (y.ok ? y.json() : {})).catch(() => ({})));
    }
    return medya.get(albumId);
  }

  function sec(i) {
    if (i === secili) return;
    secili = i;
    ses.pause(); cal.hidden = true;
    kapak.removeAttribute('src');
    yan.classList.remove('dolu');
    if (i < 0) { ciz(); return; }
    const n = veri.noktalar[i];
    const tarz = veri.tarzlar.find((z) => z.renk === n[3]);
    yan.style.setProperty('--renk', renk(n[3]));
    requestAnimationFrame(() => yan.classList.add('dolu'));   // kapak her seçimde yeniden kayarak gelir
    adEl.textContent = n[4];
    tarzEl.textContent = tarz ? tarz.ad : '';
    medyaGetir(n[5]).then((m) => {
      if (secili !== i) return;                  // bu arada başka nokta seçildi
      if (m.kapak) kapak.src = m.kapak;
      if (m.onizleme) { cal.hidden = false; cal.dataset.url = m.onizleme; }
    });
    ciz();
  }

  function isabet(e) {
    const k = tuval.getBoundingClientRect();
    const px = e.clientX - k.left, py = e.clientY - k.top;
    let en = -1, enUzak = 18 * 18;
    for (const [x, y, , i] of ekran) {
      if (vurgu !== null && veri.noktalar[i][3] !== vurgu) continue;
      const u = (x - px) ** 2 + (y - py) ** 2;
      if (u <= enUzak) { en = i; enUzak = u; }   // eşitlikte öndeki (sonra çizilen) kazanır
    }
    return en;
  }

  tuval.addEventListener('pointerdown', (e) => {
    surukle = { x: e.clientX, y: e.clientY, yol: 0 };
    tuval.setPointerCapture(e.pointerId);
    donuyor = false;                   // elle dokunulduysa kendi kendine dönmeyi bırak
  });
  tuval.addEventListener('pointermove', (e) => {
    if (!surukle) { if (e.pointerType === 'mouse') { const i = isabet(e); if (i >= 0) sec(i); } return; }
    const dx = e.clientX - surukle.x, dy = e.clientY - surukle.y;
    surukle.yol += Math.abs(dx) + Math.abs(dy);
    aciY += dx * 0.008;
    aciX = Math.max(-1.3, Math.min(1.3, aciX - dy * 0.008));
    surukle.x = e.clientX; surukle.y = e.clientY;
    ciz();
  });
  tuval.addEventListener('pointerup', (e) => {
    const dokunus = surukle && surukle.yol < 8;
    surukle = null;
    if (dokunus) { const i = isabet(e); if (i >= 0) sec(i); }
  });
  tuval.addEventListener('pointercancel', () => { surukle = null; });
  tuval.addEventListener('keydown', (e) => {
    const d = { ArrowLeft: [-0.12, 0], ArrowRight: [0.12, 0], ArrowUp: [0, 0.12], ArrowDown: [0, -0.12] }[e.key];
    if (!d) return;
    e.preventDefault();
    donuyor = false;
    aciY += d[0]; aciX = Math.max(-1.3, Math.min(1.3, aciX + d[1]));
    ciz();
  });

  cal.addEventListener('click', () => {
    if (ses.paused) { ses.src = cal.dataset.url; ses.play().catch(() => {}); } else ses.pause();
  });
  // Çalma durumu `<audio>`da; görünüm onun yansıması (plak döner, simge değişir).
  const durum = () => { yan.classList.toggle('caliyor', !ses.paused); calSimge.textContent = ses.paused ? '▶' : '❚❚'; };
  ['play', 'pause', 'ended'].forEach((o) => ses.addEventListener(o, durum));

  // Lejant: bir tarza basınca yalnız o tarz kalır; yeniden basınca hepsi döner.
  kok.querySelectorAll('.evren-lejant button').forEach((b) => b.addEventListener('click', () => {
    const r = Number(b.dataset.renk);
    vurgu = vurgu === r ? null : r;
    kok.querySelectorAll('.evren-lejant button').forEach((x) => x.setAttribute('aria-pressed', String(Number(x.dataset.renk) === vurgu)));
    ciz();
  }));

  new IntersectionObserver(([g]) => { gorunur = g.isIntersecting; if (!gorunur) ses.pause(); }).observe(tuval);
  new ResizeObserver(() => { olc(); ciz(); }).observe(tuval);
  document.fonts?.ready.then(ciz);    // etiket yazısı yüklenince yeniden çiz
  olc(); ciz();
  requestAnimationFrame(kare);
})();

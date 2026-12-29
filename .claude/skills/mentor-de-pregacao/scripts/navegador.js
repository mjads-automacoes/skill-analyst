// Cole este arquivo inteiro na aba do YouTube (javascript_tool do Claude in Chrome). Ele cria window.M.
// Tarefas demoradas rodam sozinhas: inicie, espere e consulte M.estado(). Nada sai do navegador.
window.M = (() => {
  const v = () => document.querySelector('video.html5-main-video') || document.querySelector('video');
  const dorme = ms => new Promise(r => setTimeout(r, ms));
  const seg = t => typeof t === 'number' ? t : String(t).split(':').reduce((a, x) => a * 60 + +x, 0);
  const hms = t => [t / 3600, t / 60 % 60, t % 60].map(x => String(Math.floor(x)).padStart(2, '0')).join(':');
  const anuncio = () => !!document.querySelector('.html5-video-player.ad-showing');
  let est = { fase: 'pronto' }, segs = [], tela = null, ocupado = false;

  const rodar = (nome, f) => {
    if (ocupado) return 'OCUPADO: ' + JSON.stringify(est);
    ocupado = true; est = { fase: 'rodando', tarefa: nome };
    f().then(r => { est = { fase: 'pronto', tarefa: nome, ...r }; })
      .catch(e => { est = { fase: 'erro', tarefa: nome, erro: String(e.message || e) }; })
      .finally(() => { ocupado = false; });
    return 'iniciado: ' + nome;
  };
  const semAnuncio = async () => {
    for (let i = 0; anuncio(); i++) {
      if (i > 90) throw new Error('anúncio ainda na tela; espere terminar e repita');
      est.aviso = 'esperando o anúncio terminar'; await dorme(1000);
    }
    delete est.aviso;
  };
  const ir = async t => {
    const e = v(); if (!e) throw new Error('nenhum vídeo na página');
    if (t >= e.duration) throw new Error('minuto além do fim: ' + hms(t));
    e.currentTime = t;
    for (let i = 0; i < 150; i++) { await dorme(100); if (!e.seeking && e.readyState >= 2 && Math.abs(e.currentTime - t) < 3) return e; }
    throw new Error('o vídeo não carregou em ' + hms(t));
  };
  const limpar = () => { if (tela) tela.remove(); tela = null; return 'ok'; };

  // tempos: ['00:03:20', 415]; corte: [x, y, largura, altura] de 0 a 1, para aproximar o pregador
  const prancha = (tempos, corte = [0, 0, 1, 1]) => rodar('prancha', async () => {
    await semAnuncio(); limpar();
    const e = v(); e.pause();
    if (!e.videoWidth) throw new Error('vídeo sem imagem; dê play uma vez e repita');
    const n = tempos.length, W = innerWidth, H = innerHeight, r = (e.videoWidth * corte[2]) / (e.videoHeight * corte[3]);
    let m = null;
    for (let c = 1; c <= n; c++) { const l = Math.ceil(n / c), w = Math.min(W / c, H / l * r); if (!m || w > m.w) m = { c, w, h: w / r }; }
    const c = document.createElement('canvas'); c.width = W * 2; c.height = H * 2;
    c.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;z-index:2147483647;background:#111';
    const g = c.getContext('2d'); g.scale(2, 2); g.fillStyle = '#111'; g.fillRect(0, 0, W, H);
    const falhas = [];
    for (let i = 0; i < n; i++) {
      const t = seg(tempos[i]), x = i % m.c * m.w, y = Math.floor(i / m.c) * m.h;
      try {
        await semAnuncio(); await ir(t); await dorme(120);
        g.drawImage(e, corte[0] * e.videoWidth, corte[1] * e.videoHeight, corte[2] * e.videoWidth, corte[3] * e.videoHeight, x, y, m.w - 3, m.h - 3);
        g.fillStyle = '#000c'; g.fillRect(x, y, 66, 18); g.fillStyle = '#fff'; g.font = '13px sans-serif'; g.fillText(hms(t), x + 5, y + 14);
      } catch (z) { falhas.push(z.message); }
      est.feitos = i + 1;
    }
    document.documentElement.appendChild(c); tela = c;
    return { quadros: n - falhas.length, falhas };
  });
  const espalhar = (ini, fim, n) => { const a = seg(ini), d = (seg(fim) - a) / n; return Array.from({ length: n }, (_, i) => a + d * (i + .5)); };
  const sequencia = (t, n = 12, passo = 1, corte) => prancha(Array.from({ length: n }, (_, i) => seg(t) + i * passo), corte);

  const transcricao = () => rodar('transcricao', async () => {
    const S = 'ytd-transcript-segment-renderer,transcript-segment-view-model';
    segs = [];
    if (!document.querySelector(S)) {
      const ex = document.querySelector('#description #expand, tp-yt-paper-button#expand'); if (ex) ex.click();
      await dorme(1500);
      const b = [...document.querySelectorAll('button')].find(x => /mostrar transcri|show transcript/i.test((x.getAttribute('aria-label') || '') + ' ' + x.innerText));
      if (!b) throw new Error('a página não oferece transcrição; role até a descrição e repita');
      b.click();
      for (let i = 0; i < 40 && !document.querySelector(S); i++) await dorme(500);
      await dorme(1500);
    }
    for (const x of document.querySelectorAll(S)) {
      const m = x.innerText.replace(/\s+/g, ' ').trim().match(/^(\d+(?::\d+)+) ?(?:\d+ (?:horas?|minutos?|segundos?|hours?|minutes?|seconds?)(?:, | e | and | |$))*(.*)$/);
      if (m) segs.push([seg(m[1]), m[2]]);
    }
    if (!segs.length) throw new Error('painel de transcrição vazio');
    const bl = {};
    segs.slice(0, -1).forEach(([t, x], i) => { const k = Math.floor(t / 180); bl[k] = bl[k] || [0, 0]; bl[k][0] += x.replace(/\[[^\]]*\]/g, '').split(/\s+/).filter(Boolean).length; bl[k][1] += segs[i + 1][0] - t; });
    return { trechos: segs.length, caracteres: juntar().length, palavras_por_minuto: Object.entries(bl).filter(([, b]) => b[1] >= 60).map(([k, b]) => hms(k * 180) + ' ' + Math.round(b[0] / b[1] * 60)).join(' | ') };
  });
  const juntar = () => segs.map(([t, x]) => '[' + hms(t).replace(/^00:/, '') + '] ' + x).join('\n');
  // Leia parte por parte, até aparecer FIM. Se a resposta vier cortada, diminua o tamanho.
  const texto = (parte = 0, tamanho = 9000) => { const s = juntar(), a = parte * tamanho; return s.slice(a, a + tamanho) + (a + tamanho >= s.length ? '\nFIM' : '\n(continua: parte ' + (parte + 1) + ')'); };

  // Toca cada trecho em tempo real e mede pausas, volume e altura da voz. Precisa de um clique prévio na página.
  const voz = (inicios, dur = 30) => rodar('voz', async () => {
    await semAnuncio(); limpar();
    const e = v(), antes = [e.playbackRate, e.muted, e.volume], ctx = new AudioContext(), out = [];
    await Promise.race([ctx.resume(), dorme(1500)]);
    if (ctx.state !== 'running') { ctx.close(); throw new Error('o Chrome exige um clique: clique na página e repita'); }
    try {
      e.playbackRate = 1; e.muted = false; if (e.volume < .3) e.volume = .5;
      for (const ini of inicios) {
        const t0 = seg(ini); await semAnuncio(); await ir(t0); await e.play();
        const faixas = e.captureStream().getAudioTracks(); if (!faixas.length) throw new Error('vídeo sem áudio acessível');
        const src = ctx.createMediaStreamSource(new MediaStream(faixas)), p = ctx.createScriptProcessor(2048, 1, 1), q = [];
        p.onaudioprocess = z => {
          if (e.paused || anuncio()) return;
          const d = z.inputBuffer.getChannelData(0), sr = ctx.sampleRate; let s = 0; for (const a of d) s += a * a;
          const rms = Math.sqrt(s / d.length); let f0 = 0;
          if (rms > .003) {
            const N = 1024, lo = Math.floor(sr / 400), hi = Math.min(d.length - N, Math.floor(sr / 70)), c = []; let mx = 0;
            for (let k = lo; k <= hi; k++) { let ab = 0, bb = 0, aa = 0; for (let i = 0; i < N; i += 2) { ab += d[i] * d[i + k]; aa += d[i] * d[i]; bb += d[i + k] * d[i + k]; } c[k] = ab / Math.sqrt(aa * bb || 1); if (c[k] > mx) mx = c[k]; }
            if (mx > .6) for (let k = lo + 1; k < hi; k++) if (c[k] > .9 * mx && c[k] >= c[k - 1] && c[k] >= c[k + 1]) { f0 = sr / k; break; }
          }
          q.push([e.currentTime, 20 * Math.log10(rms + 1e-6), f0]);
        };
        src.connect(p); p.connect(ctx.destination);
        const lim = Date.now() + (dur + 45) * 1000;
        while (e.currentTime < t0 + dur && !e.ended && Date.now() < lim) await dorme(250);
        e.pause(); p.disconnect(); src.disconnect(); p.onaudioprocess = null;
        const pct = (a, x) => a.length ? [...a].sort((m, n) => m - n)[Math.floor((a.length - 1) * x)] : null;
        const db = q.map(x => x[1]), alto = pct(db, .9), piso = pct(db, .05);
        if (alto === null || alto < -60) { out.push({ inicio: hms(t0), falha: 'sem som captado' }); continue; }
        const corte = Math.max(alto - 25, piso + 4), pausas = []; let a = null;
        q.forEach(([t, d], i) => { const m = d < corte; if (m && a === null) a = t; if (a !== null && (!m || i === q.length - 1)) { if (t - a >= .6) pausas.push([t - a, a]); a = null; } });
        const fala = q.filter(x => x[1] >= corte), f = fala.map(x => x[2]).filter(Boolean), med = pct(f, .5), st = f.map(x => 12 * Math.log2(x / med)), d1 = x => x === null ? null : +x.toFixed(1);
        out.push({
          inicio: hms(t0), segundos: d1(q[q.length - 1][0] - t0), pausas: pausas.length, pausa_total_s: d1(pausas.reduce((s, x) => s + x[0], 0)),
          maiores_pausas: [...pausas].sort((x, y) => y[0] - x[0]).slice(0, 3).map(x => hms(x[1]) + ' ' + x[0].toFixed(1) + 's'),
          variacao_volume_db: d1(pct(fala.map(x => x[1]), .9) - pct(fala.map(x => x[1]), .1)),
          altura_hz: med && Math.round(med), variacao_altura_semitons: f.length > 20 ? d1(pct(st, .9) - pct(st, .1)) : null,
          fundo_alto: alto - piso < 18
        });
        est.trechos = out.length;
      }
    } finally { e.pause(); [e.playbackRate, e.muted, e.volume] = antes; ctx.close(); }
    return { medidas: out };
  });

  const info = () => { const e = v(); return JSON.stringify({ titulo: document.title.replace(/ - YouTube$/, ''), canal: (document.querySelector('ytd-channel-name a') || {}).innerText, duracao: e && e.duration ? hms(e.duration) : null, imagem: e && e.videoWidth ? e.videoWidth + 'x' + e.videoHeight : null, anuncio: anuncio(), login_exigido: /not a bot|não é um bot/i.test((document.querySelector('.ytp-error, #error-screen, yt-playability-error-supported-renderers') || {}).innerText || '') }); };
  return { info, estado: () => JSON.stringify(est), prancha, espalhar, sequencia, transcricao, texto, voz, limpar };
})(); 'M pronto';

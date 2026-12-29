// Lê a transcrição que a página do YouTube oferece a qualquer visitante. Sem API, login ou download.
// Uso: node transcricao_youtube.js LINK_OU_ID saida.txt
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [fonte = '', saida] = process.argv.slice(2);
  const id = (fonte.match(/(?:youtu\.be\/|[?&]v=|\/(?:live|shorts|embed)\/)([\w-]{11})(?![\w-])/) || fonte.match(/^([\w-]{11})$/) || [])[1];
  if (!id || !saida) { console.log('FALHA: informe o link do YouTube e o arquivo de saída.'); process.exit(1); }
  const b = await chromium.launch();
  try {
    const p = await b.newPage({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR' });
    await p.goto('https://www.youtube.com/watch?v=' + id, { waitUntil: 'domcontentloaded', timeout: 40000 });
    await p.waitForTimeout(6000); // a página monta a descrição depois de carregar
    await p.locator('#expand').first().click({ timeout: 5000 }).catch(() => {});
    await p.getByRole('button', { name: 'Mostrar transcrição' }).first().click({ timeout: 10000 });
    const sel = 'ytd-transcript-segment-renderer,transcript-segment-view-model';
    await p.waitForSelector(sel, { state: 'attached', timeout: 20000 });
    await p.waitForTimeout(1500);
    const linhas = await p.evaluate(s => [...document.querySelectorAll(s)].map(x => x.innerText), sel);
    const segs = [];
    for (const l of linhas) {
      const m = l.replace(/\s+/g, ' ').trim().match(/^(\d+(?::\d+)+) (?:\d+ (?:horas?|minutos?|segundos?)(?:, | e | )?)*(.*)$/);
      if (m) segs.push([m[1].split(':').reduce((a, x) => a * 60 + +x, 0), m[2].trim()]);
    }
    if (!segs.length) throw new Error('painel vazio');
    const h = t => [t / 3600, t / 60 % 60, t % 60].map(x => String(Math.floor(x)).padStart(2, '0')).join(':');
    fs.writeFileSync(saida, segs.map(([t, x]) => `[${h(t)}] ${x}`).join('\n'));
    // Ritmo por bloco de 3 min; a última legenda não tem duração conhecida.
    const bl = {};
    segs.slice(0, -1).forEach(([t, x], i) => {
      const k = Math.floor(t / 180), d = segs[i + 1][0] - t;
      bl[k] = bl[k] || [0, 0]; bl[k][0] += x.replace(/\[[^\]]*\]/g, '').split(/\s+/).filter(Boolean).length; bl[k][1] += d;
    });
    console.log(`${await p.title()}\n${segs.length} trechos em ${saida}\nPalavras por minuto:`);
    console.log(Object.entries(bl).filter(([, v]) => v[1] >= 60).map(([k, v]) => `${h(k * 180)} ${Math.round(v[0] / v[1] * 60)}`).join(' | '));
  } catch (e) {
    console.log('FALHA: a página não ofereceu a transcrição (' + e.message.split('\n')[0] + ').'); process.exitCode = 1;
  } finally { await b.close(); }
})();

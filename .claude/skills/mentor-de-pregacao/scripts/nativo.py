"""Prepara a pregação para o Claude analisar sem API externa: transcreve e mede a voz
neste computador e gera pranchas de quadros. Aceita arquivo ou link (Google Drive etc.)."""
import argparse, hashlib, json, os, re, subprocess, sys, time, venv, wave
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
CASA = Path.home() / ".cache" / "mentor-de-pregacao"
AMB = CASA / "ambiente"
PY = AMB / "bin" / "python"
SR = 16000


def garantir_ambiente():
    if Path(sys.prefix).resolve() == AMB.resolve():
        return
    if not (AMB / "pronto").exists():
        print("Preparando o ambiente (só na primeira vez)...", flush=True)
        venv.create(AMB, with_pip=True)
        subprocess.run([str(PY), "-m", "pip", "install", "-q", "--disable-pip-version-check", "yt-dlp",
                        "imageio-ffmpeg", "faster-whisper", "praat-parselmouth", "numpy", "pillow"], check=True)
        (AMB / "pronto").write_text("ok")
    os.execv(str(PY), [str(PY), "-u", *sys.argv])


def seg(t):
    if not re.fullmatch(r"\d+(:\d{1,2}){0,2}(\.\d+)?", t):
        sys.exit(f"Tempo inválido: {t}. Use HH:MM:SS.")
    r = 0.0
    for p in t.split(":"):
        r = r * 60 + float(p)
    return r


def hms(t):
    t = max(0, int(t))
    return f"{t // 3600:02d}:{t // 60 % 60:02d}:{t % 60:02d}"


def ff(*a):
    import imageio_ffmpeg
    return subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-nostdin", "-y", *map(str, a)],
                          capture_output=True, text=True, errors="replace")


def obter(fonte):
    p = Path(fonte).expanduser()
    if p.is_file():
        return p
    if not re.match(r"https?://", fonte):
        sys.exit(f"Arquivo não encontrado e não é um link: {fonte}")
    pasta = CASA / "videos" / hashlib.sha1(fonte.encode()).hexdigest()[:12]
    pronto = pasta / "pronto.txt"
    if pronto.exists() and Path(pronto.read_text()).is_file():
        return Path(pronto.read_text())
    pasta.mkdir(parents=True, exist_ok=True)
    import imageio_ffmpeg, yt_dlp
    print("Baixando o vídeo...", flush=True)
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "noprogress": True, "noplaylist": True,
                               "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(), "fixup": "never",
                               "format": "source/b[height<=720]/b", "outtmpl": str(pasta / "video.%(ext)s")}) as y:
            i = y.extract_info(fonte, download=True)
            arq = Path(y.prepare_filename(i))
    except yt_dlp.utils.DownloadError as e:
        sys.exit(f"DOWNLOAD RECUSADO: {e}\nPeça o arquivo do vídeo por link do Google Drive.")
    if not arq.is_file():
        sys.exit("O link não trouxe um arquivo de vídeo único.")
    pronto.write_text(str(arq))
    return arq


def duracao(arq):
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", ff("-i", arq).stderr)
    if not m:
        sys.exit("Não consegui ler esse arquivo como vídeo.")
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])


def som_de(arq, a, b, pasta):
    import numpy as np
    wav = pasta / "audio.wav"
    r = ff("-ss", f"{a:.2f}", "-i", arq, "-t", f"{b - a:.2f}", "-vn", "-ac", 1, "-ar", SR, "-c:a", "pcm_s16le", wav)
    if r.returncode or not wav.exists():
        sys.exit("Não consegui extrair o áudio:\n" + r.stderr[-500:])
    with wave.open(str(wav)) as w:
        s = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    wav.unlink()
    return s


def transcrever(som, modelo, avisar=True):
    from faster_whisper import WhisperModel
    m = WhisperModel(modelo, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    # A frase inicial incentiva o transcritor a manter hesitações, que ele tende a apagar.
    segs, _ = m.transcribe(som, language="pt", word_timestamps=True, vad_filter=True, beam_size=2,
                           condition_on_previous_text=False,
                           initial_prompt="É... ãã, então, né, irmãos, ahn, a gente, tá?")
    pals, frases, marco, t0 = [], [], 300, time.time()
    for s in segs:
        ws = [{"t": w.word.strip(), "i": float(w.start), "f": float(w.end), "p": float(w.probability)}
              for w in s.words or [] if w.word.strip()]
        if ws:
            frases.append((ws[0]["i"], s.text.strip()))
            pals += ws
        if avisar and s.end > marco:
            print(f"  {hms(s.end)} transcritos em {int(time.time() - t0)}s", flush=True)
            marco = s.end + 300
    return pals, frases


def db(x):
    import numpy as np
    return float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)) if len(x) else -180.0


def medir(som, pals, zero):
    import numpy as np, parselmouth
    trecho = lambda a, b: som[max(0, int(a * SR)):max(0, int(b * SR))]
    dur, nv = len(som) / SR, [db(trecho(w["i"], w["f"])) for w in pals]
    nivel = float(np.median(nv))
    fim_frase = lambda w: w["t"][-1] in ".?!…"

    pausas = []
    for a, b in zip(pals, pals[1:]):
        g = b["i"] - a["f"]
        if g >= .7:
            pausas.append({"minuto": hms(zero + a["f"]), "segundos": round(g, 1), "depois_de": a["t"],
                           "tipo": "silenciosa" if db(trecho(a["f"] + .1, b["i"] - .1)) < nivel - 12 else "com_som",
                           "fim_de_frase": fim_frase(a), "_t": a["f"]})
    blocos, ini = [], 0.0
    while ini < dur:
        fim = dur if dur - ini - 120 < 60 else ini + 120
        k = [n for n, w in enumerate(pals) if ini <= w["i"] < fim]
        if len(k) >= 40:
            ws = [pals[n] for n in k]
            falado = sum(w["f"] - w["i"] for w in ws) + sum(min(max(0, b["i"] - a["f"]), 2) for a, b in zip(ws, ws[1:]))
            v = [nv[n] for n in k]
            x = {"minuto": hms(zero + ini), "palavras_por_minuto": round(len(ws) / falado * 60),
                 "volume_relativo_db": round(float(np.median(v)) - nivel, 1),
                 "faixa_volume_db": round(float(np.percentile(v, 90) - np.percentile(v, 10)), 1), "_t": ini}
            f0 = parselmouth.Sound(trecho(ini, fim).astype(np.float64), SR).to_pitch(.02, 70, 500).selected_array["frequency"]
            f0 = f0[f0 > 0]
            if len(f0) > 50:
                st = 12 * np.log2(f0 / np.median(f0))
                x["variacao_tom_semitons"] = round(float(np.percentile(st, 90) - np.percentile(st, 10)), 1)
            blocos.append(x)
        ini = fim

    apagadas, avaliadas, at = [], 0, []
    for n, w in enumerate(pals):
        at.append(n)
        if fim_frase(w):
            if len(at) >= 5:
                avaliadas += 1
                q = nv[n] - float(np.median([nv[j] for j in at[:-1]]))
                if q < -10:
                    apagadas.append({"minuto": hms(zero + w["i"]), "queda_db": round(q, 1),
                                     "final": " ".join(pals[j]["t"] for j in at[-5:])})
            at = []
    susp, k = [], 0
    while k + 8 <= len(pals):
        j = pals[k:k + 8]
        c = float(np.mean([w["p"] for w in j]))
        if c < .55:
            susp.append({"minuto": hms(zero + j[0]["i"]), "confianca": round(c, 2), "texto": " ".join(w["t"] for w in j)})
        k += 8 if c < .55 else 1

    tk = [re.sub(r"[^\w-]", "", w["t"].lower()) for w in pals]
    marc = {}
    for m in ["né", "é", "ãã", "ah", "eh", "ahn", "tá", "então", "aí", "assim", "tipo", "cara", "amém", "aleluia",
              "irmãos", "gente", "na verdade", "ou seja", "quer dizer"]:
        ps = m.split()
        em = [n for n in range(len(tk)) if tk[n:n + len(ps)] == ps]
        if len(em) >= 3:
            marc[m] = {"total": len(em), "exemplos": [hms(zero + pals[n]["i"]) for n in em[::max(1, len(em) // 5)][:5]]}
    tri = Counter(" ".join(tk[n:n + 3]) for n in range(len(tk) - 2))
    ppm, sil = [b["palavras_por_minuto"] for b in blocos], [p for p in pausas if p["tipo"] == "silenciosa"]
    conf = float(np.mean([w["p"] for w in pals]))
    r = {"palavras": len(pals), "palavras_por_minuto": round(float(np.median(ppm))) if ppm else None,
         "pausas_silenciosas_de_1s5_ou_mais": sum(p["segundos"] >= 1.5 for p in sil),
         "pausas_no_meio_da_frase": sum(not p["fim_de_frase"] for p in pausas),
         "frases_com_final_apagado_pct": round(100 * len(apagadas) / avaliadas) if avaliadas else None,
         "confianca_da_transcricao": round(conf, 2), "blocos_de_2_min": blocos,
         "maiores_pausas": sorted(pausas, key=lambda p: -p["segundos"])[:25],
         "finais_apagados": sorted(apagadas, key=lambda x: x["queda_db"])[:15],
         "trechos_de_diccao_suspeita": sorted(susp, key=lambda x: x["confianca"])[:15],
         "palavras_a_conferir_no_contexto": marc,
         "palavras_dobradas": [hms(zero + pals[n]["i"]) + " " + tk[n] for n in range(1, len(tk)) if tk[n] and tk[n] == tk[n - 1]][:30],
         "expressoes_repetidas": [f"{t} ({n}x)" for t, n in tri.most_common(15) if n >= 4],
         "avisos": ["O transcritor apaga parte dos 'ééé': vícios são contagem mínima.",
                    "Dicção suspeita é indício: pode ser ruído, música, eco ou nome próprio."]}
    if conf < .7:
        r["avisos"].append("Transcrição pouco confiável: dicção e fluência não são avaliáveis.")
    alvos = {"abertura": 20.0, "conclusao": max(0.0, dur - 60)}
    if blocos:
        alvos["mais_intenso"] = max(blocos, key=lambda b: b["volume_relativo_db"])["_t"] + 50
        alvos["mais_rapido"] = max(blocos, key=lambda b: b["palavras_por_minuto"])["_t"] + 30
    if sil:
        alvos["maior_pausa"] = max(0.0, max(sil, key=lambda p: p["segundos"])["_t"] - 4)
    for x in blocos + pausas:
        x.pop("_t", None)
    return r, alvos


def prancha(arq, tempos, destino, colunas=4, casas=0):
    from PIL import Image, ImageDraw, ImageFont
    ims, tmp = [], destino.with_suffix(".tmp.jpg")
    for t in tempos:
        ff("-ss", f"{t:.2f}", "-i", arq, "-frames:v", 1, "-vf", "scale=480:-2", "-q:v", 3, tmp)
        if tmp.exists():
            with Image.open(tmp) as im:
                im = im.convert("RGB")
            tmp.unlink()
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 118, 26], fill="black")
            d.text((6, 3), hms(t) + (f",{int(t * 10) % 10}" if casas else ""), fill="white", font=ImageFont.load_default(18))
            ims.append(im)
    if ims:
        w, h = ims[0].size
        fl = Image.new("RGB", (w * colunas, h * -(-len(ims) // colunas)))
        for n, im in enumerate(ims):
            fl.paste(im, (n % colunas * w, n // colunas * h))
        fl.save(destino, quality=88)
    return len(ims)


def limites(o, arq):
    d = duracao(arq)
    a, b = seg(o.inicio), min(seg(o.fim), d) if o.fim else d
    if b - a < 30:
        sys.exit("O trecho precisa ter ao menos 30 segundos. Confira início e fim.")
    return a, b


def assistir(o):
    arq = obter(o.fonte)
    a, b = limites(o, arq)
    pasta = Path(o.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    som = som_de(arq, a, b, pasta)
    print(f"Transcrevendo {hms(b - a)}...", flush=True)
    pals, frases = transcrever(som, o.modelo)
    if len(pals) < 40:
        sys.exit("Quase nenhuma fala foi reconhecida. Confira o trecho e o áudio.")
    (pasta / "transcricao.txt").write_text("\n".join(f"[{hms(a + t)}] {x}" for t, x in frases), encoding="utf-8")
    m, alvos = medir(som, pals, a)
    print("Extraindo quadros...", flush=True)
    ts, nq = [a + (b - a) * (n + .5) / 60 for n in range(60)], 0
    for n in range(0, 60, 12):
        nq += prancha(arq, ts[n:n + 12], pasta / f"visao_geral_{n // 12 + 1}.jpg")
    for nome, t in alvos.items():
        t = min(t, max(0.0, b - a - 9))
        nq += prancha(arq, [a + t + k for k in range(8)], pasta / f"sequencia_{nome}.jpg")
    if not nq:
        m["avisos"].append("Nenhuma imagem extraída: postura, gestos e olhar não são avaliáveis.")
    (pasta / "medidas.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Pronto: {len(pals)} palavras e {nq} quadros em {pasta}")


def conferir(o):
    arq = obter(o.fonte)
    pasta = Path(o.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    fim = duracao(arq)
    for t in map(seg, o.minutos):
        a, b = max(0, t - 6), min(fim, t + 10)
        if b - a < 2:
            print(f"{hms(t)}: fora do vídeo")
            continue
        pals, _ = transcrever(som_de(arq, a, b, pasta), o.modelo, avisar=False)
        nome = pasta / f"momento_{hms(t).replace(':', '')}.jpg"
        prancha(arq, [a + (b - a) * n / 16 for n in range(16)], nome, casas=1)
        fala = "".join((f" [{w['i'] - x['f']:.1f}s]" if w["i"] - x["f"] >= .5 else "") + " " + w["t"]
                       for x, w in zip([{"f": 0}] + pals, pals))
        print(f"{hms(t)} | {nome}\n  fala:{fala}")


def main():
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="cmd", required=True)
    for nome, f in (("assistir", assistir), ("conferir", conferir)):
        c = s.add_parser(nome)
        c.set_defaults(f=f)
        c.add_argument("fonte")
        c.add_argument("--saida", required=True)
        c.add_argument("--modelo", default="large-v3-turbo", help="use small só se faltar memória ou tempo")
        if nome == "assistir":
            c.add_argument("--inicio", default="0")
            c.add_argument("--fim")
        else:
            c.add_argument("--minutos", nargs="+", required=True)
    o = p.parse_args()
    garantir_ambiente()
    o.f(o)


if __name__ == "__main__":
    main()

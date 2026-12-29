"""Gera a página de evolução e as linhas acrescentadas a ela. Só biblioteca padrão."""
import argparse, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
PESOS = {"abertura": 10, "estrutura": 15, "clareza": 10, "aplicacao_conclusao": 10,
         "ritmo": 10, "expressividade_vocal": 10, "diccao": 10, "fluencia": 5,
         "postura_movimento": 10, "gestos_olhar": 10}


def js(x):
    # Impede que um texto feche a tag <script> ou o marcador da página.
    return (json.dumps(x, ensure_ascii=False).replace("<", "\\u003c").replace("/*", "/\\u002a")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def hoje():
    return datetime.now(timezone(timedelta(hours=-3))).date().isoformat()  # horário de Brasília


def geral(notas):
    if set(notas) != set(PESOS):
        sys.exit(f"Critérios faltando: {sorted(set(PESOS) - set(notas))}; desconhecidos: "
                 f"{sorted(set(notas) - set(PESOS))}. Use null quando não for avaliável.")
    v = {k: n for k, n in notas.items() if n is not None}
    for k, n in v.items():
        if isinstance(n, bool) or not isinstance(n, (int, float)) or not 0 <= n <= 10 or n * 2 % 1:
            sys.exit(f"Nota inválida em {k}: {n}. Use 0 a 10, de 0,5 em 0,5.")
    if not v:
        sys.exit("Nenhum critério avaliável.")
    return round(sum(PESOS[k] * n for k, n in v.items()) / sum(PESOS[k] for k in v), 1)


a = argparse.ArgumentParser()
s = a.add_subparsers(dest="cmd", required=True)
c = s.add_parser("criar")
c.add_argument("--nome", required=True)
c.add_argument("--contexto", default="")
c.add_argument("--saida", required=True)
s.add_parser("linha").add_argument("--arquivo", required=True)
o = a.parse_args()

if o.cmd == "criar":
    if not o.nome.strip():
        sys.exit("Nome vazio.")
    m = (Path(__file__).parent.parent / "assets" / "evolucao.html").read_text(encoding="utf-8")
    Path(o.saida).write_text(m.replace("/*PERFIL*/null", js(
        {"nome": o.nome.strip(), "contexto": o.contexto, "desde": hoje()})), encoding="utf-8")
    print(f"Página gerada: {o.saida}")
else:
    d = json.loads(Path(o.arquivo).read_text(encoding="utf-8"))
    for k in ("titulo", "video", "notas", "prioridades"):
        if k not in d:
            sys.exit(f"Falta o campo {k}.")
    if len(d["prioridades"]) > 3:
        sys.exit("No máximo 3 prioridades.")
    d = {"data": hoje(), "rubrica": "1.0", "geral": geral(d["notas"]), **d}
    print(f"NOTA GERAL: {d['geral']}\nLINHA:\n{js(d)},\n/*PROXIMA*/")

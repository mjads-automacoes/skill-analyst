# Quando o Chrome não está disponível

## Arquivo ou link do Google Drive
```bash
python3 "SKILL/scripts/nativo.py" assistir "ARQUIVO_OU_LINK" --inicio 00:32:10 --fim 01:14:00 --saida PASTA
python3 "SKILL/scripts/nativo.py" conferir "ARQUIVO_OU_LINK" --minutos 00:41:20 00:52:05 --saida PASTA
```
Testado na nuvem (Linux); ainda não no Windows. Rode em segundo plano: a primeira vez instala os componentes, e a transcrição leva cerca de um quarto da duração. Gera `transcricao.txt`, `medidas.json` e pranchas `.jpg`: **abra todas**. No Drive, o link precisa estar como "Qualquer pessoa com o link"; avise que quem o tiver poderá ver o vídeo e que isso pode ser desfeito depois. Quem administra o canal baixa o vídeo em YouTube Studio > Conteúdo > menu do vídeo > Fazer download.

**Só o link do YouTube (parcial):**
```bash
node "SKILL/scripts/transcricao_youtube.js" "LINK" PASTA/transcricao.txt
```
Lê a transcrição que a página mostra a qualquer visitante e calcula palavras por minuto a cada 3 min. Se falhar, repita uma vez; alguns vídeos não têm transcrição. Dê nota só a `abertura`, `estrutura`, `clareza`, `aplicacao_conclusao` e `fluencia`; os outros critérios ficam `null`, porque ninguém viu nem ouviu a pessoa. Chame o relatório e a nota de **parciais**. As legendas são automáticas: erram nomes, frases e pontuação, então não critique uma frase estranha sem escuta. Registre na evolução só quando a análise estiver completa, ou se a pessoa preferir ficar com a parcial.

**Nativo:**
```bash
python3 "SKILL/scripts/nativo.py" assistir "ARQUIVO_OU_LINK" --inicio 00:32:10 --fim 01:14:00 --saida PASTA
```

Rode em segundo plano. A primeira vez instala os componentes; depois, a transcrição leva cerca de um quarto da duração do trecho. Gera `transcricao.txt`, `medidas.json` e as pranchas `visao_geral_*.jpg` (o trecho inteiro) e `sequencia_*.jpg` (um quadro por segundo). **Abra todas as pranchas.**

O YouTube bloqueia o vídeo e o download na nuvem; não tente contornar.

## Gemini
Última opção, só para vídeo público: exige chave gratuita e tem cota diária pequena. Siga `chave.md` e `gemini.md`. **Nunca peça a chave como mensagem.**

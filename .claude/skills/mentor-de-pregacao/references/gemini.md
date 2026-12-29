# Caminho alternativo: Gemini

```bash
python3 "SKILL/scripts/gemini.py" info "LINK"
python3 "SKILL/scripts/gemini.py" assistir "LINK" --inicio 00:32:10 --fim 01:14:00 --saida PASTA --pregador "terno azul"
python3 "SKILL/scripts/gemini.py" conferir "LINK" --momentos momentos.json
```

Rode `info` antes, para a duração e os capítulos. `assistir` divide o trecho em partes de 15 min; se for interrompido, o mesmo comando continua de onde parou. Rode em segundo plano.

`momentos.json` leva até 10 itens: `[{"id": 1, "minuto": "00:41:20", "pergunta": "Para onde a pessoa olha enquanto fala?"}]`. Faça pergunta neutra, que não sugira a resposta. A conferência também erra, sobretudo em hesitações de um instante.

## Falhas

- **Vídeo recusado:** só serve vídeo **público**, e a transmissão ao vivo precisa ter terminado. Mudar a visibilidade é decisão da pessoa.
- **Modelo congestionado:** ele espera e tenta sozinho. Se desistir, use `--modelo gemini-3.6-flash` em todos os comandos e registre isso em "Limites". Evite o `flash-lite`: em teste, omitiu mais fala.
- **Bloqueio por direitos autorais:** leituras e canções podem acioná-lo. O script divide o trecho e lista em `medidas.json` o que não pôde ver: declare isso.
- **Cota esgotada:** o plano gratuito dá poucos pedidos por dia a cada modelo (20, quando testado), renovados à meia-noite do horário do Pacífico (EUA). Uma pregação de 1 hora usa cerca de 7, sem contar novas tentativas: não gaste a cota com testes.
- **`possivel_omissao_ou_pausa_longa`** em `medidas.json`: pode haver fala pulada. Confira antes de criticar ali.

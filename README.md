# Mentor de Pregação

Skill para o Claude que assiste a pregações no YouTube, pelo Chrome da própria pessoa, e avalia oratória, voz, ritmo, postura, gestos, olhar e estrutura da mensagem. Sem chave e sem API externa.

## Do que precisa

- App Claude no computador, com execução de código ativada.
- Chrome aberto, com a extensão Claude in Chrome conectada à mesma conta.

## Instalar

Peça ao Claude:

> Instale a skill de https://github.com/mjads-automacoes/skill-analyst/tree/main e comece a usá-la.

**Instruções para o Claude que receber esse pedido:** a skill é a pasta `.claude/skills/mentor-de-pregacao`.
- **Claude Code:** copie a pasta para `~/.claude/skills/mentor-de-pregacao`. Se já existir uma lá, mostre à pessoa e pergunte antes de substituir.
- **Chat ou Cowork:** entregue `mentor-de-pregacao.skill`, um ZIP que tem a pasta `mentor-de-pregacao` na raiz, para a pessoa salvar pelo cartão do arquivo ou enviar em Plugins > Add > Upload plugin (ou Customize > Skills > + > Upload a skill).

Em seguida, leia o `SKILL.md` e siga-o já nesta conversa, a partir da etapa 1.

## Usar

Escreva "analise minha pregação". O Claude pergunta o nome, pede o link e entrega o relatório.

Não grave vídeos, avaliações nem chaves neste repositório: ele é público.

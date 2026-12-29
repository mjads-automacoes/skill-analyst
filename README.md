# Mentor de Pregação

Skill para o Claude que analisa pregações em vídeo: oratória, voz, dicção, ritmo, postura, gestos, olhar e estrutura da mensagem.

## Como usar

1. Em [claude.ai/code](https://claude.ai/code), no site ou no app, abra uma sessão com este repositório.
2. Escreva `/mentor-de-pregacao` e diga o seu nome.
3. Envie o vídeo por link do Google Drive, com acesso "Qualquer pessoa com o link".

Nesse caminho não há chave nem API externa: o Claude examina as imagens, e a transcrição roda na própria sessão. Se você só tiver o link do YouTube, a skill lê a transcrição que a página mostra e avalia a mensagem na hora, também sem chave. Voz e corpo ficam de fora, porque o YouTube bloqueia o vídeo na nuvem; para completá-los, envie o arquivo ou use o Gemini, que exige vídeo público, chave gratuita e tem cota diária.

O histórico de cada pregador fica numa página privada da conta de quem usa. Não grave vídeos, avaliações nem chaves neste repositório.

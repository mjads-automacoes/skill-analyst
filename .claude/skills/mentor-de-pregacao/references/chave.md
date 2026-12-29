# Chave gratuita do Gemini

## O que mostrar à pessoa (adapte o nome; mantenha os avisos)

> **[Nome], falta um passo, feito uma única vez.** Quem assiste ao vídeo é o Gemini, do Google, e ele pede uma chave gratuita:
>
> 1. Abra **https://aistudio.google.com/apikey** e entre com a sua conta Google.
> 2. Aceite os termos, se aparecerem. O Google costuma criar uma chave inicial sozinho.
> 3. Se não houver nenhuma, toque em **Create API key** (Criar chave de API). Se pedir um projeto, use o padrão ou crie um.
> 4. Copie a chave. **Não ative faturamento:** o plano gratuito basta para começar.
> 5. Volte aqui e cole a chave **na janela segura que vou abrir**, nunca como mensagem.
>
> **Antes de aceitar, saiba:**
> - O vídeo precisa estar **público** no YouTube. Não listado e privado não funcionam.
> - No plano gratuito, o Google pode usar o conteúdo enviado para melhorar os produtos dele. No plano pago, não usa.
> - O limite gratuito é de até 8 horas de vídeo do YouTube por dia, além de um limite de pedidos.
> - Trate a chave como senha. Se ela vazar, apague-a na mesma página e crie outra.

As telas do Google mudam. Se a pessoa se perder, peça que descreva o que vê, sem mostrar a chave, e consulte https://ai.google.dev/gemini-api/docs/api-key.

## Abrir a janela segura

Se a ferramenta `request_credential` existir, chame-a logo após o passo a passo, na mesma resposta, com:

- `host`: `generativelanguage.googleapis.com`
- `header_name`: `x-goog-api-key` (sem `prefix`)
- `display_name`: `Chave do Gemini`
- `reason`: `A skill usa o Gemini para assistir às pregações.`

A chave vai para o cofre do ambiente e é acrescentada aos pedidos pela rede: você nunca a vê. Diga que ela vale para as próximas sessões nesse ambiente. Se ele for compartilhado com outras pessoas, avise que as sessões delas também usarão a chave.

Depois de salva, rode `gemini.py testar`. Se ainda disser `SEM CHAVE`, espere um minuto e tente mais uma vez: chaves novas demoram a ativar.

**Se a pessoa recusar a janela,** não insista. **Se a ferramenta não existir,** indique: menu do ambiente na barra de título da sessão > Edit > Network secrets, com o mesmo host e cabeçalho. **Se a pessoa colar a chave na conversa,** não a use nem a repita: peça que a apague no Google, crie outra e use a janela.

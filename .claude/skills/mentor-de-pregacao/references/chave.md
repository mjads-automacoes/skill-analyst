# Chave gratuita do Gemini

## O que mostrar à pessoa (adapte o nome; mantenha os avisos)

> **[Nome], falta um passo, feito uma única vez.** Quem assiste ao vídeo é o Gemini, do Google, e ele pede uma chave gratuita:
>
> 1. Abra **https://aistudio.google.com/apikey** e entre com a sua conta Google.
> 2. Aceite os termos, se aparecerem. O Google costuma criar uma chave inicial sozinho.
> 3. Se não houver nenhuma, toque em **Create API key** (Criar chave de API). Se pedir um projeto, use o padrão ou crie um.
> 4. Copie a chave. **Não ative faturamento:** o plano gratuito basta para começar.
> 5. No navegador (o app do celular não salva este tipo de chave), abra esta sessão em **claude.ai/code**. No menu do ambiente, na barra de título, toque em **Edit** e procure **Network secrets**.
> 6. Adicione um segredo com estes dados e salve:
>    - Nome: `Chave do Gemini`
>    - Host: `generativelanguage.googleapis.com`
>    - Header: `x-goog-api-key`
>    - Prefixo: vazio
>    - Valor: a sua chave
> 7. Volte aqui e escreva **"chave salva"**. Nunca cole a chave na conversa.
>
> **Antes de aceitar, saiba:**
> - O vídeo precisa estar **público** no YouTube. Não listado e privado não funcionam.
> - No plano gratuito, o Google pode usar o conteúdo enviado para melhorar os produtos dele. No plano pago, não usa.
> - O limite gratuito é de até 8 horas de vídeo do YouTube por dia, além de um limite de pedidos.
> - Trate a chave como senha. Se ela vazar, apague-a na mesma página e crie outra.

As telas do Google mudam. Se a pessoa se perder, peça que descreva o que vê, sem mostrar a chave, e consulte https://ai.google.dev/gemini-api/docs/api-key.

## Por que não usar a janela do chat

A ferramenta `request_credential` **não aceita** o cabeçalho `x-goog-api-key`, o único documentado pelo Gemini para esta análise. Não a chame para este host nem salve a chave como `Authorization: Bearer`.

A chave fica no cofre do ambiente e é acrescentada aos pedidos pela rede: você nunca a vê. Diga que ela vale para todas as sessões nesse ambiente. Se ele for compartilhado com outras pessoas, avise que as sessões delas também usarão a chave.

Quando a pessoa avisar que salvou, rode `gemini.py testar`. Se ainda disser `SEM CHAVE`, espere um minuto e tente mais uma vez. Persistindo, confira com ela host, cabeçalho e prefixo vazio.

**Se Network secrets não aparecer,** consulte a documentação do ambiente antes de orientar outro caminho. **Se a pessoa colar a chave na conversa,** não a use nem a repita: peça que a apague no Google e crie outra.

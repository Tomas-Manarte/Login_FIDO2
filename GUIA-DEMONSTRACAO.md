# Guia da demonstração

O que fazer em cada cenário, o que se deve ver e **porque acontece**.

Antes de começar: servidor a correr (`python manage.py runserver`), browser em **http://localhost:8000**, e duas contas preparadas (ver [README](README.md#primeira-utilização)):

| Conta | Passkey | Grupo Direção |
|---|---|---|
| Principal (ex.: `tmcm`) | sim | sim |
| Secundária (ex.: `colaborador`) | não | não |

---

## Como a decisão é tomada

Para abrir o documento confidencial, o pedido passa por estas verificações, **por esta ordem**. A primeira que falhar trava o acesso.

| # | Condição | Onde | Se falhar |
|---|---|---|---|
| 1 | Sessão iniciada e ativa | `@login_required` + `settings.py` | vai para o login |
| 2 | Mesmo IP do início de sessão | `middleware.py` | sessão terminada |
| 3 | Pertence ao grupo Direção | `politicas_acesso.py` | 403, "não pertence ao grupo Direção" |
| 4 | Dispositivo conforme | `politicas_acesso.py` | 403, "o dispositivo não cumpre os requisitos" |
| 5 | Tem passkey registada | `politicas_acesso.py` | 403, "a conta não tem passkey registada" |
| 6 | Passkey confirmada há 60 s ou menos | `@reauthentication_required` + `adapter.py` | pede a passkey |

O `avaliador.py` **avalia** cada condição (sim ou não); o `politicas_acesso.py` **aplica** a decisão (permite ou nega). Na arquitetura da NIST SP 800-207, correspondem ao motor de políticas (*Policy Engine*, PE) e ao ponto de aplicação de políticas (*Policy Enforcement Point*, PEP).

A lista de condições na página inicial mostra o mesmo, a cores: **verde** cumprida, **vermelho riscado** em falta, **cinzento** pedida só ao abrir o documento.

---

## C1. Início de sessão com passkey

**Fazer:** na página de login, clicar em **"Entrar com uma chave de segurança"** e confirmar com o PIN ou a biometria do Windows Hello.

**Ver:** entra na página inicial sem escrever palavra-passe.

**Porquê:** o browser assina um desafio do servidor com a chave privada guardada no dispositivo. A chave nunca sai do dispositivo e só funciona no site onde foi registada. O PIN prova que quem está ao computador é o dono (verificação do utilizador).

## C2. Palavra-passe numa conta com passkey

**Fazer:** terminar a sessão e entrar com nome de utilizador e **palavra-passe**.

**Ver:** a seguir, a app pede a passkey ("Autenticação de dois componentes").

**Porquê:** como a conta tem uma passkey registada, o django-allauth trata-a como segundo fator. Uma palavra-passe roubada, sozinha, não chega para entrar.

## C3. Abrir o documento: a passkey é pedida de novo

**Fazer:** na página inicial, clicar em **"Abrir documento confidencial"**.

**Ver:** a página "Confirmar acesso" explica que foi pedido o documento confidencial e pede a passkey. Depois de confirmar, aparece "Acesso autorizado" com o documento.

**Porquê:** na Confiança Zero, cada acesso a um recurso sensível é decidido no momento, não só no login. Mesmo que alguém roube o cookie da sessão, não abre o documento sem a passkey. Se o pedido da passkey for cancelado, o documento não abre.

## C4. A confirmação expira ao fim de 60 segundos

**Fazer:** depois do C3, voltar ao início e abrir o documento outra vez; repetir depois de passar mais de 1 minuto.

**Ver:** dentro dos 60 segundos abre sem pedir nada, e a lista mostra "Passkey confirmada (válida durante mais 0:xx)". Quando o contador chega a zero, a linha fica cinzenta e o documento volta a pedir a passkey.

**Porquê:** a confiança dada pela passkey tem prazo (`ACCOUNT_REAUTHENTICATION_TIMEOUT = 60`). Evita pedir a passkey a cada clique, sem deixar a confiança aberta indefinidamente.

## C5. Fim da sessão por inatividade

**Fazer:** ficar mais de 5 minutos sem tocar na página e depois clicar em qualquer coisa.

**Ver:** o contador da sessão chega a 0:00 e o clique seguinte leva à página de login.

**Porquê:** cada pedido renova a sessão (`SESSION_SAVE_EVERY_REQUEST = True`); sem pedidos durante 5 minutos (`SESSION_COOKIE_AGE = 300`), a sessão expira no servidor. A página não se recarrega sozinha, porque uma recarga contaria como atividade.

## C6. Mudança de IP durante a sessão (simulada)

**Fazer:** em "Demonstração", clicar em **"Simular acesso de outro IP"** (pode alterar-se o IP na caixa).

**Ver:** página de login com a mensagem "Sessão terminada: o endereço IP mudou."

**Porquê:** no primeiro pedido após o login, o `middleware.py` guarda o IP; em cada pedido seguinte compara-o. Um IP diferente pode indicar um cookie de sessão roubado e usado noutro sítio. O botão grava um IP falso na sessão (`203.0.113.7`, reservado para documentação), porque em casa o IP não muda.

## C7. Passkey usada noutra origem

**Fazer:** abrir **http://127.0.0.1:8000** e tentar entrar com a passkey. Abrir a consola do browser (F12).

**Ver:** nada acontece no ecrã; a consola mostra um erro de segurança (no Firefox, `DOMException: The operation is insecure`).

**Porquê:** a passkey está associada a `localhost`. Para o browser, `127.0.0.1` é outro site, por isso recusa usá-la antes de chamar o Windows Hello. É o mesmo mecanismo que torna as passkeys resistentes ao phishing: numa página falsa, com outro endereço, a credencial não funciona.

## C8. Dispositivo não conforme (simulado)

**Fazer:** clicar em **"Simular dispositivo não conforme"** e tentar abrir o documento.

**Ver:** a linha "Dispositivo conforme" fica vermelha e riscada; ao abrir, aparece "Acesso negado: o dispositivo não cumpre os requisitos de segurança.", **sem** pedir a passkey. "Repor dispositivo conforme" volta ao normal.

**Porquê:** a política do dispositivo é verificada antes da passkey. Não faz sentido pedir a identidade num dispositivo que já não cumpre as regras (por exemplo, sem antivírus ou desatualizado).

## C9. Utilizador fora do grupo autorizado

**Fazer:** entrar com a conta secundária e tentar abrir o documento.

**Ver:** "Pertencer ao grupo Direção" e "Ter uma passkey registada" a vermelho; ao abrir, aparece "Acesso negado: não pertence ao grupo Direção."

**Porquê:** menor privilégio: estar autenticado não basta, é preciso precisar do recurso. Esta conta entra só com palavra-passe (não tem passkey), mas não chega ao documento, porque é travada logo na verificação do grupo.

---

## Resumo

| Cenário | Controlo | Resultado esperado |
|---|---|---|
| C1 | Passkey no login | Entra sem palavra-passe |
| C2 | Passkey como segundo fator | Palavra-passe sozinha não chega |
| C3 | Reautenticação no recurso | Documento pede a passkey |
| C4 | Validade da reautenticação | 60 s sem pedir; depois volta a pedir |
| C5 | Inatividade | Login após 5 min parado |
| C6 | Contexto (IP) | Sessão terminada |
| C7 | Associação à origem | Passkey recusada pelo browser |
| C8 | Estado do dispositivo | 403 antes da passkey |
| C9 | Menor privilégio | 403 por falta de permissão |
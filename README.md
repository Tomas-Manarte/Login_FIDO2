# Login_FIDO2

Protótipo de demonstração do projeto de grupo da unidade curricular de Arquiteturas de Segurança e Modelos de Confiança Zero (ASMCZ), Mestrado em Cibersegurança e Resiliência, Iscte-Sintra, 2026/2027.

Aplicação web em Django que demonstra a articulação entre a autenticação FIDO2 (passkeys) e a verificação contínua da identidade numa arquitetura de Confiança Zero (Zero Trust).

Os cenários de demonstração, o comportamento esperado em cada um e a respetiva justificação encontram-se no [Guia da demonstração](GUIA-DEMONSTRACAO.md).

## Funcionalidades

- Início de sessão com passkey (Windows Hello, Touch ID ou telemóvel), sem palavra-passe.
- Exigência da passkey como segundo fator nas contas que a tenham registada; a palavra-passe, por si só, não é suficiente.
- Página inicial com a lista das condições de acesso ao documento confidencial (verde: cumprida; vermelho e riscado: não cumprida).
- Reautenticação com passkey antes da abertura do documento, válida durante 60 segundos.
- Acesso ao documento restrito ao grupo Direção (menor privilégio) e a contas com passkey registada.
- Fim da sessão por inatividade, ao fim de 5 minutos.
- Fim da sessão quando o endereço IP se altera (simulado).
- Recusa do acesso ao documento quando o dispositivo não está conforme (simulado).
- Temporizadores da sessão e da validade da reautenticação.

## Estrutura

```
Login_FIDO2/
├── config/
│   ├── settings.py              configuração e políticas globais (passkeys, tempos, middleware)
│   └── urls.py                  endereços principais (django-allauth e aplicação demo)
├── demo/
│   ├── adapter.py               restringe a reautenticação à passkey
│   ├── avaliador.py             avalia as condições de acesso
│   ├── politicas_acesso.py      aplica as políticas: permite ou nega o acesso
│   ├── middleware.py            verifica o endereço IP em todos os pedidos
│   ├── views.py                 recursos: página inicial e documento confidencial
│   ├── simulacao.py             simulação da alteração do IP e do dispositivo não conforme
│   ├── urls.py                  endereços da aplicação
│   ├── ficheiros/               documento confidencial (fora das pastas públicas)
│   ├── static/demo/             temporizadores (contadores.js)
│   └── templates/demo/          páginas da aplicação (home.html, documento.html)
├── templates/account/           página "Confirmar acesso" (substitui a do django-allauth)
├── .env                         chave secreta (não incluída no repositório)
├── requirements.txt
└── manage.py
```

## Requisitos

- Git
- Python 3.12 ou superior (testado com Python 3.14.7)
- Django 6.1
- django-allauth 65.23.1 (com o módulo `mfa`)
- python-dotenv
- Navegador com suporte de WebAuthn (Chrome, Edge ou Firefox)
- Autenticador FIDO2: Windows Hello (Windows), Touch ID (macOS), telemóvel ou chave de segurança

## Instalação

1. Clonar o repositório (procedimento comum a todos os sistemas):

```
git clone https://github.com/Tomas-Manarte/Login_FIDO2.git
cd Login_FIDO2
```

2. Criar e ativar o ambiente virtual e instalar as dependências.

**Windows** (PowerShell):

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Caso o PowerShell bloqueie a ativação do ambiente virtual, executar previamente:

```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**macOS e Linux** (Terminal):

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Com o ambiente virtual ativo, os comandos seguintes são idênticos em todos os sistemas.

## Configuração

Os comandos desta secção devem ser executados com o ambiente virtual ativo (indicado por `(.venv)` no início da linha de comandos).

1. Gerar uma chave secreta (o comando apresenta uma sequência aleatória de caracteres):

```
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

2. Criar o ficheiro `.env` na raiz do projeto (no mesmo nível do `manage.py`), com a chave gerada entre aspas simples:

```
DJANGO_SECRET_KEY='chave_gerada'
```

Cada instalação deve usar uma chave própria. A chave não deve ser partilhada nem incluída no repositório.

3. Criar a base de dados:

```
python manage.py migrate
```

## Execução

```
python manage.py runserver
```

Aceder a http://localhost:8000. Deve usar-se `localhost` e não `127.0.0.1`, porque a passkey fica associada ao domínio em que foi registada.

Para terminar o servidor, premir `Ctrl+C` no terminal.

Em utilizações posteriores, basta ativar o ambiente virtual na pasta do projeto e iniciar o servidor:

```
.\.venv\Scripts\Activate.ps1      # Windows
source .venv/bin/activate         # macOS e Linux
python manage.py runserver
```

## Endereços

Os endereços são relativos a `http://localhost:8000`.

| Endereço | Função |
|---|---|
| `/` | Página inicial: condições de acesso, temporizadores e simulações |
| `/accounts/login/` | Início de sessão (passkey ou palavra-passe) |
| `/accounts/signup/` | Criação de conta |
| `/accounts/logout/` | Fim de sessão |
| `/accounts/email/` | Gestão e confirmação do endereço de email |
| `/accounts/password/change/` | Alteração da palavra-passe |
| `/accounts/2fa/` | Chaves de segurança: registo e gestão de passkeys |
| `/documento/` | Documento confidencial (aplica todas as políticas e exige reautenticação) |
| `/documento/ficheiro/` | Ficheiro PDF do documento, apresentado na página anterior |
| `/simular-ip/` | Simulação de um pedido proveniente de outro endereço IP |
| `/simular-dispositivo/` | Alternância do estado do dispositivo entre conforme e não conforme |

Os endereços de simulação aceitam apenas pedidos POST, enviados a partir dos botões da página inicial. A página de administração do Django (`/admin/`) encontra-se desativada.

## Primeira utilização

1. Em "Inscrever-se", criar uma conta com endereço de email.
2. Confirmar o endereço de email através da ligação apresentada no terminal do servidor (o envio de emails está configurado para a consola). A passkey só pode ser registada depois desta confirmação.
3. Em "Chaves de segurança", registar uma passkey. No Windows, a passkey é guardada no Windows Hello e fica associada ao dispositivo; no macOS, é guardada nas Palavras-passe do iCloud (Touch ID) e sincronizada entre os dispositivos Apple. Se um gestor de palavras-passe (por exemplo, o Bitwarden) intercetar o registo, selecionar a opção do próprio dispositivo.
4. Associar a conta ao grupo Direção. Como a base de dados não é incluída no repositório, este passo deve ser repetido em cada instalação. Num segundo terminal, com o ambiente virtual ativo (o servidor pode continuar em execução no primeiro):

```
python manage.py shell
```

```python
from django.contrib.auth.models import Group, User
grupo, _ = Group.objects.get_or_create(name="Direção")
User.objects.get(username="nome_da_conta").groups.add(grupo)
exit()
```

Para demonstrar o princípio do menor privilégio, criar uma segunda conta, sem passkey e fora do grupo Direção.

## Parâmetros das políticas

| Parâmetro | Ficheiro | Valor |
|---|---|---|
| `MFA_SUPPORTED_TYPES` | `config/settings.py` | `["webauthn"]`: apenas passkeys, sem códigos temporários |
| `MFA_WEBAUTHN_USER_VERIFICATION` | `config/settings.py` | `"required"`: exige PIN ou biometria |
| `ACCOUNT_REAUTHENTICATION_TIMEOUT` | `config/settings.py` | `60`: validade da reautenticação, em segundos |
| `SESSION_COOKIE_AGE` | `config/settings.py` | `300`: tempo máximo de inatividade, em segundos |
| `GRUPO_AUTORIZADO` | `demo/avaliador.py` | `"Direção"` |

## Segurança

- O ficheiro `.env` e a base de dados `db.sqlite3` não são incluídos no repositório (ver `.gitignore`).
- O servidor de desenvolvimento do Django e a definição `DEBUG = True` destinam-se exclusivamente a testes locais e não devem ser usados em produção.
- A alteração do endereço IP e o estado do dispositivo são simulados, para efeitos de demonstração.
- A página de administração do Django (`/admin/`) está desativada, porque o respetivo início de sessão usa apenas palavra-passe.

## Limitações

- O contexto (endereço IP e dispositivo) é avaliado durante a sessão, mas não no início de sessão.
- A passkey protege a credencial, mas não protege contra um dispositivo comprometido.
- Depois de apresentado, o documento pode ser guardado a partir do visualizador do navegador.
- O `avaliador.py` recorre a funções internas do django-allauth 65.23.1, que podem ser alteradas em versões futuras.

## Estado

Protótipo concluído para a demonstração do projeto.

## Autores

Maura Soares, Miguel Gato e Tomás Manarte, Iscte-Sintra.

## Documentação

Django 6.1
- [Tutorial, parte 1: projeto e aplicação](https://docs.djangoproject.com/en/6.1/intro/tutorial01/)
- [Tutorial, parte 3: vistas e templates](https://docs.djangoproject.com/en/6.1/intro/tutorial03/)
- [Definições: SECRET_KEY](https://docs.djangoproject.com/en/6.1/ref/settings/#secret-key)
- [Sessões](https://docs.djangoproject.com/en/6.1/topics/http/sessions/)
- [Middleware](https://docs.djangoproject.com/en/6.1/topics/http/middleware/)
- [Autenticação: utilizadores e grupos](https://docs.djangoproject.com/en/6.1/topics/auth/default/)
- [Ficheiros estáticos](https://docs.djangoproject.com/en/6.1/howto/static-files/)
- [Proteção contra clickjacking](https://docs.djangoproject.com/en/6.1/ref/clickjacking/)

django-allauth
- [Quickstart](https://docs.allauth.org/en/latest/installation/quickstart.html)
- [MFA: introdução](https://docs.allauth.org/en/latest/mfa/introduction.html)
- [MFA: WebAuthn](https://docs.allauth.org/en/latest/mfa/webauthn.html)
- [MFA: configuração](https://docs.allauth.org/en/latest/mfa/configuration.html)
- [Contas: configuração (reautenticação)](https://docs.allauth.org/en/latest/account/configuration.html)
- [Personalização de templates](https://docs.allauth.org/en/latest/common/templates.html)

Outras
- [python-dotenv](https://pypi.org/project/python-dotenv/)
- [NIST SP 800-207: Zero Trust Architecture](https://doi.org/10.6028/NIST.SP.800-207)
- [NIST SP 800-63B-4: Authentication and Authenticator Management](https://doi.org/10.6028/NIST.SP.800-63B-4)
- [W3C Web Authentication Level 3](https://www.w3.org/TR/webauthn-3/)
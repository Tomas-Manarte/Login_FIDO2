# Login_FIDO2

Protótipo de demonstração do projeto de grupo da unidade curricular de Arquiteturas de Segurança e Modelos de Confiança Zero (ASMCZ), Mestrado em Cibersegurança e Resiliência, Iscte-Sintra, 2026/2027.

Aplicação web em Django que demonstra a articulação entre a autenticação FIDO2 (passkeys) e a verificação contínua da identidade numa arquitetura de Confiança Zero (Zero Trust).

O que mostra cada cenário, está no [Guia da demonstração](GUIA-DEMONSTRACAO.md).

## Funcionalidades

- Início de sessão com passkey (Windows Hello ou telemóvel), sem palavra-passe.
- Numa conta com passkey, a palavra-passe sozinha não chega: a passkey é pedida como segundo fator.
- Página inicial com a lista de condições de acesso ao documento confidencial (verde: cumprida; vermelho riscado: em falta).
- Nova verificação com passkey antes de abrir o documento, válida durante 60 segundos.
- Acesso ao documento só para o grupo Direção (menor privilégio) e só para contas com passkey registada.
- Fim da sessão por inatividade (5 minutos).
- Fim da sessão quando o endereço IP muda (simulado).
- Recusa do acesso ao documento quando o dispositivo não está conforme (simulado).
- Temporizadores da sessão e da validade da passkey.

## Estrutura

```
Login_FIDO2/
├── config/
│   ├── settings.py              configuração e políticas globais (passkeys, tempos, middleware)
│   └── urls.py                  endereços principais (allauth e app demo)
├── demo/
│   ├── adapter.py               aceita só a passkey na reautenticação
│   ├── avaliador.py             avalia as condições de acesso
│   ├── politicas_acesso.py      aplica as políticas: permite ou nega o acesso
│   ├── middleware.py            verifica o endereço IP em todos os pedidos
│   ├── views.py                 recursos: página inicial e documento confidencial
│   ├── simulacao.py             simulação da mudança de IP e do dispositivo não conforme
│   ├── urls.py                  endereços da app
│   ├── ficheiros/               documento confidencial (fora das pastas públicas)
│   ├── static/demo/             temporizadores (contadores.js)
│   └── templates/demo/          páginas da app (home.html, documento.html)
├── templates/account/           página "Confirmar acesso" (substitui a do django-allauth)
├── .env                         chave secreta (não vai para o repositório)
├── requirements.txt
└── manage.py
```

## Requisitos

- Python 3.12 ou superior (testado com Python 3.14.7)
- Django 6.1
- django-allauth 65.23.1 (com o módulo `mfa`)
- python-dotenv
- Browser com suporte de WebAuthn (Chrome, Edge ou Firefox)
- Autenticador FIDO2: Windows Hello, telemóvel ou chave de segurança

## Instalação

```
git clone https://github.com/Tomas-Manarte/Login_FIDO2.git
cd Login_FIDO2
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente virtual, executar antes:

```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Configuração

1. Gerar uma chave secreta:

```
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

2. Criar um ficheiro `.env` na raiz do projeto, com a chave entre aspas simples:

```
DJANGO_SECRET_KEY='chave_gerada'
```

3. Criar a base de dados:

```
python manage.py migrate
```

## Execução

```
python manage.py runserver
```

Abrir http://localhost:8000. Usar `localhost` e não `127.0.0.1`, porque a passkey fica associada ao domínio onde foi registada.

## Primeira utilização

1. Em "Inscrever-se", criar uma conta com email.
2. Confirmar o email com o link que aparece no terminal do servidor (os emails são escritos na consola).
3. Em "Chaves de segurança", adicionar uma passkey. Se um gestor de palavras-passe (por exemplo, o Bitwarden) intercetar o registo, escolher a opção do próprio dispositivo para usar o Windows Hello.
4. Juntar a conta ao grupo Direção. A base de dados não vai para o repositório, por isso este passo repete-se em cada instalação:

```
python manage.py shell
```

```python
from django.contrib.auth.models import Group, User
grupo, _ = Group.objects.get_or_create(name="Direção")
User.objects.get(username="nome_da_conta").groups.add(grupo)
exit()
```

Para demonstrar o menor privilégio, criar uma segunda conta sem passkey e fora do grupo.

## Parâmetros das políticas

| Parâmetro | Ficheiro | Valor |
|---|---|---|
| `MFA_SUPPORTED_TYPES` | `config/settings.py` | `["webauthn"]`: só passkeys, sem códigos temporários |
| `MFA_WEBAUTHN_USER_VERIFICATION` | `config/settings.py` | `"required"`: pede o PIN ou a biometria |
| `ACCOUNT_REAUTHENTICATION_TIMEOUT` | `config/settings.py` | `60` segundos de validade da passkey |
| `SESSION_COOKIE_AGE` | `config/settings.py` | `300` segundos sem atividade |
| `GRUPO_AUTORIZADO` | `demo/avaliador.py` | `"Direção"` |

## Segurança

- O ficheiro `.env` e a base de dados `db.sqlite3` não são enviados para o repositório (ver `.gitignore`).
- O servidor de desenvolvimento do Django e a definição `DEBUG = True` destinam-se apenas a testes locais e não devem ser usados em produção.
- A mudança de endereço IP e o estado do dispositivo são simulados, para efeitos de demonstração.
- A página de administração do Django (`/admin/`) está desativada, porque o início de sessão nessa página usa apenas palavra-passe.

## Limitações

- O contexto (endereço IP e dispositivo) é avaliado durante a sessão, mas não no início de sessão.
- A passkey protege a credencial, mas não protege contra um dispositivo já comprometido.
- Depois de aberto, o documento pode ser guardado a partir do visualizador do browser.
- O `avaliador.py` usa funções internas do django-allauth 65.23.1, que podem mudar noutras versões.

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
- [Personalizar templates](https://docs.allauth.org/en/latest/common/templates.html)

Outras
- [python-dotenv](https://pypi.org/project/python-dotenv/)
- [NIST SP 800-207: Zero Trust Architecture](https://doi.org/10.6028/NIST.SP.800-207)
- [NIST SP 800-63B-4: Authentication and Authenticator Management](https://doi.org/10.6028/NIST.SP.800-63B-4)
- [W3C Web Authentication Level 3](https://www.w3.org/TR/webauthn-3/)
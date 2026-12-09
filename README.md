# Login_FIDO2

Protótipo de demonstração do projeto de grupo da unidade curricular de Arquiteturas de Segurança e Modelos de Confiança Zero (ASMCZ), Mestrado em Cibersegurança e Resiliência, Iscte-Sintra, 2026/2027.

Aplicação web em Django que demonstra a articulação entre a autenticação FIDO2 (passkeys) e a verificação contínua da identidade numa arquitetura de Confiança Zero (Zero Trust).

## Funcionalidades

- Início de sessão com passkey (Windows Hello ou telemóvel), sem palavra-passe.
- Página inicial com acesso a um documento confidencial.
- Nova verificação com passkey antes do descarregamento, se a última autenticação deixou de ser válida.
- Fim da sessão por inatividade.
- Fim da sessão quando o endereço IP muda (simulado).
- Recusa do descarregamento quando o dispositivo não está conforme (simulado).

## Requisitos

- Python 3.11 ou superior (testado com Python 3.14.7)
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

## Segurança

- O ficheiro `.env` e a base de dados `db.sqlite3` não são enviados para o repositório (ver `.gitignore`).
- O servidor de desenvolvimento do Django e a definição `DEBUG = True` destinam-se apenas a testes locais e não devem ser usados em produção.
- A mudança de endereço IP e o estado do dispositivo são simulados, para efeitos de demonstração.

## Estado

Em desenvolvimento.

## Autores

Maura Soares, Miguel Gato e Tomás Manarte, Iscte-Sintra.

## Documentação

Django 6.1
- [Tutorial, parte 1: projeto e aplicação](https://docs.djangoproject.com/en/6.1/intro/tutorial01/)
- [Tutorial, parte 3: vistas e templates](https://docs.djangoproject.com/en/6.1/intro/tutorial03/)
- [Definições: SECRET_KEY](https://docs.djangoproject.com/en/6.1/ref/settings/#secret-key)
- [Sessões](https://docs.djangoproject.com/en/6.1/topics/http/sessions/)
- [Middleware](https://docs.djangoproject.com/en/6.1/topics/http/middleware/)

django-allauth
- [Quickstart](https://docs.allauth.org/en/latest/installation/quickstart.html)
- [MFA: introdução](https://docs.allauth.org/en/latest/mfa/introduction.html)
- [MFA: WebAuthn](https://docs.allauth.org/en/latest/mfa/webauthn.html)
- [MFA: configuração](https://docs.allauth.org/en/latest/mfa/configuration.html)
- [Contas: configuração (reautenticação)](https://docs.allauth.org/en/latest/account/configuration.html)

Outras
- [python-dotenv](https://pypi.org/project/python-dotenv/)
- [NIST SP 800-207: Zero Trust Architecture](https://doi.org/10.6028/NIST.SP.800-207)
- [W3C Web Authentication Level 3](https://www.w3.org/TR/webauthn-3/)
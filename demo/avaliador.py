"""
Avaliador das condições de acesso ao documento confidencial.

Cada função responde a uma pergunta (verdadeiro ou falso) ou calcula um tempo.
As políticas (politicas_acesso.py) usam estas respostas para decidir,
e a página inicial mostra-as na lista de condições e nos temporizadores.
"""
import time

from django.conf import settings
# funções internas do django-allauth 65.23.1: podem mudar noutras versões
from allauth.account.internal.flows.login import get_authentication_records
from allauth.account.internal.flows.reauthentication import did_recently_reauthenticate
from allauth.mfa.models import Authenticator

GRUPO_AUTORIZADO = "Direção"


def pertence_grupo_autorizado(user):
    """ o utilizador pertence ao grupo autorizado? """
    return user.groups.filter(name=GRUPO_AUTORIZADO).exists()


def dispositivo_conforme(request):
    """ o dispositivo cumpre as regras de segurança? (simulado na sessão) """
    return not request.session.get("dispositivo_nao_conforme", False)


def tem_passkey_registada(user):
    """ a conta tem pelo menos uma passkey registada? """
    return Authenticator.objects.filter(user=user, type=Authenticator.Type.WEBAUTHN).exists()


def passkey_confirmada_recentemente(request):
    """ a passkey foi confirmada há 60 segundos ou menos? """
    return did_recently_reauthenticate(request)


def segundos_restantes_passkey(request):
    """ segundos até a confirmação com passkey deixar de valer (0 se já não vale) """
    registos = get_authentication_records(request, request.user)
    reautenticacoes = [registo for registo in registos if registo.get("reauthenticated")]
    if not reautenticacoes:
        return 0
    passados = time.time() - reautenticacoes[-1]["at"]
    return max(0, int(settings.ACCOUNT_REAUTHENTICATION_TIMEOUT - passados))


def avaliar_condicoes(request):
    """ avalia todas as condições e tempos, para mostrar na página inicial """
    return {
        "grupo_autorizado": pertence_grupo_autorizado(request.user),
        "dispositivo_conforme": dispositivo_conforme(request),
        "passkey_registada": tem_passkey_registada(request.user),
        "passkey_confirmada": passkey_confirmada_recentemente(request),
        # cada pedido renova a sessão, por isso ao abrir a página faltam sempre os 5 minutos inteiros
        "segundos_sessao": settings.SESSION_COOKIE_AGE,
        "segundos_passkey": segundos_restantes_passkey(request),
    }
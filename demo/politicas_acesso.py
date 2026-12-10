"""
Políticas de acesso aos recursos (decoradores aplicados às views).

Cada política pede ao avaliador (avaliador.py) o estado de uma condição.
Se a condição falhar, o acesso é negado (erro 403) e a página inicial mostra o motivo.
"""
from functools import wraps

from django.contrib import messages
from django.shortcuts import render

from . import avaliador


def negar_acesso(request, motivo):
    """ mostra a página inicial com o motivo da recusa (erro 403) """
    messages.error(request, f"Acesso negado: {motivo}")
    condicoes = avaliador.avaliar_condicoes(request)
    return render(request, "demo/home.html", {"condicoes": condicoes}, status=403)


def exige_grupo_autorizado(view):
    """ menor privilégio: só o grupo autorizado acede ao recurso """
    @wraps(view)
    def verifica_grupo(request, *args, **kwargs):
        if not avaliador.pertence_grupo_autorizado(request.user):
            return negar_acesso(request, f"não pertence ao grupo {avaliador.GRUPO_AUTORIZADO}.")
        return view(request, *args, **kwargs)
    return verifica_grupo


def exige_dispositivo_conforme(view):
    """ só dispositivos conformes acedem ao recurso """
    @wraps(view)
    def verifica_dispositivo(request, *args, **kwargs):
        if not avaliador.dispositivo_conforme(request):
            return negar_acesso(request, "o dispositivo não cumpre os requisitos de segurança.")
        return view(request, *args, **kwargs)
    return verifica_dispositivo


def exige_passkey_registada(view):
    """ só contas com passkey registada acedem ao recurso """
    @wraps(view)
    def verifica_passkey(request, *args, **kwargs):
        if not avaliador.tem_passkey_registada(request.user):
            return negar_acesso(request, "a conta não tem passkey registada (ver Chaves de segurança).")
        return view(request, *args, **kwargs)
    return verifica_passkey
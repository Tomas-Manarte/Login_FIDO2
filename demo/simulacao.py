"""
Tools para demostração
Simula possiveis ataques para mostrar as politicas de segurança implementadas.
"""
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import redirect

@login_required # type: ignore
@require_POST
def simula_ip(request):
    """ simula um pedido vindo de um outro IP """
    # IP simulado: pode ser alterado com o botão da página inicial
    ip_simulado = request.POST.get("ip_simulado")
    if ip_simulado:
        request.session["ip_simulado"] = ip_simulado
    return redirect("home")

@login_required
@require_POST
def simula_dispositivo(request):
    """ alterna o estado simulado do dispositivo: conforme / não conforme """
    estado = request.session.get("dispositivo_nao_conforme", False)
    request.session["dispositivo_nao_conforme"] = not estado
    return redirect("home")
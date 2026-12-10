from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect

from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect


class VerificaIPMiddleware:
    """Termina a sessão se  IP mudar depois do login."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            # IP do pedido (na demonstração pode ser simulado com o botão da página inicial)
            ip_atual = request.session.get("ip_simulado") or request.META.get("REMOTE_ADDR")
            ip_login = request.session.get("ip_login")

            if ip_login is None:
                # Primeiro pedido depois do login: guarda o IP
                request.session["ip_login"] = ip_atual
            elif ip_atual != ip_login:
                # O IP mudou: termina a sessão e pede novo login
                logout(request)
                messages.warning(request, "Sessão terminada: o endereço IP mudou.")
                return redirect("account_login")

        return self.get_response(request)
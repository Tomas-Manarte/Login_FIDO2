from functools import wraps

from django.conf import settings
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, HttpResponseForbidden
from allauth.account.decorators import reauthentication_required, wraps

# Create your views here.

# o doc fica fora das pastas publicas : só é entregue pela app
DOCUMENTO = settings.BASE_DIR / "demo" / "ficheiros" / "documento-confidencial.pdf"

# ----- politicas ---.
def dispositivo_conforme(view):
    """ só dispositivos conformes acedem ao recurso"""
    @wraps(view)
    def verifica_conformidade_dispositivo(request, *args, **kwargs):
        if request.session.get("dispositivo_nao_conforme"):
            return HttpResponseForbidden(
                "<h1>Acesso negado</h1>" 
                "<p>O dispositivo não cumpre os requisitos de segurança.</p>"
                  "<p><a href='/'>Voltar</a></p>")
        return view(request, *args, **kwargs)
    return verifica_conformidade_dispositivo
        

# ----- protecao de acesso a recursos (ACL) -----
@login_required
def home(request):
    """ pág. inicial: só com sessão iniciada """
    return render(request, "demo/home.html")


@login_required # type: ignore
@dispositivo_conforme
@reauthentication_required
def download(request):
    """ entrega do ficheiro confidencial """
    return FileResponse(open(DOCUMENTO, "rb"), as_attachment=True, filename="documento-confidencial.pdf")


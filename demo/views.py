from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.shortcuts import render
from allauth.account.decorators import reauthentication_required

from . import avaliador
from .politicas_acesso import (
    exige_dispositivo_conforme,
    exige_grupo_autorizado,
    exige_passkey_registada,
)

# Create your views here.

# o doc fica fora das pastas publicas : só é entregue pela app
DOCUMENTO = settings.BASE_DIR / "demo" / "ficheiros" / "documento-confidencial.pdf"




# o doc fica fora das pastas publicas : só é entregue pela app
DOCUMENTO = settings.BASE_DIR / "demo" / "ficheiros" / "documento-confidencial.pdf"


@login_required
def home(request):
    """ página inicial: só com sessão iniciada; mostra as condições de acesso """
    condicoes = avaliador.avaliar_condicoes(request)
    return render(request, "demo/home.html", {"condicoes": condicoes})


# ----- documento confidencial -----
# ordem das verificações: sessão → grupo → dispositivo → passkey registada → passkey nos últimos 60 s

@login_required # type: ignore
@exige_grupo_autorizado
@exige_dispositivo_conforme
@exige_passkey_registada
@reauthentication_required
def pagina_documento(request):
    """ página "Acesso autorizado": mostra o documento confidencial e os tempos """
    condicoes = avaliador.avaliar_condicoes(request)
    return render(request, "demo/documento.html", {"condicoes": condicoes})


@xframe_options_sameorigin  # permite mostrar o PDF numa moldura, mas só dentro deste site
@login_required # type: ignore
@exige_grupo_autorizado
@exige_dispositivo_conforme
@exige_passkey_registada
@reauthentication_required
def ficheiro_documento(request):
    """ entrega o PDF para ser mostrado no browser (sem descarregar) """
    return FileResponse(open(DOCUMENTO, "rb"), as_attachment=False, filename="documento-confidencial.pdf")
from django.conf import settings
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import FileResponse

from allauth.account.decorators import reauthentication_required

# Create your views here.

# o doc fica fora das pastas publicas : só é entregue pela app
DOCUMENTO = settings.BASE_DIR / "demo" / "ficheiros" / "documento-confidencial.pdf"

# ----- protecao de acesso a recursos (ACL) -----
@login_required
def home(request):
    """ pág. inicial: só com sessão iniciada """
    return render(request, "demo/home.html")


@login_required # type: ignore
@reauthentication_required
def download(request):
    """ entrega do ficheiro confidencial """
    return FileResponse(open(DOCUMENTO, "rb"), as_attachment=True, filename="documento-confidencial.pdf")


"""
Adaptador de contas do django-allauth para o protótipo Login_FIDO2.

------
Por omissão, a página de reautenticação ("Confirmar acesso") pede a
palavra-passe e oferece a passkey apenas como alternativa. Assim, um
atacante que tivesse obtido a palavra-passe por phishing conseguiria
concluir a reautenticação sem a passkey. Numa ACZ, 
o desafio adicional (step-up) antes de um recurso sensível deve
usar um método resistente a phishing.

Funcionamento do django-allauth (versão 65.23.1)
------------------------------------------------
O método DefaultAccountAdapter.get_reauthentication_methods devolve uma
lista de dicionários {"id", "description", "url"}, por esta ordem:
    1. "reauthenticate"              palavra-passe
    2. "mfa_reauthenticate"          app autenticadora ou códigos
    3. "mfa_reauthenticate:webauthn" chave de segurança (passkey)
O primeiro método da lista é o usado por omissão pelo decorador
@reauthentication_required.

Alteração
---------
Mantém-se apenas o método WebAuthn, para que a reautenticação seja
feita sempre com a passkey.
"""
from allauth.account.adapter import DefaultAccountAdapter


class AdaptadorConta(DefaultAccountAdapter):
    """Altera o comportamento do django-allauth neste projeto."""

    def get_reauthentication_methods(self, user):
        """Na reautenticação, aceita só a passkey (resistente a phishing)."""
        metodos = super().get_reauthentication_methods(user)
        so_passkey = [m for m in metodos if m["id"] == "mfa_reauthenticate:webauthn"]
        # Se o utilizador ainda não tiver passkey, mantém os métodos originais
        return so_passkey or metodos

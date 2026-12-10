// Contagens decrescentes da sessão e da confirmação com passkey.
// O servidor só verifica os tempos no pedido seguinte.
// A página não se recarrega sozinha: uma recarga contaria como atividade e renovava a sessão.

function contagemDecrescente(id, aoTerminar) {
  const elemento = document.getElementById(id);
  if (!elemento) return;
  let segundos = Number(elemento.dataset.segundos);
  function mostrar() {
    const minutos = Math.floor(segundos / 60);
    const resto = String(segundos % 60).padStart(2, "0");
    elemento.textContent = `${minutos}:${resto}`;
    if (segundos <= 0) {
      aoTerminar();
      return;
    }
    segundos -= 1;
    setTimeout(mostrar, 1000);
  }
  mostrar();
}

contagemDecrescente("tempo-sessao", function () {
  document.getElementById("tempo-sessao").textContent = "0:00 (sessão expirada: a próxima ação leva ao login)";
});

contagemDecrescente("tempo-passkey", function () {
  const linha = document.getElementById("linha-passkey");
  linha.className = "pendente";
    linha.textContent = "… Confirmação expirada: a passkey volta a ser pedida ao abrir o documento";
});
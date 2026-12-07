"""
Supermercado Online - Janela principal (integração das duas abas).

Utilização:
    python3 main.py                 -> usa o ficheiro "produtos.txt"
    python3 main.py outro.txt       -> usa outro ficheiro com o mesmo formato
"""

import sys
import tkinter as tk
from tkinter import messagebox, ttk

import ficheiros_e_catalogo as fc
from aba_catalogo import AbaCatalogo
from aba_carrinho import AbaCarrinho

FICHEIRO_POR_OMISSAO = "produtos.txt"
CABECALHO_POR_OMISSAO = "codigo\tnome\tcategoria\tpreco\tstock"


def carregar_catalogo(nome_ficheiro):
    """
    Chama carregar_produtos e devolve sempre (ok, produtos_ou_erro, cabecalho).
    Aceita as duas versões da função: (ok, produtos, cabecalho) ou (produtos, cabecalho).
    """
    try:
        resultado = fc.carregar_produtos(nome_ficheiro)
    except Exception as erro:  # proteção extra: nunca mostrar traceback ao utilizador
        return False, f"Erro inesperado ao ler '{nome_ficheiro}': {erro}", ""

    if isinstance(resultado, tuple) and len(resultado) == 3:
        ok, dados, cabecalho = resultado
        if not ok:
            return False, dados, ""
        return True, dados, cabecalho or CABECALHO_POR_OMISSAO

    produtos, cabecalho = resultado
    if not produtos:
        return False, f"Não foi possível carregar produtos de '{nome_ficheiro}'.", ""
    return True, produtos, cabecalho or CABECALHO_POR_OMISSAO


class AplicacaoSupermercado:
    """Janela principal com um ttk.Notebook que junta a Aba Catálogo e a Aba Carrinho."""

    def __init__(self, root, produtos, cabecalho, nome_ficheiro):
        self.root = root
        self.produtos = produtos
        self.cabecalho = cabecalho
        self.nome_ficheiro = nome_ficheiro
        self.carrinho = {}
        self.alteracoes_por_guardar = False

        self.root.geometry("1050x620")
        self.root.minsize(900, 500)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)

        self.aba_catalogo = AbaCatalogo(
            self.notebook,
            produtos=self.produtos,
            carrinho=self.carrinho,
            nome_ficheiro=self.nome_ficheiro,
            cabecalho=self.cabecalho,
            on_carrinho_mudou=self.on_carrinho_mudou,
            on_guardar_stock=self.on_guardar_stock,
        )
        self.aba_carrinho = AbaCarrinho(
            self.notebook,
            self.produtos,
            self.carrinho,
            on_compra_concluida=self.on_compra_concluida,
            on_carrinho_mudou=self.on_carrinho_mudou,
        )

        self.notebook.add(self.aba_catalogo, text="Catálogo")
        self.notebook.add(self.aba_carrinho, text="Carrinho (0)")

        # Atalho de teclado para guardar o stock (Ctrl+S)
        self.root.bind("<Control-s>", lambda _e: self.aba_catalogo.acao_guardar_stock())

        # Perguntar se quer guardar antes de fechar a janela
        self.root.protocol("WM_DELETE_WINDOW", self.ao_fechar)

        self.atualizar_titulos()

    # ------------------------------------------------------------------
    # Atualização de títulos
    # ------------------------------------------------------------------
    def atualizar_titulos(self):
        """Mostra o ficheiro em uso, um '*' se houver alterações e as unidades no carrinho."""
        marca = " *" if self.alteracoes_por_guardar else ""
        self.root.title(f"Supermercado Online - {self.nome_ficheiro}{marca}")

        total_unidades = sum(self.carrinho.values())
        self.notebook.tab(self.aba_carrinho, text=f"Carrinho ({total_unidades})")

    # ------------------------------------------------------------------
    # Callbacks usados pelas abas
    # ------------------------------------------------------------------
    def on_carrinho_mudou(self):
        """Chamado sempre que o carrinho é alterado (em qualquer uma das abas)."""
        self.aba_carrinho.atualizar()
        self.atualizar_titulos()

    def on_compra_concluida(self):
        """Chamado depois de pagar: o stock mudou e o carrinho foi esvaziado."""
        self.alteracoes_por_guardar = True
        self.aba_catalogo.atualizar()
        self.aba_carrinho.atualizar()
        self.atualizar_titulos()

    def on_guardar_stock(self, caminho=None):
        """
        Grava o stock no ficheiro indicado (ou no ficheiro atual).
        Devolve (True, mensagem) ou (False, mensagem); a Aba Catálogo mostra a mensagem.
        """
        destino = caminho or self.nome_ficheiro
        try:
            resultado = fc.guardar_produtos(destino, self.produtos, self.cabecalho)
        except Exception as erro:
            return False, f"Erro inesperado ao guardar '{destino}': {erro}"

        if isinstance(resultado, tuple):
            sucesso, mensagem = resultado
        else:
            sucesso = bool(resultado)
            mensagem = (
                f"Stock guardado com sucesso em '{destino}'."
                if sucesso
                else f"Erro ao guardar o ficheiro '{destino}'."
            )

        if sucesso:
            self.nome_ficheiro = destino
            self.alteracoes_por_guardar = False
            self.atualizar_titulos()

        return sucesso, mensagem

    # ------------------------------------------------------------------
    # Fecho da janela
    # ------------------------------------------------------------------
    def ao_fechar(self):
        """Antes de sair, pergunta se quer guardar o stock e avisa se o carrinho não foi pago."""
        if self.carrinho:
            sair = messagebox.askyesno(
                "Carrinho por pagar",
                "Ainda tens artigos no carrinho que não foram pagos.\n"
                "Queres mesmo sair?",
                parent=self.root,
            )
            if not sair:
                return

        if self.alteracoes_por_guardar:
            resposta = messagebox.askyesnocancel(
                "Alterações por guardar",
                "Existem alterações de stock por guardar.\n"
                "Queres guardar antes de sair?",
                parent=self.root,
            )
            if resposta is None:  # Cancelar
                return
            if resposta:  # Sim
                sucesso, mensagem = self.on_guardar_stock()
                if not sucesso:
                    messagebox.showerror("Erro ao guardar", mensagem, parent=self.root)
                    return

        self.root.destroy()


def main():
    nome_ficheiro = sys.argv[1] if len(sys.argv) > 1 else FICHEIRO_POR_OMISSAO

    root = tk.Tk()
    root.withdraw()  # esconder a janela até os produtos estarem carregados

    ok, dados, cabecalho = carregar_catalogo(nome_ficheiro)
    if not ok:
        messagebox.showerror(
            "Erro ao abrir o ficheiro de produtos",
            f"{dados}\n\nUtilização: python3 main.py [ficheiro_de_produtos]",
        )
        root.destroy()
        sys.exit(1)

    AplicacaoSupermercado(root, dados, cabecalho, nome_ficheiro)
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()

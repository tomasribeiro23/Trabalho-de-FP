"""
Aba 2 (Tkinter) - Carrinho e janela de fatura.
Usa apenas as funções de carrinho_e_fatura.py (sem lógica de negócio aqui).
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from tkinter import font as tkfont

from carrinho_e_fatura import (
    atualizar_quantidade_carrinho,
    remover_do_carrinho,
    calcular_resumo_carrinho,
    pagar_e_emitir_fatura,
    exportar_fatura_txt,
)


class AbaCarrinho(ttk.Frame):
    def __init__(self, parent, produtos, carrinho, on_compra_concluida, on_carrinho_mudou):
        super().__init__(parent)
        self.produtos = produtos
        self.carrinho = carrinho
        self.on_compra_concluida = on_compra_concluida
        self.on_carrinho_mudou = on_carrinho_mudou

        self._criar_tabela()
        self._criar_botoes()
        self._criar_resumo()
        self.atualizar()

    # ---------- construção da interface ----------

    def _criar_tabela(self):
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=10, pady=(10, 5))

        colunas = ("codigo", "produto", "qtd", "preco", "desconto", "subtotal")
        self.tabela = ttk.Treeview(frame, columns=colunas, show="headings", selectmode="browse")

        cabecalhos = {
            "codigo": ("Código", 70, "center"),
            "produto": ("Produto", 260, "w"),
            "qtd": ("Qtd", 60, "center"),
            "preco": ("Preço Un. (€)", 100, "e"),
            "desconto": ("Desconto", 80, "center"),
            "subtotal": ("Subtotal (€)", 100, "e"),
        }
        for col, (texto, largura, alinhamento) in cabecalhos.items():
            self.tabela.heading(col, text=texto)
            self.tabela.column(col, width=largura, anchor=alinhamento)

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=scroll.set)

        self.tabela.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def _criar_botoes(self):
        frame = ttk.Frame(self)
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Button(frame, text="Alterar quantidade", command=self._alterar_quantidade).pack(side="left", padx=(0, 5))
        ttk.Button(frame, text="Remover item", command=self._remover_item).pack(side="left", padx=5)
        ttk.Button(frame, text="Esvaziar carrinho", command=self._esvaziar).pack(side="left", padx=5)

    def _criar_resumo(self):
        frame = ttk.Frame(self)
        frame.pack(fill="x", padx=10, pady=(5, 10))

        self.lbl_bruto = ttk.Label(frame, text="Total Bruto: 0.00 €")
        self.lbl_descontos = ttk.Label(frame, text="Descontos: -0.00 €")
        self.lbl_total = ttk.Label(frame, text="Total a Pagar: 0.00 €", font=("TkDefaultFont", 12, "bold"))

        self.lbl_bruto.pack(anchor="e")
        self.lbl_descontos.pack(anchor="e")
        self.lbl_total.pack(anchor="e", pady=(0, 8))

        ttk.Button(frame, text="Pagar e Emitir Fatura", command=self._pagar).pack(anchor="e")

    # ---------- método público ----------

    def atualizar(self):
        """Recalcula o resumo e redesenha a tabela e os totais."""
        resumo = calcular_resumo_carrinho(self.produtos, self.carrinho)

        self.tabela.delete(*self.tabela.get_children())
        for item in resumo["itens"]:
            desconto = f"{item['desconto_pct']}%" if item["desconto_pct"] else "-"
            self.tabela.insert(
                "",
                "end",
                iid=item["codigo"],  # o iid é o código, facilita saber o item selecionado
                values=(
                    item["codigo"],
                    item["nome"],
                    item["quantidade"],
                    f"{item['preco_unitario']:.2f}",
                    desconto,
                    f"{item['subtotal_final']:.2f}",
                ),
            )

        self.lbl_bruto.config(text=f"Total Bruto: {resumo['total_bruto']:.2f} €")
        self.lbl_descontos.config(text=f"Descontos: -{resumo['total_descontos']:.2f} €")
        self.lbl_total.config(text=f"Total a Pagar: {resumo['total_final']:.2f} €")

    # ---------- ações ----------

    def _notificar_mudanca(self):
        if self.on_carrinho_mudou:
            self.on_carrinho_mudou()

    def _codigo_selecionado(self):
        selecao = self.tabela.selection()
        if not selecao:
            messagebox.showwarning("Carrinho", "Seleciona primeiro um artigo na tabela.")
            return None
        return selecao[0]

    def _alterar_quantidade(self):
        codigo = self._codigo_selecionado()
        if codigo is None:
            return

        nova = simpledialog.askinteger(
            "Alterar quantidade",
            f"Nova quantidade para {self.produtos[codigo]['nome']} (0 remove):",
            parent=self,
            initialvalue=self.carrinho[codigo],
            minvalue=0,
        )
        if nova is None:  # cancelou
            return

        ok, msg = atualizar_quantidade_carrinho(self.produtos, self.carrinho, codigo, nova)
        if ok:
            self._notificar_mudanca()
        else:
            messagebox.showerror("Erro", msg)

    def _remover_item(self):
        codigo = self._codigo_selecionado()
        if codigo is None:
            return

        ok, msg = remover_do_carrinho(self.carrinho, codigo)
        if ok:
            self._notificar_mudanca()
        else:
            messagebox.showerror("Erro", msg)

    def _esvaziar(self):
        if not self.carrinho:
            messagebox.showinfo("Carrinho", "O carrinho já está vazio.")
            return
        if messagebox.askyesno("Esvaziar carrinho", "Tens a certeza que queres esvaziar o carrinho?"):
            self.carrinho.clear()
            self._notificar_mudanca()

    def _pagar(self):
        ok, resultado = pagar_e_emitir_fatura(self.produtos, self.carrinho)
        if not ok:
            messagebox.showerror("Erro", resultado)
            return

        self._abrir_janela_fatura(resultado)
        if self.on_compra_concluida:
            self.on_compra_concluida()

    # ---------- janela da fatura ----------

    def _abrir_janela_fatura(self, texto_fatura):
        janela = tk.Toplevel(self)
        janela.title("Fatura")

        fonte = tkfont.nametofont("TkFixedFont")
        texto = tk.Text(janela, width=70, height=25, font=fonte, wrap="none")
        texto.insert("1.0", texto_fatura)
        texto.config(state="disabled")
        texto.pack(fill="both", expand=True, padx=10, pady=10)

        def exportar():
            caminho = filedialog.asksaveasfilename(
                parent=janela,
                defaultextension=".txt",
                filetypes=[("Ficheiro de texto", "*.txt")],
                initialfile="fatura.txt",
            )
            if not caminho:
                return
            ok, msg = exportar_fatura_txt(caminho, texto_fatura)
            if ok:
                messagebox.showinfo("Fatura", msg, parent=janela)
            else:
                messagebox.showerror("Erro", msg, parent=janela)

        ttk.Button(janela, text="Exportar Fatura (.txt)", command=exportar).pack(pady=(0, 10))


# ---------- teste isolado ----------

if __name__ == "__main__":
    produtos_teste = {
        "1001": {"nome": "Leite Meio-Gordo 1L", "categoria": "Lacticinios", "preco": 0.89, "stock": 150},
        "1002": {"nome": "Leite Magro 1L", "categoria": "Lacticinios", "preco": 0.89, "stock": 4},
        "1015": {"nome": "Pao de Forma Branco", "categoria": "Padaria", "preco": 1.29, "stock": 70},
    }
    carrinho_teste = {"1001": 6, "1002": 2, "1015": 1}

    root = tk.Tk()
    root.title("Teste - Aba Carrinho")

    aba = AbaCarrinho(
        root,
        produtos_teste,
        carrinho_teste,
        on_compra_concluida=lambda: aba.atualizar(),
        on_carrinho_mudou=lambda: aba.atualizar(),
    )
    aba.pack(fill="both", expand=True)
    root.mainloop()

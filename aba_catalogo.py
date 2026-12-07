"""
Aba 1 da interface gráfica (Tkinter) — Catálogo de Produtos, Filtros e Gravação.
Responsável: Pessoa A
"""

import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import unicodedata

import ficheiros_e_catalogo as fc

try:
    from carrinho_e_fatura import adicionar_ao_carrinho
except ImportError:
    adicionar_ao_carrinho = None


def _normalizar(texto):
    """Normaliza texto sem acentos e em minúsculas para ordenação/comparação."""
    nfd = unicodedata.normalize("NFD", str(texto))
    return "".join(c for c in nfd if unicodedata.category(c) != "Mn").lower()


def _adicionar_ao_carrinho_fallback(produtos, carrinho, codigo, quantidade):
    """
    Função de recurso usada apenas enquanto 'carrinho_e_fatura.py' (Pessoa B)
    ainda não estiver implementado, permitindo testar esta aba isoladamente.
    """
    if codigo not in produtos:
        return False, "Produto não encontrado no catálogo."
    if not isinstance(quantidade, int) or isinstance(quantidade, bool) or quantidade <= 0:
        return False, "A quantidade deve ser um número inteiro positivo."

    stock_disp = produtos[codigo]["stock"]
    qtd_atual = carrinho.get(codigo, 0)
    if qtd_atual + quantidade > stock_disp:
        return (
            False,
            f"Stock insuficiente! Disponível: {stock_disp} | Já no carrinho: {qtd_atual}.",
        )

    carrinho[codigo] = qtd_atual + quantidade
    nova_qtd = carrinho[codigo]
    extra_desc = " (10% de desconto ativo!)" if nova_qtd >= 5 else ""
    return True, f"Adicionado! Total no carrinho para este artigo: {nova_qtd} un.{extra_desc}"


class AbaCatalogo(ttk.Frame):
    """Aba de consulta, filtragem, ordenação do catálogo e adição ao carrinho."""

    COLUNAS = (
        ("codigo", "Código", 85, "center"),
        ("nome", "Produto", 290, "w"),
        ("categoria", "Categoria", 150, "w"),
        ("preco", "Preço (€)", 95, "e"),
        ("stock", "Stock", 80, "center"),
    )

    def __init__(
        self,
        parent,
        produtos,
        carrinho,
        nome_ficheiro="produtos.txt",
        cabecalho="codigo\tnome\tcategoria\tpreco\tstock",
        on_carrinho_mudou=None,
        on_guardar_stock=None,
    ):
        super().__init__(parent, padding=10)
        self.produtos = produtos
        self.carrinho = carrinho
        self.nome_ficheiro = nome_ficheiro
        self.cabecalho = cabecalho
        self.on_carrinho_mudou = on_carrinho_mudou
        self.on_guardar_stock = on_guardar_stock

        # Estado de ordenação das colunas (Extra)
        self.coluna_ordem = None
        self.ordem_decrescente = False

        # Variáveis de controlo dos filtros e ações
        self.var_nome = tk.StringVar()
        self.var_categoria = tk.StringVar(value="Todas")
        self.var_preco_min = tk.StringVar()
        self.var_preco_max = tk.StringVar()
        self.var_apenas_stock = tk.BooleanVar(value=False)
        self.var_quantidade = tk.StringVar(value="1")
        self.var_estado = tk.StringVar()

        self._configurar_estilo_e_cursor()
        self._construir_interface()
        self.atualizar()

        # Colocar o cursor de escrita a piscar no campo Nome assim que a janela abre
        self.after(150, self._focar_campo_inicial)

    # ------------------------------------------------------------------
    # Estilo visual e visibilidade dos cursores (Windows / Ubuntu / WSL)
    # ------------------------------------------------------------------
    def _configurar_estilo_e_cursor(self):
        """Garante que o ponteiro do rato e o cursor de escrita '|' são bem visíveis."""
        cursor_padrao = "top_left_arrow" if sys.platform.startswith("linux") else "arrow"
        janela_topo = self.winfo_toplevel()
        janela_topo.configure(cursor=cursor_padrao)
        self.configure(cursor=cursor_padrao)

        # Opções globais para widgets clássicos do Tk
        self.option_add("*insertBackground", "#000000")
        self.option_add("*insertWidth", 2)

        # Estilos ttk consistentes (evita texto/cursor branco sobre fundo branco em temas escuros)
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        for widget_style in ("TEntry", "TSpinbox"):
            style.configure(
                widget_style,
                foreground="#000000",
                fieldbackground="#ffffff",
                insertcolor="#000000",
                insertwidth=2,
            )

        style.configure(
            "TCombobox",
            foreground="#000000",
            fieldbackground="#ffffff",
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", "#ffffff")],
            foreground=[("readonly", "#000000")],
            selectbackground=[("readonly", "#ffffff")],
            selectforeground=[("readonly", "#000000")],
        )

        style.configure(
            "Treeview",
            rowheight=24,
            background="#ffffff",
            fieldbackground="#ffffff",
            foreground="#000000",
        )

    def _focar_campo_inicial(self):
        if hasattr(self, "entry_nome") and self.entry_nome.winfo_exists():
            self.entry_nome.focus_set()

    # ------------------------------------------------------------------
    # Construção dos widgets
    # ------------------------------------------------------------------
    def _construir_interface(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # 1. Barra de Filtros
        frame_filtros = ttk.LabelFrame(self, text="Filtros de Pesquisa", padding=8)
        frame_filtros.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        ttk.Label(frame_filtros, text="Nome:").grid(row=0, column=0, padx=(0, 4), sticky="w")
        self.entry_nome = ttk.Entry(
            frame_filtros,
            textvariable=self.var_nome,
            width=22,
            cursor="xterm",
        )
        self.entry_nome.grid(row=0, column=1, padx=(0, 10), sticky="ew")
        self.entry_nome.bind("<Return>", lambda _e: self.aplicar_filtros())

        ttk.Label(frame_filtros, text="Categoria:").grid(row=0, column=2, padx=(0, 4), sticky="w")
        self.combo_categoria = ttk.Combobox(
            frame_filtros,
            textvariable=self.var_categoria,
            state="readonly",
            width=18,
            cursor="hand2",
        )
        self.combo_categoria.grid(row=0, column=3, padx=(0, 10), sticky="ew")
        self.combo_categoria.bind("<<ComboboxSelected>>", lambda _e: self.aplicar_filtros())

        ttk.Label(frame_filtros, text="Preço mín (€):").grid(row=0, column=4, padx=(0, 4), sticky="w")
        entry_min = ttk.Entry(
            frame_filtros,
            textvariable=self.var_preco_min,
            width=7,
            cursor="xterm",
        )
        entry_min.grid(row=0, column=5, padx=(0, 8))
        entry_min.bind("<Return>", lambda _e: self.aplicar_filtros())

        ttk.Label(frame_filtros, text="Preço máx (€):").grid(row=0, column=6, padx=(0, 4), sticky="w")
        entry_max = ttk.Entry(
            frame_filtros,
            textvariable=self.var_preco_max,
            width=7,
            cursor="xterm",
        )
        entry_max.grid(row=0, column=7, padx=(0, 10))
        entry_max.bind("<Return>", lambda _e: self.aplicar_filtros())

        chk_stock = ttk.Checkbutton(
            frame_filtros,
            text="Apenas com stock",
            variable=self.var_apenas_stock,
            command=self.aplicar_filtros,
            cursor="hand2",
        )
        chk_stock.grid(row=0, column=8, padx=(0, 10))

        ttk.Button(
            frame_filtros,
            text="Filtrar",
            command=self.aplicar_filtros,
            cursor="hand2",
        ).grid(row=0, column=9, padx=(0, 4))

        ttk.Button(
            frame_filtros,
            text="Limpar",
            command=self.limpar_filtros,
            cursor="hand2",
        ).grid(row=0, column=10)

        frame_filtros.columnconfigure(1, weight=1)

        # 2. Tabela de Produtos (Treeview + Scrollbar)
        frame_tabela = ttk.Frame(self)
        frame_tabela.grid(row=1, column=0, sticky="nsew")
        frame_tabela.columnconfigure(0, weight=1)
        frame_tabela.rowconfigure(0, weight=1)

        ids_colunas = [col[0] for col in self.COLUNAS]
        self.tabela = ttk.Treeview(
            frame_tabela,
            columns=ids_colunas,
            show="headings",
            selectmode="browse",
        )
        self.tabela.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(frame_tabela, orient="vertical", command=self.tabela.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tabela.configure(yscrollcommand=scrollbar.set)

        for col_id, titulo, largura, alinhamento in self.COLUNAS:
            self.tabela.heading(
                col_id,
                text=titulo,
                command=lambda c=col_id: self.ordenar_por_coluna(c),
            )
            self.tabela.column(col_id, width=largura, minwidth=60, anchor=alinhamento)

        # Destaque visual para produtos esgotados
        self.tabela.tag_configure("sem_stock", foreground="#888888")

        # 3. Zona Inferior: Adicionar ao Carrinho + Guardar Stock
        frame_acoes = ttk.Frame(self, padding=(0, 8, 0, 4))
        frame_acoes.grid(row=2, column=0, sticky="ew")
        frame_acoes.columnconfigure(3, weight=1)

        ttk.Label(frame_acoes, text="Quantidade:").grid(row=0, column=0, padx=(0, 6))
        spin_qtd = ttk.Spinbox(
            frame_acoes,
            from_=1,
            to=999,
            textvariable=self.var_quantidade,
            width=6,
            cursor="xterm",
        )
        spin_qtd.grid(row=0, column=1, padx=(0, 8))
        spin_qtd.bind("<Return>", lambda _e: self.acao_adicionar_carrinho())

        ttk.Button(
            frame_acoes,
            text="Adicionar ao Carrinho",
            command=self.acao_adicionar_carrinho,
            cursor="hand2",
        ).grid(row=0, column=2, padx=(0, 12))

        ttk.Label(
            frame_acoes,
            text="(≥ 5 un. do mesmo produto = 10% desconto automático)",
        ).grid(row=0, column=3, sticky="w")

        ttk.Button(
            frame_acoes,
            text="Guardar Stock",
            command=self.acao_guardar_stock,
            cursor="hand2",
        ).grid(row=0, column=4, padx=(0, 6))

        ttk.Button(
            frame_acoes,
            text="Guardar Como...",
            command=self.acao_guardar_como,
            cursor="hand2",
        ).grid(row=0, column=5)

        # 4. Barra de Estado
        lbl_estado = ttk.Label(self, textvariable=self.var_estado, anchor="w")
        lbl_estado.grid(row=3, column=0, sticky="ew", pady=(2, 0))

    # ------------------------------------------------------------------
    # Atualização, filtros e ordenação
    # ------------------------------------------------------------------
    def _atualizar_lista_categorias(self):
        if hasattr(fc, "obter_categorias"):
            categorias = fc.obter_categorias(self.produtos)
        else:
            categorias = sorted({info["categoria"] for info in self.produtos.values()})

        opcoes = ["Todas"] + categorias
        self.combo_categoria["values"] = opcoes
        if self.var_categoria.get() not in opcoes:
            self.var_categoria.set("Todas")

    def _ler_preco_opcional(self, texto, nome_campo):
        limpo = texto.strip().replace(",", ".")
        if not limpo:
            return True, None
        try:
            valor = float(limpo)
        except ValueError:
            messagebox.showwarning(
                "Filtro inválido",
                f"O campo '{nome_campo}' deve conter um número válido (ex.: 1.50).",
            )
            return False, None

        if valor < 0:
            messagebox.showwarning(
                "Filtro inválido",
                f"O campo '{nome_campo}' não pode ser negativo.",
            )
            return False, None

        return True, valor

    def _atualizar_cabecalhos_ordenacao(self):
        for col_id, titulo, _, _ in self.COLUNAS:
            if col_id == self.coluna_ordem:
                seta = " ▼" if self.ordem_decrescente else " ▲"
                self.tabela.heading(col_id, text=titulo + seta)
            else:
                self.tabela.heading(col_id, text=titulo)

    def ordenar_por_coluna(self, coluna):
        """Alterna ordenação crescente/decrescente ao clicar no cabeçalho."""
        if self.coluna_ordem == coluna:
            self.ordem_decrescente = not self.ordem_decrescente
        else:
            self.coluna_ordem = coluna
            self.ordem_decrescente = False

        self._atualizar_cabecalhos_ordenacao()
        self.aplicar_filtros()

    def _ordenar_itens(self, itens):
        if not self.coluna_ordem:
            return itens

        col = self.coluna_ordem
        rev = self.ordem_decrescente

        if col == "codigo":
            chave = lambda par: (0, int(par[0])) if str(par[0]).isdigit() else (1, str(par[0]))
        elif col in ("preco", "stock"):
            chave = lambda par: par[1][col]
        else:
            chave = lambda par: _normalizar(par[1][col])

        return sorted(itens, key=chave, reverse=rev)

    def aplicar_filtros(self):
        """Recolhe os critérios da barra de filtros e atualiza a Treeview."""
        ok_min, preco_min = self._ler_preco_opcional(self.var_preco_min.get(), "Preço mínimo")
        if not ok_min:
            return
        ok_max, preco_max = self._ler_preco_opcional(self.var_preco_max.get(), "Preço máximo")
        if not ok_max:
            return

        if preco_min is not None and preco_max is not None and preco_min > preco_max:
            messagebox.showwarning(
                "Filtro inválido",
                "O preço mínimo não pode ser superior ao preço máximo.",
            )
            return

        texto_nome = self.var_nome.get().strip()
        categoria = self.var_categoria.get()
        apenas_stock = self.var_apenas_stock.get()

        try:
            resultado = fc.filtrar_produtos(
                self.produtos,
                texto_nome=texto_nome,
                categoria=categoria,
                preco_min=preco_min,
                preco_max=preco_max,
                apenas_em_stock=apenas_stock,
            )
        except TypeError:
            # Compatibilidade caso filtrar_produtos ainda não tenha preco_min
            resultado = fc.filtrar_produtos(
                self.produtos,
                texto_nome=texto_nome,
                categoria=categoria,
                preco_max=preco_max,
                apenas_em_stock=apenas_stock,
            )
            if preco_min is not None:
                resultado = {
                    cod: info
                    for cod, info in resultado.items()
                    if info["preco"] >= preco_min
                }

        itens = list(resultado.items()) if isinstance(resultado, dict) else list(resultado)
        itens = self._ordenar_itens(itens)
        self._preencher_tabela(itens)

    def _preencher_tabela(self, itens):
        selecao_anterior = self.tabela.selection()
        codigo_selecionado = selecao_anterior[0] if selecao_anterior else None

        self.tabela.delete(*self.tabela.get_children())

        for codigo, info in itens:
            cod_str = str(codigo)
            nome_visivel = unicodedata.normalize("NFC", info["nome"])
            tags = ("sem_stock",) if info["stock"] <= 0 else ()
            self.tabela.insert(
                "",
                "end",
                iid=cod_str,
                values=(
                    cod_str,
                    nome_visivel,
                    info["categoria"],
                    f"{info['preco']:.2f}",
                    info["stock"],
                ),
                tags=tags,
            )

        if codigo_selecionado and self.tabela.exists(codigo_selecionado):
            self.tabela.selection_set(codigo_selecionado)

        self.var_estado.set(
            f"A mostrar {len(itens)} de {len(self.produtos)} produtos "
            f"(clique num cabeçalho para ordenar)."
        )

    def limpar_filtros(self):
        """Repõe todos os filtros e ordenação para os valores iniciais."""
        self.var_nome.set("")
        self.var_categoria.set("Todas")
        self.var_preco_min.set("")
        self.var_preco_max.set("")
        self.var_apenas_stock.set(False)
        self.coluna_ordem = None
        self.ordem_decrescente = False
        self._atualizar_cabecalhos_ordenacao()
        self.aplicar_filtros()

    def atualizar(self):
        """
        Método público chamado pelo main.py (ex.: após pagamento na Aba 2)
        para refletir alterações de stock mantendo os filtros atuais.
        """
        self._atualizar_lista_categorias()
        self.aplicar_filtros()

    # ------------------------------------------------------------------
    # Ações de Carrinho e Persistência de Stock
    # ------------------------------------------------------------------
    def acao_adicionar_carrinho(self):
        selecao = self.tabela.selection()
        if not selecao:
            messagebox.showwarning(
                "Sem seleção",
                "Selecione primeiro um produto na tabela.",
            )
            return

        codigo = selecao[0]
        qtd_texto = self.var_quantidade.get().strip()
        try:
            quantidade = int(qtd_texto)
        except ValueError:
            messagebox.showerror(
                "Quantidade inválida",
                "Introduza um número inteiro positivo na quantidade (ex.: 1, 2, 5).",
            )
            return

        if quantidade <= 0:
            messagebox.showerror(
                "Quantidade inválida",
                "A quantidade tem de ser maior do que zero.",
            )
            return

        func_adicionar = adicionar_ao_carrinho or _adicionar_ao_carrinho_fallback
        resultado = func_adicionar(self.produtos, self.carrinho, codigo, quantidade)

        if isinstance(resultado, tuple):
            sucesso, mensagem = resultado
        else:
            sucesso = bool(resultado)
            mensagem = "Produto adicionado ao carrinho." if sucesso else "Não foi possível adicionar."

        if not sucesso:
            messagebox.showerror("Erro ao adicionar", mensagem)
            return

        self.var_quantidade.set("1")
        if self.on_carrinho_mudou:
            self.on_carrinho_mudou()

        nome_prod = unicodedata.normalize("NFC", self.produtos[codigo]["nome"])
        self.var_estado.set(f"Última ação: +{quantidade}x '{nome_prod}' adicionado ao carrinho.")
        messagebox.showinfo("Carrinho atualizado", mensagem)

    def _executar_gravacao(self, caminho):
        if self.on_guardar_stock:
            resultado = self.on_guardar_stock(caminho)
            if resultado is None:
                return
        else:
            resultado = fc.guardar_produtos(caminho, self.produtos, self.cabecalho)

        if isinstance(resultado, tuple):
            sucesso, mensagem = resultado
        else:
            sucesso = bool(resultado)
            mensagem = (
                f"Stock guardado com sucesso em '{caminho}'."
                if sucesso
                else f"Erro ao guardar o ficheiro '{caminho}'."
            )

        if sucesso:
            self.nome_ficheiro = caminho
            messagebox.showinfo("Guardar Stock", mensagem)
        else:
            messagebox.showerror("Erro ao guardar", mensagem)

    def acao_guardar_stock(self):
        """Grava o stock atualizado diretamente no ficheiro atual."""
        self._executar_gravacao(self.nome_ficheiro)

    def acao_guardar_como(self):
        """Permite escolher outro ficheiro para gravar o stock atualizado."""
        caminho = filedialog.asksaveasfilename(
            title="Guardar catálogo de produtos como...",
            defaultextension=".txt",
            initialfile="produtos_atualizado.txt",
            filetypes=[
                ("Ficheiros de texto (TSV)", "*.txt *.tsv"),
                ("Todos os ficheiros", "*.*"),
            ],
        )
        if caminho:
            self._executar_gravacao(caminho)


# ----------------------------------------------------------------------
# Bloco de teste isolado (Fase 3: correr 'python3 aba_catalogo.py')
# ----------------------------------------------------------------------
if __name__ == "__main__":
    ficheiro_teste = sys.argv[1] if len(sys.argv) > 1 else "produtos.txt"
    res_carga = fc.carregar_produtos(ficheiro_teste)

    if isinstance(res_carga, tuple) and len(res_carga) == 3:
        ok, dados_ou_erro, cabecalho_lido = res_carga
        if not ok:
            print(f"Aviso: {dados_ou_erro}")
            produtos_demo = {}
            cabecalho_lido = "codigo\tnome\tcategoria\tpreco\tstock"
        else:
            produtos_demo = dados_ou_erro
    else:
        produtos_demo, cabecalho_lido = res_carga
        if not cabecalho_lido:
            cabecalho_lido = "codigo\tnome\tcategoria\tpreco\tstock"

    # Dados mínimos de demonstração caso 'produtos.txt' não esteja na pasta atual
    if not produtos_demo:
        produtos_demo = {
            "1001": {"nome": "Leite Meio-Gordo 1L", "categoria": "Lacticinios", "preco": 0.89, "stock": 150},
            "1017": {"nome": "Carcaças 6un", "categoria": "Padaria", "preco": 1.15, "stock": 50},
            "1048": {"nome": "Bifes de Novilho kg", "categoria": "Talho", "preco": 11.99, "stock": 4},
            "1099": {"nome": "Produto Esgotado Exemplo", "categoria": "Snacks", "preco": 1.29, "stock": 0},
        }

    carrinho_demo = {}

    janela = tk.Tk()
    janela.title("Teste Isolado — Aba Catálogo (Pessoa A)")
    janela.geometry("980x560")

    notebook = ttk.Notebook(janela)
    notebook.pack(fill="both", expand=True, padx=8, pady=8)

    def _mostrar_resumo_carrinho():
        total_un = sum(carrinho_demo.values())
        notebook.tab(0, text=f"Catálogo (Carrinho: {total_un} un.)")

    aba = AbaCatalogo(
        notebook,
        produtos=produtos_demo,
        carrinho=carrinho_demo,
        nome_ficheiro=ficheiro_teste,
        cabecalho=cabecalho_lido,
        on_carrinho_mudou=_mostrar_resumo_carrinho,
    )
    notebook.add(aba, text="Catálogo")

    janela.mainloop()

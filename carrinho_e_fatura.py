"""
Módulo responsável pela gestão do carrinho de compras,
cálculo de descontos por quantidade e emissão de faturas.
(Sem input(), print() nem tkinter: recebe por parâmetro, devolve valores.)
"""

import unicodedata

TAXA_DESCONTO = 0.10
QTD_MIN_DESCONTO = 5


def calcular_preco_item(preco_unitario: float, quantidade: int) -> dict:
    """Aplica 10% de desconto sempre que quantidade >= 5."""
    subtotal_bruto = round(preco_unitario * quantidade, 2)
    if quantidade >= QTD_MIN_DESCONTO:
        desconto_pct = 10
        valor_desconto = round(subtotal_bruto * TAXA_DESCONTO, 2)
    else:
        desconto_pct = 0
        valor_desconto = 0.0
    return {
        "subtotal_bruto": subtotal_bruto,
        "desconto_pct": desconto_pct,
        "valor_desconto": valor_desconto,
        "subtotal_final": round(subtotal_bruto - valor_desconto, 2),
    }


def adicionar_ao_carrinho(
    produtos: dict,
    carrinho: dict,
    codigo: str,
    quantidade: int,
) -> tuple[bool, str]:
    """
    Valida:
      1. codigo existe em produtos
      2. quantidade é int positivo (rejeita bool, float, <= 0)
      3. carrinho.get(codigo, 0) + quantidade <= stock
    Atualiza carrinho[codigo] em caso de sucesso.
    Retorna: (True, mensagem_ok) ou (False, mensagem_erro).
    """
    if codigo not in produtos:
        return False, "Esse código não existe."

    if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
        return False, "A quantidade tem de ser um inteiro positivo."

    ja_no_carrinho = carrinho.get(codigo, 0)
    stock = produtos[codigo]["stock"]
    if ja_no_carrinho + quantidade > stock:
        return False, f"Stock insuficiente. Só podes adicionar mais {stock - ja_no_carrinho}."

    carrinho[codigo] = ja_no_carrinho + quantidade
    return True, f"{quantidade}x {produtos[codigo]['nome']} adicionado ao carrinho."


def atualizar_quantidade_carrinho(
    produtos: dict,
    carrinho: dict,
    codigo: str,
    nova_quantidade: int,
) -> tuple[bool, str]:
    """
    Altera a quantidade de um artigo no carrinho (se nova_quantidade == 0, remove).
    Valida inteiro >= 0 e limite de stock.
    """
    if codigo not in produtos:
        return False, "Esse código não existe."

    if codigo not in carrinho:
        return False, "Esse artigo não está no carrinho."

    if isinstance(nova_quantidade, bool) or not isinstance(nova_quantidade, int) or nova_quantidade < 0:
        return False, "A quantidade tem de ser um inteiro >= 0."

    if nova_quantidade == 0:
        del carrinho[codigo]
        return True, "Artigo removido do carrinho."

    if nova_quantidade > produtos[codigo]["stock"]:
        return False, f"Stock insuficiente. Máximo: {produtos[codigo]['stock']}."

    carrinho[codigo] = nova_quantidade
    return True, "Quantidade atualizada."


def remover_do_carrinho(carrinho: dict, codigo: str) -> tuple[bool, str]:
    """Remove o produto do carrinho se existir."""
    if codigo not in carrinho:
        return False, "Esse artigo não está no carrinho."

    del carrinho[codigo]
    return True, "Artigo removido do carrinho."


def calcular_resumo_carrinho(produtos: dict, carrinho: dict) -> dict:
    """
    Calcula todas as linhas e totais do carrinho em tempo real para a UI.
    Retorna: {"itens": [...], "total_bruto", "total_descontos",
              "total_final", "total_unidades"}
    """
    itens = []
    total_bruto = 0.0
    total_descontos = 0.0
    total_final = 0.0
    total_unidades = 0

    for codigo, quantidade in carrinho.items():
        produto = produtos[codigo]
        calc = calcular_preco_item(produto["preco"], quantidade)

        itens.append({
            "codigo": codigo,
            "nome": produto["nome"],
            "categoria": produto["categoria"],
            "preco_unitario": produto["preco"],
            "quantidade": quantidade,
            "desconto_pct": calc["desconto_pct"],
            "valor_desconto": calc["valor_desconto"],
            "subtotal_final": calc["subtotal_final"],
        })

        total_bruto += calc["subtotal_bruto"]
        total_descontos += calc["valor_desconto"]
        total_final += calc["subtotal_final"]
        total_unidades += quantidade

    return {
        "itens": itens,
        "total_bruto": round(total_bruto, 2),
        "total_descontos": round(total_descontos, 2),
        "total_final": round(total_final, 2),
        "total_unidades": total_unidades,
    }


def pagar_e_emitir_fatura(produtos: dict, carrinho: dict) -> tuple[bool, str]:
    """
    1. Valida carrinho não vazio e stock suficiente para todos os artigos.
    2. Agrupa artigos por categoria (ordenada alfabeticamente).
    3. Formata texto da fatura (nomes em NFC, colunas alinhadas,
       quantidades, preços unitários, descontos, poupança total e total final).
    4. Abate o stock em produtos[codigo]["stock"] -= qtd e esvazia o carrinho.
    Retorna: (True, texto_fatura) ou (False, mensagem_erro).
    """
    if not carrinho:
        return False, "O carrinho está vazio."

    for codigo, quantidade in carrinho.items():
        if codigo not in produtos:
            return False, f"O produto {codigo} já não existe."
        if quantidade > produtos[codigo]["stock"]:
            return False, f"Stock insuficiente para {produtos[codigo]['nome']}."

    categorias = {}
    for codigo, quantidade in carrinho.items():
        categorias.setdefault(produtos[codigo]["categoria"], []).append((codigo, quantidade))

    largura = 68
    linhas = [
        "=" * largura,
        f"{'FATURA':^{largura}}",
        "=" * largura,
        f"{'Produto':<36}{'Qtd':>5}{'Preço':>9}{'Desc.':>9}{'Total':>9}",
    ]

    total_final = 0.0
    total_descontos = 0.0

    for categoria in sorted(categorias):
        linhas.append("-" * largura)
        linhas.append(categoria.upper())
        for codigo, quantidade in categorias[categoria]:
            produto = produtos[codigo]
            calc = calcular_preco_item(produto["preco"], quantidade)
            nome = unicodedata.normalize("NFC", produto["nome"])[:34]
            linhas.append(
                f"  {nome:<34}{quantidade:>5}"
                f"{produto['preco']:>8.2f}€{calc['valor_desconto']:>8.2f}€"
                f"{calc['subtotal_final']:>8.2f}€"
            )
            total_final += calc["subtotal_final"]
            total_descontos += calc["valor_desconto"]

    linhas.append("=" * largura)
    linhas.append(f"{'Poupança total:':<51}{round(total_descontos, 2):>16.2f}€")
    linhas.append(f"{'TOTAL A PAGAR:':<51}{round(total_final, 2):>16.2f}€")
    linhas.append("=" * largura)

    for codigo, quantidade in carrinho.items():
        produtos[codigo]["stock"] -= quantidade
    carrinho.clear()

    return True, "\n".join(linhas)


def exportar_fatura_txt(caminho: str, texto_fatura: str) -> tuple[bool, str]:
    """(Extra) Exporta o texto da fatura para um ficheiro .txt em UTF-8."""
    try:
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(texto_fatura)
        return True, f"Fatura exportada para '{caminho}'."
    except OSError as e:
        return False, f"Erro ao guardar o ficheiro: {e}"


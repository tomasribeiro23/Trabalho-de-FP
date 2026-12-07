"""
Módulo responsável pela gestão do carrinho de compras,
cálculo de descontos por quantidade e emissão de faturas.
"""


def calcular_preco_item(preco_unitario, quantidade):
    """
    Calcula os valores para um único produto, aplicando 10% de desconto
    se a quantidade for >= 5.
    Retorna um tuplo: (subtotal_bruto, valor_desconto, total_liquido).
    """
    subtotal_bruto = preco_unitario * quantidade
    
    if quantidade >= 5 :
        desconto = 10
    else:
        desconto = 0

    valor_desconto = subtotal_bruto * (desconto / 100)
    
    total_liquido = subtotal_bruto - valor_desconto
    
    return (subtotal_bruto, valor_desconto, total_liquido)


def adicionar_ao_carrinho(produtos, carrinho):
    """
    Pede o código do produto e a quantidade ao utilizador.
    Valida:
      1. Se o código existe em 'produtos'
      2. Se a quantidade é um inteiro positivo (> 0)
      3. Se (quantidade já no carrinho + nova quantidade) <= stock disponível
    Atualiza 'carrinho' (formato: {codigo: quantidade}).
    """
    codigo_produto = input("código do produto: ").strip()
    if codigo_produto not in produtos:
        print("Esse código não existe")
        return
    else:
        produto = produtos [codigo_produto]
    try:
        quantidade = int(input(f"Quantidade de {produto['nome']} :"))
    except ValueError:
        print("A quantidade tem que ser um número inteiro")
        return

    if quantidade <= 0:
        print("A quantidade tem que ser maior que 0.")
        return
    total = carrinho.get(codigo_produto, 0) + quantidade
    if total > produto["stock"]:  
        disponivel = produto["stock"] - carrinho.get(codigo_produto, 0)
        print(f"Stock insuficiente. Só podes adicionar mais {disponivel}.")
        return

    carrinho[codigo_produto] = total
    print(f"{quantidade}x {produto['nome']} adicionado ao carrinho!")


def consultar_carrinho(produtos, carrinho):
    """
    Lista o conteúdo atual do carrinho (nome, quantidade, preço unitário,
    desconto se aplicável e subtotal) e imprime o total a pagar.
    """
    if not carrinho:
        print("O carrinho está vazio.")
        return

    total_a_pagar = 0

    for codigo, quantidade in carrinho.items():
        produto = produtos[codigo]
        subtotal_bruto, valor_desconto, total_liquido = calcular_preco_item(produto["preco"], quantidade)
        print(f"{produto['nome']} | {quantidade}x {produto['preco']:.2f}€")

        if valor_desconto > 0:
            print(f"  Desconto (10%): -{valor_desconto:.2f}€")
        print(f"  Subtotal: {total_liquido:.2f}€")

        total_a_pagar += total_liquido

    print(f"\nTotal a pagar:{total_a_pagar:.2f}€")
    

def calcular_resumo_carrinho(produtos: dict, carrinho: dict) -> dict:
    """
    Calcula todas as linhas e totais do carrinho em tempo real para a UI.
    (docstring original aqui)
    """
    itens = []
    total_bruto = 0.0
    total_descontos = 0.0
    total_final = 0.0
    total_unidades = 0

    for codigo, quantidade in carrinho.items():
        produto = produtos[codigo]
        bruto, desconto, liquido = calcular_preco_item(produto["preco"], quantidade)

        itens.append({
            "codigo": codigo,
            "nome": produto["nome"],
            "categoria": produto["categoria"],
            "preco_unitario": produto["preco"],
            "quantidade": quantidade,
            "desconto_pct": 10 if quantidade >= 5 else 0,
            "valor_desconto": desconto,
            "subtotal_final": liquido,
        })

        total_bruto += bruto
        total_descontos += desconto
        total_final += liquido
        total_unidades += quantidade

    return {
        "itens": itens,
        "total_bruto": total_bruto,
        "total_descontos": total_descontos,
        "total_final": total_final,
        "total_unidades": total_unidades,
    }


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

    if not isinstance(nova_quantidade, int) or nova_quantidade < 0:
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



def pagar_e_emitir_fatura(produtos, carrinho):
    """
    Se o carrinho não estiver vazio:
      1. Agrupa os produtos do carrinho por categoria
      2. Imprime uma fatura formatada em tabela com produtos por categoria,
         quantidades, preços, descontos e total final
      3. Atualiza o stock em 'produtos'
      4. Esvazia 'carrinho' (carrinho.clear())
    """
    if not carrinho:
        print("O carrinho está vazio.")
        return

    #1. Agrupar por categorias
    categorias = {}
    for codigo, quantidade in carrinho.items():
        categoria = produtos[codigo]["categoria"]
        categorias.setdefault(categoria, []).append((codigo, quantidade))

    #2. Imprimir fatura
    linha = "-" * 68
    print ("\n" + "=" * 68)
    print(f"{'FATURA':^68}")
    print("=" * 68)
    print(f"{'Produto':<28}{'Qtd':>5}{'Preço':>9}{'Desc.':>9}{'Total':>9}")

    total_final = 0 
    total_descontos = 0

    for categoria, itens in categorias.items():
        print(linha)
        print(categoria.upper())
        for codigo, quantidade in itens:
            produto = produtos[codigo]
            bruto, desconto, liquido = calcular_preco_item(produto["preco"], quantidade)
            print(
                f"  {produto['nome']:<26}{quantidade:>5}"
                f"{produto['preco']:>8.2f}€{desconto:>8.2f}€{liquido:>8.2f}€"
            )
            total_final += liquido
            total_descontos += desconto

        print("=" * 68)
        print(f"{'Total de descontos:':<51}{total_descontos:>16.2f}€")
        print(f"{'TOTAL A PAGAR:':<51}{total_final:>16.2f}€")
        print("=" * 68)

    #3. Atualizar stock
    for codigo, quantidade in carrinho.items():
        produtos[codigo]["stock"] -= quantidade

    #4. Esvaziar carrinho
    carrinho.clear()
    print("Compra concluída. OBRIGADO!")

def exportar_fatura_txt(caminho: str, texto_fatura: str) -> tuple[bool, str]:
    """(Extra) Exporta o texto da fatura para um ficheiro .txt em UTF-8."""
    try:
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(texto_fatura)
        return True, f"Fatura exportada para '{caminho}'."
    except OSError as e:
        return False, f"Erro ao guardar o ficheiro: {e}"
    

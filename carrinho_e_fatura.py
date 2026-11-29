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
    pass


def adicionar_ao_carrinho(produtos, carrinho):
    """
    Pede o código do produto e a quantidade ao utilizador.
    Valida:
      1. Se o código existe em 'produtos'
      2. Se a quantidade é um inteiro positivo (> 0)
      3. Se (quantidade já no carrinho + nova quantidade) <= stock disponível
    Atualiza 'carrinho' (formato: {codigo: quantidade}).
    """
    pass


def consultar_carrinho(produtos, carrinho):
    """
    Lista o conteúdo atual do carrinho (nome, quantidade, preço unitário,
    desconto se aplicável e subtotal) e imprime o total a pagar.
    """
    pass


def pagar_e_emitir_fatura(produtos, carrinho):
    """
    Se o carrinho não estiver vazio:
      1. Agrupa os produtos do carrinho por categoria
      2. Imprime uma fatura formatada em tabela com produtos por categoria,
         quantidades, preços, descontos e total final
      3. Atualiza o stock em 'produtos'
      4. Esvazia 'carrinho' (carrinho.clear())
    """
    pass

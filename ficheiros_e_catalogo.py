"""
Módulo responsável pela leitura/gravação de ficheiros de produtos
e pela consulta/filtragem do catálogo.
"""


def carregar_produtos(nome_ficheiro):
    """
    Lê o ficheiro de produtos (ignorando o cabeçalho na 1.ª linha)
    e devolve um tuplo: (produtos, cabecalho).

    Formato de 'produtos':
        {
            "P001": {
                "nome": "Leite Meio-Gordo",
                "categoria": "Laticínios",
                "preco": 0.95,
                "stock": 20
            }
        }
    """
   dic = []
   with open (nome_ficheiro, "r", encoding="utf-8") as file:
   try:
      for line in file:
          partes = 
       
   except:

def guardar_produtos(nome_ficheiro, produtos, cabecalho):
    """
    Grava o dicionário de produtos atualizado no ficheiro indicado,
    mantendo exatamente o cabeçalho e o formato original.
    Retorna True se gravou com sucesso, False em caso de erro.
    """
    pass


def mostrar_tabela_produtos(produtos):
    """
    Imprime uma lista de produtos formatada em tabela legível no terminal.
    """
    pass


def filtrar_produtos(produtos):
    """
    Interage com o utilizador para configurar filtros (ex: categoria,
    preço mínimo/máximo, texto no nome, apenas com stock > 0)
    e devolve um novo dicionário apenas com os produtos correspondentes.
    """
    pass


def consultar_catalogo(produtos):
    """
    Pergunta ao utilizador se quer ver todos os produtos ou aplicar filtros,
    e chama mostrar_tabela_produtos().
    """
    pass

"""
Módulo responsável pela leitura/gravação de ficheiros de produtos
e pela consulta/filtragem do catálogo.
"""

import unicodedata


def normalizar_texto(texto):
    """Remove acentos/diacríticos e converte para minúsculas para pesquisa."""
    nfd = unicodedata.normalize("NFD", texto)
    return "".join(c for c in nfd if unicodedata.category(c) != "Mn").lower()


def carregar_produtos(nome_ficheiro):
    """
    Lê o ficheiro TSV de produtos (UTF-8) e devolve:
      - Sucesso: (True, produtos, cabecalho)
      - Erro:    (False, mensagem_erro, "")
    """
    produtos = {}
    try:
        with open(nome_ficheiro, "r", encoding="utf-8-sig") as f:
            cabecalho = f.readline().strip()
            if not cabecalho:
                return False, "O ficheiro está vazio.", ""

            for num_linha, linha in enumerate(f, start=2):
                linha = linha.strip()
                if not linha:
                    continue
                partes = linha.split("\t")
                if len(partes) != 5:
                    return False, f"Formato inválido na linha {num_linha} (esperadas 5 colunas).", ""

                codigo = partes[0].strip()
                nome = partes[1].strip()
                categoria = partes[2].strip()
                try:
                    preco = float(partes[3].strip())
                    stock = int(partes[4].strip())
                except ValueError:
                    return False, f"Preço ou stock inválido na linha {num_linha}.", ""

                if preco < 0 or stock < 0:
                    return False, f"Preço ou stock negativo na linha {num_linha}.", ""

                produtos[codigo] = {
                    "nome": nome,
                    "categoria": categoria,
                    "preco": preco,
                    "stock": stock,
                }

    except FileNotFoundError:
        return False, f"Ficheiro não encontrado: {nome_ficheiro}", ""
    except (OSError, UnicodeDecodeError) as e:
        return False, f"Erro ao ler o ficheiro: {e}", ""

    return True, produtos, cabecalho


def guardar_produtos(nome_ficheiro, produtos, cabecalho):
    """
    Grava o dicionário de produtos atualizado no ficheiro indicado,
    mantendo exatamente o cabeçalho e o separador '\\t'.
    Retorna (True, mensagem) em caso de sucesso ou (False, mensagem) em erro.
    """
    try:
        with open(nome_ficheiro, "w", encoding="utf-8", newline="\n") as f:
            f.write(cabecalho + "\n")
            for codigo, info in produtos.items():
                f.write(
                    f"{codigo}\t{info['nome']}\t{info['categoria']}\t"
                    f"{info['preco']:.2f}\t{info['stock']}\n"
                )
        return True, "Stock guardado com sucesso."
    except OSError as e:
        return False, f"Erro ao guardar ficheiro: {e}"


def obter_categorias(produtos):
    """Devolve uma lista ordenada alfabeticamente das categorias únicas."""
    return sorted({info["categoria"] for info in produtos.values()})


def filtrar_produtos(
    produtos,
    texto_nome="",
    categoria="Todas",
    preco_min=None,
    preco_max=None,
    apenas_em_stock=False,
    ordenar_por=None,
    decrescente=False,
):
    """
    Filtra (e opcionalmente ordena) os produtos segundo os critérios recebidos,
    devolvendo um novo dicionário apenas com os produtos correspondentes.
    """
    texto_norm = normalizar_texto(texto_nome.strip()) if texto_nome else ""
    itens = []

    for codigo, info in produtos.items():
        if texto_norm and texto_norm not in normalizar_texto(info["nome"]):
            continue
        if categoria and categoria != "Todas" and info["categoria"] != categoria:
            continue
        if preco_min is not None and info["preco"] < preco_min:
            continue
        if preco_max is not None and info["preco"] > preco_max:
            continue
        if apenas_em_stock and info["stock"] <= 0:
            continue
        itens.append((codigo, info))

    if ordenar_por == "nome":
        itens.sort(key=lambda item: normalizar_texto(item[1]["nome"]), reverse=decrescente)
    elif ordenar_por == "preco":
        itens.sort(key=lambda item: item[1]["preco"], reverse=decrescente)
    elif ordenar_por == "stock":
        itens.sort(key=lambda item: item[1]["stock"], reverse=decrescente)

    return dict(itens)

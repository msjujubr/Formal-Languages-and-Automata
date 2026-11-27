import json
import sys

from pathlib import Path
from automata import *


def parece_automato(objeto: object) -> bool:
    if not isinstance(objeto, dict):
        return False

    chaves = set(objeto.keys())
    tem_base = {"alfabeto", "estados"}.issubset(chaves)
    tem_inicial = "estado-inicial" in chaves or "estado_inicial" in chaves
    tem_finais = "estados-finais" in chaves or "estados_finais" in chaves
    tem_transicoes = "transições" in chaves or "transicoes" in chaves

    return tem_base and tem_inicial and tem_finais and tem_transicoes


def extrair_dicts(conteudo: object) -> list[tuple[str, dict]]:
    encontrados: list[tuple[str, dict]] = []
    visitados: set[int] = set()

    def buscar(valor: object, chave_atual: str = "") -> None:
        if isinstance(valor, dict):
            if parece_automato(valor):
                obj_id = id(valor)
                if obj_id not in visitados:
                    visitados.add(obj_id)
                    encontrados.append((chave_atual, valor))
                return

            for chave, subvalor in valor.items():
                buscar(subvalor, str(chave))
        elif isinstance(valor, list):
            for idx, item in enumerate(valor):
                buscar(item, f"{chave_atual}[{idx}]" if chave_atual else str(idx))

    buscar(conteudo, "")
    return encontrados


def carregar_automatos(caminho_json: Path) -> tuple[Automato, Automato | None]:
    with caminho_json.open("r", encoding="utf-8") as arquivo:
        conteudo = json.load(arquivo)

    if not isinstance(conteudo, dict):
        raise ValueError("A raiz do arquivo JSON deve ser um objeto.")

    if "automato1" in conteudo and parece_automato(conteudo["automato1"]):
        af1 = Automato.from_dict(conteudo["automato1"])
        af2 = (
            Automato.from_dict(conteudo["automato2"])
            if "automato2" in conteudo and parece_automato(conteudo["automato2"])
            else None
        )
        return af1, af2

    candidatos = extrair_dicts(conteudo)
    if not candidatos:
        raise ValueError("Nenhum objeto de autômato válido encontrado no JSON.")

    af1 = Automato.from_dict(candidatos[0][1])
    af2 = Automato.from_dict(candidatos[1][1]) if len(candidatos) > 1 else None
    return af1, af2


def carregar_palavras_arquivo(caminho_txt: Path) -> list[str]:
    if not caminho_txt.is_file():
        raise FileNotFoundError("Arquivo de palavras não encontrado.")

    conteudo = caminho_txt.read_text(encoding="utf-8")
    return conteudo.split()


def testar_palavras_em_cadeia(af: Automato, palavras: list[str]) -> None:
    if not palavras:
        print("Nenhuma palavra encontrada.")
        return

    aceitas = 0
    for indice, palavra in enumerate(palavras, start=1):
        aceita = testar_palavra(af, palavra)
        if aceita:
            aceitas += 1
        status = "ACEITA" if aceita else "REJEITADA"
        print(f"  {indice}) {palavra!r}: {status}")

    rejeitadas = len(palavras) - aceitas
    print(f"{aceitas} aceita(s), {rejeitadas} rejeitada(s).")


def executar_teste_palavras(af: Automato, caminho_txt: Path) -> None:
    print("1 - Digitar palavra no terminal")
    print("2 - Testar palavras a partir de .txt")
    escolha = input("Escolha o modo de teste: ").strip()

    if escolha == "1":
        palavra = input("Digite a palavra que deseja testar (vazio para ε): ")
        aceita = testar_palavra(af, palavra)
        status = "ACEITA" if aceita else "REJEITADA"
        print(f"A palavra {palavra!r} foi {status} pelo autômato.")
    elif escolha == "2":
        palavras = carregar_palavras_arquivo(caminho_txt)
        testar_palavras_em_cadeia(af, palavras)
    else:
        print("Modo inválido, retornando ao menu.")


def exibir_info_automato(titulo: str, af: Automato) -> None:
    desc = af.descricao if af.descricao else "(sem descrição)"
    print(f"{titulo}: {desc} | estados={len(af.estados)} | finais={sorted(af.estados_finais)}")


def exibir_menu(af_atual: Automato, af1: Automato, af2: Automato | None) -> None:
    print("\n========== ASTOLFOS ==========")
    # exibir_info_automato("Autômato atual", af_atual.descricao)
    # if af2 is not None:
    #     exibir_info_automato("Autômato 2", af2)
    print("1 - Converter AFN com múltiplos estados iniciais para AFN-lambda")
    print("2 - Converter AFN-lambda para AFN")
    print("3 - Converter AFN/AFN-lambda para AFD")
    print("4 - Minimizar AFD")
    print("5 - Testar palavra(s)")
    print("6 - União de autômatos (AF1 ∪ AF2)")
    print("7 - Interseção de autômatos (AF1 ∩ AF2)")
    print("8 - Subtração de autômatos (AF1 - AF2)")
    print("9 - Complemento do autômato atual")
    print("0 - Sair")
    print("==============================")


def resolver_caminho_input(args: list[str]) -> Path:
    padrao = Path("data/input/dois_afds.json")
    if not args:
        return padrao

    if len(args) == 2 and args[0].lower() == "input":
        nome_arquivo = args[1]
        candidato_padrao = Path("data/input") / nome_arquivo
        if candidato_padrao.is_file():
            return candidato_padrao
        return Path(nome_arquivo)

    raise ValueError("Uso: python main.py [input arquivo.json]")


def main() -> int:
    diretorio_saida = Path("data/output/Py")
    arquivo_palavras = Path("data/input/teste_palavras.txt")

    try:
        caminho_json = resolver_caminho_input(sys.argv[1:])
    except ValueError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1

    if not caminho_json.is_file():
        print(f"Erro: JSON não encontrado em '{caminho_json}'", file=sys.stderr)
        return 1

    try:
        AF1, AF2 = carregar_automatos(caminho_json)
        AF = AF1
    except (OSError, json.JSONDecodeError, ValueError, TypeError, KeyError) as erro:
        print(f"Erro ao carregar os autômatos: {erro}", file=sys.stderr)
        return 1

    while True:
        exibir_menu(AF, AF1, AF2)
        try:
            opcao = input("Escolha uma opção: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nEncerrando o sistema.")
            break

        try:
            if opcao == "1":
                AF = convert_AFN_AFNlambida(AF)
                AF.salvar_json(diretorio_saida, "automatoAFN-lambda")

            elif opcao == "2":
                AF = convert_AFNlambda_AFN(AF)
                AF.salvar_json(diretorio_saida, "automatoAFN")

            elif opcao == "3":
                AF = convert_AFN_AFD(AF)
                AF.salvar_json(diretorio_saida, "automatoAFD")

            elif opcao == "4":
                AF = minimize_AFD(AF)
                AF.salvar_json(diretorio_saida, "automatoAFDmin")

            elif opcao == "5":
                executar_teste_palavras(AF, arquivo_palavras)

            elif opcao in {"6", "7", "8"}:
                if AF2 is None:
                    print("Esta operação precisa de um segundo autômato.")
                    continue

                if opcao == "6":
                    resultado = uniao_AF(AF1, AF2)
                    nome_arquivo = "automata_06_uniao"
                elif opcao == "7":
                    resultado = intersecao_AF(AF1, AF2)
                    nome_arquivo = "automata_07_interseccao"
                else:
                    resultado = subtracao_AF(AF1, AF2)
                    nome_arquivo = "automata_08_subtracao"

                resultado.salvar_json(diretorio_saida, nome_arquivo)
                AF = resultado

            elif opcao == "9":
                AF = complemento_AF(AF)
                AF.salvar_json(diretorio_saida, "automato-complemento")

            elif opcao == "0":
                print("Encerrando o sistema.")
                break

            else:
                print("Opção inválida. Escolha um número de 0 a 9.")

        except (OSError, ValueError, KeyError, TypeError) as erro:
            print(f"Não foi possível executar a operação: {erro}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
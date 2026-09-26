import json
from pathlib import Path
import sys

from sacanagens import salvar_grafo
from automata import Automato
from functions import *

def main():
  input_dir = Path("data/input")
  json_path = input_dir / "input_test.json"
  output_dir = Path("data/output")

  if not json_path.exists():
    print("Chapa, favor pocar o JSON aí né divo?")
    sys.exit(1)

  # Carregar dados JSON
  with open(json_path, "r", encoding="utf-8") as f:
    conteudo_json = json.load(f)

  print("Carregando autômatos em memória...")
  AF1_bruto = Automato.from_dict(conteudo_json["automato1"])

  # AF armazena o estado atual do autômato em processamento
  AF = AF1_bruto

  # Carrega AF2 se existir no JSON, senão usa AF1_bruto como padrão
  if "automato2" in conteudo_json:
    AF2_bruto = Automato.from_dict(conteudo_json["automato2"])
    AF2 = minimize_AFD(
        convert_AFN_AFD(
            convert_AFNlambda_AFN(convert_AFN_AFNlambida(AF2_bruto))
        )
    )
  else:
    AF2 = AF1_bruto

  print(f"Autômato AF1 Carregado: {AF}\n")
  salvar_grafo(AF, "data/output/output_Py/grafo")

  while True:
    print("\n--- Terminal Homoafetivo ---")
    print(
        "Escolha:\n"
        "1- Converter AFN múltiplos estados para AFN-lambda\n"
        "2- Converter AFN-lambda para AFN\n"
        "3- Converter AFN para AFD\n"
        "4- Minimizar AFD\n"
        "5- Teste palavras\n"
        "6- Realizar união de autômatos     (AFD-2)\n"
        "7- Realizar intersecção de AF  (AFD-2)\n"
        "8- Realizar subtração de AF    (AFD-2)\n"
        "9- Realizar complemento de AF  (AFD-1)\n"
        "0- Sair"
    )

    opcao = input("\nDigite: ").strip()

    match opcao:
      case "1":
        AF = convert_AFN_AFNlambida(AF)
        print(f"\n[OK] AF convertido para AFN-lambda:\n{AF}")
        AF.salvar_json(output_dir / "automata_01.json", chave="automatoAFN-lambida")

      case "2":
        AF = convert_AFNlambda_AFN(AF)
        print(f"\n[OK] AF convertido para AFN:\n{AF}")
        AF.salvar_json(output_dir / "automata_02.json", chave="automatoAFN")

      case "3":
        AF = convert_AFN_AFD(AF)
        print(f"\n[OK] AF convertido para AFD:\n{AF}")
        AF.salvar_json(output_dir / "automata_03.json", chave="automatoAFD")

      case "4":
        AF = minimize_AFD(AF)
        print(f"\n[OK] AF Minimizado:\n{AF}")
        AF.salvar_json(output_dir / "automata_04.json", chave="automatoAFDminim")

      case "5":
        palavra = input("Digite a palavra que deseja testar: ")
        aceito = testar_palavra(AF, palavra)
        status = "ACEITA" if aceito else "REJEITADA"
        print(f"\nA palavra '{palavra}' foi {status} pelo AF.")

      case "6":
        af_res = uniao_AF(AF, AF2)
        print(f"\n[OK] União realizada (AF ∪ AF2):\n{af_res}")
        af_res.salvar_json(output_dir / "automata_06.json", chave="uniao")

      case "7":
        af_res = interseccao_AF(AF, AF2)
        print(f"\n[OK] Intersecção realizada (AF ∩ AF2):\n{af_res}")
        af_res.salvar_json(
            output_dir / "automata_07.json", chave="interseccao"
        )

      case "8":
        af_res = subtracao_AF(AF, AF2)
        print(f"\n[OK] Subtração realizada (AF - AF2):\n{af_res}")
        af_res.salvar_json(output_dir / "automata_08.json", chave="subtracao")

      case "9":
        af_res = complemento_AF(AF)
        print(f"\n[OK] Complemento realizado (AF'):\n{af_res}")
        af_res.salvar_json(output_dir / "automata_09.json", chave="complemento")

      case "0":
        print("\nSaindo do terminal...")
        break

      case _:
        print("\nOpção inválida! Escolha um número de 0 a 9.")


if __name__ == "__main__":
  print("Awebo")
  main()
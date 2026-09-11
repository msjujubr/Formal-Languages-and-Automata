import json 
from pathlib import Path
from collections import deque

class Automato:
    def __init__(
      self, alfabeto, estados, estado_inicial, estados_finais, transicoes
    ):
        self.alfabeto = sorted(list(set(alfabeto)))
        self.estados = sorted(list(set(estados)))
        if isinstance(estado_inicial, (list, set)):
            self.estado_inicial = list(estado_inicial)
        else:
            self.estado_inicial = [estado_inicial]
        self.estados_finais = set(estados_finais)
        self.transicoes = [[t[0], t[1], t[2]] for t in transicoes]

    @classmethod
    def from_dict(cls, data):
        return cls(
            alfabeto=data["alfabeto"],
            estados=data["estados"],
            estado_inicial=data["estado-inicial"],
            estados_finais=data["estados-finais"],
            transicoes=data["transições"],
        )

    def to_dict(self):
        return {
            "alfabeto": self.alfabeto,
            "estados": self.estados,
            "estado-inicial": (
                self.estado_inicial[0]
                if len(self.estado_inicial) == 1
                else self.estado_inicial
            ),
            "estados-finais": sorted(list(self.estados_finais)),
            "transições": self.transicoes,
        }

    def salvar_json(self, destino, chave="automato1"):
        """Salva o autômato em um arquivo JSON.
        'destino' pode ser um Path de diretório + nome, ou o Path direto do arquivo.
        """
        if isinstance(destino, Path) and destino.is_dir():
            caminho_arquivo = destino / f"{chave}.json"
        elif isinstance(destino, (str, Path)) and not str(destino).endswith(".json"):
            caminho_arquivo = Path(destino) / f"{chave}.json"
        else:
            caminho_arquivo = Path(destino)

        caminho_arquivo.parent.mkdir(parents=True, exist_ok=True)

        dados = {chave: self.to_dict()}
        with open(caminho_arquivo, "w", encoding="utf-8") as f:
            json.dump(dados, f, indent=4, ensure_ascii=False)

        print(f"💾 Salvo em: {caminho_arquivo}")      
    
  
    def __repr__(self):
        return f"Automato(Estados={len(self.estados)}, Inicial={self.estado_inicial}, Finais={list(self.estados_finais)})"


# Calcula lambda (transições '&') para um conjunto de estados
def lambida(estados_conjunto, transicoes):
        resultado = set(estados_conjunto)
        pilha = list(estados_conjunto)

        while pilha:
            q = pilha.pop()
            for orig, dest, simb in transicoes:
                if orig == q and simb == "&" and dest not in resultado:
                    resultado.add(dest)
                    pilha.append(dest)
        return resultado


print("automata -- tudo legal por aqui :D")
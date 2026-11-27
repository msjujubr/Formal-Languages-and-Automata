import json

from collections import deque
from pathlib import Path
from typing import Iterable

SIMBOLO_LAMBDA = "&"


class Automato:
    def __init__(
        self,
        alfabeto: Iterable[str],
        estados: Iterable[str],
        estado_inicial: str | Iterable[str],
        estados_finais: Iterable[str],
        transicoes: Iterable[Iterable[str]],
        descricao: str = "",
    ) -> None:
        self.alfabeto = sorted(
            {str(simbolo) for simbolo in alfabeto if str(simbolo) != SIMBOLO_LAMBDA}
        )
        self.estados = sorted({str(estado) for estado in estados})

        if isinstance(estado_inicial, str):
            iniciais = [estado_inicial]
        else:
            iniciais = [str(estado) for estado in estado_inicial]
        self.estado_inicial = sorted(set(iniciais))
        self.estados_finais = {str(estado) for estado in estados_finais}
        self.descricao = str(descricao or "").strip()

        transicoes_normalizadas: list[list[str]] = []
        for transicao in transicoes:
            if len(transicao) != 3:
                raise ValueError(
                    f"Transição inválida: {transicao!r}. Use [origem, destino, símbolo]."
                )
            origem, destino, simbolo = (str(parte) for parte in transicao)
            transicoes_normalizadas.append([origem, destino, simbolo])

        self.transicoes = [
            list(t)
            for t in sorted(
                {tuple(t) for t in transicoes_normalizadas},
                key=lambda t: (t[0], t[2], t[1]),
            )
        ]
        self.validar()

    def validar(self) -> None:
        if not self.estados:
            raise ValueError("O autômato precisa ter pelo menos um estado.")
        if not self.estado_inicial:
            raise ValueError("O autômato precisa ter pelo menos um estado inicial.")

        estados = set(self.estados)
        if not set(self.estado_inicial).issubset(estados):
            faltantes = sorted(set(self.estado_inicial) - estados)
            raise ValueError(f"Estado(s) inicial(is) não declarado(s): {faltantes}")
        if not self.estados_finais.issubset(estados):
            faltantes = sorted(self.estados_finais - estados)
            raise ValueError(f"Estado(s) final(is) não declarado(s): {faltantes}")

        simbolos_validos = set(self.alfabeto) | {SIMBOLO_LAMBDA}
        for origem, destino, simbolo in self.transicoes:
            if origem not in estados or destino not in estados:
                raise ValueError(
                    f"A transição [{origem}, {destino}, {simbolo}] referencia um estado inexistente."
                )
            if simbolo not in simbolos_validos:
                raise ValueError(
                    f"O símbolo {simbolo!r} de uma transição não pertence ao alfabeto."
                )

    @classmethod
    def from_dict(cls, dados: dict) -> "Automato":
        try:
            transicoes = dados.get("transições", dados.get("transicoes"))
            if transicoes is None:
                raise KeyError("transições")

            estado_inicial = dados.get("estado-inicial", dados.get("estado_inicial"))
            estados_finais = dados.get("estados-finais", dados.get("estados_finais"))
            if estado_inicial is None:
                raise KeyError("estado-inicial")
            if estados_finais is None:
                raise KeyError("estados-finais")

            descricao = dados.get("descrição", dados.get("descricao", ""))

            return cls(
                alfabeto=dados["alfabeto"],
                estados=dados["estados"],
                estado_inicial=estado_inicial,
                estados_finais=estados_finais,
                transicoes=transicoes,
                descricao=descricao if descricao is not None else "",
            )
        except KeyError as erro:
            raise ValueError(f"Erro no JSON: chave obrigatória ausente {erro.args[0]!r}.") from erro

    def to_dict(self, usar_cedilha: bool = True) -> dict:
        chave_transicoes = "transições" if usar_cedilha else "transicoes"
        chave_descricao = "descrição" if usar_cedilha else "descricao"
        return {
            chave_descricao: self.descricao,
            "alfabeto": self.alfabeto,
            "estados": self.estados,
            "estado-inicial": (
                self.estado_inicial[0]
                if len(self.estado_inicial) == 1
                else self.estado_inicial
            ),
            "estados-finais": sorted(self.estados_finais),
            chave_transicoes: self.transicoes,
        }

    def salvar_json(
        self,
        destino: str | Path,
        nome: str = "automato1",
        usar_cedilha: bool = True,
    ) -> Path:
        caminho = Path(destino)
        if caminho.suffix.lower() != ".json":
            caminho = caminho / f"{nome}.json"

        caminho.parent.mkdir(parents=True, exist_ok=True)
        with caminho.open("w", encoding="utf-8") as arquivo:
            json.dump(
                {nome: self.to_dict(usar_cedilha=usar_cedilha)},
                arquivo,
                indent=4,
                ensure_ascii=False,
            )
        print(f"JSON salvo em: {caminho}")
        return caminho


def _compor_descricao(base: str, operacao: str) -> str:
    if base:
        return f"{base} ({operacao})"
    return operacao


def _compor_descricao_binaria(af1: Automato, af2: Automato, operacao: str) -> str:
    d1 = af1.descricao or "Autômato 1"
    d2 = af2.descricao or "Autômato 2"
    return f"{operacao}: [{d1}] e [{d2}]"


def fecho_lambda(
    estados_conjunto: Iterable[str], transicoes: Iterable[list[str]]
) -> set[str]:
    resultado = set(estados_conjunto)
    pilha = list(resultado)
    lista_transicoes = list(transicoes)

    while pilha:
        estado = pilha.pop()
        for origem, destino, simbolo in lista_transicoes:
            if origem == estado and simbolo == SIMBOLO_LAMBDA and destino not in resultado:
                resultado.add(destino)
                pilha.append(destino)
    return resultado


def testar_palavra(af: Automato, palavra: str) -> bool:
    estados_atuais = fecho_lambda(af.estado_inicial, af.transicoes)

    for simbolo in palavra:
        proximos = {
            destino
            for origem, destino, rotulo in af.transicoes
            if origem in estados_atuais and rotulo == simbolo
        }
        estados_atuais = fecho_lambda(proximos, af.transicoes)
        if not estados_atuais:
            return False

    return bool(estados_atuais & af.estados_finais)


def convert_AFN_AFNlambida(af: Automato) -> Automato:
    if len(af.estado_inicial) <= 1:
        return Automato(
            af.alfabeto,
            af.estados,
            af.estado_inicial,
            af.estados_finais,
            af.transicoes,
            descricao=_compor_descricao(af.descricao, "AFN-λ"),
        )

    novo_inicial = "Q_INIT"
    indice = 0
    while novo_inicial in af.estados:
        novo_inicial = f"Q_INIT_{indice}"
        indice += 1

    novos_estados = af.estados + [novo_inicial]
    novas_transicoes = af.transicoes + [
        [novo_inicial, estado, SIMBOLO_LAMBDA] for estado in af.estado_inicial
    ]
    return Automato(
        af.alfabeto,
        novos_estados,
        novo_inicial,
        af.estados_finais,
        novas_transicoes,
        descricao=_compor_descricao(af.descricao, "convertido para AFN-λ"),
    )


def convert_AFNlambda_AFN(af: Automato) -> Automato:
    novas_transicoes: set[tuple[str, str, str]] = set()
    novos_finais: set[str] = set()

    for estado in af.estados:
        fecho_origem = fecho_lambda({estado}, af.transicoes)
        if fecho_origem & af.estados_finais:
            novos_finais.add(estado)

        for simbolo in af.alfabeto:
            destinos_diretos = {
                destino
                for origem, destino, rotulo in af.transicoes
                if origem in fecho_origem and rotulo == simbolo
            }
            fecho_destinos = fecho_lambda(destinos_diretos, af.transicoes)
            for destino in fecho_destinos:
                novas_transicoes.add((estado, destino, simbolo))

    return Automato(
        af.alfabeto,
        af.estados,
        af.estado_inicial,
        novos_finais,
        novas_transicoes,
        descricao=_compor_descricao(af.descricao, "convertido para AFN"),
    )


def formatar_nome_conjunto(conjunto: Iterable[str], nome_vazio: str = "ERRO") -> str:
    ordenado = sorted(set(conjunto))
    return "{" + ",".join(ordenado) + "}" if ordenado else nome_vazio


def convert_AFN_AFD(af: Automato) -> Automato:
    alfabeto = [s for s in af.alfabeto if s != SIMBOLO_LAMBDA]
    todos_estados_originais = set(af.estados)
    nome_vazio = "ERRO"
    idx = 0
    while nome_vazio in todos_estados_originais:
        nome_vazio = f"ERRO_{idx}"
        idx += 1

    inicial = frozenset(fecho_lambda(af.estado_inicial, af.transicoes))
    fila = deque([inicial])
    visitados = {inicial}
    transicoes_dfa: list[list[str]] = []
    estados_dfa: set[str] = set()
    finais_dfa: set[str] = set()

    while fila:
        conjunto_atual = fila.popleft()
        nome_atual = formatar_nome_conjunto(conjunto_atual, nome_vazio)
        estados_dfa.add(nome_atual)

        if conjunto_atual & af.estados_finais:
            finais_dfa.add(nome_atual)

        for simbolo in alfabeto:
            destinos = {
                destino
                for origem, destino, rotulo in af.transicoes
                if origem in conjunto_atual and rotulo == simbolo
            }
            proximo = frozenset(fecho_lambda(destinos, af.transicoes))
            nome_proximo = formatar_nome_conjunto(proximo, nome_vazio)
            transicoes_dfa.append([nome_atual, nome_proximo, simbolo])

            if proximo not in visitados:
                visitados.add(proximo)
                fila.append(proximo)

    return Automato(
        alfabeto,
        estados_dfa,
        formatar_nome_conjunto(inicial, nome_vazio),
        finais_dfa,
        transicoes_dfa,
        descricao=_compor_descricao(af.descricao, "convertido para AFD"),
    )


def determinist(af: Automato) -> bool:
    if len(af.estado_inicial) != 1:
        return False
    destinos_por_par: dict[tuple[str, str], set[str]] = {}
    for origem, destino, simbolo in af.transicoes:
        if simbolo == SIMBOLO_LAMBDA:
            return False
        chave = (origem, simbolo)
        destinos_por_par.setdefault(chave, set()).add(destino)
    return all(len(destinos) <= 1 for destinos in destinos_por_par.values())


def completar_afd(af: Automato, alfabeto: Iterable[str] | None = None) -> Automato:
    if not determinist(af):
        raise ValueError("Erro: o autômato não é determinístico ou possui transições '&'.")

    simbolos = sorted(
        set(af.alfabeto if alfabeto is None else alfabeto) - {SIMBOLO_LAMBDA}
    )
    destino_por_par = {
        (origem, simbolo): destino for origem, destino, simbolo in af.transicoes
    }

    faltam_transicoes = any(
        (estado, simbolo) not in destino_por_par
        for estado in af.estados
        for simbolo in simbolos
    )

    estados = list(af.estados)
    estado_poco = "ERRO"
    indice = 0
    while estado_poco in estados:
        estado_poco = f"ERRO_{indice}"
        indice += 1

    if faltam_transicoes:
        estados.append(estado_poco)

    novas_transicoes: list[list[str]] = []
    for estado in estados:
        for simbolo in simbolos:
            destino = destino_por_par.get((estado, simbolo), estado_poco)
            novas_transicoes.append([estado, destino, simbolo])

    return Automato(
        simbolos,
        estados,
        af.estado_inicial,
        af.estados_finais,
        novas_transicoes,
        descricao=af.descricao,
    )


def minimize_AFD(af: Automato) -> Automato:
    if not determinist(af):
        raise ValueError("Não é AFD.")
    af = completar_afd(af)

    alcancaveis = set(af.estado_inicial)
    fila = deque(af.estado_inicial)
    saidas: dict[str, list[str]] = {estado: [] for estado in af.estados}
    for origem, destino, _ in af.transicoes:
        saidas[origem].append(destino)
    while fila:
        estado = fila.popleft()
        for destino in saidas[estado]:
            if destino not in alcancaveis:
                alcancaveis.add(destino)
                fila.append(destino)

    estados = sorted(alcancaveis)
    finais = af.estados_finais & alcancaveis
    destino_por_par = {
        (origem, simbolo): destino
        for origem, destino, simbolo in af.transicoes
        if origem in alcancaveis and destino in alcancaveis
    }

    particoes: list[set[str]] = []
    if finais:
        particoes.append(set(finais))
    nao_finais = set(estados) - finais
    if nao_finais:
        particoes.append(nao_finais)

    while True:
        indice_grupo = {
            estado: indice
            for indice, grupo in enumerate(particoes)
            for estado in grupo
        }
        novas_particoes: list[set[str]] = []
        houve_divisao = False

        for grupo in particoes:
            subgrupos: dict[tuple[int, ...], set[str]] = {}
            for estado in sorted(grupo):
                assinatura = tuple(
                    indice_grupo[destino_por_par[(estado, simbolo)]]
                    for simbolo in af.alfabeto
                )
                subgrupos.setdefault(assinatura, set()).add(estado)
            novas_particoes.extend(subgrupos.values())
            if len(subgrupos) > 1:
                houve_divisao = True

        particoes = novas_particoes
        if not houve_divisao:
            break

    particoes.sort(key=lambda grupo: (0 if grupo & finais else 1, sorted(grupo)))
    mapeamento: dict[str, str] = {}
    novos_estados: list[str] = []
    novos_finais: set[str] = set()
    for indice, grupo in enumerate(particoes):
        nome = f"M{indice}"
        novos_estados.append(nome)
        for estado in grupo:
            mapeamento[estado] = nome
        if grupo & finais:
            novos_finais.add(nome)

    novas_transicoes: list[list[str]] = []
    for grupo in particoes:
        representante = sorted(grupo)[0]
        origem_nova = mapeamento[representante]
        for simbolo in af.alfabeto:
            destino_antigo = destino_por_par[(representante, simbolo)]
            novas_transicoes.append(
                [origem_nova, mapeamento[destino_antigo], simbolo]
            )

    novo_inicial = mapeamento[af.estado_inicial[0]]
    return Automato(
        af.alfabeto,
        novos_estados,
        novo_inicial,
        novos_finais,
        novas_transicoes,
        descricao=_compor_descricao(af.descricao, "AFD minimizado"),
    )


def afd_alfabeto(af: Automato, alfabeto: Iterable[str]) -> Automato:
    deterministico = convert_AFN_AFD(af)
    return completar_afd(deterministico, alfabeto)


def operador_produto(af1: Automato, af2: Automato, tipo_operacao: str) -> Automato:
    rotulos_operacao = {
        "uniao": "União",
        "intersecao": "Interseção",
        "diferenca": "Subtração",
    }
    if tipo_operacao not in rotulos_operacao:
        raise ValueError(f"Erro: operação {tipo_operacao!r}.")

    alfabeto = sorted(set(af1.alfabeto) | set(af2.alfabeto))
    dfa1 = afd_alfabeto(af1, alfabeto)
    dfa2 = afd_alfabeto(af2, alfabeto)

    mapa1 = {(origem, simbolo): destino for origem, destino, simbolo in dfa1.transicoes}
    mapa2 = {(origem, simbolo): destino for origem, destino, simbolo in dfa2.transicoes}

    inicial = (dfa1.estado_inicial[0], dfa2.estado_inicial[0])
    fila = deque([inicial])
    nomes: dict[tuple[str, str], str] = {inicial: "P0"}
    estados: list[str] = []
    finais: set[str] = set()
    transicoes: list[list[str]] = []

    while fila:
        par = fila.popleft()
        nome_atual = nomes[par]
        estados.append(nome_atual)
        estado1, estado2 = par
        final1 = estado1 in dfa1.estados_finais
        final2 = estado2 in dfa2.estados_finais

        aceita = (
            (final1 or final2)
            if tipo_operacao == "uniao"
            else (final1 and final2)
            if tipo_operacao == "intersecao"
            else (final1 and not final2)
        )
        if aceita:
            finais.add(nome_atual)

        for simbolo in alfabeto:
            proximo = (
                mapa1[(estado1, simbolo)],
                mapa2[(estado2, simbolo)],
            )
            if proximo not in nomes:
                nomes[proximo] = f"P{len(nomes)}"
                fila.append(proximo)
            transicoes.append([nome_atual, nomes[proximo], simbolo])

    descricao_resultante = _compor_descricao_binaria(
        af1, af2, rotulos_operacao[tipo_operacao]
    )
    return Automato(
        alfabeto,
        estados,
        "P0",
        finais,
        transicoes,
        descricao=descricao_resultante,
    )


def uniao_AF(af1: Automato, af2: Automato) -> Automato:
    return operador_produto(af1, af2, "uniao")


def intersecao_AF(af1: Automato, af2: Automato) -> Automato:
    return operador_produto(af1, af2, "intersecao")


def subtracao_AF(af1: Automato, af2: Automato) -> Automato:
    return operador_produto(af1, af2, "diferenca")


def complemento_AF(af: Automato) -> Automato:
    if determinist(af):
        dfa = completar_afd(af)
    else:
        dfa = convert_AFN_AFD(af)
        dfa = completar_afd(dfa)

    novos_finais = set(dfa.estados) - dfa.estados_finais
    return Automato(
        dfa.alfabeto,
        dfa.estados,
        dfa.estado_inicial,
        novos_finais,
        dfa.transicoes,
        descricao=_compor_descricao(af.descricao, "complemento"),
    )
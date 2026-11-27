import argparse
import json
import math
import re
import sys
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

CAMPOS_AUTOMATO = {
    "alfabeto",
    "estados",
    "estado-inicial",
    "estados-finais",
    "transições",
}


def possui_campos_automato(dados: object) -> bool:
    """Verifica se um dicionário contém a estrutura básica de um autômato."""
    if not isinstance(dados, dict):
        return False

    campos = set(dados.keys())
    possui_inicial = "estado-inicial" in campos or "estado_inicial" in campos
    possui_finais = "estados-finais" in campos or "estados_finais" in campos
    possui_transicoes = "transições" in campos or "transicoes" in campos

    return (
        "alfabeto" in campos
        and "estados" in campos
        and possui_inicial
        and possui_finais
        and possui_transicoes
    )


def extrair_automatos(conteudo: object) -> list[tuple[str, dict]]:
    """
    Encontra todos os autômatos válidos em um JSON (em objetos ou listas).
    Garante identificadores únicos para evitar sobrescrita de imagens.
    """
    if not isinstance(conteudo, dict):
        raise ValueError("A raiz do JSON deve ser um objeto.")

    encontrados: list[tuple[str, dict]] = []
    ids_visitados: set[int] = set()
    contagem_nomes: dict[str, int] = {}

    def registrar(nome_base: str, objeto: dict) -> None:
        chave_limpa = nome_base.strip("_") or "automato"
        ocorrencias = contagem_nomes.get(chave_limpa, 0) + 1
        contagem_nomes[chave_limpa] = ocorrencias
        nome_final = chave_limpa if ocorrencias == 1 else f"{chave_limpa}_{ocorrencias}"
        encontrados.append((nome_final, objeto))

    def percorrer(valor: object, caminho: str = "") -> None:
        if isinstance(valor, dict):
            if possui_campos_automato(valor):
                obj_id = id(valor)
                if obj_id not in ids_visitados:
                    ids_visitados.add(obj_id)
                    registrar(caminho or "automato", valor)
                return

            for chave, subvalor in valor.items():
                novo_caminho = f"{caminho}_{chave}" if caminho else str(chave)
                percorrer(subvalor, novo_caminho)

        elif isinstance(valor, list):
            for idx, item in enumerate(valor):
                novo_caminho = f"{caminho}_{idx}" if caminho else f"item_{idx}"
                percorrer(item, novo_caminho)

    percorrer(conteudo, "")
    return encontrados


def normalizar_dados(
    dados: dict,
) -> tuple[list[str], list[str], set[str], set[str], list[list[str]]]:
    estados = sorted({str(estado) for estado in dados["estados"]})

    iniciais_raw = dados.get("estado-inicial", dados.get("estado_inicial"))
    if iniciais_raw is None:
        raise ValueError("Campo 'estado-inicial' ausente.")

    if isinstance(iniciais_raw, (list, tuple, set)):
        iniciais = {str(estado) for estado in iniciais_raw}
    else:
        iniciais = {str(iniciais_raw)}

    finais_raw = dados.get("estados-finais", dados.get("estados_finais", []))
    finais = {str(estado) for estado in finais_raw}

    transicoes_raw = dados.get("transições", dados.get("transicoes", []))
    transicoes: list[list[str]] = []

    for transicao in transicoes_raw:
        if not isinstance(transicao, (list, tuple)) or len(transicao) != 3:
            raise ValueError(f"Transição inválida: {transicao!r}.")
        transicoes.append([str(parte) for parte in transicao])

    if not estados:
        raise ValueError("O autômato não possui estados.")
    if not iniciais or not iniciais.issubset(estados):
        raise ValueError("O estado inicial não foi declarado em 'estados'.")
    if not finais.issubset(estados):
        raise ValueError("Há estado final que não foi declarado em 'estados'.")

    for origem, destino, _ in transicoes:
        if origem not in estados or destino not in estados:
            raise ValueError(
                f"Transição referencia estado inexistente: {origem} -> {destino}."
            )

    return estados, sorted(iniciais), finais, set(estados), transicoes


def _calcular_posicoes(
    estados: list[str],
    transicoes: list[list[str]],
) -> dict[str, tuple[float, float]]:
    """Calcula posições bem espaçadas para os estados."""
    n = len(estados)
    maior_rotulo = max((len(e) for e in estados), default=1)
    espaco_x = max(3.2, maior_rotulo * 0.34 + 1.8)

    if n == 1:
        return {estados[0]: (0.0, 0.0)}

    if n <= 6:
        # Leve alternância vertical quando há muitos estados em linha para dar respiro aos rótulos
        return {
            estado: (
                indice * espaco_x,
                (0.45 if (n >= 5 and indice % 2 == 1) else 0.0),
            )
            for indice, estado in enumerate(estados)
        }

    grafo = nx.DiGraph()
    grafo.add_nodes_from(estados)
    for origem, destino, _ in transicoes:
        if origem != destino:
            grafo.add_edge(origem, destino)

    k_valor = max(1.8, 2.6 / math.sqrt(n)) + maior_rotulo * 0.08
    return nx.spring_layout(grafo, seed=42, k=k_valor, scale=max(3.5, n * 0.65))


def _tamanho_fonte_estado(nome: str, raio: float) -> float:
    """Ajusta o tamanho da fonte para caber dentro do círculo do estado."""
    if len(nome) <= 2:
        return 11.0
    if len(nome) <= 4:
        return 9.5
    if len(nome) <= 7:
        return 8.0
    return max(6.5, 7.5 - (len(nome) - 7) * 0.25)


def salvar_grafo(
    dados: dict,
    caminho_saida: str | Path,
    titulo: str | None = None,
) -> Path:
    """Desenha um autômato em alta resolução e salva sua representação em PNG."""
    estados, iniciais_lista, finais, _, transicoes = normalizar_dados(dados)
    iniciais = set(iniciais_lista)

    caminho = Path(caminho_saida)
    if caminho.suffix.lower() != ".png":
        caminho = caminho.with_suffix(".png")
    caminho.parent.mkdir(parents=True, exist_ok=True)

    # Agrupa símbolos que ligam o mesmo par (origem, destino)
    transicoes_agrupadas: dict[tuple[str, str], list[str]] = {}
    for origem, destino, simbolo in transicoes:
        par = (origem, destino)
        transicoes_agrupadas.setdefault(par, [])
        if simbolo not in transicoes_agrupadas[par]:
            transicoes_agrupadas[par].append(simbolo)

    rotulos = {
        par: ", ".join(sorted(simbolos))
        for par, simbolos in transicoes_agrupadas.items()
    }

    pos = _calcular_posicoes(estados, transicoes)
    maior_rotulo = max((len(e) for e in estados), default=1)
    raio = max(0.42, min(0.75, 0.36 + maior_rotulo * 0.035))

    xs = [coord[0] for coord in pos.values()]
    ys = [coord[1] for coord in pos.values()]
    largura_dados = max(4.0, (max(xs) - min(xs)) + 4.0)
    altura_dados = max(3.5, (max(ys) - min(ys)) + 3.5)

    fig_w = min(24.0, max(10.0, largura_dados * 0.72))
    fig_h = min(16.0, max(6.0, altura_dados * 0.85))

    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica", "sans-serif"]
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    cor_borda = "#1e293b"
    cor_seta = "#334155"
    cor_rotulo = "#b91c1c"
    estilo_caixa_rotulo = {
        "boxstyle": "round,pad=0.25",
        "fc": "#ffffff",
        "ec": "#e2e8f0",
        "lw": 0.8,
        "alpha": 0.96,
    }

    try:
        # Calcula recuo em pontos para que as setas parem exatamente na borda do círculo
        fig.canvas.draw()
        ax_box = ax.get_window_extent()
        x_min_tmp = min(xs) - raio - 1.2
        x_max_tmp = max(xs) + raio + 1.2
        y_min_tmp = min(ys) - raio - 1.2
        y_max_tmp = max(ys) + raio + 1.2
        span_x = max(1e-6, x_max_tmp - x_min_tmp)
        span_y = max(1e-6, y_max_tmp - y_min_tmp)

        px_por_unid_x = ax_box.width / span_x
        px_por_unid_y = ax_box.height / span_y
        # 72 pontos por polegada / dpi atual
        pt_por_px = 72.0 / fig.dpi
        shrink_pt = raio * min(px_por_unid_x, px_por_unid_y) * pt_por_px

        # 1. Desenha arestas e auto-transições
        for (origem, destino), rotulo in rotulos.items():
            x1, y1 = pos[origem]
            x2, y2 = pos[destino]

            if origem == destino:
                loop_w = raio * 1.55
                loop_h = raio * 1.65
                centro_y = y1 + raio * 0.85

                arco = mpatches.Arc(
                    (x1, centro_y),
                    width=loop_w,
                    height=loop_h,
                    angle=0,
                    theta1=-25,
                    theta2=205,
                    color=cor_seta,
                    lw=1.7,
                    zorder=2,
                )
                ax.add_patch(arco)

                # Ponta de seta no lado direito do loop
                ang = math.radians(-15)
                px = x1 + (loop_w / 2.0) * math.cos(ang)
                py = centro_y + (loop_h / 2.0) * math.sin(ang)
                ax.annotate(
                    "",
                    xy=(px, py),
                    xytext=(px + 0.04, py + 0.12),
                    arrowprops={
                        "arrowstyle": "-|>",
                        "color": cor_seta,
                        "lw": 1.6,
                        "mutation_scale": 14,
                    },
                    zorder=3,
                )

                ax.text(
                    x1,
                    centro_y + (loop_h / 2.0) + 0.14,
                    rotulo,
                    ha="center",
                    va="bottom",
                    fontsize=9.5,
                    fontweight="bold",
                    color=cor_rotulo,
                    bbox=estilo_caixa_rotulo,
                    zorder=6,
                )
            else:
                tem_volta = (destino, origem) in rotulos
                if tem_volta:
                    rad = 0.24
                elif abs(y2 - y1) < 1e-6 and x2 < x1:
                    rad = -0.22
                else:
                    rad = 0.0

                seta = mpatches.FancyArrowPatch(
                    (x1, y1),
                    (x2, y2),
                    arrowstyle="-|>",
                    mutation_scale=16,
                    connectionstyle=f"arc3,rad={rad}",
                    color=cor_seta,
                    lw=1.7,
                    shrinkA=shrink_pt,
                    shrinkB=shrink_pt,
                    zorder=2,
                )
                ax.add_patch(seta)

                # Ponto médio deslocado perpendicularmente ao segmento
                mx = (x1 + x2) / 2.0
                my = (y1 + y2) / 2.0
                dx = x2 - x1
                dy = y2 - y1
                comp = math.hypot(dx, dy) or 1.0
                nx_dir = -dy / comp
                ny_dir = dx / comp

                desloc = rad * comp * 0.55
                if abs(rad) < 1e-6:
                    desloc = 0.22 if ny_dir >= 0 else -0.22

                ax.text(
                    mx + nx_dir * desloc,
                    my + ny_dir * desloc,
                    rotulo,
                    ha="center",
                    va="center",
                    fontsize=9.5,
                    fontweight="bold",
                    color=cor_rotulo,
                    bbox=estilo_caixa_rotulo,
                    zorder=6,
                )

        # 2. Desenha os estados
        for estado in estados:
            x, y = pos[estado]
            inicial = estado in iniciais
            final = estado in finais

            if inicial and final:
                cor_fundo = "#bae6fd"
            elif inicial:
                cor_fundo = "#bbf7d0"
            elif final:
                cor_fundo = "#fecdd3"
            else:
                cor_fundo = "#f8fafc"

            ax.add_patch(
                plt.Circle(
                    (x, y),
                    raio,
                    facecolor=cor_fundo,
                    edgecolor=cor_borda,
                    lw=2.0,
                    zorder=3,
                )
            )

            if final:
                ax.add_patch(
                    plt.Circle(
                        (x, y),
                        raio * 0.82,
                        facecolor="none",
                        edgecolor=cor_borda,
                        lw=1.6,
                        zorder=4,
                    )
                )

            ax.text(
                x,
                y,
                estado,
                ha="center",
                va="center",
                fontsize=_tamanho_fonte_estado(estado, raio),
                fontweight="bold",
                color="#0f172a",
                zorder=5,
            )

            if inicial:
                ax.annotate(
                    "início",
                    xy=(x - raio, y),
                    xytext=(x - raio - max(0.75, raio * 1.15), y),
                    arrowprops={
                        "arrowstyle": "-|>",
                        "color": cor_borda,
                        "lw": 1.8,
                        "mutation_scale": 15,
                    },
                    fontsize=9,
                    fontweight="bold",
                    color=cor_borda,
                    ha="right",
                    va="center",
                    zorder=5,
                )

        # 3. Legenda simples
        legendas = [
            mpatches.Patch(facecolor="#bbf7d0", edgecolor=cor_borda, label="Inicial"),
            mpatches.Patch(facecolor="#fecdd3", edgecolor=cor_borda, label="Final"),
            mpatches.Patch(facecolor="#bae6fd", edgecolor=cor_borda, label="Inicial e Final"),
            mpatches.Patch(facecolor="#f8fafc", edgecolor=cor_borda, label="Regular"),
        ]
        ax.legend(
            handles=legendas,
            loc="upper center",
            bbox_to_anchor=(0.5, -0.02),
            ncol=4,
            frameon=False,
            fontsize=8.5,
        )

        margem_x = max(1.6, raio * 2.2, (max(xs) - min(xs)) * 0.08)
        margem_y = max(1.6, raio * 2.4, (max(ys) - min(ys)) * 0.18)

        ax.set_xlim(min(xs) - margem_x, max(xs) + margem_x)
        ax.set_ylim(min(ys) - margem_y, max(ys) + margem_y)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(
            titulo or "Representação do Autômato",
            fontsize=13,
            fontweight="bold",
            color="#0f172a",
            pad=14,
        )

        fig.savefig(caminho, bbox_inches="tight", dpi=300, facecolor="white")
    finally:
        plt.close(fig)

    print(f"Imagem salva em: {caminho}")
    return caminho


def nome_seguro(nome: str) -> str:
    """Converte um caminho de chaves em um nome adequado para arquivo."""
    nome = re.sub(r"[^A-Za-z0-9_-]+", "_", nome)
    return nome.strip("_") or "automato"


def construir_nome_unico(
    caminho_entrada: Path,
    caminho_json: Path,
    identificador: str,
    nomes_usados: set[str],
) -> str:
    """Gera um nome de arquivo .png único dentro da pasta de saída."""
    try:
        relativo = caminho_json.relative_to(caminho_entrada).with_suffix("")
        partes_caminho = [nome_seguro(p) for p in relativo.parts if p]
        prefixo = "_".join(partes_caminho) or nome_seguro(caminho_json.stem)
    except ValueError:
        prefixo = nome_seguro(caminho_json.stem)

    sufixo = nome_seguro(identificador)
    base = f"{prefixo}_{sufixo}" if sufixo else prefixo

    candidato = base
    contador = 2
    while candidato.lower() in nomes_usados:
        candidato = f"{base}_{contador}"
        contador += 1

    nomes_usados.add(candidato.lower())
    return f"{candidato}.png"


def processar_subpasta(
    caminho_entrada: Path,
    caminho_saida: Path,
) -> tuple[int, int, int]:
    """Percorre os JSON da subpasta e salva todos os autômatos válidos."""
    arquivos_json = sorted(caminho_entrada.rglob("*.json"))

    if not arquivos_json:
        print(f"Nenhum arquivo JSON encontrado em: {caminho_entrada}")
        return 0, 0, 0

    total_encontrados = 0
    total_salvos = 0
    total_erros = 0
    nomes_usados: set[str] = set()

    for caminho_json in arquivos_json:
        print(f"\nLendo: {caminho_json}")

        try:
            with caminho_json.open("r", encoding="utf-8") as arquivo:
                conteudo = json.load(arquivo)

            automatos = extrair_automatos(conteudo)
            if not automatos:
                print("  Nenhum autômato identificado neste JSON.")
                continue

            total_encontrados += len(automatos)

            for identificador, dados in automatos:
                nome_saida = construir_nome_unico(
                    caminho_entrada,
                    caminho_json,
                    identificador,
                    nomes_usados,
                )
                destino = caminho_saida / nome_saida

                try:
                    salvar_grafo(dados, destino, titulo=f"Autômato: {identificador}")
                    total_salvos += 1
                except (ValueError, TypeError, KeyError) as erro:
                    total_erros += 1
                    print(
                        f"  Não foi possível salvar '{identificador}': {erro}",
                        file=sys.stderr,
                    )

        except (OSError, json.JSONDecodeError, ValueError, TypeError) as erro:
            total_erros += 1
            print(f"  Erro ao ler {caminho_json}: {erro}", file=sys.stderr)

    return total_encontrados, total_salvos, total_erros


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="modo", required=True)

    subparsers.add_parser(
        "input",
        help="Gera as imagens dos autômatos de entrada em data/input.",
    )

    parser_output = subparsers.add_parser(
        "output",
        help="Gera as imagens dos autômatos da pasta X dentro de data/output.",
    )
    parser_output.add_argument(
        "pasta",
        help="Nome da subpasta dentro de data/output (ex.: Asm, C, Pas, Py).",
    )

    args = parser.parse_args()

    pasta_data = Path("data").resolve()
    pasta_imagens_base = (pasta_data / "img").resolve()

    if args.modo == "input":
        caminho_entrada = (pasta_data / "input").resolve()
        caminho_saida = pasta_imagens_base / "input"
    else:
        pasta_output_base = (pasta_data / "output").resolve()
        caminho_entrada = (pasta_output_base / args.pasta).resolve()

        if (
            not caminho_entrada.is_relative_to(pasta_output_base)
            or caminho_entrada == pasta_output_base
        ):
            print(
                "Erro: informe uma subpasta válida dentro de 'data/output'.",
                file=sys.stderr,
            )
            return 1

        for item in pasta_output_base.iterdir():
            if item.is_dir() and item.name.lower() == args.pasta.lower():
                caminho_entrada = item.resolve()
                break

        caminho_saida = pasta_imagens_base / "output" / caminho_entrada.name

    if not caminho_entrada.is_dir():
        print(
            f"Erro: pasta não encontrada: {caminho_entrada}",
            file=sys.stderr,
        )
        return 1

    encontrados, salvos, erros = processar_subpasta(
        caminho_entrada,
        caminho_saida,
    )

    print("\n--- Resumo ---")
    print(f"Autômatos encontrados: {encontrados}")
    print(f"Imagens salvas: {salvos}")
    print(f"Erros: {erros}")
    print(f"Pasta de saída: {caminho_saida}")

    return 1 if erros and salvos == 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
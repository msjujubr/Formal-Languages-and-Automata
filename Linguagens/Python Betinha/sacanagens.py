from pathlib import Path
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np


# Gera o automato graficamente
def salvar_grafo(automato, caminho_saida="data/img/grafo.png"):
  caminho = Path(caminho_saida)
  caminho.parent.mkdir(parents=True, exist_ok=True)
  if caminho.suffix != ".png":
    caminho = caminho.with_suffix(".png")

  fig, ax = plt.subplots(figsize=(10, 5))

  # agrupa transições entre os mesmos pares de estados (incluindo self-loops)
  transicoes_agrupadas = {}
  for orig, dest, simb in automato.transicoes:
    chave = (orig, dest)
    if chave in transicoes_agrupadas:
      if simb not in transicoes_agrupadas[chave]:
        transicoes_agrupadas[chave].append(simb)
    else:
      transicoes_agrupadas[chave] = [simb]

  rotulos = {k: ", ".join(v) for k, v in transicoes_agrupadas.items()}

  # Define o layout dos nós (horizontal)
  G = nx.DiGraph()
  for e in automato.estados:
    G.add_node(e)
  for u, v in rotulos.keys():
    if u != v:
      G.add_edge(u, v)

  estados_ordenados = sorted(automato.estados)
  if len(estados_ordenados) <= 6:
    # Disposição linear horizontal padronizada (ex: Q0 -> Q1 -> Q2)
    pos = {estado: (i * 2.5, 0.0) for i, estado in enumerate(estados_ordenados)}
  else:
    try:
      pos = nx.planar_layout(G)
    except nx.NetworkXException:
      pos = nx.kamada_kawai_layout(G)

  node_radius = 0.35

  # Desenhar Arestas e Auto-transições
  for (orig, dest), label in rotulos.items():
    x1, y1 = pos[orig]
    x2, y2 = pos[dest]

    if orig == dest:
      # Auto-transição: arco no topo do nó
      arc = mpatches.Arc(
          (x1, y1 + node_radius * 0.7),
          width=node_radius * 1.8,
          height=node_radius * 2.2,
          angle=0,
          theta1=25,
          theta2=335,
          color="#2b2d42",
          lw=1.5,
      )
      ax.add_patch(arc)

      # Cabeça da seta do self-loop
      arrow_x = x1 + (node_radius * 0.9) * np.cos(np.radians(25))
      arrow_y = y1 + node_radius * 0.7 + (node_radius * 1.1) * np.sin(np.radians(25))
      ax.annotate(
          "",
          xy=(arrow_x, arrow_y),
          xytext=(arrow_x + 0.01, arrow_y + 0.04),
          arrowprops=dict(
              arrowstyle="-|>", color="#2b2d42", mutation_scale=14, lw=1.5
          ),
      )

      # Rótulo do self-loop
      ax.text(
          x1,
          y1 + node_radius * 2.1,
          label,
          fontsize=10,
          fontweight="bold",
          color="#d90429",
          ha="center",
          va="bottom",
          bbox=dict(
              boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.9
          ),
      )
    else:
      # Transição entre nós distintos
      tem_volta = (dest, orig) in rotulos
      rad = 0.25 if tem_volta else (0.15 if x2 < x1 else 0.0)

      arrow = mpatches.FancyArrowPatch(
          posA=(x1, y1),
          posB=(x2, y2),
          arrowstyle="-|>",
          mutation_scale=18,
          connectionstyle=f"arc3,rad={rad}",
          color="#2b2d42",
          lw=1.5,
          shrinkA=node_radius * 100,
          shrinkB=node_radius * 100,
      )
      ax.add_patch(arrow)

      # Posição central do rótulo
      mid_x = (x1 + x2) / 2
      mid_y = (y1 + y2) / 2
      offset_y = 0.18 if rad >= 0 else -0.18

      ax.text(
          mid_x,
          mid_y + offset_y,
          label,
          fontsize=10,
          fontweight="bold",
          color="#d90429",
          ha="center",
          va="center",
          bbox=dict(
              boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85
          ),
      )

  # Desenhar Estados (Nós)
  for estado in automato.estados:
    x, y = pos[estado]
    is_init = estado in automato.estado_inicial
    is_final = estado in automato.estados_finais

    # Definição de cores
    if is_init and is_final:
      cor_fundo = "#a2d2ff"
    elif is_init:
      cor_fundo = "#b7e4c7"
    elif is_final:
      cor_fundo = "#ffb7b2"
    else:
      cor_fundo = "#edf2f4"

    cor_borda = "#2b2d42"

    # Círculo externo
    circle = plt.Circle(
        (x, y),
        node_radius,
        facecolor=cor_fundo,
        edgecolor=cor_borda,
        lw=2,
        zorder=3,
    )
    ax.add_patch(circle)

    # DUPLO CÍRCULO para Estados Finais (Norma de LFA)
    if is_final:
      inner_circle = plt.Circle(
          (x, y),
          node_radius * 0.8,
          facecolor="none",
          edgecolor=cor_borda,
          lw=1.5,
          zorder=4,
      )
      ax.add_patch(inner_circle)

    # Rótulo do Estado
    ax.text(
        x,
        y,
        estado,
        fontsize=11,
        fontweight="bold",
        color="#1a1a1a",
        ha="center",
        va="center",
        zorder=5,
    )

    # SETA DE ENTRADA para Estado Inicial
    if is_init:
      ax.annotate(
          "início",
          xy=(x - node_radius, y),
          xytext=(x - node_radius - 0.7, y),
          arrowprops=dict(
              arrowstyle="-|>", color="#2b2d42", lw=2, mutation_scale=18
          ),
          fontsize=9,
          fontweight="bold",
          color="#2b2d42",
          ha="right",
          va="center",
          zorder=5,
      )

  # 5. Ajustes finais de exibição
  ax.set_aspect("equal")
  ax.axis("off")

  # Define margens adequadas para evitar cortar textos e laços
  xs = [p[0] for p in pos.values()]
  ys = [p[1] for p in pos.values()]
  ax.set_xlim(min(xs) - 1.5, max(xs) + 1.2)
  ax.set_ylim(min(ys) - 1.2, max(ys) + 1.2)

  plt.title("Representação do Autômato", fontsize=13, fontweight="bold", pad=20)
  plt.tight_layout()
  plt.savefig(caminho, bbox_inches="tight", dpi=300)
  plt.close()

  print(f"Grafo salvo em: {caminho}")

if __name__ == "__main__":
    # usar aqui para salvar manualmente grafos gerados por outras linguagens?
    # json_path = "data/output/PastaLing/output.json"
    
    # if not json_path.exists():
    #     print("Chapa, favor pocar o JSON aí né diva?")
    #     sys.exit(1)

    # # Carregar dados JSON
    # with open(json_path, "r", encoding="utf-8") as f:
    #     conteudo_json = json.load(f)

    # AF1_bruto = Automato.from_dict(conteudo_json["automatoRes"])
    # salvar_grafo(AF1_bruto, "data/img/grafLing.png")
    
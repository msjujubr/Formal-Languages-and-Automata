from collections import deque
from automata import Automato, lambida

# Presumindo a existência da classe Automato e da função lambida no módulo/escopo:
# from automato import Automato, lambida


def testar_palavra(af, palavra):
  estado_atual = lambida(set(af.estado_inicial), af.transicoes)

  for simbolo in palavra:
    proximos = set()
    for q in estado_atual:
      for orig, dest, sim in af.transicoes:
        if orig == q and sim == simbolo:
          proximos.add(dest)
    estado_atual = lambida(proximos, af.transicoes)
    if not estado_atual:
      return False

  return bool(estado_atual.intersection(af.estados_finais))


def convert_AFN_AFNlambida(af):
  if len(af.estado_inicial) <= 1:
    return af

  novo_inicial = "Q_INIT"
  i = 0

  while novo_inicial in af.estados:
    novo_inicial = f"Q_INIT_{i}"
    i += 1

  novos_estados = af.estados + [novo_inicial]
  novas_transicoes = list(af.transicoes)

  for q_init in af.estado_inicial:
    novas_transicoes.append([novo_inicial, q_init, "&"])

  return Automato(
      af.alfabeto,
      novos_estados,
      [novo_inicial],
      af.estados_finais,
      novas_transicoes,
  )


def convert_AFNlambda_AFN(af):
  novas_transicoes = []
  novos_finais = set()

  for q in af.estados:
    fecho_q = lambida({q}, af.transicoes)

    if fecho_q.intersection(af.estados_finais):
      novos_finais.add(q)

    for sim in af.alfabeto:
      if sim == "&":
        continue

      alcancaveis_sim = set()
      for orig, dest, s in af.transicoes:
        if orig in fecho_q and s == sim:
          alcancaveis_sim.add(dest)

      fecho_destinos = lambida(alcancaveis_sim, af.transicoes)
      for d in fecho_destinos:
        if [q, d, sim] not in novas_transicoes:
          novas_transicoes.append([q, d, sim])

  alfabeto_sem_lambda = [s for s in af.alfabeto if s != "&"]

  return Automato(
      alfabeto_sem_lambda,
      af.estados,
      af.estado_inicial,
      novos_finais,
      novas_transicoes,
  )


def formatar_nome_conjunto(conjunto):
  return "{" + ",".join(sorted(list(conjunto))) + "}" if conjunto else "SINK"


def convert_AFN_AFD(af):
  estado_inicial_set = frozenset(af.estado_inicial)
  fila = deque([estado_inicial_set])
  visitados = {estado_inicial_set}

  novas_transicoes = []
  novos_estados = set()
  novos_finais = set()

  while fila:
    atual = fila.popleft()
    nome_atual = formatar_nome_conjunto(atual)
    novos_estados.add(nome_atual)

    if any(q in af.estados_finais for q in atual):
      novos_finais.add(nome_atual)

    for sim in af.alfabeto:
      proximo = set()
      for orig, dest, s in af.transicoes:
        if orig in atual and s == sim:
          proximo.add(dest)

      proximo_frozen = frozenset(proximo)
      nome_proximo = formatar_nome_conjunto(proximo_frozen)
      novas_transicoes.append([nome_atual, nome_proximo, sim])

      if proximo_frozen not in visitados:
        visitados.add(proximo_frozen)
        fila.append(proximo_frozen)

  return Automato(
      af.alfabeto,
      list(novos_estados),
      formatar_nome_conjunto(estado_inicial_set),
      novos_finais,
      novas_transicoes,
  )


def minimize_AFD(af):
  # Remover estados inalcançáveis
  alcancaveis = set()
  fila = deque(af.estado_inicial)
  alcancaveis.update(af.estado_inicial)

  while fila:
    q = fila.popleft()
    for orig, dest, _ in af.transicoes:
      if orig == q and dest not in alcancaveis:
        alcancaveis.add(dest)
        fila.append(dest)

  estados_alcan = [e for e in af.estados if e in alcancaveis]
  finais_alcan = set(e for e in af.estados_finais if e in alcancaveis)
  trans_alcan = [
      t
      for t in af.transicoes
      if t[0] in alcancaveis and t[1] in alcancaveis
  ]

  # Agrupamento por equivalência
  nao_finais = set(estados_alcan) - finais_alcan
  particoes = []
  if finais_alcan:
    particoes.append(finais_alcan)
  if nao_finais:
    particoes.append(nao_finais)

  def obter_grupo(q, parts):
    for idx, p in enumerate(parts):
      if q in p:
        return idx
    return -1

  alterado = True
  while alterado:
    alterado = False
    novas_particoes = []
    for grupo in particoes:
      if len(grupo) <= 1:
        novas_particoes.append(grupo)
        continue

      subgrupos = {}
      for q in grupo:
        assinatura = []
        for sim in af.alfabeto:
          dest = next(
              (t[1] for t in trans_alcan if t[0] == q and t[2] == sim), None
          )
          assinatura.append(obter_grupo(dest, particoes) if dest else -1)

        key = tuple(assinatura)
        subgrupos.setdefault(key, set()).add(q)

      novas_particoes.extend(subgrupos.values())
      if len(subgrupos) > 1:
        alterado = True

    particoes = novas_particoes

  # Reconstrução do AFD Minimizado
  mapeamento = {}
  novos_estados = []
  novos_finais = set()

  for idx, grupo in enumerate(particoes):
    nome = f"M{idx}"
    novos_estados.append(nome)
    for q in grupo:
      mapeamento[q] = nome
    if grupo.intersection(finais_alcan):
      novos_finais.add(nome)

  novo_inicial = mapeamento[af.estado_inicial[0]]
  novas_transicoes = []
  vistos = set()

  for orig, dest, sim in trans_alcan:
    m_orig, m_dest = mapeamento[orig], mapeamento[dest]
    if (m_orig, m_dest, sim) not in vistos:
      vistos.add((m_orig, m_dest, sim))
      novas_transicoes.append([m_orig, m_dest, sim])

  return Automato(
      af.alfabeto, novos_estados, novo_inicial, novos_finais, novas_transicoes
  )


def uniao_AF(af1, af2):
  return operador_produto(af1, af2, "balburdia")


def interseccao_AF(af1, af2):
  return operador_produto(af1, af2, "serelepagens")


def subtracao_AF(af1, af2):
  return operador_produto(af1, af2, "astolfo")


def operador_produto(af1, af2, tipo_operacao):
  alfabeto = sorted(list(set(af1.alfabeto).union(af2.alfabeto)))

  def get_dest(af, q, sim):
    for orig, dest, s in af.transicoes:
      if orig == q and s == sim:
        return dest
    return None

  init1, init2 = af1.estado_inicial[0], af2.estado_inicial[0]
  estado_init_prod = f"({init1},{init2})"

  fila = deque([(init1, init2)])
  visitados = {(init1, init2)}

  novos_estados = set([estado_init_prod])
  novos_finais = set()
  novas_transicoes = []

  while fila:
    q1, q2 = fila.popleft()
    nome_atual = f"({q1},{q2})"

    is_f1 = q1 in af1.estados_finais
    is_f2 = q2 in af2.estados_finais

    if tipo_operacao == "balburdia" and (is_f1 or is_f2):
      novos_finais.add(nome_atual)
    elif tipo_operacao == "serelepagens" and (is_f1 and is_f2):
      novos_finais.add(nome_atual)
    elif tipo_operacao == "astolfo" and (is_f1 and not is_f2):
      novos_finais.add(nome_atual)

    for sim in alfabeto:
      d1 = get_dest(af1, q1, sim)
      d2 = get_dest(af2, q2, sim)

      if d1 is not None and d2 is not None:
        nome_prox = f"({d1},{d2})"
        novos_estados.add(nome_prox)
        novas_transicoes.append([nome_atual, nome_prox, sim])

        if (d1, d2) not in visitados:
          visitados.add((d1, d2))
          fila.append((d1, d2))

  return Automato(
      alfabeto,
      list(novos_estados),
      estado_init_prod,
      novos_finais,
      novas_transicoes,
  )


def complemento_AF(af):
  novos_finais = set(af.estados) - af.estados_finais
  return Automato(
      af.alfabeto, af.estados, af.estado_inicial, novos_finais, af.transicoes
  )


print("functions -- tudo legal por aqui :D")
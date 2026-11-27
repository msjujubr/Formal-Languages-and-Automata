#include "automata.hpp"

#include <algorithm>
#include <deque>
#include <map>
#include <sstream>
#include <stdexcept>
#include <unordered_map>

namespace astolfos {
namespace {

template <typename T>
std::vector<T> ordenar_unicos(const std::vector<T>& entrada) {
    std::set<T> s(entrada.begin(), entrada.end());
    return {s.begin(), s.end()};
}

std::string compor_descricao(const std::string& base, const std::string& operacao) {
    return base.empty() ? operacao : base + " (" + operacao + ")";
}

std::string compor_descricao_binaria(const Automato& a, const Automato& b,
                                     const std::string& operacao) {
    return operacao + ": [" + (a.descricao.empty() ? "Autômato 1" : a.descricao)
         + "] e [" + (b.descricao.empty() ? "Autômato 2" : b.descricao) + "]";
}

using Par = std::pair<std::string, std::string>;
using MapaTransicao = std::map<Par, std::string>;

MapaTransicao mapa_transicoes(const Automato& af) {
    MapaTransicao mapa;
    for (const auto& [origem, destino, simbolo] : af.transicoes)
        mapa[{origem, simbolo}] = destino;
    return mapa;
}

std::string nome_unico(const std::string& base, const std::set<std::string>& existentes) {
    if (!existentes.count(base)) return base;
    for (std::size_t i = 0;; ++i) {
        auto candidato = base + "_" + std::to_string(i);
        if (!existentes.count(candidato)) return candidato;
    }
}

}


Automato::Automato(const std::vector<std::string>& alfa,
                   const std::vector<std::string>& estados_,
                   const std::vector<std::string>& iniciais,
                   const std::set<std::string>& finais,
                   const std::vector<Transicao>& trans,
                   const std::string& desc)
    : estados(ordenar_unicos(estados_)),
      estado_inicial(ordenar_unicos(iniciais)),
      estados_finais(finais),
      descricao(desc) {
    for (const auto& s : alfa) if (s != SIMBOLO_LAMBDA) alfabeto.push_back(s);
    alfabeto = ordenar_unicos(alfabeto);
    transicoes = trans;
    std::sort(transicoes.begin(), transicoes.end(), [](const auto& a, const auto& b) {
        return std::tie(std::get<0>(a), std::get<2>(a), std::get<1>(a))
             < std::tie(std::get<0>(b), std::get<2>(b), std::get<1>(b));
    });
    transicoes.erase(std::unique(transicoes.begin(), transicoes.end()), transicoes.end());
    validar();
}

void Automato::validar() const {
    if (estados.empty()) throw std::invalid_argument("O autômato precisa ter pelo menos um estado.");
    if (estado_inicial.empty()) throw std::invalid_argument("O autômato precisa ter pelo menos um estado inicial.");
    std::set<std::string> qs(estados.begin(), estados.end());
    for (const auto& q : estado_inicial)
        if (!qs.count(q)) throw std::invalid_argument("Estado inicial não declarado: " + q);
    for (const auto& q : estados_finais)
        if (!qs.count(q)) throw std::invalid_argument("Estado final não declarado: " + q);
    std::set<std::string> sigma(alfabeto.begin(), alfabeto.end());
    sigma.insert(SIMBOLO_LAMBDA);
    for (const auto& [o, d, a] : transicoes) {
        if (!qs.count(o) || !qs.count(d))
            throw std::invalid_argument("Transição referencia estado inexistente: [" + o + ", " + d + ", " + a + "]");
        if (!sigma.count(a))
            throw std::invalid_argument("Símbolo de transição não pertence ao alfabeto: " + a);
    }
}

std::set<std::string> fecho_lambda(const std::set<std::string>& iniciais,
                                   const std::vector<Transicao>& transicoes) {
    std::set<std::string> resultado = iniciais;
    std::vector<std::string> pilha(iniciais.begin(), iniciais.end());
    while (!pilha.empty()) {
        auto atual = pilha.back(); pilha.pop_back();
        for (const auto& [origem, destino, simbolo] : transicoes) {
            if (origem == atual && simbolo == SIMBOLO_LAMBDA && !resultado.count(destino)) {
                resultado.insert(destino);
                pilha.push_back(destino);
            }
        }
    }
    return resultado;
}

bool testar_palavra(const Automato& af, const std::string& palavra) {
    std::set<std::string> iniciais(af.estado_inicial.begin(), af.estado_inicial.end());
    auto atuais = fecho_lambda(iniciais, af.transicoes);
    for (char c : palavra) {
        std::string simbolo(1, c);
        std::set<std::string> proximos;
        for (const auto& [origem, destino, rotulo] : af.transicoes)
            if (atuais.count(origem) && rotulo == simbolo) proximos.insert(destino);
        atuais = fecho_lambda(proximos, af.transicoes);
        if (atuais.empty()) return false;
    }
    for (const auto& q : atuais) if (af.estados_finais.count(q)) return true;
    return false;
}

Automato convert_AFN_AFNlambida(const Automato& af) {
    if (af.estado_inicial.size() <= 1)
        return Automato(af.alfabeto, af.estados, af.estado_inicial, af.estados_finais,
                        af.transicoes, compor_descricao(af.descricao, "AFN-λ"));
    std::set<std::string> existentes(af.estados.begin(), af.estados.end());
    std::string novo = nome_unico("Q_INIT", existentes);
    auto estados = af.estados; estados.push_back(novo);
    auto trans = af.transicoes;
    for (const auto& q : af.estado_inicial) trans.emplace_back(novo, q, SIMBOLO_LAMBDA);
    return Automato(af.alfabeto, estados, {novo}, af.estados_finais, trans,
                    compor_descricao(af.descricao, "convertido para AFN-λ"));
}

Automato convert_AFNlambda_AFN(const Automato& af) {
    std::vector<Transicao> trans;
    std::set<std::string> finais;
    for (const auto& q : af.estados) {
        auto fecho = fecho_lambda({q}, af.transicoes);
        for (const auto& f : af.estados_finais) if (fecho.count(f)) finais.insert(q);
        for (const auto& a : af.alfabeto) {
            std::set<std::string> destinos;
            for (const auto& [o, d, rot] : af.transicoes)
                if (fecho.count(o) && rot == a) destinos.insert(d);
            auto fecho_destinos = fecho_lambda(destinos, af.transicoes);
            for (const auto& d : fecho_destinos) trans.emplace_back(q, d, a);
        }
    }
    return Automato(af.alfabeto, af.estados, af.estado_inicial, finais, trans,
                    compor_descricao(af.descricao, "convertido para AFN"));
}

std::string formatar_nome_conjunto(const std::set<std::string>& conjunto,
                                   const std::string& nome_vazio) {
    if (conjunto.empty()) return nome_vazio;
    std::ostringstream out; out << "{";
    bool primeiro = true;
    for (const auto& q : conjunto) { if (!primeiro) out << ","; out << q; primeiro = false; }
    out << "}"; return out.str();
}

Automato convert_AFN_AFD(const Automato& af) {
    std::set<std::string> sigma(af.alfabeto.begin(), af.alfabeto.end());
    std::set<std::string> qs(af.estados.begin(), af.estados.end());
    std::string nome_vazio = nome_unico("ERRO", qs);
    std::set<std::string> iniciais(af.estado_inicial.begin(), af.estado_inicial.end());
    std::set<std::string> inicial = fecho_lambda(iniciais, af.transicoes);
    std::deque<std::set<std::string>> fila{inicial};
    std::set<std::set<std::string>> visitados{inicial};
    std::set<std::string> estados, finais;
    std::vector<Transicao> trans;
    while (!fila.empty()) {
        auto atual = fila.front(); fila.pop_front();
        auto nome_atual = formatar_nome_conjunto(atual, nome_vazio);
        estados.insert(nome_atual);
        for (const auto& q : atual) if (af.estados_finais.count(q)) finais.insert(nome_atual);
        for (const auto& a : sigma) {
            std::set<std::string> destinos;
            for (const auto& [o, d, rot] : af.transicoes)
                if (atual.count(o) && rot == a) destinos.insert(d);
            auto prox = fecho_lambda(destinos, af.transicoes);
            auto nome_prox = formatar_nome_conjunto(prox, nome_vazio);
            trans.emplace_back(nome_atual, nome_prox, a);
            if (!visitados.count(prox)) { visitados.insert(prox); fila.push_back(prox); }
        }
    }
    std::vector<std::string> estados_v(estados.begin(), estados.end());
    return Automato(af.alfabeto, estados_v, {formatar_nome_conjunto(inicial, nome_vazio)},
                    finais, trans, compor_descricao(af.descricao, "convertido para AFD"));
}

bool determinist(const Automato& af) {
    if (af.estado_inicial.size() != 1) return false;
    std::map<Par, std::set<std::string>> destinos;
    for (const auto& [o, d, a] : af.transicoes) {
        if (a == SIMBOLO_LAMBDA) return false;
        destinos[{o, a}].insert(d);
    }
    for (const auto& [chave, ds] : destinos) if (ds.size() > 1) return false;
    return true;
}

Automato completar_afd(const Automato& af,
                       const std::optional<std::vector<std::string>>& alfabeto_opcional) {
    if (!determinist(af)) throw std::invalid_argument("O autômato não é determinístico ou possui transições '&'.");
    auto sigma = ordenar_unicos(alfabeto_opcional.value_or(af.alfabeto));
    sigma.erase(std::remove(sigma.begin(), sigma.end(), SIMBOLO_LAMBDA), sigma.end());
    auto mapa = mapa_transicoes(af);
    bool falta = false;
    for (const auto& q : af.estados) for (const auto& a : sigma)
        if (!mapa.count({q, a})) falta = true;
    auto estados = af.estados;
    std::set<std::string> existentes(estados.begin(), estados.end());
    std::string poco = nome_unico("ERRO", existentes);
    if (falta) estados.push_back(poco);
    std::vector<Transicao> trans;
    for (const auto& q : estados) for (const auto& a : sigma) {
        auto it = mapa.find({q, a});
        trans.emplace_back(q, it == mapa.end() ? poco : it->second, a);
    }
    return Automato(sigma, estados, af.estado_inicial, af.estados_finais, trans, af.descricao);
}

Automato minimize_AFD(const Automato& entrada) {
    if (!determinist(entrada)) throw std::invalid_argument("Não é AFD.");
    auto af = completar_afd(entrada);
    std::map<std::string, std::vector<std::string>> saidas;
    for (const auto& [o, d, a] : af.transicoes) saidas[o].push_back(d);
    std::set<std::string> alcancaveis(af.estado_inicial.begin(), af.estado_inicial.end());
    std::deque<std::string> fila(af.estado_inicial.begin(), af.estado_inicial.end());
    while (!fila.empty()) {
        auto q = fila.front(); fila.pop_front();
        for (const auto& d : saidas[q]) if (!alcancaveis.count(d)) {
            alcancaveis.insert(d); fila.push_back(d);
        }
    }
    std::set<std::string> finais;
    for (const auto& q : af.estados_finais) if (alcancaveis.count(q)) finais.insert(q);
    auto mapa = mapa_transicoes(af);
    std::vector<std::set<std::string>> particoes;
    if (!finais.empty()) particoes.push_back(finais);
    std::set<std::string> nao_finais;
    for (const auto& q : alcancaveis) if (!finais.count(q)) nao_finais.insert(q);
    if (!nao_finais.empty()) particoes.push_back(nao_finais);

    bool dividiu = true;
    while (dividiu) {
        dividiu = false;
        std::map<std::string, std::size_t> grupo_de;
        for (std::size_t i = 0; i < particoes.size(); ++i)
            for (const auto& q : particoes[i]) grupo_de[q] = i;
        std::vector<std::set<std::string>> novas;
        for (const auto& grupo : particoes) {
            std::map<std::vector<std::size_t>, std::set<std::string>> sub;
            for (const auto& q : grupo) {
                std::vector<std::size_t> assinatura;
                for (const auto& a : af.alfabeto) {
                    auto it = mapa.find({q, a});
                    if (it == mapa.end()) throw std::logic_error("AFD incompleto durante minimização.");
                    assinatura.push_back(grupo_de.at(it->second));
                }
                sub[assinatura].insert(q);
            }
            if (sub.size() > 1) dividiu = true;
            for (auto& [assinatura, conjunto] : sub) novas.push_back(conjunto);
        }
        particoes = std::move(novas);
    }

    std::sort(particoes.begin(), particoes.end(), [&](const auto& a, const auto& b) {
        bool af = std::any_of(a.begin(), a.end(), [&](const auto& q){ return finais.count(q); });
        bool bf = std::any_of(b.begin(), b.end(), [&](const auto& q){ return finais.count(q); });
        if (af != bf) return af > bf;
        return a < b;
    });
    std::map<std::string, std::string> nome;
    std::vector<std::string> novos_estados;
    std::set<std::string> novos_finais;
    for (std::size_t i = 0; i < particoes.size(); ++i) {
        auto n = "M" + std::to_string(i); novos_estados.push_back(n);
        for (const auto& q : particoes[i]) nome[q] = n;
        for (const auto& q : particoes[i]) if (finais.count(q)) novos_finais.insert(n);
    }
    std::vector<Transicao> novas_trans;
    for (const auto& grupo : particoes) {
        const auto& representante = *grupo.begin();
        auto origem = nome.at(representante);
        for (const auto& a : af.alfabeto) {
            auto destino = mapa.at({representante, a});
            novas_trans.emplace_back(origem, nome.at(destino), a);
        }
    }
    auto inicial = nome.at(af.estado_inicial.front());
    return Automato(af.alfabeto, novos_estados, {inicial}, novos_finais, novas_trans,
                    compor_descricao(af.descricao, "AFD minimizado"));
}

Automato afd_alfabeto(const Automato& af, const std::vector<std::string>& alfabeto) {
    return completar_afd(convert_AFN_AFD(af), alfabeto);
}

Automato operador_produto(const Automato& af1, const Automato& af2,
                          const std::string& tipo) {
    if (tipo != "uniao" && tipo != "intersecao" && tipo != "diferenca")
        throw std::invalid_argument("Operação inválida: " + tipo);
    std::set<std::string> uniao_sigma(af1.alfabeto.begin(), af1.alfabeto.end());
    uniao_sigma.insert(af2.alfabeto.begin(), af2.alfabeto.end());
    std::vector<std::string> sigma(uniao_sigma.begin(), uniao_sigma.end());
    auto a = afd_alfabeto(af1, sigma), b = afd_alfabeto(af2, sigma);
    auto ma = mapa_transicoes(a), mb = mapa_transicoes(b);
    using EstadoPar = std::pair<std::string, std::string>;
    EstadoPar inicial{a.estado_inicial.front(), b.estado_inicial.front()};
    std::deque<EstadoPar> fila{inicial};
    std::map<EstadoPar, std::string> nomes{{inicial, "P0"}};
    std::vector<std::string> estados;
    std::set<std::string> finais;
    std::vector<Transicao> trans;
    while (!fila.empty()) {
        auto p = fila.front(); fila.pop_front();
        auto atual = nomes.at(p); estados.push_back(atual);
        bool f1 = a.estados_finais.count(p.first), f2 = b.estados_finais.count(p.second);
        bool aceita = tipo == "uniao" ? (f1 || f2)
                    : tipo == "intersecao" ? (f1 && f2) : (f1 && !f2);
        if (aceita) finais.insert(atual);
        for (const auto& s : sigma) {
            EstadoPar prox{ma.at({p.first, s}), mb.at({p.second, s})};
            if (!nomes.count(prox)) {
                nomes[prox] = "P" + std::to_string(nomes.size());
                fila.push_back(prox);
            }
            trans.emplace_back(atual, nomes.at(prox), s);
        }
    }
    std::string op = tipo == "uniao" ? "União" : tipo == "intersecao" ? "Interseção" : "Subtração";
    return Automato(sigma, estados, {"P0"}, finais, trans,
                    compor_descricao_binaria(af1, af2, op));
}

Automato uniao_AF(const Automato& a, const Automato& b) { return operador_produto(a, b, "uniao"); }
Automato intersecao_AF(const Automato& a, const Automato& b) { return operador_produto(a, b, "intersecao"); }
Automato subtracao_AF(const Automato& a, const Automato& b) { return operador_produto(a, b, "diferenca"); }

Automato complemento_AF(const Automato& af) {
    auto dfa = determinist(af) ? completar_afd(af) : completar_afd(convert_AFN_AFD(af));
    std::set<std::string> finais;
    for (const auto& q : dfa.estados) if (!dfa.estados_finais.count(q)) finais.insert(q);
    return Automato(dfa.alfabeto, dfa.estados, dfa.estado_inicial, finais, dfa.transicoes,
                    compor_descricao(af.descricao, "complemento"));
}

} 
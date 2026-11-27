#pragma once

#include <filesystem>
#include <optional>
#include <set>
#include <string>
#include <tuple>
#include <vector>

namespace astolfos {

inline const std::string SIMBOLO_LAMBDA = "&";
using Transicao = std::tuple<std::string, std::string, std::string>;

class Automato {
public:
    std::vector<std::string> alfabeto;
    std::vector<std::string> estados;
    std::vector<std::string> estado_inicial;
    std::set<std::string> estados_finais;
    std::vector<Transicao> transicoes;
    std::string descricao;

    Automato() = default;
    Automato(const std::vector<std::string>& alfabeto,
             const std::vector<std::string>& estados,
             const std::vector<std::string>& estado_inicial,
             const std::set<std::string>& estados_finais,
             const std::vector<Transicao>& transicoes,
             const std::string& descricao = "");

    void validar() const;
    void salvar_json(const std::filesystem::path& destino,
                     const std::string& nome = "automato1",
                     bool usar_cedilha = true) const;
};

std::set<std::string> fecho_lambda(
    const std::set<std::string>& estados,
    const std::vector<Transicao>& transicoes);

bool testar_palavra(const Automato& af, const std::string& palavra);

Automato convert_AFN_AFNlambida(const Automato& af);
Automato convert_AFNlambda_AFN(const Automato& af);
std::string formatar_nome_conjunto(const std::set<std::string>& conjunto,
                                   const std::string& nome_vazio = "ERRO");
Automato convert_AFN_AFD(const Automato& af);

bool determinist(const Automato& af);
Automato completar_afd(const Automato& af,
                       const std::optional<std::vector<std::string>>& alfabeto = std::nullopt);
Automato minimize_AFD(const Automato& af);
Automato afd_alfabeto(const Automato& af, const std::vector<std::string>& alfabeto);

Automato operador_produto(const Automato& af1, const Automato& af2,
                          const std::string& tipo_operacao);
Automato uniao_AF(const Automato& af1, const Automato& af2);
Automato intersecao_AF(const Automato& af1, const Automato& af2);
Automato subtracao_AF(const Automato& af1, const Automato& af2);
Automato complemento_AF(const Automato& af);

} 
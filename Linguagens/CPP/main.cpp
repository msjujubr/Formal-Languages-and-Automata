#include "automata.hpp"

#include <nlohmann/json.hpp>
#include <algorithm>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <vector>

using json = nlohmann::json;
using namespace astolfos;

namespace {

bool contem_chave(const json& j, const std::string& a, const std::string& b) {
    return j.contains(a) || j.contains(b);
}

bool parece_automato(const json& j) {
    if (!j.is_object()) return false;
    return j.contains("alfabeto") && j.contains("estados")
        && contem_chave(j, "estado-inicial", "estado_inicial")
        && contem_chave(j, "estados-finais", "estados_finais")
        && contem_chave(j, "transições", "transicoes");
}

const json& obter(const json& j, const std::string& a, const std::string& b) {
    if (j.contains(a)) return j.at(a);
    return j.at(b);
}

std::vector<std::string> ler_vetor_strings(const json& j) {
    if (!j.is_array()) throw std::invalid_argument("Era esperado um vetor no JSON.");
    std::vector<std::string> r;
    for (const auto& x : j) {
        if (!x.is_string()) throw std::invalid_argument("Os elementos do vetor devem ser strings.");
        r.push_back(x.get<std::string>());
    }
    return r;
}

Automato from_json(const json& j) {
    auto alfa = ler_vetor_strings(j.at("alfabeto"));
    auto estados = ler_vetor_strings(j.at("estados"));
    std::vector<std::string> iniciais;
    const auto& ini = obter(j, "estado-inicial", "estado_inicial");
    if (ini.is_string()) iniciais.push_back(ini.get<std::string>());
    else iniciais = ler_vetor_strings(ini);
    auto finais_v = ler_vetor_strings(obter(j, "estados-finais", "estados_finais"));
    std::set<std::string> finais(finais_v.begin(), finais_v.end());
    const auto& tj = obter(j, "transições", "transicoes");
    if (!tj.is_array()) throw std::invalid_argument("As transições devem formar um vetor.");
    std::vector<Transicao> trans;
    for (const auto& t : tj) {
        auto partes = ler_vetor_strings(t);
        if (partes.size() != 3) throw std::invalid_argument("Cada transição deve ter [origem, destino, símbolo].");
        trans.emplace_back(partes[0], partes[1], partes[2]);
    }
    std::string desc;
    if (j.contains("descrição")) desc = j.at("descrição").get<std::string>();
    else if (j.contains("descricao")) desc = j.at("descricao").get<std::string>();
    return Automato(alfa, estados, iniciais, finais, trans, desc);
}

void buscar_automatos(const json& valor, std::vector<std::pair<std::string, json>>& encontrados,
                      const std::string& chave = "") {
    if (valor.is_object()) {
        if (parece_automato(valor)) {
            encontrados.emplace_back(chave, valor);
            return;
        }
        for (auto it = valor.begin(); it != valor.end(); ++it)
            buscar_automatos(it.value(), encontrados, it.key());
    } else if (valor.is_array()) {
        for (std::size_t i = 0; i < valor.size(); ++i)
            buscar_automatos(valor[i], encontrados, chave.empty() ? std::to_string(i)
                                                                  : chave + "[" + std::to_string(i) + "]");
    }
}

std::pair<Automato, std::optional<Automato>> carregar_automatos(const std::filesystem::path& caminho) {
    std::ifstream in(caminho);
    if (!in) throw std::runtime_error("Não foi possível abrir o JSON: " + caminho.string());
    json conteudo; in >> conteudo;
    if (!conteudo.is_object()) throw std::invalid_argument("A raiz do JSON deve ser um objeto.");
    if (conteudo.contains("automato1") && parece_automato(conteudo["automato1"])) {
        Automato a1 = from_json(conteudo["automato1"]);
        std::optional<Automato> a2;
        if (conteudo.contains("automato2") && parece_automato(conteudo["automato2"]))
            a2 = from_json(conteudo["automato2"]);
        return {a1, a2};
    }
    std::vector<std::pair<std::string, json>> encontrados;
    buscar_automatos(conteudo, encontrados);
    if (encontrados.empty()) throw std::invalid_argument("Nenhum autômato válido encontrado no JSON.");
    std::optional<Automato> a2;
    if (encontrados.size() > 1) a2 = from_json(encontrados[1].second);
    return {from_json(encontrados[0].second), a2};
}

void salvar_json(const Automato& af, const std::filesystem::path& destino,
                 const std::string& nome, bool cedilha = true) {
    auto caminho = destino;
    if (caminho.extension() != ".json") caminho /= nome + ".json";
    std::filesystem::create_directories(caminho.parent_path());
    json j;
    auto& obj = j[nome];
    obj[cedilha ? "descrição" : "descricao"] = af.descricao;
    obj["alfabeto"] = af.alfabeto;
    obj["estados"] = af.estados;
    obj["estado-inicial"] = af.estado_inicial.size() == 1
        ? json(af.estado_inicial.front()) : json(af.estado_inicial);
    obj["estados-finais"] = std::vector<std::string>(af.estados_finais.begin(), af.estados_finais.end());
    auto& trans = obj[cedilha ? "transições" : "transicoes"] = json::array();
    for (const auto& [o, d, s] : af.transicoes) trans.push_back({o, d, s});
    std::ofstream out(caminho);
    if (!out) throw std::runtime_error("Não foi possível gravar: " + caminho.string());
    out << j.dump(4) << '\n';
    std::cout << "JSON salvo em: " << caminho << "\n";
}

std::vector<std::string> carregar_palavras(const std::filesystem::path& caminho) {
    std::ifstream in(caminho);
    if (!in) throw std::runtime_error("Arquivo de palavras não encontrado: " + caminho.string());
    std::vector<std::string> palavras;
    std::string p;
    while (in >> p) palavras.push_back(p);
    return palavras;
}

void testar_palavras_em_cadeia(const Automato& af, const std::vector<std::string>& palavras) {
    if (palavras.empty()) { std::cout << "Nenhuma palavra encontrada.\n"; return; }
    std::size_t aceitas = 0, indice = 1;
    for (const auto& p : palavras) {
        bool aceita = testar_palavra(af, p);
        if (aceita) ++aceitas;
        std::cout << "  " << indice++ << ") '" << p << "': " << (aceita ? "ACEITA" : "REJEITADA") << '\n';
    }
    std::cout << aceitas << " aceita(s), " << palavras.size() - aceitas << " rejeitada(s).\n";
}

void executar_teste(const Automato& af, const std::filesystem::path& arquivo_palavras) {
    std::cout << "1 - Digitar palavra no terminal\n2 - Testar palavras a partir de .txt\n";
    std::cout << "Escolha o modo de teste: ";
    std::string escolha; std::getline(std::cin, escolha);
    if (escolha == "1") {
        std::cout << "Digite a palavra (vazio para ε): ";
        std::string palavra; std::getline(std::cin, palavra);
        std::cout << "A palavra '" << palavra << "' foi "
                  << (testar_palavra(af, palavra) ? "ACEITA" : "REJEITADA") << ".\n";
    } else if (escolha == "2") {
        testar_palavras_em_cadeia(af, carregar_palavras(arquivo_palavras));
    } else std::cout << "Modo inválido, retornando ao menu.\n";
}

void exibir_menu() {
    std::cout << "\n========== ASTOLFOS C++ ==========\n"
              << "1 - Converter AFN com múltiplos estados iniciais para AFN-lambda\n"
              << "2 - Converter AFN-lambda para AFN\n"
              << "3 - Converter AFN/AFN-lambda para AFD\n"
              << "4 - Minimizar AFD\n"
              << "5 - Testar palavra(s)\n"
              << "6 - União de autômatos (AF1 U AF2)\n"
              << "7 - Interseção de autômatos (AF1 ^ AF2)\n"
              << "8 - Subtração de autômatos (AF1 - AF2)\n"
              << "9 - Complemento do autômato atual\n"
              << "0 - Sair\n"
              << "==================================\n";
}

} // namespace

int main(int argc, char* argv[]) {
    std::filesystem::path caminho_json = "data/input/dois_afds.json";
    if (argc == 3 && std::string(argv[1]) == "input") {
        std::filesystem::path candidato = std::filesystem::path("data/input") / argv[2];
        caminho_json = std::filesystem::is_regular_file(candidato) ? candidato : argv[2];
    } else if (argc != 1) {
        std::cerr << "Uso: astolfos [input arquivo.json]\n";
        return 1;
    }

    const std::filesystem::path diretorio_saida = "data/output/Cpp";
    const std::filesystem::path arquivo_palavras = "data/input/teste_palavras.txt";
    if (!std::filesystem::is_regular_file(caminho_json)) {
        std::cerr << "JSON não encontrado: " << caminho_json << '\n';
        return 1;
    }

    Automato AF1;
    std::optional<Automato> AF2;
    Automato AF;
    try {
        auto carregados = carregar_automatos(caminho_json);
        AF1 = carregados.first;
        AF2 = carregados.second;
        AF = AF1;
    } catch (const std::exception& e) {
        std::cerr << "Erro ao carregar autômatos: " << e.what() << '\n';
        return 1;
    }

    while (true) {
        exibir_menu();
        std::cout << "Escolha uma opção: ";
        std::string opcao;
        if (!std::getline(std::cin, opcao)) break;
        try {
            if (opcao == "1") {
                AF = convert_AFN_AFNlambida(AF);
                salvar_json(AF, diretorio_saida, "automatoAFN-lambda");
            } else if (opcao == "2") {
                AF = convert_AFNlambda_AFN(AF);
                salvar_json(AF, diretorio_saida, "automatoAFN");
            } else if (opcao == "3") {
                AF = convert_AFN_AFD(AF);
                salvar_json(AF, diretorio_saida, "automatoAFD");
            } else if (opcao == "4") {
                AF = minimize_AFD(AF);
                salvar_json(AF, diretorio_saida, "automatoAFDmin");
            } else if (opcao == "5") {
                executar_teste(AF, arquivo_palavras);
            } else if (opcao == "6" || opcao == "7" || opcao == "8") {
                if (!AF2) { std::cout << "Esta operação precisa de um segundo autômato.\n"; continue; }
                Automato resultado = opcao == "6" ? uniao_AF(AF1, *AF2)
                                    : opcao == "7" ? intersecao_AF(AF1, *AF2)
                                                   : subtracao_AF(AF1, *AF2);
                std::string nome = opcao == "6" ? "automata_06_uniao"
                                 : opcao == "7" ? "automata_07_interseccao"
                                                : "automata_08_subtracao";
                salvar_json(resultado, diretorio_saida, nome);
                AF = resultado;
            } else if (opcao == "9") {
                AF = complemento_AF(AF);
                salvar_json(AF, diretorio_saida, "automato-complemento");
            } else if (opcao == "0") {
                std::cout << "Encerrando o sistema.\n"; break;
            } else std::cout << "Opção inválida. Escolha de 0 a 9.\n";
        } catch (const std::exception& e) {
            std::cerr << "Não foi possível executar a operação: " << e.what() << '\n';
        }
    }
    return 0;
}

#ifndef ASTOLFOS_AUTOMATA_H
#define ASTOLFOS_AUTOMATA_H

#include <stdbool.h>
#include <stddef.h>

#define MAX_ESTADOS 128
#define MAX_ALFABETO 64
#define MAX_TRANSICOES 1024
#define TAM_NOME 128
#define TAM_DESCRICAO 512
#define SIMBOLO_LAMBDA "&"

typedef struct { char origem[TAM_NOME], destino[TAM_NOME], simbolo[TAM_NOME]; } Transicao;
typedef struct {
    char alfabeto[MAX_ALFABETO][TAM_NOME]; int n_alfabeto;
    char estados[MAX_ESTADOS][TAM_NOME]; int n_estados;
    char iniciais[MAX_ESTADOS][TAM_NOME]; int n_iniciais;
    char finais[MAX_ESTADOS][TAM_NOME]; int n_finais;
    Transicao transicoes[MAX_TRANSICOES]; int n_transicoes;
    char descricao[TAM_DESCRICAO];
} Automato;

bool automato_validar(const Automato *af, char *erro, size_t erro_sz);
bool carregar_automatos_json(const char *caminho, Automato *a1, Automato *a2, bool *tem_a2, char *erro, size_t erro_sz);
bool salvar_json(const Automato *af, const char *caminho, const char *nome, char *erro, size_t erro_sz);
bool testar_palavra(const Automato *af, const char *palavra);
Automato convert_AFN_AFNlambida(const Automato *af);
Automato convert_AFNlambda_AFN(const Automato *af);
Automato convert_AFN_AFD(const Automato *af);
bool determinist(const Automato *af);
Automato completar_afd(const Automato *af);
Automato minimize_AFD(const Automato *af);
Automato uniao_AF(const Automato *a, const Automato *b);
Automato intersecao_AF(const Automato *a, const Automato *b);
Automato subtracao_AF(const Automato *a, const Automato *b);
Automato complemento_AF(const Automato *af);

#endif

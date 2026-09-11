#ifndef AUTOMATA_H
#define AUTOMATA_H

#define MAX_STR 64
#define MAX_ITEMS 128
#define MAX_TRANS 512

typedef struct {
    char orig[MAX_STR];
    char dest[MAX_STR];
    char simb[MAX_STR];
} Transicao;

typedef struct {
    char alfabeto[MAX_ITEMS][MAX_STR];
    int tam_alfabeto;

    char estados[MAX_ITEMS][MAX_STR];
    int tam_estados;

    char estado_inicial[MAX_ITEMS][MAX_STR];
    int tam_estado_inicial;

    char estados_finais[MAX_ITEMS][MAX_STR];
    int tam_estados_finais;

    Transicao transicoes[MAX_TRANS];
    int tam_transicoes;
} Automato;

// Declarações de funções auxiliares e do autômato
void init_automato(Automato *af);
int contem_string(char arr[][MAX_STR], int tam, const char *str);
void adicionar_string(char arr[][MAX_STR], int *tam, const char *str);
void imprimir_automato(const Automato *af);
void salvar_json(const Automato *af, const char *caminho, const char *chave);
void lambida(char entrada[][MAX_STR], int tam_entrada, Transicao transicoes[], int tam_trans, char resultado[][MAX_STR], int *tam_resultado);

#endif
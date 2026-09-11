#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "automata.h"

void init_automato(Automato *af) {
    af->tam_alfabeto = 0;
    af->tam_estados = 0;
    af->tam_estado_inicial = 0;
    af->tam_estados_finais = 0;
    af->tam_transicoes = 0;
}

int contem_string(char arr[][MAX_STR], int tam, const char *str) {
    for (int i = 0; i < tam; i++) {
        if (strcmp(arr[i], str) == 0) return 1;
    }
    return 0;
}

void adicionar_string(char arr[][MAX_STR], int *tam, const char *str) {
    if (!contem_string(arr, *tam, str)) {
        strcpy(arr[*tam], str);
        (*tam)++;
    }
}

void lambida(char entrada[][MAX_STR], int tam_entrada, Transicao transicoes[], int tam_trans, char resultado[][MAX_STR], int *tam_resultado) {
    *tam_resultado = 0;
    char pilha[MAX_ITEMS][MAX_STR];
    int tam_pilha = 0;

    for (int i = 0; i < tam_entrada; i++) {
        adicionar_string(resultado, tam_resultado, entrada[i]);
        strcpy(pilha[tam_pilha++], entrada[i]);
    }

    while (tam_pilha > 0) {
        char q[MAX_STR];
        strcpy(q, pilha[--tam_pilha]);

        for (int i = 0; i < tam_trans; i++) {
            if (strcmp(transicoes[i].orig, q) == 0 && strcmp(transicoes[i].simb, "&") == 0) {
                if (!contem_string(resultado, *tam_resultado, transicoes[i].dest)) {
                    adicionar_string(resultado, tam_resultado, transicoes[i].dest);
                    strcpy(pilha[tam_pilha++], transicoes[i].dest);
                }
            }
        }
    }
}

void salvar_json(const Automato *af, const char *caminho, const char *chave) {
    FILE *f = fopen(caminho, "w");
    if (!f) {
        printf("Erro ao salvar arquivo em %s\n", caminho);
        return;
    }

    fprintf(f, "{\n  \"%s\": {\n", chave);

    // Alfabeto
    fprintf(f, "    \"alfabeto\": [");
    for (int i = 0; i < af->tam_alfabeto; i++) {
        fprintf(f, "\"%s\"%s", af->alfabeto[i], (i < af->tam_alfabeto - 1) ? ", " : "");
    }
    fprintf(f, "],\n");

    // Estados
    fprintf(f, "    \"estados\": [");
    for (int i = 0; i < af->tam_estados; i++) {
        fprintf(f, "\"%s\"%s", af->estados[i], (i < af->tam_estados - 1) ? ", " : "");
    }
    fprintf(f, "],\n");

    // Estado inicial
    if (af->tam_estado_inicial == 1) {
        fprintf(f, "    \"estado-inicial\": \"%s\",\n", af->estado_inicial[0]);
    } else {
        fprintf(f, "    \"estado-inicial\": [");
        for (int i = 0; i < af->tam_estado_inicial; i++) {
            fprintf(f, "\"%s\"%s", af->estado_inicial[i], (i < af->tam_estado_inicial - 1) ? ", " : "");
        }
        fprintf(f, "],\n");
    }

    // Estados finais
    fprintf(f, "    \"estados-finais\": [");
    for (int i = 0; i < af->tam_estados_finais; i++) {
        fprintf(f, "\"%s\"%s", af->estados_finais[i], (i < af->tam_estados_finais - 1) ? ", " : "");
    }
    fprintf(f, "],\n");

    // Transições
    fprintf(f, "    \"transições\": [\n");
    for (int i = 0; i < af->tam_transicoes; i++) {
        fprintf(f, "      [\"%s\", \"%s\", \"%s\"]%s\n",
                af->transicoes[i].orig, af->transicoes[i].dest, af->transicoes[i].simb,
                (i < af->tam_transicoes - 1) ? "," : "");
    }
    fprintf(f, "    ]\n  }\n}\n");

    fclose(f);
    printf("💾 Salvo em: %s\n", caminho);
}

void imprimir_automato(const Automato *af) {
    printf("Automato(Estados=%d, Inicial=[", af->tam_estados);
    for (int i = 0; i < af->tam_estado_inicial; i++) {
        printf("%s%s", af->estado_inicial[i], (i < af->tam_estado_inicial - 1) ? ", " : "");
    }
    printf("], Finais=[");
    for (int i = 0; i < af->tam_estados_finais; i++) {
        printf("%s%s", af->estados_finais[i], (i < af->tam_estados_finais - 1) ? ", " : "");
    }
    printf("])\n");
}
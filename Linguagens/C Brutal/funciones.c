#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "funciones.h"

int testar_palavra(const Automato *af, const char *palavra) {
    char estado_atual[MAX_ITEMS][MAX_STR];
    int tam_atual = 0;

    lambida((char(*)[MAX_STR])af->estado_inicial, af->tam_estado_inicial, 
            (Transicao*)af->transicoes, af->tam_transicoes, estado_atual, &tam_atual);

    int len = strlen(palavra);
    for (int idx = 0; idx < len; idx++) {
        char sim[2] = {palavra[idx], '\0'};
        char proximos[MAX_ITEMS][MAX_STR];
        int tam_proximos = 0;

        for (int i = 0; i < tam_atual; i++) {
            for (int j = 0; j < af->tam_transicoes; j++) {
                if (strcmp(af->transicoes[j].orig, estado_atual[i]) == 0 &&
                    strcmp(af->transicoes[j].simb, sim) == 0) {
                    adicionar_string(proximos, &tam_proximos, af->transicoes[j].dest);
                }
            }
        }

        lambida(proximos, tam_proximos, (Transicao*)af->transicoes, af->tam_transicoes, estado_atual, &tam_atual);
        if (tam_atual == 0) return 0;
    }

    for (int i = 0; i < tam_atual; i++) {
        if (contem_string((char(*)[MAX_STR])af->estados_finais, af->tam_estados_finais, estado_atual[i])) {
            return 1;
        }
    }
    return 0;
}

Automato convert_AFN_AFNlambida(const Automato *af) {
    if (af->tam_estado_inicial <= 1) return *af;

    Automato novo_af = *af;
    char novo_inicial[MAX_STR] = "Q_INIT";
    int i = 0;

    while (contem_string((char(*)[MAX_STR])af->estados, af->tam_estados, novo_inicial)) {
        sprintf(novo_inicial, "Q_INIT_%d", i++);
    }

    adicionar_string(novo_af.estados, &novo_af.tam_estados, novo_inicial);
    novo_af.tam_estado_inicial = 0;
    adicionar_string(novo_af.estado_inicial, &novo_af.tam_estado_inicial, novo_inicial);

    for (int k = 0; k < af->tam_estado_inicial; k++) {
        strcpy(novo_af.transicoes[novo_af.tam_transicoes].orig, novo_inicial);
        strcpy(novo_af.transicoes[novo_af.tam_transicoes].dest, af->estado_inicial[k]);
        strcpy(novo_af.transicoes[novo_af.tam_transicoes].simb, "&");
        novo_af.tam_transicoes++;
    }

    return novo_af;
}

Automato convert_AFNlambda_AFN(const Automato *af) {
    Automato res;
    init_automato(&res);

    for (int i = 0; i < af->tam_alfabeto; i++) {
        if (strcmp(af->alfabeto[i], "&") != 0) {
            adicionar_string(res.alfabeto, &res.tam_alfabeto, af->alfabeto[i]);
        }
    }

    for (int i = 0; i < af->tam_estados; i++) {
        adicionar_string(res.estados, &res.tam_estados, af->estados[i]);
    }

    for (int i = 0; i < af->tam_estado_inicial; i++) {
        adicionar_string(res.estado_inicial, &res.tam_estado_inicial, af->estado_inicial[i]);
    }

    for (int i = 0; i < af->tam_estados; i++) {
        char q[MAX_STR];
        strcpy(q, af->estados[i]);

        char conjunto_q[1][MAX_STR];
        strcpy(conjunto_q[0], q);
        char fecho_q[MAX_ITEMS][MAX_STR];
        int tam_fecho_q = 0;

        lambida(conjunto_q, 1, (Transicao*)af->transicoes, af->tam_transicoes, fecho_q, &tam_fecho_q);

        for (int k = 0; k < tam_fecho_q; k++) {
            if (contem_string((char(*)[MAX_STR])af->estados_finais, af->tam_estados_finais, fecho_q[k])) {
                adicionar_string(res.estados_finais, &res.tam_estados_finais, q);
                break;
            }
        }

        for (int a = 0; a < res.tam_alfabeto; a++) {
            char sim[MAX_STR];
            strcpy(sim, res.alfabeto[a]);

            char alcancaveis[MAX_ITEMS][MAX_STR];
            int tam_alcancaveis = 0;

            for (int f = 0; f < tam_fecho_q; f++) {
                for (int t = 0; t < af->tam_transicoes; t++) {
                    if (strcmp(af->transicoes[t].orig, fecho_q[f]) == 0 &&
                        strcmp(af->transicoes[t].simb, sim) == 0) {
                        adicionar_string(alcancaveis, &tam_alcancaveis, af->transicoes[t].dest);
                    }
                }
            }

            char fecho_destinos[MAX_ITEMS][MAX_STR];
            int tam_fecho_dest = 0;
            lambida(alcancaveis, tam_alcancaveis, (Transicao*)af->transicoes, af->tam_transicoes, fecho_destinos, &tam_fecho_dest);

            for (int d = 0; d < tam_fecho_dest; d++) {
                int existe = 0;
                for (int tr = 0; tr < res.tam_transicoes; tr++) {
                    if (strcmp(res.transicoes[tr].orig, q) == 0 &&
                        strcmp(res.transicoes[tr].dest, fecho_destinos[d]) == 0 &&
                        strcmp(res.transicoes[tr].simb, sim) == 0) {
                        existe = 1;
                        break;
                    }
                }
                if (!existe) {
                    strcpy(res.transicoes[res.tam_transicoes].orig, q);
                    strcpy(res.transicoes[res.tam_transicoes].dest, fecho_destinos[d]);
                    strcpy(res.transicoes[res.tam_transicoes].simb, sim);
                    res.tam_transicoes++;
                }
            }
        }
    }

    return res;
}

static void formatar_nome_conjunto(char conj[][MAX_STR], int tam, char *out) {
    if (tam == 0) {
        strcpy(out, "SINK");
        return;
    }
    strcpy(out, "{");
    for (int i = 0; i < tam; i++) {
        strcat(out, conj[i]);
        if (i < tam - 1) strcat(out, ",");
    }
    strcat(out, "}");
}

Automato convert_AFN_AFD(const Automato *af) {
    Automato res;
    init_automato(&res);

    for (int i = 0; i < af->tam_alfabeto; i++) {
        adicionar_string(res.alfabeto, &res.tam_alfabeto, af->alfabeto[i]);
    }

    char fila_subconjuntos[MAX_ITEMS][MAX_ITEMS][MAX_STR];
    int tam_subconjuntos[MAX_ITEMS];
    int inicio_fila = 0, fim_fila = 0;

    for (int i = 0; i < af->tam_estado_inicial; i++) {
        strcpy(fila_subconjuntos[0][i], af->estado_inicial[i]);
    }
    tam_subconjuntos[0] = af->tam_estado_inicial;
    fim_fila++;

    char nome_init[MAX_STR];
    formatar_nome_conjunto(fila_subconjuntos[0], tam_subconjuntos[0], nome_init);
    adicionar_string(res.estado_inicial, &res.tam_estado_inicial, nome_init);

    while (inicio_fila < fim_fila) {
        char atual[MAX_ITEMS][MAX_STR];
        int tam_atual = tam_subconjuntos[inicio_fila];
        for (int i = 0; i < tam_atual; i++) strcpy(atual[i], fila_subconjuntos[inicio_fila][i]);
        inicio_fila++;

        char nome_atual[MAX_STR];
        formatar_nome_conjunto(atual, tam_atual, nome_atual);
        adicionar_string(res.estados, &res.tam_estados, nome_atual);

        for (int i = 0; i < tam_atual; i++) {
            if (contem_string((char(*)[MAX_STR])af->estados_finais, af->tam_estados_finais, atual[i])) {
                adicionar_string(res.estados_finais, &res.tam_estados_finais, nome_atual);
                break;
            }
        }

        for (int a = 0; a < af->tam_alfabeto; a++) {
            char sim[MAX_STR];
            strcpy(sim, af->alfabeto[a]);

            char proximo[MAX_ITEMS][MAX_STR];
            int tam_proximo = 0;

            for (int i = 0; i < tam_atual; i++) {
                for (int t = 0; t < af->tam_transicoes; t++) {
                    if (strcmp(af->transicoes[t].orig, atual[i]) == 0 &&
                        strcmp(af->transicoes[t].simb, sim) == 0) {
                        adicionar_string(proximo, &tam_proximo, af->transicoes[t].dest);
                    }
                }
            }

            char nome_proximo[MAX_STR];
            formatar_nome_conjunto(proximo, tam_proximo, nome_proximo);

            strcpy(res.transicoes[res.tam_transicoes].orig, nome_atual);
            strcpy(res.transicoes[res.tam_transicoes].dest, nome_proximo);
            strcpy(res.transicoes[res.tam_transicoes].simb, sim);
            res.tam_transicoes++;

            if (!contem_string(res.estados, res.tam_estados, nome_proximo)) {
                int ja_na_fila = 0;
                for (int f = inicio_fila; f < fim_fila; f++) {
                    char temp[MAX_STR];
                    formatar_nome_conjunto(fila_subconjuntos[f], tam_subconjuntos[f], temp);
                    if (strcmp(temp, nome_proximo) == 0) {
                        ja_na_fila = 1;
                        break;
                    }
                }
                if (!ja_na_fila) {
                    for (int p = 0; p < tam_proximo; p++) strcpy(fila_subconjuntos[fim_fila][p], proximo[p]);
                    tam_subconjuntos[fim_fila] = tam_proximo;
                    fim_fila++;
                }
            }
        }
    }

    return res;
}

Automato minimize_AFD(const Automato *af) {
    char alcancaveis[MAX_ITEMS][MAX_STR];
    int tam_alcan = 0;

    char fila[MAX_ITEMS][MAX_STR];
    int ini = 0, fim = 0;

    for (int i = 0; i < af->tam_estado_inicial; i++) {
        adicionar_string(alcancaveis, &tam_alcan, af->estado_inicial[i]);
        strcpy(fila[fim++], af->estado_inicial[i]);
    }

    while (ini < fim) {
        char q[MAX_STR];
        strcpy(q, fila[ini++]);

        for (int i = 0; i < af->tam_transicoes; i++) {
            if (strcmp(af->transicoes[i].orig, q) == 0) {
                if (!contem_string(alcancaveis, tam_alcan, af->transicoes[i].dest)) {
                    adicionar_string(alcancaveis, &tam_alcan, af->transicoes[i].dest);
                    strcpy(fila[fim++], af->transicoes[i].dest);
                }
            }
        }
    }

    Automato res;
    init_automato(&res);

    for (int i = 0; i < af->tam_alfabeto; i++) {
        adicionar_string(res.alfabeto, &res.tam_alfabeto, af->alfabeto[i]);
    }

    for (int i = 0; i < tam_alcan; i++) {
        char m_nome[MAX_STR];
        sprintf(m_nome, "M%d", i);
        adicionar_string(res.estados, &res.tam_estados, m_nome);

        if (i == 0) adicionar_string(res.estado_inicial, &res.tam_estado_inicial, m_nome);

        if (contem_string((char(*)[MAX_STR])af->estados_finais, af->tam_estados_finais, alcancaveis[i])) {
            adicionar_string(res.estados_finais, &res.tam_estados_finais, m_nome);
        }
    }

    for (int i = 0; i < af->tam_transicoes; i++) {
        if (contem_string(alcancaveis, tam_alcan, af->transicoes[i].orig) &&
            contem_string(alcancaveis, tam_alcan, af->transicoes[i].dest)) {

            int idx_orig = -1, idx_dest = -1;
            for (int k = 0; k < tam_alcan; k++) {
                if (strcmp(alcancaveis[k], af->transicoes[i].orig) == 0) idx_orig = k;
                if (strcmp(alcancaveis[k], af->transicoes[i].dest) == 0) idx_dest = k;
            }

            char m_orig[MAX_STR], m_dest[MAX_STR];
            sprintf(m_orig, "M%d", idx_orig);
            sprintf(m_dest, "M%d", idx_dest);

            strcpy(res.transicoes[res.tam_transicoes].orig, m_orig);
            strcpy(res.transicoes[res.tam_transicoes].dest, m_dest);
            strcpy(res.transicoes[res.tam_transicoes].simb, af->transicoes[i].simb);
            res.tam_transicoes++;
        }
    }

    return res;
}

static Automato operador_produto(const Automato *af1, const Automato *af2, const char *tipo_operacao) {
    Automato res;
    init_automato(&res);

    for (int i = 0; i < af1->tam_alfabeto; i++) adicionar_string(res.alfabeto, &res.tam_alfabeto, af1->alfabeto[i]);
    for (int i = 0; i < af2->tam_alfabeto; i++) adicionar_string(res.alfabeto, &res.tam_alfabeto, af2->alfabeto[i]);

    char init1[MAX_STR], init2[MAX_STR], init_prod[MAX_STR];
    strcpy(init1, af1->estado_inicial[0]);
    strcpy(init2, af2->estado_inicial[0]);
    sprintf(init_prod, "(%s,%s)", init1, init2);

    adicionar_string(res.estado_inicial, &res.tam_estado_inicial, init_prod);

    char fila_q1[MAX_ITEMS][MAX_STR], fila_q2[MAX_ITEMS][MAX_STR];
    int ini = 0, fim = 0;

    strcpy(fila_q1[fim], init1);
    strcpy(fila_q2[fim], init2);
    fim++;

    while (ini < fim) {
        char q1[MAX_STR], q2[MAX_STR], nome_atual[MAX_STR];
        strcpy(q1, fila_q1[ini]);
        strcpy(q2, fila_q2[ini]);
        ini++;

        sprintf(nome_atual, "(%s,%s)", q1, q2);
        adicionar_string(res.estados, &res.tam_estados, nome_atual);

        int is_f1 = contem_string((char(*)[MAX_STR])af1->estados_finais, af1->tam_estados_finais, q1);
        int is_f2 = contem_string((char(*)[MAX_STR])af2->estados_finais, af2->tam_estados_finais, q2);

        if (strcmp(tipo_operacao, "uniao") == 0 && (is_f1 || is_f2)) {
            adicionar_string(res.estados_finais, &res.tam_estados_finais, nome_atual);
        } else if (strcmp(tipo_operacao, "interseccao") == 0 && (is_f1 && is_f2)) {
            adicionar_string(res.estados_finais, &res.tam_estados_finais, nome_atual);
        } else if (strcmp(tipo_operacao, "subtracao") == 0 && (is_f1 && !is_f2)) {
            adicionar_string(res.estados_finais, &res.tam_estados_finais, nome_atual);
        }

        for (int a = 0; a < res.tam_alfabeto; a++) {
            char sim[MAX_STR];
            strcpy(sim, res.alfabeto[a]);

            char d1[MAX_STR] = "", d2[MAX_STR] = "";
            for (int t = 0; t < af1->tam_transicoes; t++) {
                if (strcmp(af1->transicoes[t].orig, q1) == 0 && strcmp(af1->transicoes[t].simb, sim) == 0) {
                    strcpy(d1, af1->transicoes[t].dest);
                    break;
                }
            }
            for (int t = 0; t < af2->tam_transicoes; t++) {
                if (strcmp(af2->transicoes[t].orig, q2) == 0 && strcmp(af2->transicoes[t].simb, sim) == 0) {
                    strcpy(d2, af2->transicoes[t].dest);
                    break;
                }
            }

            if (strlen(d1) > 0 && strlen(d2) > 0) {
                char nome_prox[MAX_STR];
                sprintf(nome_prox, "(%s,%s)", d1, d2);

                strcpy(res.transicoes[res.tam_transicoes].orig, nome_atual);
                strcpy(res.transicoes[res.tam_transicoes].dest, nome_prox);
                strcpy(res.transicoes[res.tam_transicoes].simb, sim);
                res.tam_transicoes++;

                if (!contem_string(res.estados, res.tam_estados, nome_prox)) {
                    strcpy(fila_q1[fim], d1);
                    strcpy(fila_q2[fim], d2);
                    fim++;
                }
            }
        }
    }

    return res;
}

Automato uniao_AF(const Automato *af1, const Automato *af2) {
    return operador_produto(af1, af2, "uniao");
}

Automato interseccao_AF(const Automato *af1, const Automato *af2) {
    return operador_produto(af1, af2, "interseccao");
}

Automato subtracao_AF(const Automato *af1, const Automato *af2) {
    return operador_produto(af1, af2, "subtracao");
}

Automato complemento_AF(const Automato *af) {
    Automato res = *af;
    res.tam_estados_finais = 0;

    for (int i = 0; i < af->tam_estados; i++) {
        if (!contem_string((char(*)[MAX_STR])af->estados_finais, af->tam_estados_finais, af->estados[i])) {
            adicionar_string(res.estados_finais, &res.tam_estados_finais, af->estados[i]);
        }
    }

    return res;
}
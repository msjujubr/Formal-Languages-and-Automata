#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "automata.h"
#include "funciones.h"

void carregar_exemplo_automato(Automato *af1, Automato *af2) {
    init_automato(af1);

    adicionar_string(af1->alfabeto, &af1->tam_alfabeto, "a");
    adicionar_string(af1->alfabeto, &af1->tam_alfabeto, "b");

    adicionar_string(af1->estados, &af1->tam_estados, "q0");
    adicionar_string(af1->estados, &af1->tam_estados, "q1");

    adicionar_string(af1->estado_inicial, &af1->tam_estado_inicial, "q0");
    adicionar_string(af1->estados_finais, &af1->tam_estados_finais, "q1");

    strcpy(af1->transicoes[0].orig, "q0"); strcpy(af1->transicoes[0].dest, "q0"); strcpy(af1->transicoes[0].simb, "a");
    strcpy(af1->transicoes[1].orig, "q0"); strcpy(af1->transicoes[1].dest, "q1"); strcpy(af1->transicoes[1].simb, "b");
    strcpy(af1->transicoes[2].orig, "q1"); strcpy(af1->transicoes[2].dest, "q1"); strcpy(af1->transicoes[2].simb, "b");
    af1->tam_transicoes = 3;

    *af2 = *af1;
}

int main() {
    Automato AF1_bruto, AF2_bruto, AF, AF2, af_res;

    printf("Carregando autômatos em memória...\n");
    carregar_exemplo_automato(&AF1_bruto, &AF2_bruto);

    AF = AF1_bruto;
    AF2 = AF2_bruto;

    printf("Autômato AF1 Carregado: ");
    imprimir_automato(&AF);
    printf("\n");

    char opcao[10];
    char palavra[MAX_STR];

    while (1) {
        printf("\n--- Terminal Homoafetivo ---\n");
        printf("Escolha:\n");
        printf("1- Converter AFN múltiplos estados para AFN-lambda\n");
        printf("2- Converter AFN-lambda para AFN\n");
        printf("3- Converter AFN para AFD\n");
        printf("4- Minimizar AFD\n");
        printf("5- Teste palavras\n");
        printf("6- Realizar união de autômatos     (AFD-2)\n");
        printf("7- Realizar intersecção de AF  (AFD-2)\n");
        printf("8- Realizar subtração de AF    (AFD-2)\n");
        printf("9- Realizar complemento de AF  (AFD-1)\n");
        printf("0- Sair\n");

        printf("\nDigite: ");
        if (scanf("%9s", opcao) != 1) break;

        if (strcmp(opcao, "1") == 0) {
            AF = convert_AFN_AFNlambida(&AF);
            printf("\n[OK] AF convertido para AFN-lambda:\n");
            imprimir_automato(&AF);
            salvar_json(&AF, "automata_01.json", "automatoAFN-lambida");
        } else if (strcmp(opcao, "2") == 0) {
            AF = convert_AFNlambda_AFN(&AF);
            printf("\n[OK] AF convertido para AFN:\n");
            imprimir_automato(&AF);
            salvar_json(&AF, "automata_02.json", "automatoAFN");
        } else if (strcmp(opcao, "3") == 0) {
            AF = convert_AFN_AFD(&AF);
            printf("\n[OK] AF convertido para AFD:\n");
            imprimir_automato(&AF);
            salvar_json(&AF, "automata_03.json", "automatoAFD");
        } else if (strcmp(opcao, "4") == 0) {
            AF = minimize_AFD(&AF);
            printf("\n[OK] AF Minimizado:\n");
            imprimir_automato(&AF);
            salvar_json(&AF, "automata_04.json", "automatoAFDminim");
        } else if (strcmp(opcao, "5") == 0) {
            printf("Digite a palavra que deseja testar: ");
            scanf("%63s", palavra);
            int aceito = testar_palavra(&AF, palavra);
            printf("\nA palavra '%s' foi %s pelo AF.\n", palavra, aceito ? "ACEITA" : "REJEITADA");
        } else if (strcmp(opcao, "6") == 0) {
            af_res = uniao_AF(&AF, &AF2);
            printf("\n[OK] União realizada (AF ∪ AF2):\n");
            imprimir_automato(&af_res);
            salvar_json(&af_res, "automata_06.json", "uniao");
        } else if (strcmp(opcao, "7") == 0) {
            af_res = interseccao_AF(&AF, &AF2);
            printf("\n[OK] Intersecção realizada (AF ∩ AF2):\n");
            imprimir_automato(&af_res);
            salvar_json(&af_res, "automata_07.json", "interseccao");
        } else if (strcmp(opcao, "8") == 0) {
            af_res = subtracao_AF(&AF, &AF2);
            printf("\n[OK] Subtração realizada (AF - AF2):\n");
            imprimir_automato(&af_res);
            salvar_json(&af_res, "automata_08.json", "subtracao");
        } else if (strcmp(opcao, "9") == 0) {
            af_res = complemento_AF(&AF);
            printf("\n[OK] Complemento realizado (AF'):\n");
            imprimir_automato(&af_res);
            salvar_json(&af_res, "automata_09.json", "complemento");
        } else if (strcmp(opcao, "0") == 0) {
            printf("\nSaindo do terminal...\n");
            break;
        } else {
            printf("\nOpção inválida! Escolha um número de 0 a 9.\n");
        }
    }

    return 0;
}
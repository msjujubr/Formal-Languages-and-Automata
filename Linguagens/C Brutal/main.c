#include "automata.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

static void menu(void){
    puts("\n========== ASTOLFOS C ==========");
    puts("1 - Converter AFN com múltiplos estados iniciais para AFN-lambda");
    puts("2 - Converter AFN-lambda para AFN");
    puts("3 - Converter AFN/AFN-lambda para AFD");
    puts("4 - Minimizar AFD");
    puts("5 - Testar palavra(s)");
    puts("6 - União de autômatos (AF1 U AF2)");
    puts("7 - Interseção de autômatos (AF1 ^ AF2)");
    puts("8 - Subtração de autômatos (AF1 - AF2)");
    puts("9 - Complemento do autômato atual");
    puts("0 - Sair\n================================");
}
static int salvar(const Automato*a,const char*nome){char path[512],e[256];snprintf(path,sizeof(path),"data/output/C/%s.json",nome);if(!salvar_json(a,path,nome,e,sizeof(e))){fprintf(stderr,"Erro: %s\n",e);return 0;}return 1;}
static void testar(const Automato*a){char modo[32],palavra[4096];puts("1 - Digitar palavra no terminal\n2 - Testar palavras de data/input/teste_palavras.txt");printf("Modo: ");if(!fgets(modo,sizeof(modo),stdin))return;if(modo[0]=='1'){printf("Palavra (vazio para epsilon): ");if(!fgets(palavra,sizeof(palavra),stdin))return;palavra[strcspn(palavra,"\r\n")]=0;printf("A palavra '%s' foi %s.\n",palavra,testar_palavra(a,palavra)?"ACEITA":"REJEITADA");}else if(modo[0]=='2'){FILE*f=fopen("data/input/teste_palavras.txt","r");if(!f){puts("Arquivo de palavras não encontrado.");return;}int aceitas=0,total=0;while(fscanf(f,"%4095s",palavra)==1){bool ok=testar_palavra(a,palavra);printf("%d) '%s': %s\n",++total,palavra,ok?"ACEITA":"REJEITADA");aceitas+=ok;}fclose(f);printf("%d aceita(s), %d rejeitada(s).\n",aceitas,total-aceitas);}else puts("Modo inválido.");}
int main(int argc,char**argv){char caminho[512]="data/input/dois_afds.json",erro[256];if(argc==3&&!strcmp(argv[1],"input")){snprintf(caminho,sizeof(caminho),"data/input/%s",argv[2]);FILE*f=fopen(caminho,"r");if(!f){snprintf(caminho,sizeof(caminho),"%s",argv[2]);}else fclose(f);}else if(argc!=1){fprintf(stderr,"Uso: %s [input arquivo.json]\n",argv[0]);return 1;}
    mkdir("data",0777);mkdir("data/output",0777);mkdir("data/output/C",0777);
    Automato af1={0},af2={0},atual={0};bool tem2=false;if(!carregar_automatos_json(caminho,&af1,&af2,&tem2,erro,sizeof(erro))){fprintf(stderr,"Falha ao carregar: %s\n",erro);return 1;}atual=af1;
    char op[32];for(;;){menu();printf("Escolha uma opção: ");if(!fgets(op,sizeof(op),stdin))break;switch(op[0]){
        case '1': atual=convert_AFN_AFNlambida(&atual);salvar(&atual,"automatoAFN-lambda");break;
        case '2': atual=convert_AFNlambda_AFN(&atual);salvar(&atual,"automatoAFN");break;
        case '3': atual=convert_AFN_AFD(&atual);salvar(&atual,"automatoAFD");break;
        case '4': atual=minimize_AFD(&atual);if(!atual.n_estados)puts("Não foi possível minimizar: verifique se a entrada é um AFD com até 128 estados.");else salvar(&atual,"automatoAFDmin");break;
        case '5': testar(&atual);break;
        case '6': case '7': case '8': if(!tem2){puts("Esta operação precisa de um segundo autômato.");break;}if(op[0]=='6')atual=uniao_AF(&af1,&af2);else if(op[0]=='7')atual=intersecao_AF(&af1,&af2);else atual=subtracao_AF(&af1,&af2);salvar(&atual,op[0]=='6'?"automata_06_uniao":op[0]=='7'?"automata_07_interseccao":"automata_08_subtracao");break;
        case '9': atual=complemento_AF(&atual);salvar(&atual,"automato-complemento");break;
        case '0': puts("Encerrando o sistema.");return 0;
        default: puts("Opção inválida.");break;
    }}return 0;
}

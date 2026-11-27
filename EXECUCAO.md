# Guia de Execução do Sistema

Este documento apresenta como compilar e executar as três implementações em: **Python**, **C** e **C++**. Os comandos abaixo devem ser executados a partir da **raiz do projeto**.

## Estrutura do projeto

```text
.
├── data/
│   ├── img/
│   ├── input/
│   │   ├── dois_afds.json
│   │   └── teste_palavras.txt
│   └── output/
├── Linguagens/
│   ├── C Brutal/
│   │   ├── automata.c
│   │   ├── automata.h
│   │   └── main.c
│   ├── CPP/
│   │   ├── automata.cpp
│   │   ├── automata.hpp
│   │   └── main.cpp
│   └── Python Betinha/
│       ├── automata.py
│       └── main.py
├── .gitignore
├── EXECUCAO.md
└── README.md
```

> **Atenção:** os nomes das pastas contêm espaços. Por isso, mantenha os caminhos entre aspas nos comandos do terminal.

## Arquivos de entrada

Por padrão, o programa procura o arquivo JSON na pasta `data/input/`:

```text
data/input/dois_afds.json
```

Para o teste em lote de palavras, utiliza:

```text
data/input/teste_palavras.txt
```

O JSON deve conter pelo menos um autômato. As operações de **união**, **interseção** e **subtração** exigem dois autômatos, normalmente identificados como `automato1` e `automato2`.

Exemplo de estrutura:

```json
{
  "automato1": {
    "descricao": "Exemplo",
    "alfabeto": ["a", "b"],
    "estados": ["q0", "q1"],
    "estado-inicial": "q0",
    "estados-finais": ["q1"],
    "transicoes": [
      ["q0", "q1", "a"],
      ["q1", "q1", "b"]
    ]
  }
}
```

> O símbolo `&` representa uma transição lambda e não deve ser incluído no alfabeto.

## Preparar os diretórios de saída

Na raiz do projeto, execute:

```bash
mkdir -p data/output/Py data/output/C data/output/Cpp
```

Cada implementação grava seus resultados em uma pasta própria:

| Linguagem | Diretório de saída |
|---|---|
| Python | `data/output/Py/` |
| C | `data/output/C/` |
| C++ | `data/output/Cpp/` |

## Execução - PYTHON
**Requisitos:** Python 3+, dependências do `req.txt` caso deseje gerar o autômato em png.

```bash
python3 "Linguagens/Python Betinha/main.py"
```

Para carregar outro arquivo JSON localizado em `data/input/`:

```bash
python3 "Linguagens/Python Betinha/main.py" input outro_arquivo.json
```


## Desenho dos Autômatos
O sistema também permite gerar representações gráficas dos autômatos no formato **PNG**, facilitando a visualização dos estados, transições, estados iniciais e estados finais.

Para isso, use o script `imagens.py`, na raiz do projeto. A geração das imagens é realizada a partir dos arquivos JSON existentes nas pastas de entrada e saída.

### Preparação do ambiente

Como a geração das imagens depende de bibliotecas externas, é necessário configurar o ambiente virtual Python.

Caso o ambiente `.venv` ainda não exista, crie-o:

```bash
python3 -m venv .venv
```

Ative o ambiente virtual e instale as dependências especificadas em req.txt:

```bash
source .venv/bin/activate
pip install -r req.txt
```

Essa instalação disponibiliza as bibliotecas necessárias para a leitura dos arquivos JSON, organização dos grafos e renderização das imagens.

### Gerar imagens dos autômatos de entrada
Para gerar as imagens dos autômatos presentes nos arquivos JSON da pasta `data/input/`, execute:
```bash
python imagens.py input
```

As imagens são armazenadas em: `data/img/input/`

### Gerar imagens dos autômatos resultantes
Também é possível gerar imagens dos autômatos produzidos pelas operações do sistema.

Para isso, informe a subpasta desejada dentro de `data/output/`:
```bash
python imagens.py output Py
```

As imagens serão armazenadas em diretórios correspondentes:

```text
data/img/output/
├── Py/
├── C/
└── Cpp/
```

Dessa forma, é possível visualizar tanto os autômatos originais quanto os resultados das conversões e operações realizadas pelo sistema.

## Execução - C
**Requisitos:** `pkg-config` e `json-c` para leitura e escrita de JSON.

No Linux, instale as dependências com:

```bash
sudo apt update
sudo apt install build-essential pkg-config libjson-c-dev
```

### Compilar

Na raiz do projeto, execute:

```bash
gcc -std=c11 -Wall -Wextra -Wpedantic \
    -I"Linguagens/C Brutal" \
    "Linguagens/C Brutal/main.c" \
    "Linguagens/C Brutal/automata.c" \
    -o astolfos_c \
    $(pkg-config --cflags --libs json-c)
```

O comando gera o executável `astolfos_c` na raiz do projeto.

### Executar

```bash
./astolfos_c
```

Para carregar outro JSON:

```bash
./astolfos_c input outro_arquivo.json
```

O programa procura primeiro `data/input/outro_arquivo.json`. Caso não encontre, tenta utilizar o caminho informado diretamente.

_Sempre que algum arquivo `.c` ou `.h` for modificado, execute novamente o comando de compilação desta seção._

## Execução - C++
**Requisitos:** compilador G++, suporte a C++17, `nlohmann/json`.

No Ubuntu/Debian, instale as dependências com:

```bash
sudo apt update
sudo apt install build-essential nlohmann-json3-dev
```

### Compilar

Na raiz do projeto, execute:

```bash
g++ -std=c++17 -Wall -Wextra -Wpedantic \
    -I"Linguagens/CPP" \
    "Linguagens/CPP/main.cpp" \
    "Linguagens/CPP/automata.cpp" \
    -o astolfos_cpp
```

O comando gera o executável `astolfos_cpp` na raiz do projeto.

### Executar

```bash
./astolfos_cpp
```

Para carregar outro JSON:

```bash
./astolfos_cpp input outro_arquivo.json
```

O programa procura primeiro `data/input/outro_arquivo.json`. Caso não encontre, tenta utilizar o caminho informado diretamente.

_Sempre que algum arquivo `.cpp` ou `.hpp` for modificado, execute novamente o comando de compilação desta seção._

## 7. Opções do menu

As versões disponibilizam as seguintes operações:

| Opção | Operação |
|---:|---|
| 1 | Converter AFN com múltiplos estados iniciais para AFN-λ |
| 2 | Converter AFN-λ para AFN |
| 3 | Converter AFN ou AFN-λ para AFD |
| 4 | Minimizar AFD |
| 5 | Testar palavra(s) |
| 6 | União de autômatos (`AF1 ∪ AF2`) |
| 7 | Interseção de autômatos (`AF1 ∩ AF2`) |
| 8 | Subtração de autômatos (`AF1 - AF2`) |
| 9 | Complemento do autômato atual |
| 0 | Sair |

Na opção `5`, escolha entre digitar uma palavra diretamente ou testar as palavras contidas em `data/input/teste_palavras.txt`. Uma linha vazia digitada no terminal representa a palavra vazia (`ε`).

As opções `6`, `7` e `8` precisam de dois autômatos carregados no JSON de entrada.
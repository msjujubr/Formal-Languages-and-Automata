#  Processador de Autômatos Finitos

![Assembly](https://img.shields.io/badge/Linguagem-Assembly-red.svg)
![Python](https://img.shields.io/badge/Linguagem-Python-green.svg)
![C](https://img.shields.io/badge/Linguagem-C-blue.svg)
![Pascal](https://img.shields.io/badge/Linguagem-Pascal-orange.svg)
![VSCode](https://img.shields.io/badge/IDE-VSCode-informational)
![OS](https://img.shields.io/badge/OS-Linux-blueviolet)


Este projeto consiste no desenvolvimento de um **processador e simulador de Autômatos Finitos**, elaborado como trabalho final da disciplina de **Linguagens Formais e Autômatos**.


O sistema permite representar, manipular, converter, minimizar e realizar operações entre diferentes tipos de Autômatos Finitos. Além disso, possibilita testar palavras de entrada para verificar sua aceitação pelo autômato.

O projeto possui uma abordagem **multilinguagem**, utilizando a mesma especificação de entrada para diferentes implementações.


# Funcionalidades
O sistema implementa as seguintes operações:

1. **AFN → AFN-λ**  
   Conversão de AFN com múltiplos estados iniciais.

2. **AFN-λ → AFN**  
   Eliminação das transições vazias utilizando o fecho-λ.

3. **AFN → AFD**  
   Conversão pelo método da construção dos subconjuntos.

4. **Minimização de AFD**  
   Redução do número de estados por equivalência de estados.

5. **Teste de palavras**  
   Simulação de AFD, AFN e AFN-λ para verificar aceitação.

6. **União** 

   $AF_1 \cup AF_2$

7. **Intersecção**

   $AF_1 \cap AF_2$

8. **Subtração**
  
   $AF_1 - AF_2$

9. **Complemento**
   
   $\overline{AF}$
   
  As operações binárias são realizadas utilizando a **construção do produto cartesiano de estados**.


# Representação dos Autômatos

Os autômatos são definidos pela quíntupla:

$$M = (Q,\Sigma,\delta,q_0,F)$$

onde:

- \($Q$\): conjunto de estados;
- \($\Sigma$\): alfabeto;
- \($\delta$\): função de transição;
- \($q_0$\): estado inicial;
- \($F$\): conjunto de estados finais.

As transições são representadas por:

```text
[estado_origem, estado_destino, símbolo]
```

Exemplo:

```text
[Q0, Q1, a]
```

Para transições vazias, utiliza-se `&`:

```text
[Q0, Q1, &]
```

## Formato de entrada

Os autômatos são armazenados em arquivos **JSON**, permitindo utilizar os mesmos dados nas diferentes implementações.

Exemplo:

```json
{
    "alphabet": ["a", "b"],
    "states": ["Q0", "Q1", "Q2"],
    "initial_state": "Q0",
    "final_states": ["Q2"],
    "transitions": [
        ["Q0", "Q0", "a"],
        ["Q0", "Q0", "b"],
        ["Q0", "Q1", "a"],
        ["Q1", "Q2", "b"]
    ]
}
```

Para AFN, uma combinação de estado e símbolo pode possuir múltiplos destinos.
Para AFN-λ, `&` representa uma transição vazia, que não consome símbolo da entrada.

## Gerenciamento dos autômatos

O sistema utiliza dois autômatos principais:

```text
AF1
AF2
```

Operações unárias, como conversão, minimização e complemento, atuam sobre `AF1`.

Operações binárias utilizam `AF1` e `AF2`, armazenando o resultado novamente em `AF1`:

```text
AF1 + operação + AF2
          ↓
       resultado
          ↓
          AF1
```

Isso permite encadear operações, por exemplo:

```text
AF1
 ↓
AFN → AFD
 ↓
Minimização
 ↓
União com AF2
```

## Exemplo

Considere:

$$\Sigma = \{a,b\}$$

$$Q = \{Q0,Q1,Q2\}$$


com `Q0` como estado inicial e `Q2` como estado final.

Transições:

```text
[Q0, Q0, a]
[Q0, Q0, b]
[Q0, Q1, a]
[Q1, Q2, b]
```

Palavras de teste:

**Aceitas**

```text
ab
abab
```

**Rejeitadas**

```text
abb
bbb
```

Esses casos podem ser utilizados para validar a simulação e as conversões implementadas.

## Estrutura do projeto

```text
.
├── data/
│   ├── input/
│   │   └── input_test.json
│   ├── output/
│   └── imgs/
│
├── Linguagens/
│   ├── Assembly/
│   ├── C Brutal/
│   ├── Pascal Sigma/
│   └── Python Betinha/
│
├── main
└── README.md
```

## Execução

As implementações estão organizadas na pasta `Linguagens/`.

Os arquivos de entrada são armazenados em `data/input/` e os resultados
gerados são direcionados para as pastas de saída correspondentes.

A implementação em Python também permite gerar representações visuais
dos autômatos.

## Referências

*A fundamentação teórica do projeto*
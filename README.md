#  Linguagens Formais e Autômatos

![Cpp](https://img.shields.io/badge/Linguagem-CPP-red.svg)
![Python](https://img.shields.io/badge/Linguagem-Python-green.svg)
![C](https://img.shields.io/badge/Linguagem-C-blue.svg)
![VSCode](https://img.shields.io/badge/IDE-VSCode-informational)
![OS](https://img.shields.io/badge/OS-Linux-blueviolet)


Este projeto consiste no desenvolvimento de um **processador e simulador de Autômatos Finitos**. O projeto permite representar autômatos, reconhecer palavras, realizar conversões entre modelos, minimizar autômatos determinísticos e executar operações entre linguagens regulares. 

O sistema possui implementações em **Python, C e C++**. As três versões trabalham com arquivos JSON para a descrição dos autômatos e disponibilizam as operações por meio de um menu interativo.

O repositório contém três implementações do processador de autômatos. Os requisitos, comandos de compilação, execução, seleção de arquivos JSON e utilização do menu estão descritos no guia **[EXECUCAO.md](EXECUCAO.md)**.

## Fundamentos e Representação Matemática

Um autômato finito é representado, de forma geral, pela estrutura:

$$A=(Q,\Sigma,I,F,\Delta)$$

em que:

- \(Q\) é um conjunto finito e não vazio de estados;
- \(\Sigma\) é o alfabeto de entrada, formado por símbolos;
- \(I\subseteq Q\) é o conjunto de estados iniciais;
- \(F\subseteq Q\) é o conjunto de estados finais;
- \(\Delta\) é a relação de transição entre estados.


A representação com um conjunto de estados iniciais permite descrever autômatos com um ou mais estados iniciais. Para um AFD, exige-se um único estado inicial e uma transição unívoca para cada par estado-símbolo.

Uma transição é descrita por uma origem, um destino e um rótulo. As transições são representadas por:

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


### Modelos de Autômatos
- **AFN:** pode ter mais de um estado inicial e/ou mais de um destino para um mesmo par estado-símbolo.
- **AFN-λ:** permite transições que não consomem símbolos.
- **AFD:** possui exatamente um estado inicial, não possui transições lambda e tem no máximo um destino para cada par estado-símbolo. Um AFD completo possui exatamente um destino para cada par estado-símbolo.

A implementação representa os estados iniciais como uma lista, mesmo quando há apenas um.


## Formato de Entrada

Os autômatos são armazenados em arquivos **JSON**, de modo que a mesma descrição possa ser utilizada pelas implementações nas diferentes linguagens.

Cada autômato contém os seguintes dados:

| Campo | Descrição |
|---|---|
| `alfabeto` | Símbolos permitidos na entrada. |
| `estados` | Conjunto de estados do autômato. |
| `estado-inicial` | Estado inicial ou lista de estados iniciais. |
| `estados-finais` | Conjunto de estados de aceitação. |
| `transições` | Relações no formato `[origem, destino, símbolo]`. |
| `descrição` | Identificação textual opcional do autômato. |

Exemplo de arquivo com um autômato:

```json
{
  "automato1": {
    "descrição": "Exemplo de AFN",
    "alfabeto": ["a", "b"],
    "estados": ["Q0", "Q1", "Q2"],
    "estado-inicial": "Q0",
    "estados-finais": ["Q2"],
    "transições": [
      ["Q0", "Q0", "a"],
      ["Q0", "Q0", "b"],
      ["Q0", "Q1", "a"],
      ["Q1", "Q2", "b"]
    ]
  }
}
```

> **Observação:** nas implementações atuais, cada símbolo da palavra é lido como um caractere individual. Portanto, utilize alfabetos cujos símbolos sejam representados por um único caractere, como `a`, `b` e `0`.


## Reconhecimento de Palavras 
O reconhecimento consiste em determinar se uma palavra ($w\in\Sigma^*$) pertence à linguagem aceita pelo autômato.


### Fecho Lambda

O fecho lambda de um conjunto ($S\subseteq Q$), representado por ($E(S)$), reúne todos os estados alcançáveis a partir de algum estado de ($S$) por zero ou mais transições lambda:


$$E(S)=\{q\in Q\mid \exists p\in S,\ p\xrightarrow{\lambda^*}q\}$$

Como são permitidas zero transições, todo estado pertencente a ($S$) também pertence ao seu fecho:

$$S\subseteq E(S)$$

O fecho é calculado por exploração sucessiva das transições lambda até que nenhum novo estado possa ser alcançado. Estados já visitados não precisam ser explorados novamente, o que também evita repetição indefinida em ciclos de transições vazias.

### Evolução dos Estados
Seja \($C_i$\) o conjunto de estados possíveis após a leitura dos primeiros \($i$\) símbolos da palavra. Antes da leitura, considera-se o fecho lambda dos estados iniciais:

$$C_0=E(I)$$

Para cada símbolo \($a\in\Sigma$\), primeiro são reunidos os destinos alcançados por transições rotuladas com \($a$\):

$$D(C_i,a)=\{q\in Q\mid \exists p\in C_i,\ (p,a,q)\in\Delta\}$$

Em seguida, são consideradas todas as transições lambda possíveis a partir desses destinos:

$$C_{i+1}=E(D(C_i,a))$$

Após a leitura completa da palavra, ocorre aceitação quando pelo menos um estado possível é final:

$$w\in L(A)\iff C_{|w|}\cap F\neq\varnothing$$

Essa condição também trata a palavra vazia \(\varepsilon\): ela é aceita quando o fecho lambda dos estados iniciais contém pelo menos um estado final.

## Conversões entre autômatos
As conversões alteram a representação do autômato, mas devem preservar a linguagem reconhecida.

### AFN com múltiplos estados iniciais para AFN-\($\lambda$\)

Considere um AFN cujo conjunto de estados iniciais seja:

$$I=\{q_1,q_2,\ldots,q_n\}$$

É possível obter um único estado inicial criando um novo estado \($q_s$\), que não pertence ao conjunto original de estados. O novo conjunto inicial passa a ser:

$$I'=\{q_s\}$$

E são acrescentadas transições lambda do novo estado para cada estado inicial anterior:

$$\Delta'=\Delta\cup\{(q_s,\lambda,q)\mid q\in I\}$$

Os estados finais e as transições originais são preservados. Como a escolha de qualquer estado inicial antigo ocorre por uma transição que não consome entrada, a linguagem reconhecida não é 
alterada.



### AFN-\($\lambda$\) para AFN

A eliminação das transições vazias é realizada unindo seus efeitos às transições rotuladas e aos estados finais.

Primeiro, um estado passa a ser final quando seu fecho lambda contém pelo menos um estado final original:

$$F'=\{q\in Q\mid E(\{q\})\cap F\neq\varnothing\}$$

Para cada estado \($q$\) e símbolo \($a\in\Sigma$\), a nova relação de transição é:

$$\Delta'(q,a)=
E\left(
\bigcup_{p\in E(\{q\})}\Delta(p,a)
\right)
$$

A expressão considera as transições vazias que podem ocorrer antes do consumo de \($a$\), a transição que consome esse símbolo e as transições vazias possíveis depois dele. Assim, todos os caminhos que antes dependiam de transições vazias passam a estar representados por transições rotuladas.

### AFN ou AFN-\($\lambda$\) para AFD
A construção dos subconjuntos transforma o não determinismo em estados que representam conjuntos de possibilidades do autômato original.

Se o conjunto original de estados é \($Q$\), os estados do novo AFD pertencem ao conjunto das partes de \($Q$\):

$$Q_D\subseteq\mathcal{P}(Q)$$
Na construção, são necessários apenas os subconjuntos alcançáveis a partir do estado inicial.

O estado inicial do AFD é o fecho lambda do conjunto inicial original:

$$q_{0D}=E(I)$$


A transição para um subconjunto \($S\subseteq Q$\) e um símbolo \($a$\) é:

$$\delta_D(S,a)=
E\left(\bigcup_{q\in S}\Delta(q,a)\right)$$

Um subconjunto é final quando contém pelo menos um estado final do autômato original:

$$F_D=\{S\subseteq Q\mid S\cap F\neq\varnothing\}$$

O procedimento inicia no subconjunto inicial e explora as transições para todos os símbolos do alfabeto. Cada subconjunto novo é processado uma única vez. Se nenhuma transição do AFN puder ser realizada para determinado símbolo, alcança-se o conjunto vazio, que funciona como estado poço do AFD.

O AFD obtido é determinístico e reconhece a mesma linguagem do autômato de origem.

## Determinismo, Completude e Minimização

Um autômato é determinístico quando possui um único estado inicial, não possui transições lambda e cada par formado por estado e símbolo possui no máximo um destino:

$$|\delta(q,a)|\leq 1$$

A completude é uma propriedade adicional. Um AFD completo possui exatamente um destino para cada combinação de estado e símbolo:

$$\forall q\in Q,\ \forall a\in\Sigma,\quad |\delta(q,a)|=1$$

Portanto, todo AFD completo é determinístico, mas um AFD determinístico pode ser incompleto.

### Estado poço

Para completar um AFD, identifica-se cada par \($(q,a)$\) sem transição definida. As transições ausentes passam a apontar para um novo estado não final, denominado estado poço, aqui representado por \($q_\bot$\):

$$\delta'(q,a)=q_\bot$$

Para qualquer símbolo do alfabeto, o estado poço retorna a si mesmo:

$$\delta'(q_\bot,a)=q_\bot,\quad\forall a\in\Sigma$$

Desse modo, a função de transição fica definida para todos os pares de estado e símbolo. O estado poço não altera a linguagem reconhecida, pois qualquer palavra que alcance esse estado será rejeitada.


### Minimização de AFD

A minimização busca obter um AFD equivalente com o menor número possível de estados. A ideia central é reunir estados que não podem ser distinguidos por nenhuma palavra futura.

Dois estados \($p$\) e \($q$\) são equivalentes quando, para toda palavra \($w\in\Sigma^*$\), a leitura de \($w$\) a partir desses estados leva ambos à aceitação ou ambos à rejeição:

$$p\sim q\iff
\forall w\in\Sigma^*,\quad
\left(\delta^*(p,w)\in F\iff\delta^*(q,w)\in F\right)$$

A minimização é organizada nas seguintes etapas:

1. **Determinismo e completude:** a entrada deve ser um AFD. Caso existam transições ausentes, elas são definidas por meio de um estado poço.
2. **Remoção de estados inalcançáveis:** são mantidos somente os estados que podem ser alcançados a partir do estado inicial. Os demais não participam de qualquer execução iniciada corretamente e podem ser removidos.
3. **Partição inicial:** os estados alcançáveis são separados em dois grupos, estados finais e estados não finais. Um estado final não pode ser equivalente a um não final, pois a palavra vazia já os distingue.
4. **Refinamento:** para cada estado, considera-se a classe de equivalência alcançada por cada símbolo do alfabeto. Estados do mesmo grupo que apontam para classes diferentes são separados.
5. **Construção do quociente:** quando não há mais divisões, cada classe de equivalência torna-se um único estado do AFD minimizado. As transições, o estado inicial e os estados finais são definidos a partir dessas classes.

Ao final, cada estado representa uma classe de estados equivalentes do autômato original. A linguagem permanece preservada:

$$L(A)=L(A_{\min})$$


## Operações entre linguagens regulares

As operações entre dois autômatos utilizam a construção produto. Antes da combinação, os operandos são representados como AFDs completos sobre um mesmo alfabeto. O alfabeto comum é a união dos alfabetos originais:

$$\Sigma=\Sigma_1\cup\Sigma_2$$

Sejam os autômatos:

$$A_1=(Q_1,\Sigma,I_1,F_1,\delta_1);  A_2=(Q_2,\Sigma,I_2,F_2,\delta_2)$$

Os estados do produto são pares de estados, um de cada autômato:

$$Q_P\subseteq Q_1\times Q_2$$

O estado inicial é o par formado pelos estados iniciais dos operandos:

$$q_{0P}=(q_{01},q_{02})$$

Para cada símbolo \($a\in\Sigma$\), os dois componentes avançam simultaneamente:

$$\delta_P((p,q),a)=
(\delta_1(p,a),\delta_2(q,a))$$

A condição que determina se um par é final depende da operação desejada.

### União ($\cup$)

A união aceita uma palavra quando pelo menos um dos autômatos a aceita. 

$$F_P=\{(p,q)\mid p\in F_1\lor q\in F_2\}$$

A linguagem resultante é:

$$L(A_1\cup A_2)=L(A_1)\cup L(A_2)$$

### Interseção ($\cap$)
A interseção aceita somente as palavras reconhecidas simultaneamente pelos dois autômatos. Portanto:

$$F_P=\{(p,q)\mid p\in F_1\land q\in F_2\}$$

A linguagem resultante é:

$$L(A_1\cap A_2)=L(A_1)\cap L(A_2)$$

### Diferença ($-$)

A diferença entre linguagens aceita as palavras reconhecidas pelo primeiro autômato e não reconhecidas pelo segundo:

$$F_P=\{(p,q)\mid p\in F_1\land q\notin F_2\}$$

A linguagem resultante é:

$$L(A_1-A_2)=L(A_1)\setminus L(A_2)$$

A construção dos estados e das transições do produto é a mesma para as três operações. O que muda é somente o critério de aceitação dos pares.


## Complemento de uma Linguagem

O complemento de uma linguagem regular é formado por todas as palavras do universo considerado que não pertencem à linguagem original. 

$$\overline{L(A)}=\Sigma^*\setminus L(A)$$

Para construir o complemento por meio de um autômato, é necessário trabalhar com um AFD completo. Caso o autômato original seja não determinístico, primeiro é convertido para AFD; em seguida, são definidas as transições que estiverem ausentes.

Com o AFD completo, preservam-se os estados, o alfabeto, o estado inicial e as transições. Apenas o conjunto de estados finais é invertido:

$$F'=Q\setminus F$$

Dessa forma, as palavras anteriormente aceitas passam a ser rejeitadas, e as anteriormente rejeitadas passam a ser aceitas. O complemento é sempre relativo ao alfabeto adotado, pois é esse alfabeto que define o universo \($\Sigma^*$\).


## Equivalência entre autômatos

Duas representações de autômatos são equivalentes quando reconhecem exatamente a mesma linguagem:

$$A\equiv B\iff L(A)=L(B)$$

Uma forma de verificar essa igualdade é utilizar a diferença simétrica:

$$L(A)\triangle L(B)=
(L(A)\setminus L(B))\cup(L(B)\setminus L(A))$$

Os autômatos são equivalentes se, e somente se, a diferença simétrica for vazia:

$$A\equiv B\iff L(A)\triangle L(B)=\varnothing$$


---

## Organização e Uso

O sistema trabalha com um autômato principal e, quando disponível no arquivo de entrada, um segundo autômato.

As operações que envolvem um único autômato — como conversões, minimização, reconhecimento e complemento — são aplicadas ao autômato corrente. Nas operações binárias — união, interseção e diferença — são considerados os dois autômatos carregados originalmente. O resultado da operação binária passa a ser o autômato corrente.

Os dados de entrada são preservados em JSON e os resultados são exportados para diretórios separados por linguagem. Isso permite comparar as saídas das implementações e reutilizar os autômatos resultantes como entradas em execuções posteriores.

### Exemplo: 
Considere o alfabeto $\Sigma=\{a,b\}$, o conjunto de estados $Q=\{Q0,Q1,Q2\}$, com \($Q0$\) como estado inicial e \($Q2$\) como estado final, e as transições:

```text
[Q0, Q0, a]
[Q0, Q0, b]
[Q0, Q1, a]
[Q1, Q2, b]
```

A palavra `ab` é aceita, pois existe o caminho:

$$Q0\xrightarrow{a}Q1\xrightarrow{b}Q2$$

A palavra `abb` é rejeitada, pois, após alcançar \($Q2$\), não existe transição que consuma o último símbolo `b`, e o caminho alternativo que permanece em \($Q0$\) não termina em estado final.


##  Execução
Consulte diretamente a seção correspondente à linguagem desejada:

- [Execução da versão Python](EXECUCAO.md#4-executar-a-versão-python);
- [Compilação e execução da versão C](EXECUCAO.md#5-compilar-e-executar-a-versão-c);
- [Compilação e execução da versão C++](EXECUCAO.md#6-compilar-e-executar-a-versão-c).

Todos os comandos do guia devem ser executados a partir da raiz do projeto, para que os caminhos relativos de entrada e saída sejam resolvidos corretamente.

## Referências

HOPCROFT, John E.; MOTWANI, Rajeev; ULLMAN, Jeffrey D. **Introduction to automata theory, languages, and computation**. 3. ed. Boston: Pearson/Addison-Wesley, 2007.s
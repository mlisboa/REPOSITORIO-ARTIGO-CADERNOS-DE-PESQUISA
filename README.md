# Sistema de Otimização de Cursos e Ações de Capacitação

Sistema computacional desenvolvido em Python para apoiar o planejamento e a seleção de cursos e ações de capacitação de servidores, considerando a dotação orçamentária disponível, o número previsto de servidores atendidos, os custos, a obrigatoriedade das ações e diferentes cenários de planejamento.

A seleção é realizada por meio de um modelo de **programação linear inteira binária**, resolvido pelo GLPK (GNU Linear Programming Kit), utilizando o executável `glpsol`.

## Sumário

- [Objetivo](#objetivo)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Requisitos e instalação](#requisitos-e-instalação)
- [Como executar](#como-executar)
- [Cenários de otimização](#cenários-de-otimização)
- [Estrutura das planilhas de entrada](#estrutura-das-planilhas-de-entrada)
- [Modelo matemático](#modelo-matemático)
- [Resultados](#resultados)
- [Solução de problemas](#solução-de-problemas)

## Objetivo

O sistema auxilia a tomada de decisão sobre quais cursos e ações de capacitação devem ser selecionados diante de uma restrição orçamentária. A partir de uma planilha Excel e da escolha de um cenário, o programa constrói a formulação matemática, aciona o solver GLPK e apresenta a relação das ações selecionadas, a previsão total de atendimentos e o custo estimado.

O modelo contempla três contextos: **normalidade**, **contingenciamento** e **fortalecimento**. Cada contexto utiliza uma função objetivo específica, mantendo as restrições de orçamento e de inclusão das ações obrigatórias.

## Estrutura do repositório

| Arquivo | Descrição |
| --- | --- |
| [`README.md`](README.md) | Documentação e instruções de uso do projeto. |
| [`COMO EXECUTAR.txt`](COMO%20EXECUTAR.txt) | Instruções originais de execução. |
| [`otimizacao_cursos_interativo.py`](otimizacao_cursos_interativo.py) | Código-fonte Python responsável pela leitura dos dados, geração do modelo, execução do solver e apresentação dos resultados. |
| [`glpsol.exe`](glpsol.exe) | Executável do GLPK disponibilizado para Windows. |
| [`Tabela_Exemplo_Basico_Cenario01.xlsx`](Tabela_Exemplo_Basico_Cenario01.xlsx) | Planilha de exemplo básico — cenário 1. |
| [`Tabela_Exemplo_Basico_Cenario02.xlsx`](Tabela_Exemplo_Basico_Cenario02.xlsx) | Planilha de exemplo básico — cenário 2. |
| [`Tabela_Exemplo_Basico_Cenario03.xlsx`](Tabela_Exemplo_Basico_Cenario03.xlsx) | Planilha de exemplo básico — cenário 3. |
| [`Tabela_Exemplo_Completo_Cenario01.xlsx`](Tabela_Exemplo_Completo_Cenario01.xlsx) | Planilha de exemplo completo — cenário 1. |
| [`Tabela_Exemplo_Completo_Cenario02.xlsx`](Tabela_Exemplo_Completo_Cenario02.xlsx) | Planilha de exemplo completo — cenário 2. |
| [`Tabela_Exemplo_Completo_Cenario03.xlsx`](Tabela_Exemplo_Completo_Cenario03.xlsx) | Planilha de exemplo completo — cenário 3. |
| [`RESULTADO CENARIO 01 COMPLETO.txt`](RESULTADO%20CENARIO%2001%20COMPLETO.txt) | Resultado de referência do exemplo completo — cenário 1. |
| [`RESULTADO CENARIO 02 COMPLETO.txt`](RESULTADO%20CENARIO%2002%20COMPLETO.txt) | Resultado de referência do exemplo completo — cenário 2. |
| [`RESULTADO CENARIO 03 COMPLETO.txt`](RESULTADO%20CENARIO%2003%20COMPLETO.txt) | Resultado de referência do exemplo completo — cenário 3. |

## Requisitos e instalação

### 1. Obter os arquivos

Na página principal do repositório no GitHub, selecione **Code → Download ZIP**. Extraia o arquivo ZIP em uma pasta de sua preferência.

Também é possível clonar o repositório usando a URL disponibilizada no botão **Code**.

### 2. Instalar o Python

É necessário possuir o Python 3 instalado. Caso ainda não esteja disponível, obtenha-o em [python.org](https://www.python.org/downloads/).

No Windows, durante a instalação, habilite a opção de adicionar o Python ao `PATH`, quando disponível.

Abra o Prompt de Comando (CMD), PowerShell ou terminal e verifique a instalação:

```shell
python --version
```

### 3. Instalar as bibliotecas Python

Execute:

```shell
python -m pip install pandas openpyxl
```

- `pandas`: leitura e manipulação dos dados das planilhas.
- `openpyxl`: suporte à leitura de arquivos Excel no formato `.xlsx`.

Os módulos `subprocess`, `os` e `re` fazem parte da biblioteca padrão do Python e não necessitam de instalação separada.

### 4. Disponibilizar o solver GLPK

No Windows, utilize o arquivo `glpsol.exe` fornecido no repositório. Execute o programa Python a partir da pasta que contém esse executável ou adicione a pasta do GLPK à variável de ambiente `PATH`.

Verifique se o solver pode ser encontrado:

```shell
glpsol --version
```

No PowerShell, para testar diretamente o executável da pasta atual, pode-se utilizar `./glpsol.exe --version`. O script Python, entretanto, chama `glpsol` pelo nome, portanto ele deve estar acessível ao processo que executa o programa.

Em Linux ou macOS, instale a versão nativa do GLPK e confirme que o comando `glpsol` está disponível. Por exemplo:

```shell
# Debian / Ubuntu
sudo apt install glpk-utils
```

```shell
# macOS, com Homebrew
brew install glpk
```

Referência: [GLPK — GNU Linear Programming Kit](https://www.gnu.org/software/glpk/).

## Como executar

### Passo 1 — Acessar a pasta do projeto

Abra um terminal na pasta extraída ou clonada, onde estão o código Python e as planilhas Excel.

### Passo 2 — Executar o programa

Digite o comando indicado no arquivo original de instruções:

```shell
python otimizacao_cursos_interativo.py
```

Se o Python 3 estiver disponível pelo comando `python3` em seu sistema, utilize-o no lugar de `python` nos comandos.

### Passo 3 — Informar a planilha de entrada

O programa solicitará:

```text
=== SISTEMA DE OTIMIZAÇÃO DE CURSOS/AÇÕES ===

Digite o nome do arquivo com os dados:
```

Informe o nome completo de uma das planilhas, incluindo a extensão `.xlsx`. Por exemplo:

```text
Tabela_Exemplo_Completo_Cenario01.xlsx
```

### Passo 4 — Selecionar o cenário

Em seguida, o programa apresentará o menu:

```text
Tipos de Cenário
1-Normalidade
2-Contigenciamento
3-Fortalecimento

Digite a opção de cenário:
```

Digite `1`, `2` ou `3`, conforme o cenário desejado, e pressione Enter.

Para reproduzir os exemplos disponibilizados no repositório, recomenda-se utilizar a opção correspondente ao número indicado no nome da planilha:

| Opção | Cenário | Exemplo básico | Exemplo completo |
| :---: | --- | --- | --- |
| 1 | Normalidade | [Planilha 01](Tabela_Exemplo_Basico_Cenario01.xlsx) | [Planilha 01](Tabela_Exemplo_Completo_Cenario01.xlsx) |
| 2 | Contingenciamento | [Planilha 02](Tabela_Exemplo_Basico_Cenario02.xlsx) | [Planilha 02](Tabela_Exemplo_Completo_Cenario02.xlsx) |
| 3 | Fortalecimento | [Planilha 03](Tabela_Exemplo_Basico_Cenario03.xlsx) | [Planilha 03](Tabela_Exemplo_Completo_Cenario03.xlsx) |

> **Importante:** o cenário é definido pela opção digitada no menu, e não pelo nome do arquivo Excel. O programa não valida se os dois correspondem.

### Passo 5 — Conferir os dados e continuar

O programa apresenta os dados carregados e os nomes das colunas. Quando aparecer a mensagem `Digite <ENTER> para Continuar`, pressione Enter.

A dotação orçamentária total (DOT) é obtida da planilha. Se o primeiro valor encontrado for menor ou igual a zero, o programa solicitará a digitação de uma dotação positiva.

### Passo 6 — Consultar os resultados

O programa gera o modelo matemático, executa o GLPK e apresenta os resultados no terminal. Repita os passos anteriores para executar os demais cenários.

## Cenários de otimização

| Cenário | Critério utilizado na função objetivo |
| --- | --- |
| **1 — Normalidade** | Maximiza a soma dos números previstos de servidores atendidos pelas ações selecionadas. |
| **2 — Contingenciamento** | Combina o número previsto de servidores com um fator que favorece custos menores, representando um contexto de austeridade fiscal. |
| **3 — Fortalecimento** | Utiliza o critério do cenário 2 multiplicado por um peso associado à grande área. No código atual, a área `INOVAÇÃO` recebe peso 1 e as demais recebem peso 2. |

O limite orçamentário é obtido dos dados de entrada, independentemente do cenário escolhido. A seleção de um cenário não altera automaticamente o orçamento.

## Estrutura das planilhas de entrada

O programa lê a primeira aba da planilha Excel. Os cabeçalhos abaixo devem ser mantidos exatamente como utilizados pelo código-fonte, incluindo espaços e acentos.

| Coluna | Descrição |
| --- | --- |
| `GRANDE ÁREA` | Identificação da grande área à qual o curso ou ação pertence. |
| `CURSO` | Nome do curso ou da ação de capacitação. |
| `CUSTO PREVISTO` | Custo estimado da ação, em valor numérico. |
| `No DE SERVIDORES PREVISTOS` | Quantidade prevista de servidores a serem atendidos. O cabeçalho utiliza literalmente `No`. |
| `OBRIGATÓRIO` | Indicador numérico: `1` para ação obrigatória e `0` para ação não obrigatória. |
| `DOTAÇÃO ORÇAMENTÁRIA ATUAL` | Dotação orçamentária total disponível para a seleção. |

A coluna `PESO` é criada ou sobrescrita automaticamente pelo programa: recebe valor 1 nos cenários 1 e 2; no cenário 3, recebe os pesos conforme a grande área.

Para utilizar dados próprios, recomenda-se copiar uma das planilhas de exemplo, preservar os cabeçalhos, preencher uma ação por linha e informar custos e quantidades numéricos válidos. Mantenha a dotação orçamentária consistente em todas as linhas, pois o código utiliza o primeiro valor distinto encontrado nessa coluna.

## Modelo matemático

### Notação

| Símbolo | Significado |
| --- | --- |
| $i$ | Índice da grande área. |
| $j$ | Índice do curso ou ação dentro da grande área. |
| $x_{ij}$ | Variável binária: 1 se a ação for selecionada e 0 caso contrário. |
| $s_{ij}$ | Número previsto de servidores atendidos pela ação. |
| $c_{ij}$ | Custo previsto da ação. |
| $p_i$ | Peso associado à grande área. |
| $DOT$ | Dotação orçamentária total. |
| $NTS$ | Soma dos números previstos de servidores atendidos. |
| $CE$ | Custo total estimado das ações selecionadas. |

### Funções objetivo

**Cenário 1 — Normalidade**

$$
\max \sum_{i,j} s_{ij}x_{ij}
$$

**Cenário 2 — Contingenciamento**

$$
\max \sum_{i,j}(1\,000\,000-c_{ij})s_{ij}x_{ij}
$$

**Cenário 3 — Fortalecimento**

$$
\max \sum_{i,j}(1\,000\,000-c_{ij})s_{ij}p_i x_{ij}
$$

O valor 1.000.000 é uma constante definida no código-fonte, não a dotação orçamentária. O fator de custo diminui à medida que o custo aumenta e pode tornar-se negativo quando o custo ultrapassa essa constante. O critério dos cenários 2 e 3 não é uma razão custo-benefício nem uma minimização isolada de custos.

### Restrições comuns

**Limite orçamentário:**

$$
\sum_{i,j} c_{ij}x_{ij} \leq DOT
$$

**Inclusão obrigatória:** para cada ação marcada como obrigatória,

$$
x_{ij}=1
$$

**Domínio das variáveis:**

$$
x_{ij}\in\{0,1\}
$$

**Indicadores calculados:**

$$
NTS=\sum_{i,j}s_{ij}x_{ij}
$$

$$
CE=\sum_{i,j}c_{ij}x_{ij}
$$

A formulação é gravada em formato CPLEX LP e resolvida pelo GLPK. O código impõe a inclusão das ações obrigatórias, mesmo que isso torne o problema inviável quando seus custos excedem a dotação.

## Resultados

### Informações exibidas no terminal

- **NTS (Número Total de Servidores a Serem Atendidos):** soma das quantidades previstas para as ações selecionadas. Não representa necessariamente pessoas distintas, pois não há identificação individual dos servidores no modelo.
- **Cursos/Ações Selecionados (Xij = 1):** relação das ações escolhidas.
- **Valor Estimado dos Cursos/Ações:** soma dos custos previstos das ações selecionadas.
- **Detalhes das variáveis:** identificação das variáveis binárias selecionadas, como `X1_1` e `X1_2`.

### Arquivos gerados durante a execução

| Arquivo | Conteúdo |
| --- | --- |
| `formulacao_matematica.lp` | Modelo matemático gerado a partir da planilha e do cenário. |
| `resultado_formulacao.txt` | Relatório produzido pelo GLPK, contendo o estado da solução, valor da função objetivo e valores das variáveis. |

Os dois arquivos são gravados na pasta de trabalho atual e podem ser sobrescritos a cada nova execução. Para preservar os resultados de diferentes cenários, copie ou renomeie esses arquivos antes de executar novamente.

### Resultados de referência

O repositório apresenta arquivos de resultados para os três exemplos completos:

- [Resultado do cenário 1 — Normalidade](RESULTADO%20CENARIO%2001%20COMPLETO.txt)
- [Resultado do cenário 2 — Contingenciamento](RESULTADO%20CENARIO%2002%20COMPLETO.txt)
- [Resultado do cenário 3 — Fortalecimento](RESULTADO%20CENARIO%2003%20COMPLETO.txt)

> **Validação da solução:** consulte o estado informado pelo GLPK no arquivo `resultado_formulacao.txt`. A mensagem de execução bem-sucedida do programa indica que o processo do solver terminou sem erro, mas não garante, por si só, a existência de uma solução viável ou ótima. Para confirmar a otimalidade, verifique se o relatório indica `INTEGER OPTIMAL`. Confira também o custo total e a inclusão de todas as ações obrigatórias.

## Solução de problemas

| Problema | Orientação |
| --- | --- |
| Comando `python` não reconhecido | Verifique a instalação do Python e sua disponibilidade no `PATH`. |
| Erro `ModuleNotFoundError` para `pandas` ou `openpyxl` | Execute `python -m pip install pandas openpyxl` no mesmo ambiente usado para executar o programa. |
| Comando `glpsol` não encontrado | Verifique o executável do GLPK e a configuração do `PATH`. |
| Erro `FileNotFoundError` | Confira a pasta atual e o nome da planilha, incluindo a extensão `.xlsx`. Não deixe o nome em branco: o código assume `Tabela_Exemplo.xlsx`, que não consta na relação de exemplos apresentada. |
| Erro `KeyError` | Confira se os cabeçalhos da planilha correspondem exatamente aos exigidos pelo código. |
| Cenário inválido | Informe somente `1`, `2` ou `3` no menu. |
| Problema inviável | Confira a dotação e a soma dos custos das ações obrigatórias. |
| Resultado inesperado | Confira a planilha utilizada, a opção de cenário, os pesos e o relatório original do solver. |

---

O sistema destina-se ao apoio à decisão no planejamento de ações de capacitação. Os resultados dependem dos dados informados, das regras implementadas e da validade da solução produzida pelo solver.

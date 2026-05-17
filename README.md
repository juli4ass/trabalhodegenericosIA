python src\main.py
# Algoritmo Genético para sequência-alvo secreta

Projeto em Python que simula, visualiza e analisa um Algoritmo Genético para descobrir uma sequência secreta de 10 números entre 1 e 20. A lógica é a mesma da aula: o fitness vale de 0 a 10 e conta quantos números do indivíduo aparecem no alvo, independentemente da posição.

## O que este trabalho faz

Este trabalho tenta descobrir uma sequência secreta usando Algoritmo Genético. Ele começa com 20 sequências aleatórias, compara cada uma com o alvo secreto e vai melhorando a população geração por geração com seleção, crossover, mutação e elitismo.

Para mostrar que o resultado muda conforme os parâmetros, o programa executa três experimentos completos com taxas de mutação diferentes e compara o comportamento de cada um em uma tela visual única.

## Relação com a aula

Em sala, o professor escolhia uma sequência secreta e cada tentativa era comparada pelo número de acertos. Este projeto reproduz essa dinâmica e acrescenta análise evolutiva ao longo das gerações.

## Regras do indivíduo

- Lista com 10 inteiros.
- Valores entre 1 e 20.
- Sem repetição.
- Ordenação crescente.

## Fitness

O fitness principal é a quantidade de números em comum com o alvo, sem considerar posição. Exemplo: se 7 números do indivíduo aparecem na sequência-secreta, o fitness é 7.

Para desempate interno na seleção, é usada uma segunda métrica: a soma dos números acertados. O critério principal continua sendo a quantidade de acertos.

## Operadores genéticos

- **População inicial:** 20 indivíduos válidos gerados aleatoriamente.
- **Seleção:** torneio com `k = 2`.
- **Crossover:** 1 ou 2 pontos, com reparo para manter validade.
- **Mutação:** troca de um gene por outro valor válido ainda não presente no indivíduo.
- **Elitismo:** preserva automaticamente o melhor indivíduo da geração.
- **Parada:** fitness 10, máximo de gerações ou estagnação.

## Diferencial do trabalho

O runner executa **três experimentos completos** com a mesma sequência-alvo e seeds diferentes, variando apenas a taxa de mutação:

- Experimento A: mutação baixa (`0.05`)
- Experimento B: mutação média (`0.15`)
- Experimento C: mutação alta (`0.30`)

Isso permite comparar como os parâmetros mudam a velocidade de convergência, a diversidade e o resultado final.

## Visualização

A figura final usa um layout widescreen em grade 3x3. Cada coluna representa um experimento e contém:

- gráfico de evolução do fitness com melhor e médio por geração;
- gráfico da diversidade populacional;
- área de texto com o melhor indivíduo por geração e um resumo final.

## Estrutura

- `src/ga_core.py` - núcleo do algoritmo genético
- `src/experiments.py` - execução dos três experimentos e coleta dos resultados
- `src/visual.py` - figura comparativa e layout final
- `src/main.py` - ponto de entrada da aplicação
- `src/metrics.py` - médias, diversidade e avaliação da população
- `src/individual.py` - criação e reparo de indivíduos
- `src/fitness.py` - fitness principal e critério de desempate
- `src/selection.py` - seleção por torneio
- `src/operators.py` - crossover e mutação
- `src/target.py` - geração da sequência-alvo secreta

## Como executar

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute a simulação completa:

```bash
python src/main.py
```

Parâmetros úteis:

```bash
python src/main.py --seed 42
python src/main.py --target-seed 99
python src/main.py --no-show
python src/main.py --generations 500 --stagnation 60
```

Por padrão o gráfico abre na tela ao final. Use `--no-show` apenas se quiser salvar a figura sem exibir a janela.

## Como interpretar

O gráfico do fitness mostra se a população está chegando ao alvo. O fitness médio indica se a melhoria está espalhada entre os indivíduos ou restrita a poucos. A diversidade mostra o quanto a população ainda explora soluções diferentes.

Se um experimento atinge fitness 10, o algoritmo para imediatamente. Caso contrário, ele encerra quando atinge o limite de gerações ou quando detecta estagnação.

## Observação

A sequência-alvo permanece secreta durante a execução e só é exibida no fim quando `--debug-target` é usado.

import random
import sys
import time
import numpy as np
import matplotlib.pyplot as plt

# ==============================================================================
# CONFIGURAÇÕES INICIAIS E REPRODUTIBILIDADE
# ==============================================================================

# Fixando a semente para garantir a reprodutibilidade (Exigência do Edital)
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

# Aumentando o limite de recursão do Python por segurança
sys.setrecursionlimit(100000)

# ==============================================================================
# ALGORITMO PRINCIPAL E SUB-ROTINA INSTRUMENTADA
# ==============================================================================

def counting_sort_para_radix(lista, exp, base=10):
    """
    Sub-rotina estável de ordenação (Counting Sort) adaptada para processar
    o dígito específico determinado pelo expoente (exp) na base escolhida.
    """
    n = len(lista)
    saida = [0] * n            # Vetor auxiliar para o resultado ordenado da passada
    contagem = [0] * base      # Vetor de frequências para os dígitos da base (0 a base-1)
    operacoes = 0              # Contador de acessos a arrays para instrumentação empírica

    # 1. Contar as ocorrências dos dígitos na posição atual
    for i in range(n):
        digito = (lista[i] // exp) % base
        contagem[digito] += 1
        operacoes += 2         # Conta 1 leitura em 'lista' e 1 escrita em 'contagem'

    # 2. Atualizar contagem para conter as posições reais dos elementos no vetor de saída
    for i in range(1, base):
        contagem[i] += contagem[i - 1]
        operacoes += 2         # Conta 1 leitura e 1 escrita no array de contagem

    # 3. Construir o array de saída (de trás para frente para manter a estabilidade)
    i = n - 1
    while i >= 0:
        digito = (lista[i] // exp) % base
        posicao = contagem[digito] - 1
        saida[posicao] = lista[i]
        contagem[digito] -= 1
        operacoes += 4         # Conta os acessos cruzados entre lista, contagem e saída
        i -= 1

    # 4. Copiar o vetor auxiliar de saída de volta para a lista original
    for i in range(n):
        lista[i] = saida[i]
        operacoes += 2         # Conta 1 leitura de 'saida' e 1 escrita em 'lista'

    return operacoes

def radix_sort_lsd(arr, base=10):
    """
    Algoritmo Radix Sort Least Significant Digit (LSD).
    Gerencia as passagens da sub-rotina estável do dígito menos ao mais significativo.
    """
    if len(arr) == 0:
        return {"lista": arr, "comparacoes": 0, "trocas": 0, "operacoes_aux": 0}
    
    # Tratamento para permitir números negativos (Desafio extra do edital)
    minimo = min(arr)
    deslocamento = 0
    if minimo < 0:
        deslocamento = abs(minimo)
        arr = [x + deslocamento for x in arr]

    maximo = max(arr)
    exp = 1
    total_operacoes = 0

    # Executa o Counting Sort para cada dígito do maior elemento encontrado
    while maximo // exp > 0:
        total_operacoes += counting_sort_para_radix(arr, exp, base)
        exp *= base

    # Desfaz o deslocamento caso existam números negativos
    if deslocamento > 0:
        arr = [x - deslocamento for x in arr]

    # Retorna o dicionário com as métricas no formato exigido pelo edital
    return {"lista": arr, "comparacoes": 0, "trocas": 0, "operacoes_aux": total_operacoes}

# ==============================================================================
# VERSÃO VERBOSE (Passo a passo didático para a apresentação)
# ==============================================================================

def radix_sort_verbose(arr, base=10):
    """
    Versão visual do algoritmo para a demonstração passo a passo de 3 minutos.
    Imprime o estado do vetor após consolidar cada casa posicional.
    """
    print(f"Lista original: {arr}")
    if len(arr) == 0: return arr
    maximo = max(arr)
    exp = 1
    passo = 1
    while maximo // exp > 0:
        counting_sort_para_radix(arr, exp, base)
        print(f"Passo {passo} (Posição do dígito {exp}): {arr}")
        exp *= base
        passo += 1
    return arr

print("--- DEMONSTRAÇÃO DA VERSÃO VERBOSE ---")
radix_sort_verbose([170, 45, 75, 90, 802, 24, 2, 66])
print("-" * 50)

# ==============================================================================
# VALIDAÇÃO AUTOMÁTICA DE CORRETUDE
# ==============================================================================

casos_teste = {
    "Lista vazia": [],
    "Um elemento": [7],
    "Dois elementos": [15, 3],
    "Já ordenada": [1, 2, 3, 4, 5],
    "Ordem inversa": [5, 4, 3, 2, 1],
    "Com duplicatas": [3, 1, 4, 1, 5, 9, 2, 6, 5],
    "Todos iguais": [9, 9, 9, 9],
    "Aleatório 100 elementos": list(np.random.randint(0, 1000, 100)),
    "Negativos e positivos": [-5, 3, -1, 0, 8, -2]
}

print("🧪 VALIDANDO IMPLEMENTAÇÃO CONTRA O SORTED():")
for nome, caso in casos_teste.items():
    copia_para_radix = caso.copy()
    resultado_custom = radix_sort_lsd(copia_para_radix)["lista"]
    resultado_esperado = sorted(caso)
    
    sucesso = resultado_custom == resultado_esperado
    print(f"{nome}: {'✔️ Passou' if sucesso else '❌ Falhou'}")
print("-" * 50)

# ==============================================================================
# GRÁFICO 1: ANÁLISE DE OPERAÇÕES ESTRUTURAIS (N=32)
# ==============================================================================

n_32 = 32
ordenado = list(range(n_32))
inverso = list(range(n_32, 0, -1))
aleatorio = list(np.random.randint(0, 1000, n_32))

op_ordenado = radix_sort_lsd(ordenado.copy())["operacoes_aux"]
op_inverso = radix_sort_lsd(inverso.copy())["operacoes_aux"]
op_aleatorio = radix_sort_lsd(aleatorio.copy())["operacoes_aux"]

cenarios = ['Ordenado', 'Inverso', 'Aleatório']
valores = [op_ordenado, op_inverso, op_aleatorio]

plt.figure(figsize=(8, 5))
plt.bar(cenarios, valores, color=['#4CAF50', '#FF5722', '#2196F3'])
plt.title('Operações Estruturais do Radix Sort (N=32)')
plt.ylabel('Quantidade de Acessos/Operações')
plt.show()

# ==============================================================================
# PROVA EMPÍRICA DE ESTABILIDADE (TUPLAS ALUNOS)
# ==============================================================================

dados_alunos = [(8.5, "Iago"), (7.0, "Thiago"), (8.5, "Elder"), (6.0, "Raimundo")]

def radix_sort_tuplas_estabilidade(lista):
    """
    Ordenação estável adaptada para chaves de ponto flutuante via indexação estável,
    comprovando que a ordem relativa original é mantida para chaves iguais.
    """
    lista_transformada = [int(item[0] * 10) for item in lista] # Multiplica por 10 para virar inteiro
    indices = list(range(len(lista)))
    max_val = max(lista_transformada)
    exp = 1
    
    while max_val // exp > 0:
        saida = [0] * len(indices)
        contagem = [0] * 10
        for idx in indices:
            digito = (lista_transformada[idx] // exp) % 10
            contagem[digito] += 1
        for i in range(1, 10):
            contagem[i] += contagem[i-1]
        for idx in reversed(indices):
            digito = (lista_transformada[idx] // exp) % 10
            saida[contagem[digito]-1] = idx
            contagem[digito] -= 1
        indices = saida
        exp *= 10
        
    return [lista[i] for i in indices]

resultado_estabilidade = radix_sort_tuplas_estabilidade(dados_alunos)
print("Resultado da ordenação por nota (Teste de Estabilidade):")
for aluno in resultado_estabilidade:
    print(aluno)
print("\nO algoritmo manteve 'Iago' antes de 'Elder'? ", 
      resultado_estabilidade.index((8.5, "Iago")) < resultado_estabilidade.index((8.5, "Elder")))
print("-" * 50)

# ==============================================================================
# GRÁFICO 2: EXPERIMENTOS TEMPORAIS (RADIX VS QUICK SORT BASELINE)
# ==============================================================================

def quick_sort(arr):
    if len(arr) <= 1: return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort(left) + middle + right

tamanhos = [500, 1000, 2000, 5000, 10000]
tempos_radix = []
tempos_quick = []

for n in tamanhos:
    dados_teste = list(np.random.randint(0, 50000, n))
    
    # Medindo Radix Sort
    t0 = time.perf_counter()
    radix_sort_lsd(dados_teste.copy(), base=10)
    t1 = time.perf_counter()
    tempos_radix.append(t1 - t0)
    
    # Medindo Quick Sort (Baseline de Comparação)
    t0 = time.perf_counter()
    quick_sort(dados_teste.copy())
    t1 = time.perf_counter()
    tempos_quick.append(t1 - t0)

# Renderizando Gráfico de Desempenho Temporal Linear
plt.figure(figsize=(10, 5))
plt.plot(tamanhos, tempos_radix, label='Radix Sort LSD (Base 10)', marker='o', color='blue')
plt.plot(tamanhos, tempos_quick, label='Quick Sort (Baseline)', marker='x', color='red')
plt.title('Comparativo de Tempo de Execução Linear')
plt.xlabel('Tamanho do Vetor (N)')
plt.ylabel('Tempo (segundos)')
plt.legend()
plt.grid(True)
plt.show()

# ==============================================================================
# GRÁFICO 3: ANÁLISE DE SENSIBILIDADE (MUDANÇA DE BASE 10 VS BASE 128)
# ==============================================================================

tempos_base_10 = []
tempos_base_128 = []

for n in tamanhos:
    dados_teste = list(np.random.randint(0, 100000, n))
    
    # Coleta de tempos na Base 10
    t0 = time.perf_counter()
    radix_sort_lsd(dados_teste.copy(), base=10)
    tempos_base_10.append(time.perf_counter() - t0)
    
    # Coleta de tempos na Base 128
    t0 = time.perf_counter()
    radix_sort_lsd(dados_teste.copy(), base=128)
    tempos_base_128.append(time.perf_counter() - t0)

# Renderizando Gráfico do Impacto do Tamanho da Base
plt.figure(figsize=(10, 5))
plt.plot(tamanhos, tempos_base_10, label='Radix LSD (Base 10)', marker='o')
plt.plot(tamanhos, tempos_base_128, label='Radix LSD (Base 128)', marker='s')
plt.title('Impacto do Tamanho da Base no Radix Sort')
plt.xlabel('N')
plt.ylabel('Tempo (s)')
plt.legend()
plt.grid(True)
plt.show()

import sys
from collections import defaultdict

class MaxHeap:
    def __init__(self):
        self.heap = []

    def push(self, prioridade, id_da_tarefa):
        self.heap.append((prioridade, id_da_tarefa))
        self._sift_up(len(self.heap) - 1)

    def pop(self):
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()
        max_item = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._sift_down(0)
        return max_item

    def _sift_up(self, indice):
        pai = (indice - 1) // 2
        while indice > 0 and self.heap[indice][0] > self.heap[pai][0]:
            self.heap[indice], self.heap[pai] = self.heap[pai], self.heap[indice]
            indice = pai
            pai = (indice - 1) // 2

    def _sift_down(self, indice):
        tamanho = len(self.heap)
        while True:
            esquerda = 2 * indice + 1
            direita = 2 * indice + 2
            maior = indice
            if esquerda < tamanho and self.heap[esquerda][0] > self.heap[maior][0]:
                maior = esquerda
            if direita < tamanho and self.heap[direita][0] > self.heap[maior][0]:
                maior = direita
            if maior == indice:
                break
            self.heap[indice], self.heap[maior] = self.heap[maior], self.heap[indice]
            indice = maior

    def is_empty(self):
        return len(self.heap) == 0

class GrafoDirecionado:
    def __init__(self):
        self.adjacente = defaultdict(list)
        self.in_degree = defaultdict(int)
        self.tarefas = set()

    def adicionar_tarefa(self, tarefa):
        self.tarefas.add(tarefa)
        if tarefa not in self.in_degree:
            self.in_degree[tarefa] = 0

    def adicionar_dependencia(self, de_tarefa, para_tarefa):
        self.adicionar_tarefa(de_tarefa)
        self.adicionar_tarefa(para_tarefa)
        self.adjacente[de_tarefa].append(para_tarefa)
        self.in_degree[para_tarefa] += 1

    def tem_ciclo(self):
        visitado = {tarefa: 0 for tarefa in self.tarefas}

        def dfs(tarefa):
            visitado[tarefa] = 1
            for vizinho in self.adjacente[tarefa]:
                if visitado[vizinho] == 1:
                    return True
                if visitado[vizinho] == 0:
                    if dfs(vizinho):
                        return True
            visitado[tarefa] = 2
            return False

        for tarefa in self.tarefas:
            if visitado[tarefa] == 0:
                if dfs(tarefa):
                    return True
        return False

class Orquestrador:
    def __init__(self):
        self.grafo = GrafoDirecionado()
        self.prioridades = {}
        self.fila_pronta = MaxHeap()
        self.completado = set()
        self.order_de_exec = []

    def adicionar_tarefa(self, id_da_tarefa, prioridade=1, dependencias=None):
        if dependencias is None:
            dependencias = []
        self.grafo.adicionar_tarefa(id_da_tarefa)
        self.prioridades[id_da_tarefa] = prioridade
        for dep in dependencias:
            self.grafo.adicionar_dependencia(dep, id_da_tarefa)

    def construir_fila_pronta(self):
        self.fila_pronta = MaxHeap()
        for tarefa in self.grafo.tarefas:
            if self.grafo.in_degree[tarefa] == 0:
                self.fila_pronta.push(self.prioridades.get(tarefa, 1), tarefa)

    def run(self):
        if self.grafo.tem_ciclo():
            print("Erro: Ciclo detectado")
            return False

        self.construir_fila_pronta()
        self.order_de_exec = []
        self.completado = set()

        while not self.fila_pronta.is_empty():
            _, tarefa = self.fila_pronta.pop()
            if tarefa in self.completado:
                continue
            print(f"Executando tarefa: {tarefa} (prioridade {self.prioridades.get(tarefa, 1)})")
            self.order_de_exec.append(tarefa)
            self.completado.add(tarefa)

            for vizinho in self.grafo.adjacente[tarefa]:
                self.grafo.in_degree[vizinho] -= 1
                if self.grafo.in_degree[vizinho] == 0:
                    self.fila_pronta.push(self.prioridades.get(vizinho, 1), vizinho)

        success = len(self.completado) == len(self.grafo.tarefas)
        if success:
            print("\nWorkflow executado com sucesso")
            print("Ordem de execução:", self.order_de_exec)
        return success


if __name__ == "__main__":
    engine = Orquestrador()
    
    engine.adicionar_tarefa("A", prioridade=5)
    engine.adicionar_tarefa("B", prioridade=3, dependencias=["A"])
    engine.adicionar_tarefa("C", prioridade=8, dependencias=["A"])
    engine.adicionar_tarefa("D", prioridade=2, dependencias=["B", "C"])
    engine.adicionar_tarefa("E", prioridade=10)
    engine.adicionar_tarefa("F", prioridade=1, dependencias=["E", "D"])

    engine.run()

    print("\n--- Teste com ciclo ---")
    engine2 = Orquestrador()
    engine2.adicionar_tarefa("X")
    engine2.adicionar_tarefa("Y", dependencias=["X"])
    engine2.adicionar_tarefa("Z", dependencias=["Y"])
    engine2.adicionar_tarefa("X", dependencias=["Z"])  # cria ciclo
    engine2.run()
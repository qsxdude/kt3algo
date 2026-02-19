import heapq
from collections import defaultdict

class TransportGraph:
    def __init__(self):
        self.stations = []
        self.station_index = {}
        self.graph = defaultdict(list)
        self.edges = []
        
    def add_station(self, name):
        if name not in self.station_index:
            self.station_index[name] = len(self.stations)
            self.stations.append(name)
            
    def add_route(self, from_station, to_station, weight):
        if weight is None or weight == '-':
            return
            
        self.add_station(from_station)
        self.add_station(to_station)
        weight = float(weight)
        
        self.graph[from_station].append((to_station, weight))
        self.graph[to_station].append((from_station, weight))
        self.edges.append((from_station, to_station, weight))
        
    def build_from_matrix(self, matrix_data):
        stations = [
            "Центр вокзал", "Пл Ленина", "Автостанция1", "Университет",
            "Вокзал Северный", "Автостанция2", "Парковая", "Портовая"
        ]
        
        for station in stations:
            self.add_station(station)
            
        for i, from_station in enumerate(stations):
            for j, to_station in enumerate(stations):
                if i != j and matrix_data[i][j] != '-':
                    self.add_route(from_station, to_station, matrix_data[i][j])
    
    def shortest_path_Dijkstra(self, start):
        distances = {station: float('inf') for station in self.stations}
        distances[start] = 0
        visited = set()
        heap = [(0, start)]
        
        while heap:
            current_dist, current_station = heapq.heappop(heap)
            if current_station in visited:
                continue
            visited.add(current_station)
            
            for neighbor, weight in self.graph[current_station]:
                if neighbor not in visited:
                    new_dist = current_dist + weight
                    if new_dist < distances[neighbor]:
                        distances[neighbor] = new_dist
                        heapq.heappush(heap, (new_dist, neighbor))
        
        return distances
    
    def shortest_path_BellmanFord(self, start):
        distances = {station: float('inf') for station in self.stations}
        distances[start] = 0
        
        for _ in range(len(self.stations) - 1):
            updated = False
            for from_station, to_station, weight in self.edges:
                if distances[from_station] + weight < distances[to_station]:
                    distances[to_station] = distances[from_station] + weight
                    updated = True
                if distances[to_station] + weight < distances[from_station]:
                    distances[from_station] = distances[to_station] + weight
                    updated = True
            if not updated:
                break
        
        for from_station, to_station, weight in self.edges:
            if distances[from_station] + weight < distances[to_station]:
                raise ValueError("Обнаружен отрицательный цикл")
        
        return distances
    
    def all_pairs_shortest_paths_FloydWarshall(self):
        n = len(self.stations)
        dist = [[float('inf')] * n for _ in range(n)]
        
        for i in range(n):
            dist[i][i] = 0
            
        for from_station, to_station, weight in self.edges:
            i = self.station_index[from_station]
            j = self.station_index[to_station]
            dist[i][j] = weight
            dist[j][i] = weight
        
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][j] > dist[i][k] + dist[k][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
        
        return dist

class NetworkOptimizer:
    def __init__(self, transport_graph):
        self.graph = transport_graph
    
    def find(self, parent, i):
        if parent[i] != i:
            parent[i] = self.find(parent, parent[i])
        return parent[i]
    
    def union(self, parent, rank, x, y):
        root_x = self.find(parent, x)
        root_y = self.find(parent, y)
        if rank[root_x] < rank[root_y]:
            parent[root_x] = root_y
        elif rank[root_x] > rank[root_y]:
            parent[root_y] = root_x
        else:
            parent[root_y] = root_x
            rank[root_x] += 1
    
    def minimum_spanning_tree_Kruskal(self):
        edges = sorted(self.graph.edges, key=lambda x: x[2])
        parent = {}
        rank = {}
        
        for station in self.graph.stations:
            parent[station] = station
            rank[station] = 0
        
        mst_edges = []
        total_weight = 0
        
        for edge in edges:
            from_station, to_station, weight = edge
            root_from = self.find(parent, from_station)
            root_to = self.find(parent, to_station)
            
            if root_from != root_to:
                mst_edges.append(edge)
                total_weight += weight
                self.union(parent, rank, root_from, root_to)
        
        return mst_edges, total_weight
    
    def minimum_spanning_tree_Prim(self):
        if not self.graph.stations:
            return [], 0
            
        visited = set()
        start_station = self.graph.stations[0]
        visited.add(start_station)
        mst_edges = []
        total_weight = 0
        available_edges = []
        
        for neighbor, weight in self.graph.graph[start_station]:
            heapq.heappush(available_edges, (weight, start_station, neighbor))
        
        while available_edges and len(visited) < len(self.graph.stations):
            weight, from_station, to_station = heapq.heappop(available_edges)
            if to_station in visited:
                continue
            visited.add(to_station)
            mst_edges.append((from_station, to_station, weight))
            total_weight += weight
            
            for neighbor, new_weight in self.graph.graph[to_station]:
                if neighbor not in visited:
                    heapq.heappush(available_edges, (new_weight, to_station, neighbor))
        
        return mst_edges, total_weight

def create_transport_network():
    matrix_data = [
        [0, 1.2, 3.5, '-', 4.0, '-', '-', '-'],
        [1.2, 0, 2.1, 0.8, '-', 3.0, 1.5, '-'],
        [3.5, 2.1, 0, '-', '-', 5.4, '-', 4.2],
        ['-', 0.8, '-', 0, 2.7, 1.9, '-', '-'],
        [4.0, '-', '-', 2.7, 0, '-', 3.3, 6.0],
        ['-', 3.0, 5.4, 1.9, '-', 0, 2.5, '-'],
        ['-', 1.5, '-', '-', 3.3, 2.5, 0, '-'],
        ['-', '-', 4.2, '-', 6.0, '-', '-', 0]
    ]
    
    transport_graph = TransportGraph()
    transport_graph.build_from_matrix(matrix_data)
    return transport_graph

def main():
    print("Оптимизация транспортной сети")
    print("=" * 40)
    
    transport_graph = create_transport_network()
    optimizer = NetworkOptimizer(transport_graph)
    
    print("\n1. Алгоритм Дейкстры:")
    start = "Центр вокзал"
    result = transport_graph.shortest_path_Dijkstra(start)
    
    for station, dist in result.items():
        if dist != float('inf'):
            print(f"{start} -> {station}: {dist:.1f} км")
    
    print("\n2. Алгоритм Беллмана-Форда:")
    try:
        result = transport_graph.shortest_path_BellmanFord(start)
        for station, dist in result.items():
            if dist != float('inf'):
                print(f"{start} -> {station}: {dist:.1f} км")
    except ValueError as e:
        print(f"Ошибка: {e}")
    
    print("\n3. Алгоритм Флойда-Уоршелла:")
    matrix = transport_graph.all_pairs_shortest_paths_FloydWarshall()
    stations = transport_graph.stations
    
    print(" " * 12, end="")
    for station in stations:
        print(f"{station[:12]:12}", end="")
    print()
    
    for i, station in enumerate(stations):
        print(f"{station[:12]:12}", end="")
        for j in range(len(stations)):
            dist = matrix[i][j]
            if dist == float('inf'):
                print(" -         ", end="")
            else:
                print(f" {dist:<10.1f}", end="")
        print()
    
    print("\n4. Алгоритм Крускала:")
    edges, total = optimizer.minimum_spanning_tree_Kruskal()
    for edge in edges:
        print(f"{edge[0]} - {edge[1]}: {edge[2]} км")
    print(f"Общая длина: {total:.1f} км")
    
    print("\n5. Алгоритм Прима:")
    edges, total = optimizer.minimum_spanning_tree_Prim()
    for edge in edges:
        print(f"{edge[0]} - {edge[1]}: {edge[2]} км")
    print(f"Общая длина: {total:.1f} км")

if __name__ == "__main__":
    main()
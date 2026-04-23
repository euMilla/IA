"""
TravelGenius IA - Sistema de Rotas com Algoritmo IDA*
Versão Premium - Recursos Avançados
Autor: Projeto NP2
Data: 23/04/2026
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
from math import radians, sin, cos, sqrt, asin
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
import threading
import time
from datetime import datetime
import heapq
import random
import json

# ==================== CONFIGURACOES ====================

MODOS_TRANSPORTE = {
    "Caminhada": {"velocidade": 5, "cor": "#00cc88", "icone": "🚶", "custo_km": 0.0, "pedagio_free": True, "co2_km": 0},
    "Bicicleta": {"velocidade": 15, "cor": "#44cc44", "icone": "🚲", "custo_km": 0.0, "pedagio_free": True, "co2_km": 0},
    "Moto": {"velocidade": 60, "cor": "#ffaa33", "icone": "🏍️", "custo_km": 0.3, "pedagio_free": False, "co2_km": 0.08},
    "Carro": {"velocidade": 80, "cor": "#ff5555", "icone": "🚗", "custo_km": 0.6, "pedagio_free": False, "co2_km": 0.12},
    "Onibus": {"velocidade": 65, "cor": "#9955ff", "icone": "🚌", "custo_km": 0.2, "pedagio_free": False, "co2_km": 0.03},
    "Taxi": {"velocidade": 70, "cor": "#ff77aa", "icone": "🚕", "custo_km": 2.5, "pedagio_free": False, "co2_km": 0.12},
    "Aviao": {"velocidade": 800, "cor": "#44aaff", "icone": "✈️", "custo_km": 1.5, "pedagio_free": True, "co2_km": 0.25}
}

CORES = {
    "bg_principal": "#0a0e1a",
    "bg_painel": "#111827",
    "bg_mapa": "#1a1f2e",
    "primaria": "#3b82f6",
    "secundaria": "#10b981",
    "destaque": "#ef4444",
    "texto": "#9ca3af",
    "texto_claro": "#f3f4f6",
    "sucesso": "#10b981",
    "erro": "#ef4444",
    "aviso": "#f59e0b",
    "info": "#8b5cf6"
}

# Dicionário de curiosidades sobre as cidades
CURIOSIDADES = {
    "São Paulo": ["🌆 Maior cidade da América do Sul", "🍜 Possui a maior comunidade japonesa fora do Japão", "🚁 Tem a maior frota de helicópteros do mundo"],
    "Rio de Janeiro": ["🏖️ Cristo Redentor é uma das 7 maravilhas do mundo", "🎭 O Carnaval do Rio é o maior do mundo", "🌳 Floresta da Tijuca é a maior floresta urbana do mundo"],
    "Belo Horizonte": ["🍺 Capital mundial dos bares", "🏗️ Primeira cidade planejada do Brasil", "🍽️ Berço da comida de boteco"],
    "Brasília": ["🏛️ Patrimônio Mundial da UNESCO", "✈️ Formato de avião visto de cima", "🌵 Tem o maior gramado do mundo"],
    "Curitiba": ["🌿 Capital ecológica do Brasil", "🚌 Pioneira em transporte público", "📚 Tem a maior universidade do sul do Brasil"],
    "Porto Alegre": ["📖 Capital da literatura", "🎪 Berço do Churrasco", "🌧️ Uma das cidades mais frias do Brasil"],
    "Salvador": ["🥁 Berço do axé music", "⛪ Possui mais de 365 igrejas", "🎨 Centro histórico mais rico do Brasil"],
    "Recife": ["🌊 Cidade dos arrecifes", "🎵 Berço do frevo e maracatu", "🏖️ Praia de Boa Viagem é a mais famosa"],
    "Fortaleza": ["🏄 Capital do kitesurf", "🎭 Tem o terceiro maior carnaval do Brasil", "🌅 Pôr do sol mais bonito do nordeste"],
    "Manaus": ["🌳 Coração da Amazônia", "🎭 Teatro Amazonas é símbolo da cidade", "🏊 Encontro das águas do Rio Negro e Solimões"]
}

# Clima médio das cidades (temperatura em °C)
CLIMA = {
    "São Paulo": {"temp": 19, "clima": "🌤️", "melhor_epoca": "Março a Maio"},
    "Rio de Janeiro": {"temp": 24, "clima": "☀️", "melhor_epoca": "Abril a Outubro"},
    "Belo Horizonte": {"temp": 21, "clima": "🌤️", "melhor_epoca": "Maio a Setembro"},
    "Brasília": {"temp": 21, "clima": "☀️", "melhor_epoca": "Abril a Agosto"},
    "Curitiba": {"temp": 16, "clima": "🌧️", "melhor_epoca": "Março a Maio"},
    "Porto Alegre": {"temp": 19, "clima": "🌤️", "melhor_epoca": "Outubro a Dezembro"},
    "Salvador": {"temp": 26, "clima": "☀️", "melhor_epoca": "Setembro a Março"},
    "Recife": {"temp": 27, "clima": "☀️", "melhor_epoca": "Agosto a Novembro"},
    "Fortaleza": {"temp": 27, "clima": "☀️", "melhor_epoca": "Julho a Dezembro"},
    "Manaus": {"temp": 27, "clima": "🌧️", "melhor_epoca": "Junho a Setembro"}
}

CIDADES_DADOS = {
    1: {"nome": "São Paulo", "lat": -23.5505, "lon": -46.6333, "x": 350, "y": 450, "pop": "12.3M", "desc": "A cidade que não pode parar", "codigo": "SP", "regiao": "Sudeste"},
    2: {"nome": "Rio de Janeiro", "lat": -22.9068, "lon": -43.1729, "x": 500, "y": 400, "pop": "6.7M", "desc": "Cidade maravilhosa", "codigo": "RJ", "regiao": "Sudeste"},
    3: {"nome": "Belo Horizonte", "lat": -19.9167, "lon": -43.9333, "x": 450, "y": 300, "pop": "2.5M", "desc": "Capital dos bares", "codigo": "BH", "regiao": "Sudeste"},
    4: {"nome": "Brasília", "lat": -15.8267, "lon": -47.9218, "x": 550, "y": 180, "pop": "3.0M", "desc": "Capital do Brasil", "codigo": "BSB", "regiao": "Centro-Oeste"},
    5: {"nome": "Curitiba", "lat": -25.4284, "lon": -49.2733, "x": 280, "y": 500, "pop": "1.9M", "desc": "Capital ecológica", "codigo": "CWB", "regiao": "Sul"},
    6: {"nome": "Porto Alegre", "lat": -30.0346, "lon": -51.2177, "x": 250, "y": 600, "pop": "1.5M", "desc": "Capital dos gaúchos", "codigo": "POA", "regiao": "Sul"},
    7: {"nome": "Salvador", "lat": -12.9777, "lon": -38.5016, "x": 520, "y": 520, "pop": "2.9M", "desc": "Capital da alegria", "codigo": "SSA", "regiao": "Nordeste"},
    8: {"nome": "Recife", "lat": -8.0476, "lon": -34.8770, "x": 600, "y": 480, "pop": "1.6M", "desc": "Capital do frevo", "codigo": "REC", "regiao": "Nordeste"},
    9: {"nome": "Fortaleza", "lat": -3.7172, "lon": -38.5434, "x": 580, "y": 280, "pop": "2.7M", "desc": "Terra do sol", "codigo": "FOR", "regiao": "Nordeste"},
    10: {"nome": "Manaus", "lat": -3.1190, "lon": -60.0217, "x": 120, "y": 100, "pop": "2.2M", "desc": "Coração da Amazônia", "codigo": "MAO", "regiao": "Norte"}
}

CONEXOES_DADOS = [
    (1, 2, 430, 45), (2, 1, 430, 45),
    (1, 3, 590, 65), (3, 1, 590, 65),
    (2, 3, 440, 50), (3, 2, 440, 50),
    (3, 4, 720, 90), (4, 3, 720, 90),
    (2, 4, 1150, 140), (4, 2, 1150, 140),
    (1, 4, 1015, 120), (4, 1, 1015, 120),
    (1, 5, 410, 48), (5, 1, 410, 48),
    (2, 5, 850, 95), (5, 2, 850, 95),
    (3, 5, 990, 110), (5, 3, 990, 110),
    (5, 6, 740, 85), (6, 5, 740, 85),
    (2, 7, 1200, 150), (7, 2, 1200, 150),
    (3, 7, 1350, 170), (7, 3, 1350, 170),
    (4, 7, 1450, 180), (7, 4, 1450, 180),
    (7, 8, 850, 95), (8, 7, 850, 95),
    (8, 9, 800, 90), (9, 8, 800, 90),
    (4, 9, 2200, 250), (9, 4, 2200, 250),
    (2, 9, 2800, 320), (9, 2, 2800, 320),
    (1, 10, 4000, 450), (10, 1, 4000, 450),
    (4, 10, 2200, 280), (10, 4, 2200, 280),
]

def criar_banco_completo():
    try:
        if os.path.exists("travel_ia.db"):
            os.remove("travel_ia.db")
        
        conn = sqlite3.connect("travel_ia.db")
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE cidades (
                id INTEGER PRIMARY KEY,
                nome TEXT, latitude REAL, longitude REAL,
                x_canvas INTEGER, y_canvas INTEGER,
                populacao TEXT, descricao TEXT, codigo TEXT, regiao TEXT
            )
        ''')
        
        for cid, dados in CIDADES_DADOS.items():
            cursor.execute('''
                INSERT INTO cidades VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (cid, dados["nome"], dados["lat"], dados["lon"], dados["x"], dados["y"],
                  dados["pop"], dados["desc"], dados["codigo"], dados["regiao"]))
        
        cursor.execute('''
            CREATE TABLE conexoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                origem_id INTEGER, destino_id INTEGER,
                distancia_km REAL, pedagio REAL
            )
        ''')
        
        for orig, dest, dist, ped in CONEXOES_DADOS:
            cursor.execute('INSERT INTO conexoes (origem_id, destino_id, distancia_km, pedagio) VALUES (?, ?, ?, ?)',
                          (orig, dest, dist, ped))
        
        cursor.execute('''
            CREATE TABLE historico (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                origem TEXT, destino TEXT, modo_transporte TEXT, algoritmo TEXT,
                caminho TEXT, distancia REAL, tempo_viagem TEXT,
                custo_combustivel REAL, custo_pedagio REAL, custo_total REAL,
                co2 REAL, nos_explorados INTEGER, tempo_calculo_ms REAL, data_hora TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE favoritos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                origem TEXT, destino TEXT, modo_transporte TEXT,
                data_adicao TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Erro ao criar banco: {e}")
        return False

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return R * c

# ==================== ALGORITMOS ====================

@dataclass
class No:
    id: int
    nome: str
    custo: float
    heuristica: float
    pai: Optional['No'] = None
    
    @property
    def f(self):
        return self.custo + self.heuristica

class IDAStar:
    def __init__(self, grafo, coords, nomes):
        self.grafo = grafo
        self.coords = coords
        self.nomes = nomes
        self.explorados = 0
        
    def h(self, a, b):
        lat1, lon1 = self.coords[a]
        lat2, lon2 = self.coords[b]
        return haversine(lat1, lon1, lat2, lon2)
    
    def buscar(self, inicio, fim):
        self.explorados = 0
        limite = self.h(inicio, fim)
        
        while True:
            no_inicial = No(inicio, self.nomes[inicio], 0, self.h(inicio, fim))
            resultado, novo_limite = self._buscar(no_inicial, fim, limite)
            
            if resultado:
                caminho = []
                atual = resultado
                while atual:
                    caminho.append(atual.id)
                    atual = atual.pai
                return list(reversed(caminho)), resultado.custo, self.explorados
            
            if novo_limite == float('inf'):
                return None, 0, self.explorados
            limite = novo_limite
    
    def _buscar(self, no, fim, limite):
        self.explorados += 1
        if no.f > limite:
            return None, no.f
        if no.id == fim:
            return no, limite
        
        proximo = float('inf')
        vizinhos = []
        
        if no.id in self.grafo:
            for vid, dist in self.grafo[no.id].items():
                if no.pai and vid == no.pai.id:
                    continue
                h_val = self.h(vid, fim)
                novo = No(vid, self.nomes[vid], no.custo + dist, h_val, no)
                vizinhos.append(novo)
        
        vizinhos.sort(key=lambda x: x.f)
        
        for v in vizinhos:
            res, novo_limite = self._buscar(v, fim, limite)
            if res:
                return res, limite
            if novo_limite < proximo:
                proximo = novo_limite
        
        return None, proximo

class Dijkstra:
    def __init__(self, grafo):
        self.grafo = grafo
        self.explorados = 0
    
    def buscar(self, inicio, fim):
        self.explorados = 0
        dist = {inicio: 0}
        prev = {}
        heap = [(0, inicio)]
        
        while heap:
            d, atual = heapq.heappop(heap)
            self.explorados += 1
            
            if atual == fim:
                caminho = []
                node = fim
                while node in prev:
                    caminho.append(node)
                    node = prev[node]
                caminho.append(inicio)
                return list(reversed(caminho)), d, self.explorados
            
            if d > dist.get(atual, float('inf')):
                continue
            
            if atual in self.grafo:
                for viz, peso in self.grafo[atual].items():
                    nova_dist = d + peso
                    if nova_dist < dist.get(viz, float('inf')):
                        dist[viz] = nova_dist
                        prev[viz] = atual
                        heapq.heappush(heap, (nova_dist, viz))
        
        return None, 0, self.explorados

class Guloso:
    def __init__(self, grafo, coords):
        self.grafo = grafo
        self.coords = coords
        self.explorados = 0
    
    def h(self, a, b):
        lat1, lon1 = self.coords[a]
        lat2, lon2 = self.coords[b]
        return haversine(lat1, lon1, lat2, lon2)
    
    def buscar(self, inicio, fim):
        self.explorados = 0
        visitados = set()
        prev = {}
        heap = [(self.h(inicio, fim), inicio, 0)]
        
        while heap:
            _, atual, custo = heapq.heappop(heap)
            self.explorados += 1
            
            if atual in visitados:
                continue
            visitados.add(atual)
            
            if atual == fim:
                caminho = []
                node = fim
                while node in prev:
                    caminho.append(node)
                    node = prev[node]
                caminho.append(inicio)
                return list(reversed(caminho)), custo, self.explorados
            
            if atual in self.grafo:
                for viz, peso in self.grafo[atual].items():
                    if viz not in visitados:
                        prev[viz] = atual
                        heapq.heappush(heap, (self.h(viz, fim), viz, custo + peso))
        
        return None, 0, self.explorados

# ==================== INTERFACE PRINCIPAL ====================

class MapaCanvas(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.zoom = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.particle_effects = []
        
        self.bind("<MouseWheel>", self.on_zoom)
        self.bind("<ButtonPress-1>", self.on_drag_start)
        self.bind("<B1-Motion>", self.on_drag_move)
    
    def on_zoom(self, event):
        factor = 1.1 if event.delta > 0 else 0.9
        self.zoom *= factor
        self.zoom = max(0.5, min(3.0, self.zoom))
        self.event_generate("<<MapaRedesenhar>>")
    
    def on_drag_start(self, event):
        self.drag_start_x = event.x
        self.drag_start_y = event.y
    
    def on_drag_move(self, event):
        dx = event.x - self.drag_start_x
        dy = event.y - self.drag_start_y
        self.offset_x += dx
        self.offset_y += dy
        self.drag_start_x = event.x
        self.drag_start_y = event.y
        self.event_generate("<<MapaRedesenhar>>")
    
    def transform(self, x, y):
        return x * self.zoom + self.offset_x, y * self.zoom + self.offset_y

class TravelGeniusApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TravelGenius IA - Sistema Inteligente de Rotas Premium")
        self.root.geometry("1500x950")
        self.root.configure(bg=CORES["bg_principal"])
        
        self.ultimo_caminho = None
        self.ultimo_resultado = None
        self.evitar_pedagio = tk.BooleanVar(value=False)
        self.animacao_ativa = False
        
        self.carregar_dados()
        self.criar_widgets()
        self.iniciar_animacoes()
    
    def carregar_dados(self):
        self.cidades = {}
        self.cidades_rev = {}
        self.coords = {}
        self.coords_canvas = {}
        self.populacoes = {}
        self.descricoes = {}
        self.codigos = {}
        self.regioes = {}
        self.grafo = {}
        self.pedagios = {}
        
        if not os.path.exists("travel_ia.db"):
            criar_banco_completo()
        
        try:
            conn = sqlite3.connect("travel_ia.db")
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, nome, latitude, longitude, x_canvas, y_canvas, populacao, descricao, codigo, regiao FROM cidades")
            for row in cursor.fetchall():
                cid, nome, lat, lon, x, y, pop, desc, cod, reg = row
                self.cidades[cid] = nome
                self.cidades_rev[nome] = cid
                self.coords[cid] = (lat, lon)
                self.coords_canvas[cid] = (x, y)
                self.populacoes[cid] = pop
                self.descricoes[cid] = desc
                self.codigos[cid] = cod
                self.regioes[cid] = reg
            
            cursor.execute("SELECT origem_id, destino_id, distancia_km, pedagio FROM conexoes")
            for orig, dest, dist, ped in cursor.fetchall():
                if orig not in self.grafo:
                    self.grafo[orig] = {}
                    self.pedagios[orig] = {}
                self.grafo[orig][dest] = dist
                self.pedagios[orig][dest] = ped
            
            conn.close()
            print(f"✅ Carregadas {len(self.cidades)} cidades")
            
        except Exception as e:
            print(f"Erro ao carregar: {e}")
            self.usar_dados_fallback()
    
    def usar_dados_fallback(self):
        for cid, dados in CIDADES_DADOS.items():
            self.cidades[cid] = dados["nome"]
            self.cidades_rev[dados["nome"]] = cid
            self.coords[cid] = (dados["lat"], dados["lon"])
            self.coords_canvas[cid] = (dados["x"], dados["y"])
            self.populacoes[cid] = dados["pop"]
            self.descricoes[cid] = dados["desc"]
            self.codigos[cid] = dados["codigo"]
            self.regioes[cid] = dados["regiao"]
        
        for orig, dest, dist, ped in CONEXOES_DADOS:
            if orig not in self.grafo:
                self.grafo[orig] = {}
                self.pedagios[orig] = {}
            self.grafo[orig][dest] = dist
            self.pedagios[orig][dest] = ped
    
    def criar_widgets(self):
        # Header com gradiente
        header = tk.Frame(self.root, bg=CORES["primaria"], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # Título e slogan
        titulo_frame = tk.Frame(header, bg=CORES["primaria"])
        titulo_frame.pack(expand=True)
        
        tk.Label(titulo_frame, text="✈️ TravelGenius IA", font=('Helvetica', 26, 'bold'),
                bg=CORES["primaria"], fg="white").pack()
        tk.Label(titulo_frame, text="Sua jornada inteligente começa aqui | IA + Algoritmos Avançados", 
                font=('Helvetica', 10), bg=CORES["primaria"], fg="#dbeafe").pack()
        
        # Container principal
        main = tk.Frame(self.root, bg=CORES["bg_principal"])
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Painel esquerdo
        left = tk.Frame(main, bg=CORES["bg_painel"], width=380)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left.pack_propagate(False)
        
        canvas = tk.Canvas(left, bg=CORES["bg_painel"], highlightthickness=0)
        scroll = ttk.Scrollbar(left, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=CORES["bg_painel"])
        
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        canvas.create_window((0, 0), window=scrollable, anchor="nw", width=360)
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        self.criar_secao_viagem(scrollable)
        self.criar_secao_transporte(scrollable)
        self.criar_secao_algoritmo(scrollable)
        self.criar_secao_preferencias(scrollable)
        self.criar_secao_curiosidades(scrollable)
        self.criar_secao_acoes(scrollable)
        
        # Painel direito
        right = tk.Frame(main, bg=CORES["bg_mapa"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Controles do mapa
        map_controls = tk.Frame(right, bg=CORES["bg_painel"], height=45)
        map_controls.pack(fill=tk.X, pady=(0, 5))
        
        tk.Label(map_controls, text="🗺️ MAPA INTERATIVO", font=('Helvetica', 13, 'bold'),
                bg=CORES["bg_painel"], fg=CORES["secundaria"]).pack(side=tk.LEFT, padx=15)
        
        tk.Label(map_controls, text="🖱️ Arraste para mover | Scroll para zoom", 
                bg=CORES["bg_painel"], fg=CORES["texto"], font=('Helvetica', 9)).pack(side=tk.RIGHT, padx=15)
        
        # Botão de reset do mapa
        reset_btn = tk.Button(map_controls, text="⟳ Resetar Mapa", command=self.resetar_mapa,
                             bg=CORES["info"], fg="white", font=('Helvetica', 9),
                             padx=10, pady=3, cursor='hand2', bd=0)
        reset_btn.pack(side=tk.RIGHT, padx=10)
        
        self.mapa = MapaCanvas(right, bg=CORES["bg_mapa"], highlightthickness=1,
                               highlightbackground=CORES["primaria"])
        self.mapa.pack(fill=tk.BOTH, expand=True)
        self.mapa.bind("<<MapaRedesenhar>>", lambda e: self.desenhar_mapa())
        
        # Frame de resultados melhorado
        result_frame = tk.Frame(right, bg=CORES["bg_painel"], height=220)
        result_frame.pack(fill=tk.X, pady=(10, 0))
        result_frame.pack_propagate(False)
        
        self.criar_resultados(result_frame)
        
        # Status bar com efeito
        status = tk.Frame(self.root, bg=CORES["primaria"], height=32)
        status.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_var = tk.StringVar(value="✨ Pronto para viajar! Selecione origem e destino")
        tk.Label(status, textvariable=self.status_var, bg=CORES["primaria"], 
                fg="white", anchor=tk.W, padx=15, font=('Helvetica', 9)).pack(fill=tk.X)
        
        self.desenhar_mapa()
    
    def criar_secao_viagem(self, parent):
        frame = tk.LabelFrame(parent, text="📍 ORIGEM E DESTINO", font=('Helvetica', 11, 'bold'),
                             bg=CORES["bg_painel"], fg=CORES["primaria"], padx=15, pady=12)
        frame.pack(fill=tk.X, padx=10, pady=(0, 12))
        
        tk.Label(frame, text="🌍 Origem:", bg=CORES["bg_painel"], fg=CORES["texto"], 
                font=('Helvetica', 10)).pack(anchor=tk.W, pady=(0, 3))
        self.origem_var = tk.StringVar()
        self.origem_combo = ttk.Combobox(frame, textvariable=self.origem_var,
                                         values=list(self.cidades.values()), state="readonly",
                                         font=('Helvetica', 10))
        self.origem_combo.pack(fill=tk.X, pady=(0, 12))
        self.origem_combo.bind('<<ComboboxSelected>>', self.mostrar_info_cidade)
        
        tk.Label(frame, text="🎯 Destino:", bg=CORES["bg_painel"], fg=CORES["texto"],
                font=('Helvetica', 10)).pack(anchor=tk.W, pady=(0, 3))
        self.destino_var = tk.StringVar()
        self.destino_combo = ttk.Combobox(frame, textvariable=self.destino_var,
                                         values=list(self.cidades.values()), state="readonly",
                                         font=('Helvetica', 10))
        self.destino_combo.pack(fill=tk.X)
        self.destino_combo.bind('<<ComboboxSelected>>', self.mostrar_info_cidade)
    
    def criar_secao_transporte(self, parent):
        frame = tk.LabelFrame(parent, text="🚗 MODO DE TRANSPORTE", font=('Helvetica', 11, 'bold'),
                             bg=CORES["bg_painel"], fg=CORES["primaria"], padx=15, pady=12)
        frame.pack(fill=tk.X, padx=10, pady=(0, 12))
        
        self.modo_var = tk.StringVar(value="Carro")
        modos_frame = tk.Frame(frame, bg=CORES["bg_painel"])
        modos_frame.pack()
        
        row, col = 0, 0
        for modo, info in MODOS_TRANSPORTE.items():
            rb = tk.Radiobutton(modos_frame, text=f"{info['icone']} {modo}",
                               variable=self.modo_var, value=modo,
                               bg=CORES["bg_painel"], fg=info['cor'],
                               selectcolor=CORES["bg_painel"], font=('Helvetica', 9))
            rb.grid(row=row, column=col, sticky=tk.W, padx=8, pady=3)
            col += 1
            if col > 2:
                col = 0
                row += 1
    
    def criar_secao_algoritmo(self, parent):
        frame = tk.LabelFrame(parent, text="🤖 ALGORITMO DE IA", font=('Helvetica', 11, 'bold'),
                             bg=CORES["bg_painel"], fg=CORES["primaria"], padx=15, pady=12)
        frame.pack(fill=tk.X, padx=10, pady=(0, 12))
        
        self.algo_var = tk.StringVar(value="IDA*")
        algo_frame = tk.Frame(frame, bg=CORES["bg_painel"])
        algo_frame.pack()
        
        algos = [("⭐ IDA* (Recomendado)", "IDA*"), ("📊 Dijkstra (Preciso)", "Dijkstra"), ("🎯 Guloso (Rápido)", "Guloso")]
        for i, (nome, valor) in enumerate(algos):
            rb = tk.Radiobutton(algo_frame, text=nome, variable=self.algo_var, value=valor,
                               bg=CORES["bg_painel"], fg=CORES["texto"], selectcolor=CORES["bg_painel"],
                               font=('Helvetica', 9))
            rb.grid(row=0, column=i, padx=10)
        
        # Descrição dos algoritmos
        desc_frame = tk.Frame(frame, bg=CORES["bg_painel"])
        desc_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(desc_frame, text="💡 IDA*: Equilíbrio perfeito entre velocidade e precisão", 
                bg=CORES["bg_painel"], fg=CORES["aviso"], font=('Helvetica', 8)).pack()
    
    def criar_secao_preferencias(self, parent):
        frame = tk.LabelFrame(parent, text="⚙️ PREFERÊNCIAS", font=('Helvetica', 11, 'bold'),
                             bg=CORES["bg_painel"], fg=CORES["primaria"], padx=15, pady=12)
        frame.pack(fill=tk.X, padx=10, pady=(0, 12))
        
        tk.Checkbutton(frame, text="🚫 Evitar pedágios (economize dinheiro)", variable=self.evitar_pedagio,
                      bg=CORES["bg_painel"], fg=CORES["texto"], selectcolor=CORES["bg_painel"],
                      font=('Helvetica', 9)).pack(anchor=tk.W, pady=3)
        
        tk.Label(frame, text="💡 Dica: Evitar pedágios pode resultar em rotas mais longas",
                bg=CORES["bg_painel"], fg=CORES["aviso"], font=('Helvetica', 8)).pack(anchor=tk.W, pady=(3, 0))
    
    def criar_secao_curiosidades(self, parent):
        frame = tk.LabelFrame(parent, text="🎲 DESCUBRA MAIS", font=('Helvetica', 11, 'bold'),
                             bg=CORES["bg_painel"], fg=CORES["primaria"], padx=15, pady=12)
        frame.pack(fill=tk.X, padx=10, pady=(0, 12))
        
        # Frase motivacional
        frases = [
            "🌍 Viajar é a única coisa que comprada que te faz mais rico!",
            "✈️ A vida é uma viagem, aproveite cada destino!",
            "🌟 Explore o desconhecido, descubra o extraordinário!",
            "🗺️ O mundo é um livro, quem não viaja lê apenas uma página!"
        ]
        
        self.frase_label = tk.Label(frame, text=random.choice(frases), 
                                   bg=CORES["bg_painel"], fg=CORES["secundaria"],
                                   font=('Helvetica', 9, 'italic'), wraplength=320)
        self.frase_label.pack(pady=5)
        
        # Botão curiosidade
        self.curiosidade_btn = tk.Button(frame, text="🔍 Ver curiosidade sobre cidade selecionada",
                                        command=self.mostrar_curiosidade,
                                        bg=CORES["info"], fg="white", font=('Helvetica', 9),
                                        padx=10, pady=5, cursor='hand2', bd=0)
        self.curiosidade_btn.pack(fill=tk.X, pady=5)
    
    def criar_secao_acoes(self, parent):
        frame = tk.Frame(parent, bg=CORES["bg_painel"])
        frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.calcular_btn = tk.Button(frame, text="🔍 CALCULAR ROTA", command=self.calcular_rota,
                                     bg=CORES["secundaria"], fg="white", font=('Helvetica', 12, 'bold'),
                                     padx=20, pady=12, cursor='hand2', bd=0, relief=tk.RAISED)
        self.calcular_btn.pack(fill=tk.X, pady=(0, 10))
        
        btn_frame = tk.Frame(frame, bg=CORES["bg_painel"])
        btn_frame.pack(fill=tk.X)
        
        self.exportar_btn = tk.Button(btn_frame, text="💾 EXPORTAR", command=self.exportar,
                                     bg=CORES["primaria"], fg="white", font=('Helvetica', 10),
                                     padx=10, pady=8, cursor='hand2', bd=0, state=tk.DISABLED)
        self.exportar_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        tk.Button(btn_frame, text="⭐ FAVORITOS", command=self.mostrar_favoritos,
                 bg=CORES["info"], fg="white", font=('Helvetica', 10),
                 padx=10, pady=8, cursor='hand2', bd=0).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        tk.Button(btn_frame, text="📜 HISTÓRICO", command=self.mostrar_historico,
                 bg=CORES["primaria"], fg="white", font=('Helvetica', 10),
                 padx=10, pady=8, cursor='hand2', bd=0).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Botão salvar favorito
        self.salvar_fav_btn = tk.Button(frame, text="❤️ SALVAR ROTA COMO FAVORITA", command=self.salvar_favorito,
                                       bg=CORES["destaque"], fg="white", font=('Helvetica', 10),
                                       padx=10, pady=8, cursor='hand2', bd=0, state=tk.DISABLED)
        self.salvar_fav_btn.pack(fill=tk.X, pady=(10, 0))
    
    def criar_resultados(self, parent):
        # Título
        tk.Label(parent, text="📊 RESULTADOS DA VIAGEM", font=('Helvetica', 13, 'bold'),
                bg=CORES["bg_painel"], fg=CORES["secundaria"]).pack(pady=(10, 10))
        
        # Grid de resultados
        labels = [
            ("🛤️ ROTA:", "rota"),
            ("📏 DISTÂNCIA:", "dist"),
            ("⏱️ TEMPO VIAGEM:", "tempo"),
            ("💰 COMBUSTÍVEL:", "comb"),
            ("🛣️ PEDÁGIOS:", "ped"),
            ("💵 CUSTO TOTAL:", "total"),
            ("🌱 EMISSÃO CO2:", "co2"),
            ("⚡ DESEMPENHO:", "perf")
        ]
        
        for i, (text, key) in enumerate(labels):
            row = i // 2
            col = (i % 2) * 2
            
            bg_cor = CORES["bg_painel"] if row % 2 == 0 else "#1a2234"
            
            tk.Label(parent, text=text, font=('Helvetica', 9, 'bold'),
                    bg=bg_cor, fg=CORES["primaria"]).grid(row=row, column=col, sticky=tk.W, padx=15, pady=6)
            
            setattr(self, f"{key}_label", tk.Label(parent, text="---", bg=bg_cor, 
                                                   fg=CORES["texto_claro"], font=('Helvetica', 9)))
            getattr(self, f"{key}_label").grid(row=row, column=col+1, sticky=tk.W, padx=15, pady=6)
        
        # Dica do dia
        self.dica_label = tk.Label(parent, text="💡 Dica: Utilize o IDA* para o melhor equilíbrio entre velocidade e precisão!",
                                   bg=CORES["bg_painel"], fg=CORES["aviso"], font=('Helvetica', 8, 'italic'))
        self.dica_label.grid(row=4, column=0, columnspan=4, sticky=tk.W, padx=15, pady=10)
    
    def mostrar_info_cidade(self, event=None):
        cidade = self.origem_var.get() or self.destino_var.get()
        if cidade and cidade in CLIMA:
            clima_info = CLIMA[cidade]
            self.status_var.set(f"🌍 {cidade}: {clima_info['clima']} {clima_info['temp']}°C em média | Melhor época: {clima_info['melhor_epoca']}")
    
    def mostrar_curiosidade(self):
        cidade = self.origem_var.get() or self.destino_var.get()
        if cidade and cidade in CURIOSIDADES:
            curiosidade = random.choice(CURIOSIDADES[cidade])
            messagebox.showinfo(f"✨ Curiosidade sobre {cidade}", curiosidade)
        else:
            messagebox.showinfo("ℹ️ Curiosidade", "Selecione uma cidade para ver curiosidades interessantes!")
    
    def resetar_mapa(self):
        if hasattr(self, 'mapa'):
            self.mapa.zoom = 1.0
            self.mapa.offset_x = 0
            self.mapa.offset_y = 0
            self.desenhar_mapa()
            self.status_var.set("🗺️ Mapa resetado para a visualização padrão!")
    
    def iniciar_animacoes(self):
        def animar_frases():
            frases = [
                "🌍 Viajar é a única coisa que comprada que te faz mais rico!",
                "✈️ A vida é uma viagem, aproveite cada destino!",
                "🌟 Explore o desconhecido, descubra o extraordinário!",
                "🗺️ O mundo é um livro, quem não viaja lê apenas uma página!",
                "🏔️ As melhores histórias são escritas nas estradas!",
                "🌅 Cada destino tem uma história para contar!",
                "🎒 Viajar é investir em memórias, não em coisas!",
                "✨ A aventura começa quando você sai da sua zona de conforto!"
            ]
            idx = 0
            while True:
                time.sleep(15)
                if hasattr(self, 'frase_label'):
                    self.frase_label.config(text=frases[idx % len(frases)])
                    idx += 1
        
        thread = threading.Thread(target=animar_frases, daemon=True)
        thread.start()
    
    def desenhar_mapa(self):
        if not hasattr(self, 'mapa'):
            return
            
        self.mapa.delete("all")
        
        if not self.coords_canvas:
            self.mapa.create_text(400, 300, text="Carregando mapa...", fill=CORES["texto"])
            return
        
        width = self.mapa.winfo_width()
        height = self.mapa.winfo_height()
        
        if width <= 1:
            width = 800
            height = 500
        
        # Desenha fundo com grid
        for i in range(0, width, 50):
            self.mapa.create_line(i, 0, i, height, fill="#1a1f2e", width=0.5)
        for i in range(0, height, 50):
            self.mapa.create_line(0, i, width, i, fill="#1a1f2e", width=0.5)
        
        # Desenha conexões
        desenhadas = set()
        for orig, viz in self.grafo.items():
            for dest, dist in viz.items():
                if (orig, dest) not in desenhadas and orig in self.coords_canvas and dest in self.coords_canvas:
                    x1, y1 = self.coords_canvas[orig]
                    x2, y2 = self.coords_canvas[dest]
                    nx1, ny1 = self.mapa.transform(x1, y1)
                    nx2, ny2 = self.mapa.transform(x2, y2)
                    
                    tem_pedagio = self.pedagios.get(orig, {}).get(dest, 0) > 0
                    cor = "#f59e0b" if tem_pedagio else "#475569"
                    largura = 3 if tem_pedagio else 2
                    
                    self.mapa.create_line(nx1, ny1, nx2, ny2, fill=cor, width=largura)
                    
                    mx, my = (nx1 + nx2)/2, (ny1 + ny2)/2
                    self.mapa.create_text(mx, my-8, text=f"{dist:.0f}km", 
                                         fill=CORES["primaria"], font=('Helvetica', 7))
                    
                    if tem_pedagio:
                        self.mapa.create_text(mx, my+5, text=f"R${self.pedagios[orig][dest]:.0f}", 
                                             fill="#f59e0b", font=('Helvetica', 6))
                    
                    desenhadas.add((orig, dest))
        
        # Desenha caminho com efeito
        if hasattr(self, 'ultimo_caminho') and self.ultimo_caminho:
            for i in range(len(self.ultimo_caminho)-1):
                orig = self.ultimo_caminho[i]
                dest = self.ultimo_caminho[i+1]
                if orig in self.coords_canvas and dest in self.coords_canvas:
                    x1, y1 = self.coords_canvas[orig]
                    x2, y2 = self.coords_canvas[dest]
                    nx1, ny1 = self.mapa.transform(x1, y1)
                    nx2, ny2 = self.mapa.transform(x2, y2)
                    
                    # Efeito de glow
                    for offset in range(3):
                        self.mapa.create_line(nx1+offset, ny1+offset, nx2+offset, ny2+offset, 
                                             fill=CORES["secundaria"], width=7-offset*2, 
                                             capstyle=tk.ROUND, stipple="gray50" if offset>0 else "")
                    self.mapa.create_line(nx1, ny1, nx2, ny2, fill=CORES["secundaria"], width=5, capstyle=tk.ROUND)
        
        # Desenha cidades
        for cid, nome in self.cidades.items():
            x, y = self.coords_canvas[cid]
            nx, ny = self.mapa.transform(x, y)
            
            tem_caminho = hasattr(self, 'ultimo_caminho') and self.ultimo_caminho
            if tem_caminho and cid in self.ultimo_caminho:
                if cid == self.ultimo_caminho[0]:
                    cor = "#10b981"
                    simbolo = "🚩"
                    raio = 20
                elif cid == self.ultimo_caminho[-1]:
                    cor = "#ef4444"
                    simbolo = "🏁"
                    raio = 20
                else:
                    cor = "#3b82f6"
                    simbolo = "●"
                    raio = 14
            else:
                cor = "#6b7280"
                simbolo = "●"
                raio = 12
            
            # Efeito de brilho
            self.mapa.create_oval(nx-raio-2, ny-raio-2, nx+raio+2, ny+raio+2, 
                                 fill=cor, outline="", stipple="gray25")
            self.mapa.create_oval(nx-raio, ny-raio, nx+raio, ny+raio, 
                                 fill=cor, outline="white", width=2)
            
            self.mapa.create_text(nx, ny-raio-5, text=nome, fill="white",
                                 font=('Helvetica', 9, 'bold'))
            
            self.mapa.create_text(nx, ny+raio+5, text=self.codigos.get(cid, ""),
                                 fill=CORES["texto"], font=('Helvetica', 7))
            
            if simbolo != "●":
                self.mapa.create_text(nx, ny, text=simbolo, font=('Helvetica', raio), fill="white")
        
        self.desenhar_legenda()
    
    def desenhar_legenda(self):
        width = self.mapa.winfo_width()
        height = self.mapa.winfo_height()
        
        if width <= 1:
            return
        
        leg_x, leg_y = width - 195, height - 145
        self.mapa.create_rectangle(leg_x-5, leg_y-5, width-10, height-10,
                                   fill=CORES["bg_painel"], outline=CORES["primaria"], width=1)
        
        y = leg_y
        self.mapa.create_text(leg_x, y, text="📖 LEGENDA", fill=CORES["secundaria"],
                             font=('Helvetica', 9, 'bold'), anchor=tk.W)
        y += 20
        
        self.mapa.create_oval(leg_x, y-6, leg_x+12, y+6, fill="#10b981", outline="white", width=1)
        self.mapa.create_text(leg_x+20, y, text="Origem", fill=CORES["texto_claro"],
                             font=('Helvetica', 8), anchor=tk.W)
        y += 18
        
        self.mapa.create_oval(leg_x, y-6, leg_x+12, y+6, fill="#ef4444", outline="white", width=1)
        self.mapa.create_text(leg_x+20, y, text="Destino", fill=CORES["texto_claro"],
                             font=('Helvetica', 8), anchor=tk.W)
        y += 18
        
        self.mapa.create_oval(leg_x, y-6, leg_x+12, y+6, fill="#3b82f6", outline="white", width=1)
        self.mapa.create_text(leg_x+20, y, text="Parada", fill=CORES["texto_claro"],
                             font=('Helvetica', 8), anchor=tk.W)
        y += 18
        
        self.mapa.create_oval(leg_x, y-6, leg_x+12, y+6, fill="#6b7280", outline="white", width=1)
        self.mapa.create_text(leg_x+20, y, text="Não visitada", fill=CORES["texto_claro"],
                             font=('Helvetica', 8), anchor=tk.W)
        y += 18
        
        self.mapa.create_line(leg_x, y, leg_x+15, y, fill="#f59e0b", width=3)
        self.mapa.create_text(leg_x+20, y, text="Com pedágio", fill=CORES["texto_claro"],
                             font=('Helvetica', 8), anchor=tk.W)
        y += 18
        
        self.mapa.create_line(leg_x, y, leg_x+15, y, fill="#475569", width=2)
        self.mapa.create_text(leg_x+20, y, text="Sem pedágio", fill=CORES["texto_claro"],
                             font=('Helvetica', 8), anchor=tk.W)
    
    def formatar_tempo(self, horas):
        if horas < 0.1:
            minutos = int(horas * 60)
            return f"{minutos} minutos"
        elif horas < 1:
            minutos = int(horas * 60)
            return f"{minutos} minutos"
        else:
            h = int(horas)
            m = int((horas - h) * 60)
            if m > 0:
                return f"{h}h {m}min"
            else:
                return f"{h} horas"
    
    def calcular_rota(self):
        origem = self.origem_var.get()
        destino = self.destino_var.get()
        
        if not origem or not destino:
            messagebox.showwarning("Atenção", "Selecione origem e destino!")
            return
        
        if origem == destino:
            messagebox.showwarning("Atenção", "Origem e destino não podem ser iguais!")
            return
        
        oid = self.cidades_rev[origem]
        did = self.cidades_rev[destino]
        
        self.status_var.set("🔄 Calculando rota com IA...")
        self.calcular_btn.config(state=tk.DISABLED, bg="#666666")
        
        def executar():
            algo = self.algo_var.get()
            modo = self.modo_var.get()
            info = MODOS_TRANSPORTE[modo]
            evitar = self.evitar_pedagio.get()
            
            inicio = time.time()
            
            if algo == "IDA*":
                buscador = IDAStar(self.grafo, self.coords, self.cidades)
                caminho, _, nos = buscador.buscar(oid, did)
            elif algo == "Dijkstra":
                buscador = Dijkstra(self.grafo)
                caminho, _, nos = buscador.buscar(oid, did)
            else:
                buscador = Guloso(self.grafo, self.coords)
                caminho, _, nos = buscador.buscar(oid, did)
            
            tempo_calc = (time.time() - inicio) * 1000
            
            if caminho:
                distancia_total = 0
                pedagio_total = 0
                
                for i in range(len(caminho)-1):
                    orig_atual = caminho[i]
                    dest_atual = caminho[i+1]
                    if orig_atual in self.grafo and dest_atual in self.grafo[orig_atual]:
                        distancia_total += self.grafo[orig_atual][dest_atual]
                        if not info["pedagio_free"] and not evitar:
                            pedagio_total += self.pedagios.get(orig_atual, {}).get(dest_atual, 0)
                
                horas_viagem = distancia_total / info['velocidade']
                tempo_formatado = self.formatar_tempo(horas_viagem)
                
                custo_combustivel = distancia_total * info['custo_km']
                custo_total = custo_combustivel + pedagio_total
                co2_total = distancia_total * info['co2_km']
                
                self.root.after(0, lambda: self.mostrar_resultado(
                    caminho, distancia_total, tempo_formatado, custo_combustivel,
                    pedagio_total, custo_total, co2_total, nos, tempo_calc, origem, destino, modo, algo
                ))
            else:
                self.root.after(0, self.mostrar_erro)
        
        threading.Thread(target=executar, daemon=True).start()
    
    def mostrar_resultado(self, caminho, dist, tempo, comb, ped, total, co2, nos, tempo_calc, origem, destino, modo, algo):
        self.calcular_btn.config(state=tk.NORMAL, bg=CORES["secundaria"])
        self.exportar_btn.config(state=tk.NORMAL)
        self.salvar_fav_btn.config(state=tk.NORMAL)
        
        nomes = [self.cidades[c] for c in caminho]
        rota_str = " → ".join(nomes)
        
        self.ultimo_caminho = caminho
        self.ultimo_resultado = (rota_str, dist, tempo, comb, ped, total, co2, nos, tempo_calc, origem, destino, modo, algo)
        
        self.rota_label.config(text=rota_str[:45] + ("..." if len(rota_str) > 45 else ""))
        self.dist_label.config(text=f"{dist:.1f} km")
        self.tempo_label.config(text=tempo)
        self.comb_label.config(text=f"R$ {comb:.2f}")
        self.ped_label.config(text=f"R$ {ped:.2f}")
        self.total_label.config(text=f"R$ {total:.2f}")
        self.co2_label.config(text=f"{co2:.1f} kg")
        
        qtd_pedagios = sum(1 for i in range(len(caminho)-1) 
                          if self.pedagios.get(caminho[i], {}).get(caminho[i+1], 0) > 0)
        
        self.perf_label.config(text=f"⚡ {tempo_calc:.1f}ms | {nos} nós | {algo}" +
                              (f" | {qtd_pedagios} pedágios" if ped > 0 else ""))
        
        # Sugestão de economia
        if ped > 100:
            self.dica_label.config(text=f"💡 Dica: Você pagaria R$ {ped:.2f} em pedágios. Use a opção 'Evitar pedágios' para economizar!", 
                                   fg=CORES["aviso"])
        else:
            self.dica_label.config(text="💡 Dica: Utilize o IDA* para o melhor equilíbrio entre velocidade e precisão!", 
                                   fg=CORES["aviso"])
        
        self.status_var.set(f"✅ {origem} → {destino}: {dist:.1f} km, {tempo} | Emissão: {co2:.1f}kg CO2")
        self.desenhar_mapa()
        
        self.salvar_historico(origem, destino, modo, algo, rota_str, dist, tempo, comb, ped, total, co2, nos, tempo_calc)
    
    def mostrar_erro(self):
        self.calcular_btn.config(state=tk.NORMAL, bg=CORES["secundaria"])
        self.status_var.set("❌ Rota não encontrada")
        messagebox.showerror("Erro", "Não foi possível encontrar uma rota!")
    
    def salvar_favorito(self):
        if not self.ultimo_resultado:
            messagebox.showwarning("Atenção", "Calcule uma rota primeiro!")
            return
        
        origem = self.origem_var.get()
        destino = self.destino_var.get()
        modo = self.modo_var.get()
        
        try:
            conn = sqlite3.connect("travel_ia.db")
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO favoritos (origem, destino, modo_transporte, data_adicao)
                VALUES (?, ?, ?, ?)
            ''', (origem, destino, modo, datetime.now().strftime("%d/%m/%Y %H:%M:%S")))
            conn.commit()
            conn.close()
            messagebox.showinfo("Sucesso", f"❤️ Rota {origem} → {destino} salva nos favoritos!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {e}")
    
    def salvar_historico(self, origem, destino, modo, algo, rota, dist, tempo, comb, ped, total, co2, nos, tempo_calc):
        try:
            conn = sqlite3.connect("travel_ia.db")
            cursor = conn.cursor()
            cursor.execute('''INSERT INTO historico 
                           (origem, destino, modo_transporte, algoritmo, caminho, distancia, tempo_viagem,
                            custo_combustivel, custo_pedagio, custo_total, co2, nos_explorados, tempo_calculo_ms, data_hora)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                           (origem, destino, modo, algo, rota, dist, tempo, comb, ped, total, co2, nos, tempo_calc,
                            datetime.now().strftime("%d/%m/%Y %H:%M:%S")))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Erro ao salvar: {e}")
    
    def mostrar_favoritos(self):
        try:
            conn = sqlite3.connect("travel_ia.db")
            cursor = conn.cursor()
            cursor.execute("SELECT origem, destino, modo_transporte, data_adicao FROM favoritos ORDER BY id DESC")
            dados = cursor.fetchall()
            conn.close()
            
            if not dados:
                messagebox.showinfo("Favoritos", "Nenhuma rota favorita salva ainda!")
                return
            
            win = tk.Toplevel(self.root)
            win.title("⭐ Rotas Favoritas")
            win.geometry("600x400")
            win.configure(bg=CORES["bg_principal"])
            
            tk.Label(win, text="⭐ MINHAS ROTAS FAVORITAS", font=('Helvetica', 14, 'bold'),
                    bg=CORES["bg_principal"], fg=CORES["secundaria"]).pack(pady=15)
            
            cols = ("Origem", "Destino", "Transporte", "Adicionado em")
            tree = ttk.Treeview(win, columns=cols, show="headings", height=15)
            
            for col in cols:
                tree.heading(col, text=col)
                tree.column(col, width=130)
            
            for item in dados:
                tree.insert("", tk.END, values=item)
            
            tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            def carregar_favorito():
                selecionado = tree.selection()
                if selecionado:
                    item = tree.item(selecionado[0])['values']
                    self.origem_var.set(item[0])
                    self.destino_var.set(item[1])
                    self.modo_var.set(item[2])
                    win.destroy()
                    messagebox.showinfo("Sucesso", f"Rota {item[0]} → {item[1]} carregada!")
            
            btn_frame = tk.Frame(win, bg=CORES["bg_principal"])
            btn_frame.pack(pady=10)
            
            tk.Button(btn_frame, text="📌 Carregar Rota", command=carregar_favorito,
                     bg=CORES["secundaria"], fg="white", font=('Helvetica', 10),
                     padx=20, pady=5, cursor='hand2', bd=0).pack(side=tk.LEFT, padx=10)
            
            tk.Button(btn_frame, text="Fechar", command=win.destroy,
                     bg=CORES["primaria"], fg="white", font=('Helvetica', 10),
                     padx=20, pady=5, cursor='hand2', bd=0).pack(side=tk.LEFT, padx=10)
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro: {e}")
    
    def exportar(self):
        if not self.ultimo_resultado:
            return
        
        rota, dist, tempo, comb, ped, total, co2, nos, tempo_calc, origem, destino, modo, algo = self.ultimo_resultado
        
        texto = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                         TRAVELGENIUS IA - RELATÓRIO PREMIUM                   ║
╚══════════════════════════════════════════════════════════════════════════════╝

📅 DATA: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
📍 ORIGEM: {origem}
🎯 DESTINO: {destino}
🚗 MODO: {modo}
🤖 ALGORITMO: {algo}
🌱 PREOCUPAÇÃO AMBIENTAL: {"Sim" if self.evitar_pedagio.get() else "Não"}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🛤️ ROTA COMPLETA:
   {rota}

📊 RESUMO DA VIAGEM:
   ┌─────────────────────────────────────────────────────────────────┐
   │  • Distância total:      {dist:>8.1f} km                                    │
   │  • Tempo estimado:       {tempo:>20}                      │
   │  • Custo combustível:    R$ {comb:>8.2f}                                   │
   │  • Custo pedágios:       R$ {ped:>8.2f}                                   │
   │  • Custo TOTAL:          R$ {total:>8.2f}                                   │
   │  • Emissão de CO₂:       {co2:>8.1f} kg                                    │
   └─────────────────────────────────────────────────────────────────┘

⚡ DESEMPENHO DO ALGORITMO:
   • Nós explorados: {nos}
   • Tempo de cálculo: {tempo_calc:.2f} ms

🌍 INFORMAÇÕES ADICIONAIS:
   • Clima em {origem}: {CLIMA.get(origem, {}).get('clima', 'N/A')} {CLIMA.get(origem, {}).get('temp', 'N/A')}°C
   • Clima em {destino}: {CLIMA.get(destino, {}).get('clima', 'N/A')} {CLIMA.get(destino, {}).get('temp', 'N/A')}°C
   • Melhor época para visitar {destino}: {CLIMA.get(destino, {}).get('melhor_epoca', 'N/A')}

💡 CURIOSIDADE:
   {random.choice(CURIOSIDADES.get(destino, ["Viajar é a melhor forma de aprender!"]))}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TravelGenius IA - Sua jornada inteligente começa aqui!
"""
        arquivo = filedialog.asksaveasfilename(defaultextension=".txt", 
                                                filetypes=[("Arquivo texto", "*.txt"), ("Todos os arquivos", "*.*")])
        if arquivo:
            with open(arquivo, 'w', encoding='utf-8') as f:
                f.write(texto)
            messagebox.showinfo("Sucesso", "📄 Relatório exportado com sucesso!")
    
    def mostrar_historico(self):
        try:
            conn = sqlite3.connect("travel_ia.db")
            cursor = conn.cursor()
            cursor.execute("SELECT data_hora, origem, destino, modo_transporte, distancia, tempo_viagem, custo_total, co2 FROM historico ORDER BY id DESC LIMIT 15")
            dados = cursor.fetchall()
            conn.close()
            
            if not dados:
                messagebox.showinfo("Histórico", "Nenhuma viagem registrada ainda!")
                return
            
            win = tk.Toplevel(self.root)
            win.title("📜 Histórico de Viagens")
            win.geometry("950x450")
            win.configure(bg=CORES["bg_principal"])
            
            tk.Label(win, text="📜 HISTÓRICO DE VIAGENS", font=('Helvetica', 14, 'bold'),
                    bg=CORES["bg_principal"], fg=CORES["secundaria"]).pack(pady=15)
            
            cols = ("Data", "Origem", "Destino", "Modo", "Distância", "Tempo", "Custo", "CO₂")
            tree = ttk.Treeview(win, columns=cols, show="headings", height=15)
            
            larguras = {"Data": 130, "Origem": 100, "Destino": 100, "Modo": 80, 
                       "Distância": 80, "Tempo": 100, "Custo": 90, "CO₂": 70}
            
            for col in cols:
                tree.heading(col, text=col)
                tree.column(col, width=larguras.get(col, 100), anchor=tk.CENTER)
            
            for item in dados:
                tree.insert("", tk.END, values=item)
            
            tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            tk.Button(win, text="Fechar", command=win.destroy,
                     bg=CORES["primaria"], fg="white", font=('Helvetica', 10),
                     padx=30, pady=8, cursor='hand2', bd=0).pack(pady=15)
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro: {e}")

# ==================== MAIN ====================

if __name__ == "__main__":
    print("="*60)
    print("🚀 TravelGenius IA - Premium")
    print("Sistema Inteligente de Rotas com IA")
    print("Recursos: IDA*, Mapas Interativos, Pedágios, CO2, Favoritos +")
    print("="*60)
    
    root = tk.Tk()
    app = TravelGeniusApp(root)
    root.mainloop()
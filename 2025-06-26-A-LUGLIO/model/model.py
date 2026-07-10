import networkx as nx
from networkx import Graph

from database.DAO import DAO
from model.Circuit import Piazzamento


class Model:
    def __init__(self):
        self._graph = nx.Graph()
        self._nodes = []
        self._idMap = {}

        # Variabili per salvare il risultato del Punto 2
        self._best_championship = []
        self._max_imprevedibilita = -1.0

        # Salvo la componente più grande calcolata nel punto 1
        self._componente_maggiore = []



    def getYears(self):
        return DAO.getAllYears()

    def buildGraph(self, year1, year2):
        self._graph.clear()

        # 1. Aggiungo TUTTI i circuiti come nodi
        self._nodes = DAO.getAllNodes()
        self._graph.add_nodes_from(self._nodes)

        # 2. Popolo il dizionario 'risultati' per ogni nodo
        for c in self._nodes:
            c.risultati.clear()  # Pulisco per sicurezza

            #Eseguiamo la query. Se NON ci sono gare, raw_data sarà una lista vuota: []
            raw_data = DAO.getPiazzamenti(c.circuitId, year1, year2)
            ## raw_data è una lista di dizionari tipo:
            # [{'year': 2020, 'driverId': 1, 'position': 1}, {'year': 2020, ...}, {'year': 2021, ...}]
            for row in raw_data:
                y = row['year']
                if y not in c.risultati:
                    c.risultati[y] = []
                # Aggiungo l'oggetto Piazzamento
                c.risultati[y].append(Piazzamento(row['driverId'], row['position']))

        for i in range(len(self._nodes)):
            for j in range(i + 1, len(self._nodes)):

                # Estraggo i due nodi da confrontare
                u = self._nodes[i]
                v = self._nodes[j]

                # REGOLE PER L'ARCO
                # Entrambi devono avere il dizionario pieno (hanno ospitato gare)
                if len(u.risultati) > 0 and len(v.risultati) > 0:

                    peso_u = 0
                    for lista_piazz in u.risultati.values():
                        for p in lista_piazz:
                            if p.position is not None:  #predno solo chi ha tagliato il traguardo
                                peso_u += 1

                    peso_v = 0
                    for lista_piazz in v.risultati.values():
                        for p in lista_piazz:
                            if p.position is not None:  #predno solo chi ha tagliato il traguardo
                                peso_v += 1


                    # 3. Peso totale dell'arco
                    peso_totale = peso_u + peso_v

                    # 4. Aggiungo l'arco al grafo
                    self._graph.add_edge(u, v, weight=peso_totale)


    def getNumNodes(self):
        return len(self._nodes)

    def getNumEdges(self):
        return len(self._graph.edges)

    def getCompConnesse(self):
        if not self._graph or len(self._graph.nodes) == 0:
            return []

            # 1. Trovo tutte le componenti connesse
            # nx.connected_components restituisce una lista di SET (insiemi) di nodi.
        componenti = list(nx.connected_components(self._graph))

        # 2. Trovo la componente più grande
        # La funzione max() con 'key=len' trova automaticamente il SET con più elementi
        self._componente_maggiore = max(componenti, key=len)

        risultato = []

        # 3. Itero SOLO sui nodi che appartengono a questa componente maggiore
        for n in self._componente_maggiore:

            # self._graph[n] mi restituisce tutti i nodi collegati a 'n'
            # e i relativi attributi dell'arco (come il weight)
            vicini = self._graph[n]

            if len(vicini) > 0:
                # Estraggo i pesi di tutti gli archi attaccati a 'n'
                # (vicini.values() restituisce i dizionari degli attributi, es: {'weight': 40})
                pesi_incidenti = []
                for attributi_arco in vicini.values():
                    pesi_incidenti.append(attributi_arco['weight'])

                # Trovo il peso massimo
                max_peso = max(pesi_incidenti)
            else:
                # Se è un nodo isolato (non dovrebbe succedere qui, ma per sicurezza)
                max_peso = 0

            # Salvo in una lista una TUPLA con (oggetto_circuito, peso_massimo)
            risultato.append((n, max_peso))

        # 4. Ordino la lista in senso decrescente in base al peso (il secondo elemento della tupla)
        # x[1] indica a Python di guardare il max_peso per fare l'ordinamento
        risultato.sort(key=lambda x: x[1], reverse=True)

        return risultato


    #PUNTO 2
    def _calcola_indice_I(self, circuito):
        """Metodo di supporto per calcolare l'imprevedibilità di un singolo circuito"""
        nPtot = 0
        nP = 0

        # Ciclo su tutte le liste di piloti (tutte le edizioni)
        for lista_piloti in circuito.risultati.values():
            nPtot += len(lista_piloti)  # Tutti gli iscritti (anche i ritirati)

            for pilota in lista_piloti:
                if pilota.position is not None:  # Solo chi ha tagliato il traguardo
                    nP += 1

        if nPtot == 0:
            return 0  # Prevenzione divisione per zero

        return 1 - (nP / nPtot)

    def get_dream_championship(self, K, M):
        # 1. Recupero la componente connessa maggiore dal grafo
        components = list(nx.connected_components(self._graph))
        if not components:
            return None, 0
        comp_maggiore = max(components, key=len)

        # 2. Filtro i circuiti validi e mi calcolo l'Indice I in anticipo
        # (Calcolarlo prima velocizza la ricorsione in modo pazzesco)
        self._circuiti_validi = []
        self._indici = {}  # Dizionario per salvare l'indice I di ogni circuito

        for n in comp_maggiore:
            # "nei quali si è corso almeno M volte": vuol dire che il dizionario ha almeno M chiavi (anni)
            if len(n.risultati) >= M:
                self._circuiti_validi.append(n)
                self._indici[n] = self._calcola_indice_I(n)

        # Controllo se ci sono abbastanza circuiti per fare un campionato di K gare
        if len(self._circuiti_validi) < K:
            return None, 0

        # 3. Inizializzo le variabili per la ricorsione e la faccio partire
        self._best_subset = []
        self._best_score = -1.0

        self._ricorsione(parziale=[], start_index=0, K=K)

        return self._best_subset, self._best_score

    def _ricorsione(self, parziale, start_index, K):
        """Funzione ricorsiva per trovare la combinazione migliore"""

        # CASO BASE: Ho scelto esattamente K gare
        if len(parziale) == K:
            # Calcolo la somma degli indici di questa combinazione
            score_corrente = 0
            for circuito in parziale:
                score_corrente += self._indici[circuito]

            # Se è il record assoluto, lo salvo!
            if score_corrente > self._best_score:
                self._best_score = score_corrente
                self._best_subset = list(parziale)  # IMPORTANTE: fare una copia della lista
            return

        # OTTIMIZZAZIONE: Se non mi rimangono abbastanza circuiti da esplorare per arrivare a K, mi fermo
        if len(parziale) + (len(self._circuiti_validi) - start_index) < K:
            return

        # CICLO RICORSIVO (Generazione delle combinazioni)
        for i in range(start_index, len(self._circuiti_validi)):
            nodo_scelto = self._circuiti_validi[i]

            # 1. Aggiungo
            parziale.append(nodo_scelto)

            # 2. Esploro (nota l'indice i+1 per evitare doppioni come AB e BA)
            self._ricorsione(parziale, i + 1, K)

            # 3. Faccio Backtracking (Tolgo)
            parziale.pop()
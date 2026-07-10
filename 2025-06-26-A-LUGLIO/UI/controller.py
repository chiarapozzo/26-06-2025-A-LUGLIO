import flet as ft


class Controller:
    def __init__(self, view, model):
        # the view, with the graphical elements of the UI
        self._view = view
        # the model, which implements the logic of the program and holds the data
        self._model = model

    def fillDDYears(self):
        years = self._model.getYears()
        for y in years:
            self._view._ddYear1.options.append(ft.dropdown.Option(y))
            self._view._ddYear2.options.append(ft.dropdown.Option(y))
        self._view._page.update()

    def handleBuildGraph(self, e):

        year1 = self._view._ddYear1.value
        year2 = self._view._ddYear2.value
        if year1 is None or year2 is None:
            self._view.create_alert("Selezionare entrambi gli anni")
            return

        if int(year1) > int(year2):
            self._view.create_alert("Year1 deve essere minore di Year2")
            return

        self._model.buildGraph(year1, year2)
        self._view._txt_result.controls.clear()
        self._view._txt_result.controls.append(ft.Text("Grafo correttamente creato: "))
        self._view._txt_result.controls.append(ft.Text(f"Numero di nodi: {self._model.getNumNodes()}"))
        self._view._txt_result.controls.append(ft.Text(f"Numero di archi: {self._model.getNumEdges()}"))
        self._view._page.update()




    def handlePrintDetails(self, e):

        nodi_ordinati = self._model.getCompConnesse()

        if len(nodi_ordinati) == 0:
            self._view.create_alert("Devi prima creare il grafo!")
            return

        self._view._txt_result.controls.clear()


        self._view._txt_result.controls.append(
            ft.Text(f"Stampa dettagli:")
        )


        for nodo, peso_max in nodi_ordinati:
            # Assicurati che l'oggetto nodo (Circuit) abbia l'attributo 'name'
            testo = f"Circuito: {nodo.name} - Peso massimo incidente: {peso_max}"
            self._view._txt_result.controls.append(ft.Text(testo))

        self._view._page.update()

    def handleCercaDreamChampionship(self, e):
        # 1. Controllo se il grafo esiste
        if not self._model._graph or len(self._model._graph.nodes) == 0:
            self._view.create_alert("Crea prima il grafo!")
            return

        # 2. Lettura e conversione parametri
        try:
            # Presumo tu abbia due caselle di testo chiamate txt_K e txt_M
            K = int(self._view._txtInSoglia.value)
            M = int(self._view._txtInNumDiEdizioni.value)
        except ValueError:
            self._view.create_alert("Inserire valori interi validi per Soglia e Edizioni!")
            return

        # 3. Chiamo il model
        best_subset, max_score = self._model.get_dream_championship(K, M)

        # 4. Stampo i risultati
        self._view._txt_result.controls.clear()

        if best_subset is None:
            self._view._txt_result.controls.append(ft.Text(f"Non ci sono abbastanza circuiti validi per K={K} e M={M}"))
        else:
            self._view._txt_result.controls.append(
                ft.Text(f"--- DREAM CHAMPIONSHIP (Indice Tot: {max_score:.4f}) ---", weight="bold"))

            # Stampo i circuiti vincitori
            for circuito in best_subset:
                # Stampo il nome e, se vuoi, l'indice di quel singolo circuito
                indice_singolo = self._model._indici[circuito]
                self._view._txt_result.controls.append(
                    ft.Text(f"{circuito.name} - Indice I: {indice_singolo:.4f}")
                )

        self._view._page.update()



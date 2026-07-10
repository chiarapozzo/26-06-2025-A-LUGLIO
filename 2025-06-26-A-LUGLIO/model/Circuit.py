from dataclasses import dataclass, field


@dataclass
class Piazzamento:
    driverId: int
    position: int

@dataclass
class Circuit:
    circuitId: int
    circuitRef: str
    name: str
    location: str
    country: str
    lat:float
    lng: float
    alt:int
    url: str
    # field(init=False) dice al costruttore di non aspettarsi questo parametro
    # quando fai Circuit(**row) dal database.
    # default_factory=dict crea un dizionario vuoto in automatico.
    risultati: dict = field(default_factory=dict, init=False)

    def __hash__(self):
        return hash(self.circuitId)
    def __eq__(self, other):
        return self.circuitId == other.circuitId
    def __str__(self):
        return str(self.name)
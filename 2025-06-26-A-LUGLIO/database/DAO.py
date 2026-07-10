from database.DB_connect import DBConnect
from model.Circuit import Circuit


class DAO():
    @staticmethod
    def getAllCircuits():
        cnx = DBConnect.get_connection()
        cursor = cnx.cursor(dictionary=True)
        query = """SELECT * 
                    from circuits"""
        cursor.execute(query)

        res = []
        for row in cursor:
            res.append(row)

        cursor.close()
        cnx.close()
        return res

    @staticmethod
    def getAllYears():
        cnx = DBConnect.get_connection()
        cursor = cnx.cursor(dictionary=True)
        query = """select distinct year
                    from races 
                    order by year desc"""
        cursor.execute(query)

        res = []
        for row in cursor:
            res.append(row["year"])

        cursor.close()
        cnx.close()
        return res

    @staticmethod
    def getAllNodes():
        cnx = DBConnect.get_connection()
        cursor = cnx.cursor(dictionary=True)
        query = """select distinct *
                    from circuits  """
        cursor.execute(query)

        res = []
        for row in cursor:
            res.append(Circuit(**row))

        cursor.close()
        cnx.close()
        return res

    @staticmethod
    def getPiazzamenti(circuitId, year1, year2):
        """Prende i piazzamenti per un dato circuito in un range di anni"""
        cnx = DBConnect.get_connection()
        cursor = cnx.cursor(dictionary=True)
        # Non serve joinare circuits qui, abbiamo già il circuitId
        query = """
                    SELECT ra.year, re.driverId, re.position
                    FROM results re, races ra
                    WHERE re.raceId = ra.raceId 
                    AND ra.circuitId = %s
                    AND ra.year >= %s AND ra.year <= %s
                    
                    """
        cursor.execute(query, (circuitId, year1, year2))
        res = []
        for row in cursor:
            res.append(row)  # Restituiamo i dizionari raw, li gestirà il Model
        cursor.close()
        cnx.close()
        return res


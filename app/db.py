from app import config
from .config import Config
import mysql.connector
import bcrypt
from mysql.connector import Error
from mysql.connector.pooling import PooledMySQLConnection
from mysql.connector.abstracts import MySQLConnectionAbstract
from .help import format_date, format_minutes

type Base = PooledMySQLConnection | MySQLConnectionAbstract

class DB:
    @staticmethod
    def get_db()->Base:
        host = config.get("DB_HOST")
        user = config.get("DB_USER")
        password = config.get("DB_PASSWORD")
        database = config.get("DB_NAME")

        return mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )

    @staticmethod
    def check_email_used(email: str) -> bool:
        connection : Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)
        checkEmail = "SELECT id FROM utilisateur WHERE mail = %s"
        cursor.execute(checkEmail, (email,))
        res = cursor.fetchone()

        cursor.close()
        connection.close()
        return res

    @staticmethod
    def password_hash(mdpClair: str)-> str:
        return bcrypt.hashpw(mdpClair.encode(), bcrypt.gensalt())

    @staticmethod
    def password_verify(mdpClair:str, mdpHash:str)->bool:
        return bcrypt.checkpw(mdpClair.encode(), mdpHash.encode())

    @staticmethod
    def inscription(nom: str, prenom: str, mail:str, password: str, ville: str, rue: str, code_postal: str, tel: str) -> dict[str, str]:
        if(DB.check_email_used(mail)):
            return ("L'email renseigné est déja utilisé.", "danger")

        connection : Base = DB.get_db()
        cursor = connection.cursor()

        passwordHash= DB.password_hash(password)
        inser = "INSERT INTO utilisateur (nom, prenom, mail, motDePasse, ville, rue, codePostal, telephone, permission) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
        try:
            params=(nom, prenom, mail, passwordHash, ville, rue, code_postal, tel, "campeur")
            cursor.execute(inser, params)
            connection.commit()
            message = ("Votre compte a été crée, vous pouvez vous y connecter.", "success")
        except Error as e:
            connection.rollback()
            message = (f"Erreur lors de la création de l'utilisateur : {e}", "danger")
        finally:
            cursor.close()
            connection.close()
        
        return message

    @staticmethod
    def connexion(email:str, mdpClair:str) -> tuple[str, str] | dict[str, str | int]:
        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)
        recupHash = "SELECT motDePasse FROM utilisateur WHERE mail=%s"
        cursor.execute(recupHash, (email,))
        mdpHash=cursor.fetchone()
        if mdpHash is None or (not DB.password_verify(mdpClair, mdpHash["motDePasse"])):
            return ("Identifiants incorrects.", "danger")
        
        recupInfos = "SELECT * FROM utilisateur WHERE mail=%s"
        cursor.execute(recupInfos, (email,))
        infos=cursor.fetchone()
        return infos

    @staticmethod
    def updateProfil(id:int, nom:str, prenom:str, ville:str, rue:str, codePostal:str, tel:str):
        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)
        update="UPDATE utilisateur SET nom=%s, prenom=%s, ville=%s, rue=%s, codePostal=%s, telephone=%s WHERE id=%s"
        cursor.execute(update, (nom, prenom, ville, rue, codePostal, tel, id,))
        connection.commit()

    @staticmethod
    def addTokenSuppression(id: int, token: str):
        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)
        sql = "INSERT INTO suppression_token (token, id_utilisateur) VALUES (%s, %s)"
        cursor.execute(sql, (token, id,))
        connection.commit()
        cursor.close()
        connection.close()

    @staticmethod
    def supprimerCompte(id: int, token: str):
        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT token FROM suppression_token WHERE id_utilisateur = %s AND token = %s", (id, token))
        exists = cursor.fetchone()

        if exists is None:
            cursor.close()
            connection.close()
            return False

        cursor.execute("DELETE FROM suppression_token WHERE id_utilisateur = %s", (id,))
        cursor.execute("DELETE FROM inscription WHERE id_utilisateur = %s", (id,))
        cursor.execute("DELETE FROM utilisateur WHERE id = %s", (id,))
        connection.commit()
        cursor.close()
        connection.close()

        return True

    @staticmethod
    def listerCreneaux(date: str) -> list[tuple[str, str, int, str | None, str | None, str | None, int, int, str]]:
        # TODO

        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM animation")
        animations=cursor.fetchall()
        query = """
            SELECT *, 
                    (SELECT COUNT(*) FROM inscription WHERE inscription.id_creneau = creneau.id) AS nb_inscriptions
            FROM creneau 
            INNER JOIN animation ON creneau.id_animation = animation.id 
            WHERE creneau.date >= %s
            """
        cursor.execute(query, (date,))
        creneaux=cursor.fetchall()
        
        print([animations, creneaux])
        # - récupérer les animations où la date est >= à la date passée en paramètre (table creneau)
        # - si 2 lignes ont la même dans dans la table creneau, alors on considère que c'est un seul créneau (faire un select distinct ?)
        # PARAMETRES
        # - "date" est la date au format SQL
        # RETURN
        # - une liste d'animations, chaque animation est une liste elle-même
        # - faire des inner join pour récup les tables nécessaires
        # 1er élément d'une animation : libelle (table animation) 
        # 2ème élément d'une animation : description (table animation)
        # 3ème élément d'une animation : duree (table animation)
        # 4ème élément d'une animation : image (table animation)
        # 5ème élément d'une animation : image2 (table animation)
        # 6ème élément d'une animation : image3 (table animation)
        # 7ème élément d'une animation : somme des inscrits à une animation (table inscrit)
        # 8ème élément d'une animation : places_max (table animation)
        # 9ème élément d'une animation : date (table animation)
        ...

    @staticmethod
    def getCreneauxInscrit(id: int, date: str):
        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                c.id,
                a.libelle,
                a.description,
                a.duree,
                c.date
            FROM inscription i
            INNER JOIN creneau c ON c.id = i.id_creneau
            INNER JOIN animation a ON a.id = c.id_animation
            WHERE i.id_utilisateur = %s
                AND c.date >= %s
            ORDER BY c.date ASC
            """,
            (id, date)
        )
        creneaux = cursor.fetchall()

        for creneau in creneaux:
            creneau["date"] = format_date(creneau["date"].isoformat().replace("T", " "), "verbose")
            creneau["duree"] = format_minutes(creneau["duree"])

        cursor.close()
        connection.close()

        return creneaux

    @staticmethod
    def desinscriptionCreneau(id_utilisateur: int, id_creneau: int):
        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)

        sql = "DELETE FROM inscription WHERE id_creneau = %s AND id_utilisateur = %s"
        cursor.execute(sql, (id_creneau, id_utilisateur,))
        connection.commit()

        cursor.close()
        connection.close()

    @staticmethod
    def getCreneauxOfAnimateur(id: int):
        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)

        sql_creneaux = """
            SELECT
                c.id,
                a.libelle,
                a.description,
                a.duree,
                c.date,
                (
                    c.date <= NOW()
                    AND DATE_ADD(c.date, INTERVAL a.duree MINUTE) > NOW()
                ) AS en_cours
            FROM creneau c
            INNER JOIN animation a ON a.id = c.id_animation
            WHERE c.id_animateur = %s
                AND DATE_ADD(c.date, INTERVAL a.duree MINUTE) > NOW()
            ORDER BY c.date ASC;
        """

        sql_inscrits = """
            SELECT
                u.nom,
                u.prenom,
                u.mail
            FROM inscription i
            INNER JOIN utilisateur u ON u.id = i.id_utilisateur
            WHERE i.id_creneau = %s
            ORDER BY u.nom ASC, u.prenom ASC;
        """

        cursor.execute(sql_creneaux, (id,))
        creneaux = cursor.fetchall()

        for creneau in creneaux:
            cursor.execute(sql_inscrits, (creneau["id"],))
            creneau["inscrits"] = cursor.fetchall()
            creneau["en_cours"] = bool(creneau["en_cours"])
            creneau["date"] = format_date(creneau["date"].isoformat().replace("T", " "), "verbose")
            creneau["duree"] = format_minutes(creneau["duree"])

        cursor.close()
        connection.close()

        return creneaux
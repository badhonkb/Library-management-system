from importlib.resources import files

from mysql.connector import IntegrityError, errorcode

from .db import connect, get_db


class SchemaDAO:
    @staticmethod
    def initialize():
        schema = files("book_manager").joinpath("schema.sql").read_text(encoding="utf-8")
        with connect() as connection, connection.cursor() as cursor:
            cursor.execute(schema)
            # Consume each statement's result and surface any later MySQL error.
            while cursor.nextset():
                pass


class UserDAO:
    @staticmethod
    def create(username, password_hash):
        try:
            with get_db().cursor() as cursor:
                cursor.execute(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                    (username, password_hash),
                )
        except IntegrityError as error:
            if error.errno != errorcode.ER_DUP_ENTRY:
                raise
            return False
        return True

    @staticmethod
    def find_for_login(username):
        with get_db().cursor(dictionary=True, buffered=True) as cursor:
            cursor.execute(
                "SELECT id, password_hash FROM users WHERE username = %s",
                (username,),
            )
            return cursor.fetchone()

    @staticmethod
    def find_by_id(user_id):
        with get_db().cursor(dictionary=True, buffered=True) as cursor:
            cursor.execute("SELECT id, username FROM users WHERE id = %s", (user_id,))
            return cursor.fetchone()


class BookDAO:
    @staticmethod
    def list_books(search):
        query = """
            SELECT books.id, books.title, books.description, books.page_count,
                   books.author, books.quantity, users.username AS added_by_name
            FROM books
            JOIN users ON books.added_by = users.id
        """
        parameters = ()
        if search:
            escaped = search.replace("!", "!!").replace("%", "!%").replace("_", "!_")
            pattern = f"%{escaped}%"
            query += " WHERE books.title LIKE %s ESCAPE '!' OR books.author LIKE %s ESCAPE '!'"
            parameters = (pattern, pattern)
        query += " ORDER BY books.id DESC"
        with get_db().cursor(dictionary=True) as cursor:
            cursor.execute(query, parameters)
            return cursor.fetchall()

    @staticmethod
    def find(book_id):
        with get_db().cursor(dictionary=True, buffered=True) as cursor:
            cursor.execute(
                "SELECT title, description, page_count, author, quantity FROM books WHERE id = %s",
                (book_id,),
            )
            return cursor.fetchone()

    @staticmethod
    def create(book, user_id):
        with get_db().cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO books (title, description, page_count, author, quantity, added_by)
                VALUES (%(title)s, %(description)s, %(page_count)s, %(author)s, %(quantity)s, %(user_id)s)
                """,
                {**book, "user_id": user_id},
            )

    @staticmethod
    def update(book_id, book):
        with get_db().cursor() as cursor:
            cursor.execute(
                """
                UPDATE books
                SET title = %(title)s, description = %(description)s,
                    page_count = %(page_count)s, author = %(author)s, quantity = %(quantity)s
                WHERE id = %(book_id)s
                """,
                {**book, "book_id": book_id},
            )
            return cursor.rowcount == 1

    @staticmethod
    def delete(book_id):
        with get_db().cursor() as cursor:
            cursor.execute("DELETE FROM books WHERE id = %s", (book_id,))
            return cursor.rowcount == 1

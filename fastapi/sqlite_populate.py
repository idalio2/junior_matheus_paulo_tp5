import sqlite3

from security.senhas import gerar_hash_senha


def popular_banco(conexao: sqlite3.Connection):
    cursor = conexao.cursor()

    usuarios = [
        ("admin", gerar_hash_senha("infnet"), "admin"),
        ("usuario2", gerar_hash_senha("teste123"), "user"),
        ("usuario3", gerar_hash_senha("teste456"), "user"),
    ]

    cursor.executemany(
        """
        INSERT INTO users (username, password_hash, role)
        VALUES (?, ?, ?)
            ON CONFLICT(username) DO UPDATE SET
            password_hash=excluded.password_hash,
                                         role=excluded.role
        """,
        usuarios,
    )

    predictions = [
        ("Quero meu dinheiro de volta", "Refund request", "admin"),
        ("Meu produto ainda não chegou", "Product inquiry", "usuario2"),
        ("Preciso de suporte técnico", "Technical issue", "usuario3"),
    ]

    for texto, intencao, username in predictions:
        cursor.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        )

        owner_id = cursor.fetchone()[0]

        cursor.execute(
            """
            INSERT INTO predictions (texto, intencao, owner_id)
            SELECT ?, ?, ?
                WHERE NOT EXISTS (
                SELECT 1 FROM predictions
                WHERE texto = ? AND owner_id = ?
            )
            """,
            (texto, intencao, owner_id, texto, owner_id)
        )


if __name__ == "__main__":
    from sqlite_database import criar_banco

    criar_banco()
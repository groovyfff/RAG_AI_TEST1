import requests

# Текст нашей будущей базы данных — он уже зашит прямо здесь!
LARGE_TEXT_DATA = [
    {
        "title": "REST API Development Standards",
        "content": "All backend routes must follow RESTful design principles. Use nouns for resource paths (e.g., /api/v1/users). Every response must return valid JSON. Use standard HTTP status codes: 200 OK for successful reads, 201 Created for successful writes, 400 Bad Request for validation errors, and 500 Internal Server Error for unhandled exceptions. Authentication is handled stateless via JWT tokens placed in the Authorization Bearer header."
    },
    {
        "title": "Стандарти асинхронності в FastAPI",
        "content": "При розробці бекенду на FastAPI всі операції вводу-виводу (I/O bound), такі як запити до бази даних PostgreSQL, звернення до векторної БД Qdrant або виклики локальної Ollama, мають бути строго асинхронними через async/await. Синхронний код всередині асинхронних роутів блокує Event Loop і знижує пропускну здатність сервера до нуля, перетворюючи асинхронний фреймворк на повільний однопоточний процес."
    },
    {
        "title": "Database Indexing & PostgreSQL optimization",
        "content": "Database optimization requires strict control over indexing. Indexes should be created on foreign keys and columns that are frequently used in WHERE clauses, JOIN conditions, or ORDER BY operations. Never index columns with low cardinality (like boolean values). Remember that while B-Tree indexes speed up SELECT queries significantly, they introduce a performance overhead on INSERT, UPDATE, and DELETE actions because the database index tree needs to be rebuilt."
    },
    {
        "title": "Політика безпеки паролів та JWT",
        "content": "Авторизація користувачів базується на JSON Web Tokens (JWT). Access токен має короткий термін дії (зазвичай 15 хвилин) і використовується для швидкої валідації запитів без звернення до головної БД. Refresh токен зберігається в базі даних под хешем і служить для випуску нових access токенів. Паролі користувачів в базі даних PostgreSQL ніколи не зберігаються у відкритому вигляді — тільки у вигляді хешу з використанням алгоритму bcrypt або argon2id."
    }
]

def chunk_text(text: str, max_chars: int = 400, overlap: int = 100) -> list:
    """Нарезка длинного текста на куски (чанги)"""
    chunks = []
    start = 0
    while start < len(text):
        end = start + max_chars
        chunks.append(text[start:end])
        start += (max_chars - overlap)
    return chunks

def run_seeder():
    print("Запуск сидера базы данных...")
    url = "http://127.0.0.1:8000/add-document"
    
    for doc in LARGE_TEXT_DATA:
        print(f"\nОбробка документа: {doc['title']}")
        chunks = chunk_text(doc["content"])
        
        for i, chunk in enumerate(chunks):
            payload = {
                "title": f"{doc['title']} (Part {i+1})",
                "content": chunk
            }
            try:
                response = requests.post(url, json=payload)
                if response.status_code == 200:
                    print(f" -> Чанг {i+1} успішно завантажено. ID: {response.json().get('document_id')}")
                else:
                    print(f" -> Помилка: {response.text}")
            except Exception as e:
                print(f"Не вдалося підключитися до сервера: {e}")
                return

if __name__ == "__main__":
    run_seeder()

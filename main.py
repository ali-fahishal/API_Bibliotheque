import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


class Book(BaseModel):
    id: int
    title: str
    author: str
    year: int | None
    is_available: bool = True

# ======================= Gestion de la data =====================================


def load_books() -> list[Book]:
    """ Lire un fichier JSON --> Python dict/list"""

    with open("books_data.json", "r") as f:
        data = json.load(f)

    return [Book(**item) for item in data]

    # Le ** decompresse le dict en argument nommer pour construire l'objet book


def save_books(books: list[Book]) -> None:
    """ Ecrire dans le fichier JSON <-- Python (dict/list)"""

    with open("books_data.json", "w") as f:
        json.dump([book.model_dump() for book in books], f, indent=2)

    # book.model.dump() : Methode pydantic qui transforme un objet book en dict python
    # c'est l'inverse de Book(**item)

# =========================== Fin gestion de la data ================================


app = FastAPI()

books = load_books()


@app.get("/books")
async def get_books(skip: int = 0, limit: int = 10, author: str | None = None) -> list[Book]:
    """Get all books

    Returns:
        list[Book]: List of books
    """

    result = books

    if author is not None:
        result = [book for book in result if author.lower()
                  in book.author.lower()]

    return result[skip: skip + limit]


@app.post("/books")
async def create_book(book: Book) -> Book:
    """Create a new book

    Args:
        book: Book to create

    Returns:
        Book: Created book
    """

    if any(existing_book.id == book.id for existing_book in books):
        raise HTTPException(status_code=409, detail="Book already exists")

    books.append(book)
    save_books(books)
    return book


@app.get("/book/{book_id}")
async def get_book(book_id: int) -> Book:
    """Get a book by its ID

    Args:
        book_id: ID of the book to get

    Returns:
        Book: Book found
    """
    for book in books:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")


@app.delete("/book/{book_id}")
async def delete_book(book_id: int) -> dict:
    """Delete a book by its ID

    Args:
        book_id: ID of the book to delete

    Returns:
        dict: Message indicating the book was deleted
    """
    for book in books:
        if book.id == book_id:
            books.remove(book)
            save_books(books)
            return {"message": "Book deleted"}
    raise HTTPException(status_code=404, detail="Book not found")


# ================Test the API===============

from oocana import Context
import requests
import typing

#region generated meta
import typing
class Inputs(typing.TypedDict):
    title: str
    author: str | None
class Outputs(typing.TypedDict):
    title: str
    author: str
    first_publish_year: str
    isbn: str
    cover_url: str
    description: str
#endregion

def main(params: Inputs, context: Context) -> Outputs:
    title = params["title"]
    author = params.get("author")
    
    book_info = get_book_info(title, author)
    if not book_info:
        raise ValueError(f"未找到书籍信息: {title} - {author}")
    
    return {
        "title": book_info["title"],
        "author": ", ".join(book_info["author"]) if isinstance(book_info["author"], list) else str(book_info["author"]),
        "first_publish_year": str(book_info["first_publish_year"]) if book_info["first_publish_year"] else "",
        "isbn": book_info["isbn"][0] if book_info["isbn"] else "",
        "cover_url": book_info["cover_url"] or "",
        "description": book_info["description"] or ""
    }

def get_book_info(title, author):
    open_library_info = _get_book_info_open_library(title, author)
    google_books_info = _get_book_info_google_books(title, author)

    if not open_library_info and not google_books_info:
        return None

    # Merge information, giving preference to Google Books for description
    if open_library_info and google_books_info:
        merged_info = open_library_info
        if not merged_info.get("description") and google_books_info.get("description"):
            merged_info["description"] = google_books_info["description"]
        return merged_info
    
    return open_library_info or google_books_info

def _get_book_info_open_library(title, author):
    """
    Fetches book information from the Open Library API.

    Args:
        title (str): The title of the book.
        author (str, optional): The author of the book.

    Returns:
        dict: A dictionary containing the book's information, 
              or None if the book is not found.
    """
    base_url = "http://openlibrary.org/search.json"
    params = {"title": title}
    if author:
        params["author"] = author
    
    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()  # Raise an exception for bad status codes
        data = response.json()
        
        if data.get("numFound", 0) > 0:
            book_data = data.get("docs")[0]
            # Extract relevant information
            title = book_data.get("title")
            author_name = book_data.get("author_name", [])
            first_publish_year = book_data.get("first_publish_year")
            isbn = book_data.get("isbn", [])
            
            # To get the cover image, we can use the cover_i value
            cover_id = book_data.get("cover_i")
            cover_url = f"http://covers.openlibrary.org/b/id/{cover_id}-L.jpg" if cover_id else None

            # To get the description, we need to fetch the work details
            work_key = book_data.get("key")
            description = None
            if work_key:
                work_url = f"http://openlibrary.org{work_key}.json"
                work_response = requests.get(work_url)
                if work_response.status_code == 200:
                    work_data = work_response.json()
                    description_obj = work_data.get("description")
                    if isinstance(description_obj, dict):
                        description = description_obj.get("value")
                    elif isinstance(description_obj, str):
                        description = description_obj

            return {
                "title": title,
                "author": author_name,
                "first_publish_year": first_publish_year,
                "isbn": isbn,
                "cover_url": cover_url,
                "description": description
            }
        else:
            return None

    except requests.exceptions.RequestException as e:
        print(f"An error occurred with Open Library API: {e}")
        return None

def _get_book_info_google_books(title, author):
    """
    Fetches book information from the Google Books API.

    Args:
        title (str): The title of the book.
        author (str, optional): The author of the book.

    Returns:
        dict: A dictionary containing the book's information, 
              or None if the book is not found.
    """
    base_url = "https://www.googleapis.com/books/v1/volumes"
    query_parts = [f"intitle:{title}"]
    if author:
        query_parts.append(f"inauthor:{author}")
    params = {"q": "+".join(query_parts)}
    
    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()  # Raise an exception for bad status codes
        data = response.json()
        
        if data.get("totalItems", 0) > 0:
            book_data = data.get("items")[0]["volumeInfo"]
            # Extract relevant information
            title = book_data.get("title")
            authors = book_data.get("authors", [])
            published_date = book_data.get("publishedDate")
            # Extract year from publishedDate
            first_publish_year = published_date.split('-')[0] if published_date else None

            isbn_13 = None
            for identifier in book_data.get("industryIdentifiers", []):
                if identifier["type"] == "ISBN_13":
                    isbn_13 = identifier["identifier"]

            cover_url = book_data.get("imageLinks", {}).get("thumbnail")
            description = book_data.get("description")

            return {
                "title": title,
                "author": authors,
                "first_publish_year": first_publish_year,
                "isbn": [isbn_13] if isbn_13 else [],
                "cover_url": cover_url,
                "description": description
            }
        else:
            return None

    except requests.exceptions.RequestException as e:
        print(f"An error occurred with Google Books API: {e}")
        return None
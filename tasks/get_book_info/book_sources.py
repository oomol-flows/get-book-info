import requests
import urllib.parse
from bs4 import BeautifulSoup


def get_douban_book_info(title, author):
    """
    Fetches book information from Douban Books API.
    
    Args:
        title (str): The title of the book.
        author (str, optional): The author of the book.
    
    Returns:
        dict: A dictionary containing the book's information, 
              or None if the book is not found.
    """
    try:
        # Use Douban API v2 search
        base_url = "https://api.douban.com/v2/book/search"
        query = title
        if author:
            query += f" {author}"
        
        params = {
            "q": query,
            "count": 1
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(base_url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("books") and len(data["books"]) > 0:
                book_data = data["books"][0]
                
                # Extract authors
                authors = [author_info["name"] for author_info in book_data.get("author", [])]
                
                # Extract publication year
                pubdate = book_data.get("pubdate", "")
                first_publish_year = pubdate.split("-")[0] if pubdate else None
                
                # Extract ISBN
                isbn_list = []
                isbn_10 = book_data.get("isbn10")
                isbn_13 = book_data.get("isbn13")
                if isbn_13:
                    isbn_list.append(isbn_13)
                elif isbn_10:
                    isbn_list.append(isbn_10)
                
                return {
                    "title": book_data.get("title"),
                    "author": authors,
                    "first_publish_year": first_publish_year,
                    "isbn": isbn_list,
                    "cover_url": book_data.get("image"),
                    "description": book_data.get("summary", "").strip()
                }
        
        return None
        
    except Exception as e:
        print(f"An error occurred with Douban API: {e}")
        return None


def get_dangdang_book_info(title, author):
    """
    Fetches book information from Dangdang by web scraping.
    
    Args:
        title (str): The title of the book.
        author (str, optional): The author of the book.
    
    Returns:
        dict: A dictionary containing the book's information, 
              or None if the book is not found.
    """
    try:
        query = title
        if author:
            query += f" {author}"
        
        encoded_query = urllib.parse.quote(query)
        search_url = f"http://search.dangdang.com/?key={encoded_query}&act=input"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(search_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find first book result
            book_items = soup.find_all('li', class_='line1')
            if not book_items:
                return None
            
            first_book = book_items[0]
            
            # Extract title
            title_elem = first_book.find('a', class_='pic')
            book_title = title_elem.get('title') if title_elem else None
            
            # Extract author (simplified extraction)
            author_elem = first_book.find('span', class_='search_book_author')
            book_author = []
            if author_elem:
                author_links = author_elem.find_all('a')
                book_author = [link.get_text().strip() for link in author_links if link.get_text().strip()]
            
            # Extract cover image
            img_elem = first_book.find('img')
            cover_url = img_elem.get('data-original') or img_elem.get('src') if img_elem else None
            if cover_url and not cover_url.startswith('http'):
                if cover_url.startswith('//'):
                    cover_url = 'https:' + cover_url
                elif cover_url.startswith('/'):
                    cover_url = 'http://www.dangdang.com' + cover_url
            
            if book_title:
                return {
                    "title": book_title,
                    "author": book_author,
                    "first_publish_year": None,  # Hard to extract from search results
                    "isbn": [],
                    "cover_url": cover_url,
                    "description": None
                }
        
        return None
        
    except Exception as e:
        print(f"An error occurred with Dangdang scraping: {e}")
        return None


def get_jd_book_info(title, author):
    """
    Fetches book information from JD Books by web scraping.
    
    Args:
        title (str): The title of the book.
        author (str, optional): The author of the book.
    
    Returns:
        dict: A dictionary containing the book's information, 
              or None if the book is not found.
    """
    try:
        query = title
        if author:
            query += f" {author}"
        
        encoded_query = urllib.parse.quote(query)
        search_url = f"https://search.jd.com/Search?keyword={encoded_query}&enc=utf-8&book=y"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(search_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find first book result
            book_items = soup.find_all('li', class_='gl-item')
            if not book_items:
                return None
            
            first_book = book_items[0]
            
            # Extract title
            title_elem = first_book.find('em')
            book_title = title_elem.get_text().strip() if title_elem else None
            
            # Extract cover image
            img_elem = first_book.find('img')
            cover_url = None
            if img_elem:
                cover_url = img_elem.get('data-lazy-img') or img_elem.get('src')
                if cover_url and not cover_url.startswith('http'):
                    cover_url = 'https:' + cover_url
            
            if book_title:
                return {
                    "title": book_title,
                    "author": [],  # Hard to extract from search results
                    "first_publish_year": None,
                    "isbn": [],
                    "cover_url": cover_url,
                    "description": None
                }
        
        return None
        
    except Exception as e:
        print(f"An error occurred with JD scraping: {e}")
        return None


def get_open_library_book_info(title, author):
    """
    Fetches book information from the Open Library API.

    Args:
        title (str): The title of the book.
        author (str, optional): The author of the book.

    Returns:
        dict: A dictionary containing the book's information, 
              or None if the book is not found.
    """
    base_url = "https://openlibrary.org/search.json"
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
            cover_url = f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg" if cover_id else None

            # To get the description, we need to fetch the work details
            work_key = book_data.get("key")
            description = None
            if work_key:
                work_url = f"https://openlibrary.org{work_key}.json"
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


def get_google_books_info(title, author):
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
            # Ensure Google Books cover URL is HTTPS
            if cover_url and cover_url.startswith('http://'):
                cover_url = cover_url.replace('http://', 'https://')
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
from oocana import Context
import typing
from .book_sources import (
    get_open_library_book_info,
    get_google_books_info
)

import os
import requests
from urllib.parse import urlparse

#region generated meta
import typing
class Inputs(typing.TypedDict):
    title: str
    author: str | None
class Outputs(typing.TypedDict):
    title: typing.NotRequired[str | None]
    author: typing.NotRequired[str | None]
    first_publish_year: typing.NotRequired[str | None]
    isbn: typing.NotRequired[str | None]
    cover_url: typing.NotRequired[str | None]
    description: typing.NotRequired[str | None]
    cover_file: typing.NotRequired[str | None]
#endregion

def main(params: Inputs, context: Context) -> Outputs:
    title = params["title"]
    author = params.get("author")

    book_info = get_book_info(title, author)
    if not book_info:
        return {
            "title": None,
            "author": None,
            "first_publish_year": None,
            "isbn": None,
            "cover_url": None,
            "description": None,
            "cover_file": None
        }

    # Download cover image if cover_url exists
    downloaded_cover_file = None
    if book_info.get("cover_url"):
        try:
            downloaded_cover_file = download_cover_image(book_info["cover_url"], context)
        except Exception as e:
            context.log(f"Failed to download cover image: {e}")

    return {
        "title": book_info["title"],
        "author": ", ".join(book_info["author"]) if isinstance(book_info["author"], list) else str(book_info["author"]),
        "first_publish_year": str(book_info["first_publish_year"]) if book_info["first_publish_year"] else None,
        "isbn": book_info["isbn"][0] if book_info["isbn"] else None,
        "cover_url": book_info["cover_url"] or None,
        "description": book_info["description"] or None,
        "cover_file": downloaded_cover_file
    }

def get_book_info(title, author):
    # Then try international sources
    open_library_info = get_open_library_book_info(title, author)
    google_books_info = get_google_books_info(title, author)

    # Collect all available information
    all_sources = [open_library_info, google_books_info]
    available_sources = [info for info in all_sources if info is not None]
    
    if not available_sources:
        return None

    # Merge information, prioritizing Chinese sources for Chinese books
    merged_info = available_sources[0]
    
    # Fill missing fields from other sources
    for source_info in available_sources[1:]:
        if not merged_info.get("description") and source_info.get("description"):
            merged_info["description"] = source_info["description"]
        if not merged_info.get("cover_url") and source_info.get("cover_url"):
            merged_info["cover_url"] = source_info["cover_url"]
        if not merged_info.get("isbn") and source_info.get("isbn"):
            merged_info["isbn"] = source_info["isbn"]
    
    return merged_info

def download_cover_image(cover_url: str, context: Context) -> str:
    """Download cover image from URL to context.session_dir"""
    # Extract filename from URL
    parsed_url = urlparse(cover_url)
    filename = os.path.basename(parsed_url.path)
    
    # If no filename found or invalid extension, generate one
    if not filename or not any(filename.lower().endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']):
        filename = f"cover_{hash(cover_url) % 10000}.jpg"
    
    # Create full path in session directory
    cover_file = os.path.join(context.session_dir, filename)
    
    # Create directory if it doesn't exist
    os.makedirs(context.session_dir, exist_ok=True)
    
    # Download the image
    response = requests.get(cover_url, stream=True)
    response.raise_for_status()
    
    # Save the image
    with open(cover_file, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    
    return cover_file


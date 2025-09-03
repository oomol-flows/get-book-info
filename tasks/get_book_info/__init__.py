from oocana import Context
import typing
from .book_sources import (
    get_douban_book_info,
    get_dangdang_book_info,
    get_jd_book_info,
    get_open_library_book_info,
    get_google_books_info
)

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
    # Try Chinese sources first for better Chinese book support
    douban_info = get_douban_book_info(title, author)
    dangdang_info = get_dangdang_book_info(title, author)
    jd_info = get_jd_book_info(title, author)
    
    # Then try international sources
    open_library_info = get_open_library_book_info(title, author)
    google_books_info = get_google_books_info(title, author)

    # Collect all available information
    all_sources = [douban_info, dangdang_info, jd_info, open_library_info, google_books_info]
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


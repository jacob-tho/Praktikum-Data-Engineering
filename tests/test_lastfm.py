import pytest
from unittest.mock import MagicMock, patch
from Extraction.lastfm import get_artist_info, scrape_listeners, get_page


@patch("Extraction.lastfm.requests.get")
def test_lastfm_api(mock_lastfm_get):
    mock_lastfm_get.return_value.json.return_value = {
        "results": {
            "artistmatches": {
                "artist": [{"name": "Test Artist", "mbid": "12345", "url": "http://test.com"}]
            }
        }
    }
    name, mbid, url = get_artist_info("Test Artist")
    assert name == "Test Artist"
    assert mbid == "12345"
    assert url == "http://test.com"

# Mock HTML content for different scenarios
PAGINATION_HTML = """
<html>
    <ul class="pagination-list">
        <li><a>1</a></li>
        <li><a>2</a></li>
        <li><a>Next</a></li>
    </ul>
</html>
"""

PAGE_1_HTML = """
<html>
    <h3 class="top-listeners-item-name">
        <a class="link-block-target">User1</a>
    </h3>
    <h3 class="top-listeners-item-name">
        <a class="link-block-target">User2</a>
    </h3>
</html>
"""

PAGE_2_HTML = """
<html>
    <h3 class="top-listeners-item-name">
        <a class="link-block-target">User3</a>
    </h3>
    <h3 class="top-listeners-item-name">
        <a class="link-block-target">User4</a>
    </h3>
</html>
"""

EMPTY_PAGE_HTML = """
<html>
    <ul class="pagination-list">
        <li><a>1</a></li>
    </ul>
</html>
"""

INVALID_HTML = """
<html>
    <div>No relevant data</div>
</html>
"""


@patch("Extraction.lastfm.requests.get")
def test_scrape_listeners_multiple_pages(mock_get):
    mock_get.side_effect = [
        MagicMock(content=PAGINATION_HTML.encode()),
        MagicMock(content=PAGE_1_HTML.encode()),
        MagicMock(content=PAGE_2_HTML.encode())
    ]

    result = scrape_listeners("http://test.com")
    assert result == ["User1", "User2", "User3", "User4"]

@patch("Extraction.lastfm.requests.get")
def test_scrape_listeners_empty_page(mock_get):
    mock_get.return_value = MagicMock(content=EMPTY_PAGE_HTML.encode())

    result = scrape_listeners("http://test.com")
    assert result == []


@patch("Extraction.lastfm.requests.get")
def test_scrape_listeners_invalid_html(mock_get):
    mock_get.return_value = MagicMock(content=INVALID_HTML.encode())

    result = scrape_listeners("http://test.com")
    assert result == None


@patch("Extraction.lastfm.requests.get")
def test_get_page(mock_get):
    mock_get.return_value = MagicMock(content=PAGINATION_HTML.encode())

    pages = get_page("http://test.com")
    assert pages == 2

from bs4 import BeautifulSoup

def extract_plain_text_from_tei(tei_xml: str) -> str:
    """
    Converts TEI XML returned by GROBID into clean readable text.
    We extract <p>, <title>, <abstract> tags for MVP.
    """

    # Parse XML using BeautifulSoup with lxml parser
    soup = BeautifulSoup(tei_xml, "lxml")

    # Collect text from important sections
    paragraphs = soup.find_all(["p", "title", "abstract"])

    # Join them with spacing
    text = "\n\n".join(
        [p.get_text(separator=" ", strip=True) for p in paragraphs]
    )

    return text

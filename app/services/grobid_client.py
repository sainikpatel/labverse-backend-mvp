import httpx
from app.config import settings


async def send_pdf_to_grobid(filepath: str) -> str:
    """
    Sends a PDF file to the GROBID server and returns the TEI XML response as text.
    """

    grobid_endpoint = f"{settings.grobid_url}/api/processFulltextDocument"

    # Open file in binary mode for upload
    with open(filepath, "rb") as f:
        files = {"input": (filepath, f, "application/pdf")}

        # Make async request to GROBID
        async with httpx.AsyncClient(timeout=180.0) as client:
            response = await client.post(grobid_endpoint, files=files)

    # Raise error if HTTP status is not 200
    response.raise_for_status()

    # Return TEI XML string
    return response.text

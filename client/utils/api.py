import requests
from config import API_URL


def upload_pdfs_api(files):

    files_payload = [
        ("files", (file.name, file.read(), "application/pdf"))
        for file in files
    ]

    response = requests.post(
        f"{API_URL}/upload-pdfs",
        files=files_payload
    )
    return response


def ask_question_api(question: str):
    response = requests.post(
        f"{API_URL}/ask",
        json={"question": question}
    )
    return response
import os
import shutil
from fastapi import UploadFile
from typing import List
from logger import logger

UPLOAD_DIR = "./uploaded_docs"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def save_uploaded_files(files: List[UploadFile]) -> List[str]:
    file_paths = []

    for file in files:
        tmp_path = os.path.join(UPLOAD_DIR, file.filename)

        # Write file bytes to disk
        with open(tmp_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        file_paths.append(tmp_path)
        logger.info(f"Saved: {file.filename}")

    return file_paths
"""
gdrive_watcher.py
─────────────────
Watches a Google Drive folder for new .docx / .doc files.
Uses Google Drive API v3 with a Service Account for zero-cost auth.

Service Account Setup (one-time):
  1. Google Cloud Console → APIs & Services → Enable "Google Drive API"
  2. Create Service Account → Download JSON key → save as service_account.json
  3. Share your "Video Scripts" folder with the service account email (viewer)
"""

import json
import os
import io
import logging
from datetime import datetime

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from docx import Document

from config import (
    GDRIVE_FOLDER_ID,
    GOOGLE_SERVICE_ACCOUNT_JSON,
    PROCESSED_IDS_FILE,
)

logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

# ── Helpers ───────────────────────────────────────────────────────────────────

def _get_drive_service():
    """Return an authenticated Google Drive service object."""
    creds = service_account.Credentials.from_service_account_file(
        GOOGLE_SERVICE_ACCOUNT_JSON, scopes=SCOPES
    )
    return build("drive", "v3", credentials=creds, cache_discovery=False)


def _load_processed_ids() -> set:
    """Load set of already-processed file IDs from disk."""
    if os.path.exists(PROCESSED_IDS_FILE):
        with open(PROCESSED_IDS_FILE, "r") as f:
            return set(json.load(f))
    return set()


def _save_processed_ids(ids: set):
    """Persist processed file IDs to disk."""
    with open(PROCESSED_IDS_FILE, "w") as f:
        json.dump(list(ids), f, indent=2)


def _extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract plain text from a .docx byte stream."""
    doc = Document(io.BytesIO(file_bytes))
    return "\n".join(para.text for para in doc.paragraphs if para.text.strip())


def _download_file(service, file_id: str) -> bytes:
    """Download raw bytes of a Drive file."""
    request = service.files().get_media(fileId=file_id)
    buf = io.BytesIO()
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    return buf.getvalue()


def _export_google_doc(service, file_id: str) -> bytes:
    """Export a native Google Doc as .docx bytes."""
    request = service.files().export_media(
        fileId=file_id,
        mimeType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    buf = io.BytesIO()
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    return buf.getvalue()


# ── Public API ────────────────────────────────────────────────────────────────

def get_new_scripts() -> list[dict]:
    """
    Poll the Google Drive folder and return a list of NEW scripts.

    Each returned dict has:
        {
            "id":      <drive file id>,
            "name":    <file name without extension>,
            "content": <extracted plain text>,
        }
    """
    if not GDRIVE_FOLDER_ID:
        logger.warning("GDRIVE_FOLDER_ID not set — skipping Drive check.")
        return []

    service = _get_drive_service()
    processed = _load_processed_ids()

    # Query all docs in the folder (both .docx uploads and native Google Docs)
    query = (
        f"'{GDRIVE_FOLDER_ID}' in parents and trashed = false and ("
        "mimeType = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'"
        " or mimeType = 'application/msword'"
        " or mimeType = 'application/vnd.google-apps.document'"
        ")"
    )
    results = (
        service.files()
        .list(
            q=query,
            fields="files(id, name, mimeType, createdTime)",
            orderBy="createdTime desc",
            pageSize=50,
        )
        .execute()
    )

    files = results.get("files", [])
    new_scripts = []

    for f in files:
        file_id = f["id"]
        if file_id in processed:
            continue

        logger.info(f"New file detected: {f['name']} ({file_id})")

        try:
            # Export or download depending on type
            if f["mimeType"] == "application/vnd.google-apps.document":
                raw_bytes = _export_google_doc(service, file_id)
            else:
                raw_bytes = _download_file(service, file_id)

            text = _extract_text_from_docx(raw_bytes)

            if not text.strip():
                logger.warning(f"File {f['name']} appears empty — skipping.")
                continue

            # Strip extension for a clean title
            title = os.path.splitext(f["name"])[0]

            new_scripts.append(
                {"id": file_id, "name": title, "content": text}
            )

            # Mark as processed immediately so we don't retry on next poll
            processed.add(file_id)
            _save_processed_ids(processed)

        except Exception as e:
            logger.error(f"Failed to read file {f['name']}: {e}")

    return new_scripts

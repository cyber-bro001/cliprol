"""HTTP routes for video processing."""

from contextlib import aclosing
from uuid import UUID

from fastapi import APIRouter, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, field_validator

from helpers.sse import stream_sse_events
from downloader.url_validation import validate_video_url
from services.processing_service import process_uploaded_video, process_url_video
from services.http_errors import authentication_http_error
from services.project_service import (
    ProjectStateConflictError,
    update_project_status,
    ProjectUnavailableError,
    get_authorized_project_user,
)
from supabase_folder.supabase_client import create_user_client
from settings import settings

router = APIRouter()
SSE_HEADERS = {"Cache-Control": "no-cache"}


class ProcessRequest(BaseModel):
    url: str
    project_id: UUID

    @field_validator("url")
    @classmethod
    def validate_source_url(cls, value: str) -> str:
        return validate_video_url(value)


def sse_response(events):
    return StreamingResponse(
        stream_sse_events(events),
        media_type="text/event-stream",
        headers=SSE_HEADERS,
    )


def extract_bearer_token(authorization: str) -> str:
    scheme, token = authorization.split(" ", 1)
    if scheme.lower() != "bearer" or not token:
        raise ValueError("Invalid authorization scheme")
    return token


def authorize_processing_project(authorization: str, project_id: str):
    try:
        token = extract_bearer_token(authorization)
    except ValueError as exc:
        raise HTTPException(401, "Sign in to access this project.", headers={"Cache-Control": "no-store"}) from exc

    try:
        client = create_user_client(token)
        user = get_authorized_project_user(
            token, project_id, required_status="processing", client=client
        )
    except ProjectUnavailableError as exc:
        raise HTTPException(404, "Project not found or unavailable.", headers={"Cache-Control": "no-store"}) from exc
    except ProjectStateConflictError as exc:
        raise HTTPException(409, "This project is not ready for processing.", headers={"Cache-Control": "no-store"}) from exc
    except Exception as exc:
        raise authentication_http_error(exc, project_id=project_id) from exc
    return user, client


@router.post("/process-url")
async def process_video(request: ProcessRequest, authorization: str = Header(...)):
    project_id = str(request.project_id)
    user, client = authorize_processing_project(authorization, project_id)

    return sse_response(process_url_video(request.url, user.id, project_id, client=client))


@router.post("/upload-video")
async def process_upload(
    file: UploadFile | None = File(None),
    project_id: UUID = Form(...),
    authorization: str = Header(...),
):
    project_id = str(project_id)
    try:
        user, client = authorize_processing_project(authorization, project_id)
    except HTTPException:
        if file is not None:
            await file.close()
        raise

    # Reject input only after ownership is verified, then close the project
    # lifecycle so an invalid upload cannot remain stuck in "processing".
    if file is None:
        update_project_status(project_id, user.id, "error", client=client)
        raise HTTPException(422, "An uploaded video file is required.")

    if file.size is not None and file.size > settings.max_upload_bytes:
        await file.close()
        update_project_status(project_id, user.id, "error", client=client)
        raise HTTPException(413, "Uploaded video exceeds the size limit.")

    async def events():
        try:
            async with aclosing(process_uploaded_video(
                file.file, user.id, project_id, file.filename or "source.mp4", client=client,
                max_upload_bytes=settings.max_upload_bytes,
            )) as processing:
                async for event in processing:
                    yield event
        finally:
            await file.close()

    return sse_response(events())

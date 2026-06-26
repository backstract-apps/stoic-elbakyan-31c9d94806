from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_snap_solve_records(
    request: Request,
    db: Session,
):

    query = db.query(models.SnapSolveRecords)

    snap_solve_records_all = query.all()
    snap_solve_records_all = (
        [new_data.to_dict() for new_data in snap_solve_records_all]
        if snap_solve_records_all
        else snap_solve_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_solve_records_all": snap_solve_records_all},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_snap_puzzles(
    request: Request,
    db: Session,
):

    query = db.query(models.SnapPuzzles)

    snap_puzzles_all = query.all()
    snap_puzzles_all = (
        [new_data.to_dict() for new_data in snap_puzzles_all]
        if snap_puzzles_all
        else snap_puzzles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_puzzles_all": snap_puzzles_all},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_snap_user_stats(
    request: Request,
    db: Session,
):

    query = db.query(models.SnapUserStats)

    snap_user_stats_all = query.all()
    snap_user_stats_all = (
        [new_data.to_dict() for new_data in snap_user_stats_all]
        if snap_user_stats_all
        else snap_user_stats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_user_stats_all": snap_user_stats_all},
    }
    return res


async def get_snap_phrases(
    request: Request,
    db: Session,
):

    query = db.query(models.SnapPhrases)

    snap_phrases_all = query.all()
    snap_phrases_all = (
        [new_data.to_dict() for new_data in snap_phrases_all]
        if snap_phrases_all
        else snap_phrases_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_phrases_all": snap_phrases_all},
    }
    return res


async def get_snap_solve_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapSolveRecords)
    query = query.filter(and_(models.SnapSolveRecords.id == id))

    snap_solve_records_one = query.first()

    snap_solve_records_one = (
        (
            snap_solve_records_one.to_dict()
            if hasattr(snap_solve_records_one, "to_dict")
            else vars(snap_solve_records_one)
        )
        if snap_solve_records_one
        else snap_solve_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_solve_records_one": snap_solve_records_one},
    }
    return res


async def post_snap_solve_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnapSolveRecords,
):
    user_id: Union[int, float] = raw_data.user_id
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    solved: Union[int, float] = raw_data.solved
    attempts_used: Union[int, float] = raw_data.attempts_used
    hint_used: Union[int, float] = raw_data.hint_used
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    share_token: str = raw_data.share_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "solved": solved,
        "user_id": user_id,
        "hint_used": hint_used,
        "puzzle_id": puzzle_id,
        "share_token": share_token,
        "attempts_used": attempts_used,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_snap_solve_records = models.SnapSolveRecords(**record_to_be_added)
    db.add(new_snap_solve_records)
    db.commit()
    db.refresh(new_snap_solve_records)
    snap_solve_records_inserted_record = new_snap_solve_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "snap_solve_records_inserted_record": snap_solve_records_inserted_record
        },
    }
    return res


async def put_snap_solve_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnapSolveRecordsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    solved: Union[int, float] = raw_data.solved
    attempts_used: Union[int, float] = raw_data.attempts_used
    hint_used: Union[int, float] = raw_data.hint_used
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    share_token: str = raw_data.share_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SnapSolveRecords)
    query = query.filter(and_(models.SnapSolveRecords.id == id))
    snap_solve_records_edited_record = query.first()

    if snap_solve_records_edited_record:
        for key, value in {
            "id": id,
            "solved": solved,
            "user_id": user_id,
            "hint_used": hint_used,
            "puzzle_id": puzzle_id,
            "share_token": share_token,
            "attempts_used": attempts_used,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(snap_solve_records_edited_record, key, value)

        db.commit()

        db.refresh(snap_solve_records_edited_record)

        snap_solve_records_edited_record = (
            snap_solve_records_edited_record.to_dict()
            if hasattr(snap_solve_records_edited_record, "to_dict")
            else vars(snap_solve_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_solve_records_edited_record": snap_solve_records_edited_record},
    }
    return res


async def delete_snap_solve_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapSolveRecords)
    query = query.filter(and_(models.SnapSolveRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snap_solve_records_deleted = record_to_delete.to_dict()
    else:
        snap_solve_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_solve_records_deleted": snap_solve_records_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJheXVzaC5zb3RpQG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICJlMmFjMjk5MjNkMDA0MzM5YTkyMjgyY2MzZTdkM2RmZiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBeXVzaFNvdGkiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODMwNzIxNjEsICJleHBpcnlfdGltZSI6IDE3ODMwNzIxNjF94eN5XEqiRy1wFzEYavG0sGQsVYP3W6yevcRG1VUj0EYui2jcy9rD_sfpWJ5zOJfwRs5VpkjgBUuxqmWneyIxAg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_c0c60d1b755246c09a7850170df29c51",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_snap_user_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapUserStats)
    query = query.filter(and_(models.SnapUserStats.id == id))

    snap_user_stats_one = query.first()

    snap_user_stats_one = (
        (
            snap_user_stats_one.to_dict()
            if hasattr(snap_user_stats_one, "to_dict")
            else vars(snap_user_stats_one)
        )
        if snap_user_stats_one
        else snap_user_stats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_user_stats_one": snap_user_stats_one},
    }
    return res


async def get_snap_emoji_options(
    request: Request,
    db: Session,
):

    query = db.query(models.SnapEmojiOptions)

    snap_emoji_options_all = query.all()
    snap_emoji_options_all = (
        [new_data.to_dict() for new_data in snap_emoji_options_all]
        if snap_emoji_options_all
        else snap_emoji_options_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_emoji_options_all": snap_emoji_options_all},
    }
    return res


async def get_snap_emoji_options_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapEmojiOptions)
    query = query.filter(and_(models.SnapEmojiOptions.id == id))

    snap_emoji_options_one = query.first()

    snap_emoji_options_one = (
        (
            snap_emoji_options_one.to_dict()
            if hasattr(snap_emoji_options_one, "to_dict")
            else vars(snap_emoji_options_one)
        )
        if snap_emoji_options_one
        else snap_emoji_options_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_emoji_options_one": snap_emoji_options_one},
    }
    return res


async def post_snap_emoji_options(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnapEmojiOptions,
):
    phrase_id: Union[int, float] = raw_data.phrase_id
    emoji_char: str = raw_data.emoji_char
    label: str = raw_data.label
    is_correct: Union[int, float] = raw_data.is_correct
    distractor_for_phrase_id: Union[int, float] = raw_data.distractor_for_phrase_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "label": label,
        "phrase_id": phrase_id,
        "emoji_char": emoji_char,
        "is_correct": is_correct,
        "created_at_dt": created_at_dt,
        "distractor_for_phrase_id": distractor_for_phrase_id,
    }
    new_snap_emoji_options = models.SnapEmojiOptions(**record_to_be_added)
    db.add(new_snap_emoji_options)
    db.commit()
    db.refresh(new_snap_emoji_options)
    snap_emoji_options_inserted_record = new_snap_emoji_options.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "snap_emoji_options_inserted_record": snap_emoji_options_inserted_record
        },
    }
    return res


async def post_snap_user_stats(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnapUserStats,
):
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    last_solved_date_dt: str = convert_to_datetime(raw_data.last_solved_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "last_solved_date_dt": last_solved_date_dt,
    }
    new_snap_user_stats = models.SnapUserStats(**record_to_be_added)
    db.add(new_snap_user_stats)
    db.commit()
    db.refresh(new_snap_user_stats)
    snap_user_stats_inserted_record = new_snap_user_stats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_user_stats_inserted_record": snap_user_stats_inserted_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """xiCeJY-zDlL2txT6j6uPEJFvgImgT7tNQEQKv_ke9nE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_snap_phrases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapPhrases)
    query = query.filter(and_(models.SnapPhrases.id == id))

    snap_phrases_one = query.first()

    snap_phrases_one = (
        (
            snap_phrases_one.to_dict()
            if hasattr(snap_phrases_one, "to_dict")
            else vars(snap_phrases_one)
        )
        if snap_phrases_one
        else snap_phrases_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_phrases_one": snap_phrases_one},
    }
    return res


async def post_snap_phrases(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnapPhrases,
):
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    template: str = raw_data.template
    position: Union[int, float] = raw_data.position
    correct_emoji_sequence: str = raw_data.correct_emoji_sequence
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "position": position,
        "template": template,
        "puzzle_id": puzzle_id,
        "created_at_dt": created_at_dt,
        "correct_emoji_sequence": correct_emoji_sequence,
    }
    new_snap_phrases = models.SnapPhrases(**record_to_be_added)
    db.add(new_snap_phrases)
    db.commit()
    db.refresh(new_snap_phrases)
    snap_phrases_inserted_record = new_snap_phrases.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_phrases_inserted_record": snap_phrases_inserted_record},
    }
    return res


async def put_snap_phrases_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnapPhrasesId,
):
    id: str = raw_data.id
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    template: str = raw_data.template
    position: Union[int, float] = raw_data.position
    correct_emoji_sequence: str = raw_data.correct_emoji_sequence
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SnapPhrases)
    query = query.filter(and_(models.SnapPhrases.id == id))
    snap_phrases_edited_record = query.first()

    if snap_phrases_edited_record:
        for key, value in {
            "id": id,
            "position": position,
            "template": template,
            "puzzle_id": puzzle_id,
            "created_at_dt": created_at_dt,
            "correct_emoji_sequence": correct_emoji_sequence,
        }.items():
            setattr(snap_phrases_edited_record, key, value)

        db.commit()

        db.refresh(snap_phrases_edited_record)

        snap_phrases_edited_record = (
            snap_phrases_edited_record.to_dict()
            if hasattr(snap_phrases_edited_record, "to_dict")
            else vars(snap_phrases_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_phrases_edited_record": snap_phrases_edited_record},
    }
    return res


async def delete_snap_phrases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapPhrases)
    query = query.filter(and_(models.SnapPhrases.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snap_phrases_deleted = record_to_delete.to_dict()
    else:
        snap_phrases_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_phrases_deleted": snap_phrases_deleted},
    }
    return res


async def get_snap_puzzles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapPuzzles)
    query = query.filter(and_(models.SnapPuzzles.id == id))

    snap_puzzles_one = query.first()

    snap_puzzles_one = (
        (
            snap_puzzles_one.to_dict()
            if hasattr(snap_puzzles_one, "to_dict")
            else vars(snap_puzzles_one)
        )
        if snap_puzzles_one
        else snap_puzzles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_puzzles_one": snap_puzzles_one},
    }
    return res


async def post_snap_puzzles(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnapPuzzles,
):
    title: str = raw_data.title
    category: str = raw_data.category
    publish_date_dt: str = convert_to_datetime(raw_data.publish_date_dt)
    status: str = raw_data.status
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "category": category,
        "created_by": created_by,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "publish_date_dt": publish_date_dt,
    }
    new_snap_puzzles = models.SnapPuzzles(**record_to_be_added)
    db.add(new_snap_puzzles)
    db.commit()
    db.refresh(new_snap_puzzles)
    snap_puzzles_inserted_record = new_snap_puzzles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_puzzles_inserted_record": snap_puzzles_inserted_record},
    }
    return res


async def put_snap_puzzles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnapPuzzlesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    category: str = raw_data.category
    publish_date_dt: str = convert_to_datetime(raw_data.publish_date_dt)
    status: str = raw_data.status
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SnapPuzzles)
    query = query.filter(and_(models.SnapPuzzles.id == id))
    snap_puzzles_edited_record = query.first()

    if snap_puzzles_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "category": category,
            "created_by": created_by,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "publish_date_dt": publish_date_dt,
        }.items():
            setattr(snap_puzzles_edited_record, key, value)

        db.commit()

        db.refresh(snap_puzzles_edited_record)

        snap_puzzles_edited_record = (
            snap_puzzles_edited_record.to_dict()
            if hasattr(snap_puzzles_edited_record, "to_dict")
            else vars(snap_puzzles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_puzzles_edited_record": snap_puzzles_edited_record},
    }
    return res


async def delete_snap_puzzles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapPuzzles)
    query = query.filter(and_(models.SnapPuzzles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snap_puzzles_deleted = record_to_delete.to_dict()
    else:
        snap_puzzles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_puzzles_deleted": snap_puzzles_deleted},
    }
    return res


async def put_snap_emoji_options_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnapEmojiOptionsId,
):
    id: str = raw_data.id
    phrase_id: Union[int, float] = raw_data.phrase_id
    emoji_char: str = raw_data.emoji_char
    label: str = raw_data.label
    is_correct: Union[int, float] = raw_data.is_correct
    distractor_for_phrase_id: Union[int, float] = raw_data.distractor_for_phrase_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SnapEmojiOptions)
    query = query.filter(and_(models.SnapEmojiOptions.id == id))
    snap_emoji_options_edited_record = query.first()

    if snap_emoji_options_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "phrase_id": phrase_id,
            "emoji_char": emoji_char,
            "is_correct": is_correct,
            "created_at_dt": created_at_dt,
            "distractor_for_phrase_id": distractor_for_phrase_id,
        }.items():
            setattr(snap_emoji_options_edited_record, key, value)

        db.commit()

        db.refresh(snap_emoji_options_edited_record)

        snap_emoji_options_edited_record = (
            snap_emoji_options_edited_record.to_dict()
            if hasattr(snap_emoji_options_edited_record, "to_dict")
            else vars(snap_emoji_options_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_emoji_options_edited_record": snap_emoji_options_edited_record},
    }
    return res


async def delete_snap_emoji_options_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapEmojiOptions)
    query = query.filter(and_(models.SnapEmojiOptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snap_emoji_options_deleted = record_to_delete.to_dict()
    else:
        snap_emoji_options_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_emoji_options_deleted": snap_emoji_options_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """xiCeJY-zDlL2txT6j6uPEJFvgImgT7tNQEQKv_ke9nE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def put_snap_user_stats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnapUserStatsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    longest_streak: Union[int, float] = raw_data.longest_streak
    last_solved_date_dt: str = convert_to_datetime(raw_data.last_solved_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SnapUserStats)
    query = query.filter(and_(models.SnapUserStats.id == id))
    snap_user_stats_edited_record = query.first()

    if snap_user_stats_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
            "last_solved_date_dt": last_solved_date_dt,
        }.items():
            setattr(snap_user_stats_edited_record, key, value)

        db.commit()

        db.refresh(snap_user_stats_edited_record)

        snap_user_stats_edited_record = (
            snap_user_stats_edited_record.to_dict()
            if hasattr(snap_user_stats_edited_record, "to_dict")
            else vars(snap_user_stats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_user_stats_edited_record": snap_user_stats_edited_record},
    }
    return res


async def delete_snap_user_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SnapUserStats)
    query = query.filter(and_(models.SnapUserStats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snap_user_stats_deleted = record_to_delete.to_dict()
    else:
        snap_user_stats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snap_user_stats_deleted": snap_user_stats_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """xiCeJY-zDlL2txT6j6uPEJFvgImgT7tNQEQKv_ke9nE=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res

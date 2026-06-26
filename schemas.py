from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class SnapEmojiOptions(BaseModel):
    phrase_id: int
    emoji_char: str
    label: Optional[str]=None
    is_correct: int
    distractor_for_phrase_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSnapEmojiOptions(BaseModel):
    phrase_id: int
    emoji_char: str
    label: Optional[str]=None
    is_correct: int
    distractor_for_phrase_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SnapPhrases(BaseModel):
    puzzle_id: int
    template: str
    position: int
    correct_emoji_sequence: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSnapPhrases(BaseModel):
    puzzle_id: int
    template: str
    position: int
    correct_emoji_sequence: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SnapPuzzles(BaseModel):
    title: str
    category: str
    publish_date_dt: Any
    status: str
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSnapPuzzles(BaseModel):
    title: str
    category: str
    publish_date_dt: Any
    status: str
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SnapSolveRecords(BaseModel):
    user_id: Optional[Union[int, float]]=None
    puzzle_id: int
    solved: int
    attempts_used: int
    hint_used: int
    completed_at_dt: Optional[Any]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSnapSolveRecords(BaseModel):
    user_id: Optional[Union[int, float]]=None
    puzzle_id: int
    solved: int
    attempts_used: int
    hint_used: int
    completed_at_dt: Optional[Any]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SnapUserStats(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_solved_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSnapUserStats(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_solved_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnapSolveRecords(BaseModel):
    user_id: Optional[Union[int, float]]=None
    puzzle_id: Union[int, float] = Field(...)
    solved: Union[int, float] = Field(...)
    attempts_used: Union[int, float] = Field(...)
    hint_used: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSnapSolveRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    puzzle_id: Union[int, float] = Field(...)
    solved: Union[int, float] = Field(...)
    attempts_used: Union[int, float] = Field(...)
    hint_used: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnapEmojiOptions(BaseModel):
    phrase_id: Union[int, float] = Field(...)
    emoji_char: str = Field(..., max_length=10)
    label: Optional[str]=None
    is_correct: Union[int, float] = Field(...)
    distractor_for_phrase_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnapUserStats(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_solved_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnapPhrases(BaseModel):
    puzzle_id: Union[int, float] = Field(...)
    template: str = Field(..., max_length=100)
    position: Union[int, float] = Field(...)
    correct_emoji_sequence: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSnapPhrasesId(BaseModel):
    id: str = Field(..., max_length=100)
    puzzle_id: Union[int, float] = Field(...)
    template: str = Field(..., max_length=100)
    position: Union[int, float] = Field(...)
    correct_emoji_sequence: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnapPuzzles(BaseModel):
    title: str = Field(..., max_length=255)
    category: str = Field(..., max_length=50)
    publish_date_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSnapPuzzlesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    category: str = Field(..., max_length=50)
    publish_date_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSnapEmojiOptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    phrase_id: Union[int, float] = Field(...)
    emoji_char: str = Field(..., max_length=10)
    label: Optional[str]=None
    is_correct: Union[int, float] = Field(...)
    distractor_for_phrase_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutSnapUserStatsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    longest_streak: Optional[Union[int, float]]=None
    last_solved_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnapSolveRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_snap_solve_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnapSolveRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_snap_solve_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnapUserStatsIdQueryParams(BaseModel):
    """Query parameter validation for get_snap_user_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnapEmojiOptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_snap_emoji_options_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnapPhrasesIdQueryParams(BaseModel):
    """Query parameter validation for get_snap_phrases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnapPhrasesIdQueryParams(BaseModel):
    """Query parameter validation for delete_snap_phrases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnapPuzzlesIdQueryParams(BaseModel):
    """Query parameter validation for get_snap_puzzles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnapPuzzlesIdQueryParams(BaseModel):
    """Query parameter validation for delete_snap_puzzles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnapEmojiOptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_snap_emoji_options_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnapUserStatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_snap_user_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

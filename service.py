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


async def get_cuisine_spotlights(
    request: Request,
    db: Session,
):

    query = db.query(models.CuisineSpotlights)

    cuisine_spotlights_all = query.all()
    cuisine_spotlights_all = (
        [new_data.to_dict() for new_data in cuisine_spotlights_all]
        if cuisine_spotlights_all
        else cuisine_spotlights_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisine_spotlights_all": cuisine_spotlights_all},
    }
    return res


async def get_cuisine_spotlights_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CuisineSpotlights)
    query = query.filter(and_(models.CuisineSpotlights.id == id))

    cuisine_spotlights_one = query.first()

    cuisine_spotlights_one = (
        (
            cuisine_spotlights_one.to_dict()
            if hasattr(cuisine_spotlights_one, "to_dict")
            else vars(cuisine_spotlights_one)
        )
        if cuisine_spotlights_one
        else cuisine_spotlights_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisine_spotlights_one": cuisine_spotlights_one},
    }
    return res


async def post_cuisine_spotlights(
    request: Request,
    db: Session,
    raw_data: schemas.PostCuisineSpotlights,
):
    cuisine_category_id: Union[int, float] = raw_data.cuisine_category_id
    title: str = raw_data.title
    body: str = raw_data.body
    cover_image_url: str = raw_data.cover_image_url
    is_active: Union[int, float] = raw_data.is_active
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cover_image_url": cover_image_url,
        "published_at_dt": published_at_dt,
        "cuisine_category_id": cuisine_category_id,
    }
    new_cuisine_spotlights = models.CuisineSpotlights(**record_to_be_added)
    db.add(new_cuisine_spotlights)
    db.commit()
    db.refresh(new_cuisine_spotlights)
    cuisine_spotlights_inserted_record = new_cuisine_spotlights.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "cuisine_spotlights_inserted_record": cuisine_spotlights_inserted_record
        },
    }
    return res


async def put_cuisine_spotlights_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCuisineSpotlightsId,
):
    id: str = raw_data.id
    cuisine_category_id: Union[int, float] = raw_data.cuisine_category_id
    title: str = raw_data.title
    body: str = raw_data.body
    cover_image_url: str = raw_data.cover_image_url
    is_active: Union[int, float] = raw_data.is_active
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CuisineSpotlights)
    query = query.filter(and_(models.CuisineSpotlights.id == id))
    cuisine_spotlights_edited_record = query.first()

    if cuisine_spotlights_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cover_image_url": cover_image_url,
            "published_at_dt": published_at_dt,
            "cuisine_category_id": cuisine_category_id,
        }.items():
            setattr(cuisine_spotlights_edited_record, key, value)

        db.commit()

        db.refresh(cuisine_spotlights_edited_record)

        cuisine_spotlights_edited_record = (
            cuisine_spotlights_edited_record.to_dict()
            if hasattr(cuisine_spotlights_edited_record, "to_dict")
            else vars(cuisine_spotlights_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisine_spotlights_edited_record": cuisine_spotlights_edited_record},
    }
    return res


async def delete_cuisine_spotlights_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CuisineSpotlights)
    query = query.filter(and_(models.CuisineSpotlights.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cuisine_spotlights_deleted = record_to_delete.to_dict()
    else:
        cuisine_spotlights_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisine_spotlights_deleted": cuisine_spotlights_deleted},
    }
    return res


async def get_dietary_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.DietaryTags)

    dietary_tags_all = query.all()
    dietary_tags_all = (
        [new_data.to_dict() for new_data in dietary_tags_all]
        if dietary_tags_all
        else dietary_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dietary_tags_all": dietary_tags_all},
    }
    return res


async def get_dietary_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DietaryTags)
    query = query.filter(and_(models.DietaryTags.id == id))

    dietary_tags_one = query.first()

    dietary_tags_one = (
        (
            dietary_tags_one.to_dict()
            if hasattr(dietary_tags_one, "to_dict")
            else vars(dietary_tags_one)
        )
        if dietary_tags_one
        else dietary_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dietary_tags_one": dietary_tags_one},
    }
    return res


async def post_dietary_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostDietaryTags,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {"name": name, "slug": slug, "created_at_dt": created_at_dt}
    new_dietary_tags = models.DietaryTags(**record_to_be_added)
    db.add(new_dietary_tags)
    db.commit()
    db.refresh(new_dietary_tags)
    dietary_tags_inserted_record = new_dietary_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dietary_tags_inserted_record": dietary_tags_inserted_record},
    }
    return res


async def put_dietary_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDietaryTagsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DietaryTags)
    query = query.filter(and_(models.DietaryTags.id == id))
    dietary_tags_edited_record = query.first()

    if dietary_tags_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(dietary_tags_edited_record, key, value)

        db.commit()

        db.refresh(dietary_tags_edited_record)

        dietary_tags_edited_record = (
            dietary_tags_edited_record.to_dict()
            if hasattr(dietary_tags_edited_record, "to_dict")
            else vars(dietary_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dietary_tags_edited_record": dietary_tags_edited_record},
    }
    return res


async def delete_dietary_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DietaryTags)
    query = query.filter(and_(models.DietaryTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        dietary_tags_deleted = record_to_delete.to_dict()
    else:
        dietary_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dietary_tags_deleted": dietary_tags_deleted},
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

    secret_key = """4xLIJsb3aCNt3nvLvlSsv1clxcG4bKfbkQ7CdVeWCWU="""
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


async def get_user_follows(
    request: Request,
    db: Session,
):

    query = db.query(models.UserFollows)

    user_follows_all = query.all()
    user_follows_all = (
        [new_data.to_dict() for new_data in user_follows_all]
        if user_follows_all
        else user_follows_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_all": user_follows_all},
    }
    return res


async def get_user_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFollows)
    query = query.filter(and_(models.UserFollows.id == id))

    user_follows_one = query.first()

    user_follows_one = (
        (
            user_follows_one.to_dict()
            if hasattr(user_follows_one, "to_dict")
            else vars(user_follows_one)
        )
        if user_follows_one
        else user_follows_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_one": user_follows_one},
    }
    return res


async def post_user_follows(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserFollows,
):
    follower_id: Union[int, float] = raw_data.follower_id
    following_id: Union[int, float] = raw_data.following_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "follower_id": follower_id,
        "following_id": following_id,
        "created_at_dt": created_at_dt,
    }
    new_user_follows = models.UserFollows(**record_to_be_added)
    db.add(new_user_follows)
    db.commit()
    db.refresh(new_user_follows)
    user_follows_inserted_record = new_user_follows.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_inserted_record": user_follows_inserted_record},
    }
    return res


async def put_user_follows_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserFollowsId,
):
    id: str = raw_data.id
    follower_id: Union[int, float] = raw_data.follower_id
    following_id: Union[int, float] = raw_data.following_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserFollows)
    query = query.filter(and_(models.UserFollows.id == id))
    user_follows_edited_record = query.first()

    if user_follows_edited_record:
        for key, value in {
            "id": id,
            "follower_id": follower_id,
            "following_id": following_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_follows_edited_record, key, value)

        db.commit()

        db.refresh(user_follows_edited_record)

        user_follows_edited_record = (
            user_follows_edited_record.to_dict()
            if hasattr(user_follows_edited_record, "to_dict")
            else vars(user_follows_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_edited_record": user_follows_edited_record},
    }
    return res


async def get_recipe_dietary_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.RecipeDietaryTags)

    recipe_dietary_tags_all = query.all()
    recipe_dietary_tags_all = (
        [new_data.to_dict() for new_data in recipe_dietary_tags_all]
        if recipe_dietary_tags_all
        else recipe_dietary_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_dietary_tags_all": recipe_dietary_tags_all},
    }
    return res


async def get_recipe_dietary_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeDietaryTags)
    query = query.filter(and_(models.RecipeDietaryTags.id == id))

    recipe_dietary_tags_one = query.first()

    recipe_dietary_tags_one = (
        (
            recipe_dietary_tags_one.to_dict()
            if hasattr(recipe_dietary_tags_one, "to_dict")
            else vars(recipe_dietary_tags_one)
        )
        if recipe_dietary_tags_one
        else recipe_dietary_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_dietary_tags_one": recipe_dietary_tags_one},
    }
    return res


async def post_recipe_dietary_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecipeDietaryTags,
):
    recipe_id: Union[int, float] = raw_data.recipe_id
    dietary_tag_id: Union[int, float] = raw_data.dietary_tag_id

    record_to_be_added = {"recipe_id": recipe_id, "dietary_tag_id": dietary_tag_id}
    new_recipe_dietary_tags = models.RecipeDietaryTags(**record_to_be_added)
    db.add(new_recipe_dietary_tags)
    db.commit()
    db.refresh(new_recipe_dietary_tags)
    recipe_dietary_tags_inserted_record = new_recipe_dietary_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "recipe_dietary_tags_inserted_record": recipe_dietary_tags_inserted_record
        },
    }
    return res


async def put_recipe_dietary_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecipeDietaryTagsId,
):
    id: str = raw_data.id
    recipe_id: Union[int, float] = raw_data.recipe_id
    dietary_tag_id: Union[int, float] = raw_data.dietary_tag_id

    query = db.query(models.RecipeDietaryTags)
    query = query.filter(and_(models.RecipeDietaryTags.id == id))
    recipe_dietary_tags_edited_record = query.first()

    if recipe_dietary_tags_edited_record:
        for key, value in {
            "id": id,
            "recipe_id": recipe_id,
            "dietary_tag_id": dietary_tag_id,
        }.items():
            setattr(recipe_dietary_tags_edited_record, key, value)

        db.commit()

        db.refresh(recipe_dietary_tags_edited_record)

        recipe_dietary_tags_edited_record = (
            recipe_dietary_tags_edited_record.to_dict()
            if hasattr(recipe_dietary_tags_edited_record, "to_dict")
            else vars(recipe_dietary_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "recipe_dietary_tags_edited_record": recipe_dietary_tags_edited_record
        },
    }
    return res


async def get_cuisine_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.CuisineCategories)

    cuisine_categories_all = query.all()
    cuisine_categories_all = (
        [new_data.to_dict() for new_data in cuisine_categories_all]
        if cuisine_categories_all
        else cuisine_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisine_categories_all": cuisine_categories_all},
    }
    return res


async def get_cuisine_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CuisineCategories)
    query = query.filter(and_(models.CuisineCategories.id == id))

    cuisine_categories_one = query.first()

    cuisine_categories_one = (
        (
            cuisine_categories_one.to_dict()
            if hasattr(cuisine_categories_one, "to_dict")
            else vars(cuisine_categories_one)
        )
        if cuisine_categories_one
        else cuisine_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisine_categories_one": cuisine_categories_one},
    }
    return res


async def post_cuisine_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCuisineCategories,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    cover_image_url: str = raw_data.cover_image_url
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "description": description,
        "is_featured": is_featured,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cover_image_url": cover_image_url,
    }
    new_cuisine_categories = models.CuisineCategories(**record_to_be_added)
    db.add(new_cuisine_categories)
    db.commit()
    db.refresh(new_cuisine_categories)
    cuisine_categories_inserted_record = new_cuisine_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "cuisine_categories_inserted_record": cuisine_categories_inserted_record
        },
    }
    return res


async def put_cuisine_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCuisineCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    description: str = raw_data.description
    cover_image_url: str = raw_data.cover_image_url
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CuisineCategories)
    query = query.filter(and_(models.CuisineCategories.id == id))
    cuisine_categories_edited_record = query.first()

    if cuisine_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "description": description,
            "is_featured": is_featured,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cover_image_url": cover_image_url,
        }.items():
            setattr(cuisine_categories_edited_record, key, value)

        db.commit()

        db.refresh(cuisine_categories_edited_record)

        cuisine_categories_edited_record = (
            cuisine_categories_edited_record.to_dict()
            if hasattr(cuisine_categories_edited_record, "to_dict")
            else vars(cuisine_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisine_categories_edited_record": cuisine_categories_edited_record},
    }
    return res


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


async def delete_recipe_dietary_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeDietaryTags)
    query = query.filter(and_(models.RecipeDietaryTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recipe_dietary_tags_deleted = record_to_delete.to_dict()
    else:
        recipe_dietary_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_dietary_tags_deleted": recipe_dietary_tags_deleted},
    }
    return res


async def get_collection_recipes(
    request: Request,
    db: Session,
):

    query = db.query(models.CollectionRecipes)

    collection_recipes_all = query.all()
    collection_recipes_all = (
        [new_data.to_dict() for new_data in collection_recipes_all]
        if collection_recipes_all
        else collection_recipes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_recipes_all": collection_recipes_all},
    }
    return res


async def get_collection_recipes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CollectionRecipes)
    query = query.filter(and_(models.CollectionRecipes.id == id))

    collection_recipes_one = query.first()

    collection_recipes_one = (
        (
            collection_recipes_one.to_dict()
            if hasattr(collection_recipes_one, "to_dict")
            else vars(collection_recipes_one)
        )
        if collection_recipes_one
        else collection_recipes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_recipes_one": collection_recipes_one},
    }
    return res


async def post_collection_recipes(
    request: Request,
    db: Session,
    raw_data: schemas.PostCollectionRecipes,
):
    collection_id: Union[int, float] = raw_data.collection_id
    recipe_id: Union[int, float] = raw_data.recipe_id
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    record_to_be_added = {
        "recipe_id": recipe_id,
        "added_at_dt": added_at_dt,
        "collection_id": collection_id,
    }
    new_collection_recipes = models.CollectionRecipes(**record_to_be_added)
    db.add(new_collection_recipes)
    db.commit()
    db.refresh(new_collection_recipes)
    collection_recipes_inserted_record = new_collection_recipes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "collection_recipes_inserted_record": collection_recipes_inserted_record
        },
    }
    return res


async def put_collection_recipes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCollectionRecipesId,
):
    id: str = raw_data.id
    collection_id: Union[int, float] = raw_data.collection_id
    recipe_id: Union[int, float] = raw_data.recipe_id
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    query = db.query(models.CollectionRecipes)
    query = query.filter(and_(models.CollectionRecipes.id == id))
    collection_recipes_edited_record = query.first()

    if collection_recipes_edited_record:
        for key, value in {
            "id": id,
            "recipe_id": recipe_id,
            "added_at_dt": added_at_dt,
            "collection_id": collection_id,
        }.items():
            setattr(collection_recipes_edited_record, key, value)

        db.commit()

        db.refresh(collection_recipes_edited_record)

        collection_recipes_edited_record = (
            collection_recipes_edited_record.to_dict()
            if hasattr(collection_recipes_edited_record, "to_dict")
            else vars(collection_recipes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_recipes_edited_record": collection_recipes_edited_record},
    }
    return res


async def get_recipe_steps(
    request: Request,
    db: Session,
):

    query = db.query(models.RecipeSteps)

    recipe_steps_all = query.all()
    recipe_steps_all = (
        [new_data.to_dict() for new_data in recipe_steps_all]
        if recipe_steps_all
        else recipe_steps_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_steps_all": recipe_steps_all},
    }
    return res


async def get_recipe_steps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeSteps)
    query = query.filter(and_(models.RecipeSteps.id == id))

    recipe_steps_one = query.first()

    recipe_steps_one = (
        (
            recipe_steps_one.to_dict()
            if hasattr(recipe_steps_one, "to_dict")
            else vars(recipe_steps_one)
        )
        if recipe_steps_one
        else recipe_steps_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_steps_one": recipe_steps_one},
    }
    return res


async def post_recipe_steps(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecipeSteps,
):
    recipe_id: Union[int, float] = raw_data.recipe_id
    step_number: Union[int, float] = raw_data.step_number
    instruction: str = raw_data.instruction
    image_url: str = raw_data.image_url

    record_to_be_added = {
        "image_url": image_url,
        "recipe_id": recipe_id,
        "instruction": instruction,
        "step_number": step_number,
    }
    new_recipe_steps = models.RecipeSteps(**record_to_be_added)
    db.add(new_recipe_steps)
    db.commit()
    db.refresh(new_recipe_steps)
    recipe_steps_inserted_record = new_recipe_steps.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_steps_inserted_record": recipe_steps_inserted_record},
    }
    return res


async def put_recipe_steps_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecipeStepsId,
):
    id: str = raw_data.id
    recipe_id: Union[int, float] = raw_data.recipe_id
    step_number: Union[int, float] = raw_data.step_number
    instruction: str = raw_data.instruction
    image_url: str = raw_data.image_url

    query = db.query(models.RecipeSteps)
    query = query.filter(and_(models.RecipeSteps.id == id))
    recipe_steps_edited_record = query.first()

    if recipe_steps_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "recipe_id": recipe_id,
            "instruction": instruction,
            "step_number": step_number,
        }.items():
            setattr(recipe_steps_edited_record, key, value)

        db.commit()

        db.refresh(recipe_steps_edited_record)

        recipe_steps_edited_record = (
            recipe_steps_edited_record.to_dict()
            if hasattr(recipe_steps_edited_record, "to_dict")
            else vars(recipe_steps_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_steps_edited_record": recipe_steps_edited_record},
    }
    return res


async def delete_recipe_steps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeSteps)
    query = query.filter(and_(models.RecipeSteps.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recipe_steps_deleted = record_to_delete.to_dict()
    else:
        recipe_steps_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_steps_deleted": recipe_steps_deleted},
    }
    return res


async def get_recipes(
    request: Request,
    db: Session,
):

    query = db.query(models.Recipes)

    recipes_all = query.all()
    recipes_all = (
        [new_data.to_dict() for new_data in recipes_all] if recipes_all else recipes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipes_all": recipes_all},
    }
    return res


async def get_recipes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Recipes)
    query = query.filter(and_(models.Recipes.id == id))

    recipes_one = query.first()

    recipes_one = (
        (
            recipes_one.to_dict()
            if hasattr(recipes_one, "to_dict")
            else vars(recipes_one)
        )
        if recipes_one
        else recipes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipes_one": recipes_one},
    }
    return res


async def post_recipes(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecipes,
):
    author_id: Union[int, float] = raw_data.author_id
    title: str = raw_data.title
    description: str = raw_data.description
    cultural_context: str = raw_data.cultural_context
    prep_time_minutes: Union[int, float] = raw_data.prep_time_minutes
    cook_time_minutes: Union[int, float] = raw_data.cook_time_minutes
    servings: Union[int, float] = raw_data.servings
    difficulty: str = raw_data.difficulty
    hero_image_url: str = raw_data.hero_image_url
    status: str = raw_data.status
    is_featured: Union[int, float] = raw_data.is_featured
    view_count: Union[int, float] = raw_data.view_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "servings": servings,
        "author_id": author_id,
        "difficulty": difficulty,
        "view_count": view_count,
        "description": description,
        "is_featured": is_featured,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "hero_image_url": hero_image_url,
        "cultural_context": cultural_context,
        "cook_time_minutes": cook_time_minutes,
        "prep_time_minutes": prep_time_minutes,
    }
    new_recipes = models.Recipes(**record_to_be_added)
    db.add(new_recipes)
    db.commit()
    db.refresh(new_recipes)
    recipes_inserted_record = new_recipes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipes_inserted_record": recipes_inserted_record},
    }
    return res


async def put_recipes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecipesId,
):
    id: str = raw_data.id
    author_id: Union[int, float] = raw_data.author_id
    title: str = raw_data.title
    description: str = raw_data.description
    cultural_context: str = raw_data.cultural_context
    prep_time_minutes: Union[int, float] = raw_data.prep_time_minutes
    cook_time_minutes: Union[int, float] = raw_data.cook_time_minutes
    servings: Union[int, float] = raw_data.servings
    difficulty: str = raw_data.difficulty
    hero_image_url: str = raw_data.hero_image_url
    status: str = raw_data.status
    is_featured: Union[int, float] = raw_data.is_featured
    view_count: Union[int, float] = raw_data.view_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Recipes)
    query = query.filter(and_(models.Recipes.id == id))
    recipes_edited_record = query.first()

    if recipes_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "servings": servings,
            "author_id": author_id,
            "difficulty": difficulty,
            "view_count": view_count,
            "description": description,
            "is_featured": is_featured,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "hero_image_url": hero_image_url,
            "cultural_context": cultural_context,
            "cook_time_minutes": cook_time_minutes,
            "prep_time_minutes": prep_time_minutes,
        }.items():
            setattr(recipes_edited_record, key, value)

        db.commit()

        db.refresh(recipes_edited_record)

        recipes_edited_record = (
            recipes_edited_record.to_dict()
            if hasattr(recipes_edited_record, "to_dict")
            else vars(recipes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipes_edited_record": recipes_edited_record},
    }
    return res


async def delete_recipes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Recipes)
    query = query.filter(and_(models.Recipes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recipes_deleted = record_to_delete.to_dict()
    else:
        recipes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipes_deleted": recipes_deleted},
    }
    return res


async def get_user_cuisine_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserCuisinePreferences)

    user_cuisine_preferences_all = query.all()
    user_cuisine_preferences_all = (
        [new_data.to_dict() for new_data in user_cuisine_preferences_all]
        if user_cuisine_preferences_all
        else user_cuisine_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_cuisine_preferences_all": user_cuisine_preferences_all},
    }
    return res


async def get_user_cuisine_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserCuisinePreferences)
    query = query.filter(and_(models.UserCuisinePreferences.id == id))

    user_cuisine_preferences_one = query.first()

    user_cuisine_preferences_one = (
        (
            user_cuisine_preferences_one.to_dict()
            if hasattr(user_cuisine_preferences_one, "to_dict")
            else vars(user_cuisine_preferences_one)
        )
        if user_cuisine_preferences_one
        else user_cuisine_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_cuisine_preferences_one": user_cuisine_preferences_one},
    }
    return res


async def post_user_cuisine_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserCuisinePreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    cuisine_category_id: Union[int, float] = raw_data.cuisine_category_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "cuisine_category_id": cuisine_category_id,
    }
    new_user_cuisine_preferences = models.UserCuisinePreferences(**record_to_be_added)
    db.add(new_user_cuisine_preferences)
    db.commit()
    db.refresh(new_user_cuisine_preferences)
    user_cuisine_preferences_inserted_record = new_user_cuisine_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_cuisine_preferences_inserted_record": user_cuisine_preferences_inserted_record
        },
    }
    return res


async def put_user_cuisine_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserCuisinePreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    cuisine_category_id: Union[int, float] = raw_data.cuisine_category_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserCuisinePreferences)
    query = query.filter(and_(models.UserCuisinePreferences.id == id))
    user_cuisine_preferences_edited_record = query.first()

    if user_cuisine_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "cuisine_category_id": cuisine_category_id,
        }.items():
            setattr(user_cuisine_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_cuisine_preferences_edited_record)

        user_cuisine_preferences_edited_record = (
            user_cuisine_preferences_edited_record.to_dict()
            if hasattr(user_cuisine_preferences_edited_record, "to_dict")
            else vars(user_cuisine_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_cuisine_preferences_edited_record": user_cuisine_preferences_edited_record
        },
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    recipe_id: Union[int, float] = raw_data.recipe_id
    user_id: Union[int, float] = raw_data.user_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    photo_url: str = raw_data.photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "user_id": user_id,
        "photo_url": photo_url,
        "recipe_id": recipe_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    recipe_id: Union[int, float] = raw_data.recipe_id
    user_id: Union[int, float] = raw_data.user_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    photo_url: str = raw_data.photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "user_id": user_id,
            "photo_url": photo_url,
            "recipe_id": recipe_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    country_of_origin: str = raw_data.country_of_origin
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "bio": bio,
        "role": role,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "country_of_origin": country_of_origin,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    country_of_origin: str = raw_data.country_of_origin
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "role": role,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "country_of_origin": country_of_origin,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_collections(
    request: Request,
    db: Session,
):

    query = db.query(models.Collections)

    collections_all = query.all()
    collections_all = (
        [new_data.to_dict() for new_data in collections_all]
        if collections_all
        else collections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_all": collections_all},
    }
    return res


async def get_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Collections)
    query = query.filter(and_(models.Collections.id == id))

    collections_one = query.first()

    collections_one = (
        (
            collections_one.to_dict()
            if hasattr(collections_one, "to_dict")
            else vars(collections_one)
        )
        if collections_one
        else collections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_one": collections_one},
    }
    return res


async def post_collections(
    request: Request,
    db: Session,
    raw_data: schemas.PostCollections,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    description: str = raw_data.description
    is_public: Union[int, float] = raw_data.is_public
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "is_public": is_public,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_collections = models.Collections(**record_to_be_added)
    db.add(new_collections)
    db.commit()
    db.refresh(new_collections)
    collections_inserted_record = new_collections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_inserted_record": collections_inserted_record},
    }
    return res


async def put_collections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCollectionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    description: str = raw_data.description
    is_public: Union[int, float] = raw_data.is_public
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Collections)
    query = query.filter(and_(models.Collections.id == id))
    collections_edited_record = query.first()

    if collections_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "is_public": is_public,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(collections_edited_record, key, value)

        db.commit()

        db.refresh(collections_edited_record)

        collections_edited_record = (
            collections_edited_record.to_dict()
            if hasattr(collections_edited_record, "to_dict")
            else vars(collections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_edited_record": collections_edited_record},
    }
    return res


async def delete_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Collections)
    query = query.filter(and_(models.Collections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        collections_deleted = record_to_delete.to_dict()
    else:
        collections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_deleted": collections_deleted},
    }
    return res


async def get_recipe_ingredients(
    request: Request,
    db: Session,
):

    query = db.query(models.RecipeIngredients)

    recipe_ingredients_all = query.all()
    recipe_ingredients_all = (
        [new_data.to_dict() for new_data in recipe_ingredients_all]
        if recipe_ingredients_all
        else recipe_ingredients_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_ingredients_all": recipe_ingredients_all},
    }
    return res


async def get_recipe_ingredients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeIngredients)
    query = query.filter(and_(models.RecipeIngredients.id == id))

    recipe_ingredients_one = query.first()

    recipe_ingredients_one = (
        (
            recipe_ingredients_one.to_dict()
            if hasattr(recipe_ingredients_one, "to_dict")
            else vars(recipe_ingredients_one)
        )
        if recipe_ingredients_one
        else recipe_ingredients_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_ingredients_one": recipe_ingredients_one},
    }
    return res


async def post_recipe_ingredients(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecipeIngredients,
):
    recipe_id: Union[int, float] = raw_data.recipe_id
    sort_order: Union[int, float] = raw_data.sort_order
    quantity: str = raw_data.quantity
    unit: str = raw_data.unit
    ingredient_name: str = raw_data.ingredient_name
    notes: str = raw_data.notes

    record_to_be_added = {
        "unit": unit,
        "notes": notes,
        "quantity": quantity,
        "recipe_id": recipe_id,
        "sort_order": sort_order,
        "ingredient_name": ingredient_name,
    }
    new_recipe_ingredients = models.RecipeIngredients(**record_to_be_added)
    db.add(new_recipe_ingredients)
    db.commit()
    db.refresh(new_recipe_ingredients)
    recipe_ingredients_inserted_record = new_recipe_ingredients.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "recipe_ingredients_inserted_record": recipe_ingredients_inserted_record
        },
    }
    return res


async def put_recipe_ingredients_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecipeIngredientsId,
):
    id: str = raw_data.id
    recipe_id: Union[int, float] = raw_data.recipe_id
    sort_order: Union[int, float] = raw_data.sort_order
    quantity: str = raw_data.quantity
    unit: str = raw_data.unit
    ingredient_name: str = raw_data.ingredient_name
    notes: str = raw_data.notes

    query = db.query(models.RecipeIngredients)
    query = query.filter(and_(models.RecipeIngredients.id == id))
    recipe_ingredients_edited_record = query.first()

    if recipe_ingredients_edited_record:
        for key, value in {
            "id": id,
            "unit": unit,
            "notes": notes,
            "quantity": quantity,
            "recipe_id": recipe_id,
            "sort_order": sort_order,
            "ingredient_name": ingredient_name,
        }.items():
            setattr(recipe_ingredients_edited_record, key, value)

        db.commit()

        db.refresh(recipe_ingredients_edited_record)

        recipe_ingredients_edited_record = (
            recipe_ingredients_edited_record.to_dict()
            if hasattr(recipe_ingredients_edited_record, "to_dict")
            else vars(recipe_ingredients_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_ingredients_edited_record": recipe_ingredients_edited_record},
    }
    return res


async def delete_recipe_ingredients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeIngredients)
    query = query.filter(and_(models.RecipeIngredients.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recipe_ingredients_deleted = record_to_delete.to_dict()
    else:
        recipe_ingredients_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_ingredients_deleted": recipe_ingredients_deleted},
    }
    return res


async def get_recipe_cuisine_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.RecipeCuisineTags)

    recipe_cuisine_tags_all = query.all()
    recipe_cuisine_tags_all = (
        [new_data.to_dict() for new_data in recipe_cuisine_tags_all]
        if recipe_cuisine_tags_all
        else recipe_cuisine_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_cuisine_tags_all": recipe_cuisine_tags_all},
    }
    return res


async def get_recipe_cuisine_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeCuisineTags)
    query = query.filter(and_(models.RecipeCuisineTags.id == id))

    recipe_cuisine_tags_one = query.first()

    recipe_cuisine_tags_one = (
        (
            recipe_cuisine_tags_one.to_dict()
            if hasattr(recipe_cuisine_tags_one, "to_dict")
            else vars(recipe_cuisine_tags_one)
        )
        if recipe_cuisine_tags_one
        else recipe_cuisine_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_cuisine_tags_one": recipe_cuisine_tags_one},
    }
    return res


async def post_recipe_cuisine_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecipeCuisineTags,
):
    recipe_id: Union[int, float] = raw_data.recipe_id
    cuisine_category_id: Union[int, float] = raw_data.cuisine_category_id

    record_to_be_added = {
        "recipe_id": recipe_id,
        "cuisine_category_id": cuisine_category_id,
    }
    new_recipe_cuisine_tags = models.RecipeCuisineTags(**record_to_be_added)
    db.add(new_recipe_cuisine_tags)
    db.commit()
    db.refresh(new_recipe_cuisine_tags)
    recipe_cuisine_tags_inserted_record = new_recipe_cuisine_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "recipe_cuisine_tags_inserted_record": recipe_cuisine_tags_inserted_record
        },
    }
    return res


async def put_recipe_cuisine_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecipeCuisineTagsId,
):
    id: str = raw_data.id
    recipe_id: Union[int, float] = raw_data.recipe_id
    cuisine_category_id: Union[int, float] = raw_data.cuisine_category_id

    query = db.query(models.RecipeCuisineTags)
    query = query.filter(and_(models.RecipeCuisineTags.id == id))
    recipe_cuisine_tags_edited_record = query.first()

    if recipe_cuisine_tags_edited_record:
        for key, value in {
            "id": id,
            "recipe_id": recipe_id,
            "cuisine_category_id": cuisine_category_id,
        }.items():
            setattr(recipe_cuisine_tags_edited_record, key, value)

        db.commit()

        db.refresh(recipe_cuisine_tags_edited_record)

        recipe_cuisine_tags_edited_record = (
            recipe_cuisine_tags_edited_record.to_dict()
            if hasattr(recipe_cuisine_tags_edited_record, "to_dict")
            else vars(recipe_cuisine_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "recipe_cuisine_tags_edited_record": recipe_cuisine_tags_edited_record
        },
    }
    return res


async def get_recipe_images(
    request: Request,
    db: Session,
):

    query = db.query(models.RecipeImages)

    recipe_images_all = query.all()
    recipe_images_all = (
        [new_data.to_dict() for new_data in recipe_images_all]
        if recipe_images_all
        else recipe_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_images_all": recipe_images_all},
    }
    return res


async def get_recipe_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeImages)
    query = query.filter(and_(models.RecipeImages.id == id))

    recipe_images_one = query.first()

    recipe_images_one = (
        (
            recipe_images_one.to_dict()
            if hasattr(recipe_images_one, "to_dict")
            else vars(recipe_images_one)
        )
        if recipe_images_one
        else recipe_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_images_one": recipe_images_one},
    }
    return res


async def post_recipe_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecipeImages,
):
    recipe_id: Union[int, float] = raw_data.recipe_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    caption: str = raw_data.caption
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "caption": caption,
        "image_url": image_url,
        "recipe_id": recipe_id,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_recipe_images = models.RecipeImages(**record_to_be_added)
    db.add(new_recipe_images)
    db.commit()
    db.refresh(new_recipe_images)
    recipe_images_inserted_record = new_recipe_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_images_inserted_record": recipe_images_inserted_record},
    }
    return res


async def put_recipe_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecipeImagesId,
):
    id: str = raw_data.id
    recipe_id: Union[int, float] = raw_data.recipe_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    caption: str = raw_data.caption
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RecipeImages)
    query = query.filter(and_(models.RecipeImages.id == id))
    recipe_images_edited_record = query.first()

    if recipe_images_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "image_url": image_url,
            "recipe_id": recipe_id,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(recipe_images_edited_record, key, value)

        db.commit()

        db.refresh(recipe_images_edited_record)

        recipe_images_edited_record = (
            recipe_images_edited_record.to_dict()
            if hasattr(recipe_images_edited_record, "to_dict")
            else vars(recipe_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_images_edited_record": recipe_images_edited_record},
    }
    return res


async def delete_recipe_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeImages)
    query = query.filter(and_(models.RecipeImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recipe_images_deleted = record_to_delete.to_dict()
    else:
        recipe_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_images_deleted": recipe_images_deleted},
    }
    return res


async def delete_collection_recipes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CollectionRecipes)
    query = query.filter(and_(models.CollectionRecipes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        collection_recipes_deleted = record_to_delete.to_dict()
    else:
        collection_recipes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_recipes_deleted": collection_recipes_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrZXljcnlzdGFsOTJAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiOGQyNWZiZGM2NjFlNDY0YWIyNjllNjk0YmMzZWFlMGUiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExNCIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiQ3J5c3RhbEtleSIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTE3Mzc4MywgImV4cGlyeV90aW1lIjogMTc4MTE3Mzc4M327vHaDj-0PaDf1isuZConiUvM45nPwjzn48fbEWn1rmZeHxOfb-CTyK92pm0JdxAu3tlb_M2T---Jpas1ScXAK",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f432c6a3ddf44c1dab8e770547709b8c",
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


async def delete_recipe_cuisine_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeCuisineTags)
    query = query.filter(and_(models.RecipeCuisineTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recipe_cuisine_tags_deleted = record_to_delete.to_dict()
    else:
        recipe_cuisine_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_cuisine_tags_deleted": recipe_cuisine_tags_deleted},
    }
    return res


async def delete_user_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFollows)
    query = query.filter(and_(models.UserFollows.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_follows_deleted = record_to_delete.to_dict()
    else:
        user_follows_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_deleted": user_follows_deleted},
    }
    return res


async def delete_user_cuisine_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserCuisinePreferences)
    query = query.filter(and_(models.UserCuisinePreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_cuisine_preferences_deleted = record_to_delete.to_dict()
    else:
        user_cuisine_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_cuisine_preferences_deleted": user_cuisine_preferences_deleted},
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

    secret_key = """4xLIJsb3aCNt3nvLvlSsv1clxcG4bKfbkQ7CdVeWCWU="""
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


async def delete_cuisine_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CuisineCategories)
    query = query.filter(and_(models.CuisineCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cuisine_categories_deleted = record_to_delete.to_dict()
    else:
        cuisine_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisine_categories_deleted": cuisine_categories_deleted},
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
            """4xLIJsb3aCNt3nvLvlSsv1clxcG4bKfbkQ7CdVeWCWU=""",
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

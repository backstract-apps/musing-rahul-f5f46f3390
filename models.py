from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CollectionRecipes(Base):
    __tablename__ = "collection_recipes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    collection_id = Column(Integer)
    recipe_id = Column(Integer)
    added_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Collections(Base):
    __tablename__ = "collections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    description = Column(String, nullable=True)
    is_public = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CuisineCategories(Base):
    __tablename__ = "cuisine_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    slug = Column(String)
    description = Column(String, nullable=True)
    cover_image_url = Column(String, nullable=True)
    is_featured = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CuisineSpotlights(Base):
    __tablename__ = "cuisine_spotlights"

    id = Column(Integer, primary_key=True, autoincrement=True)
    cuisine_category_id = Column(Integer)
    title = Column(String)
    body = Column(String, nullable=True)
    cover_image_url = Column(String, nullable=True)
    is_active = Column(Integer)
    published_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DietaryTags(Base):
    __tablename__ = "dietary_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    slug = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String)
    avatar_url = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    country_of_origin = Column(String, nullable=True)
    role = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RecipeCuisineTags(Base):
    __tablename__ = "recipe_cuisine_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer)
    cuisine_category_id = Column(Integer)


class RecipeDietaryTags(Base):
    __tablename__ = "recipe_dietary_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer)
    dietary_tag_id = Column(Integer)


class RecipeImages(Base):
    __tablename__ = "recipe_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer)
    image_url = Column(String)
    sort_order = Column(Integer)
    caption = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RecipeIngredients(Base):
    __tablename__ = "recipe_ingredients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer)
    sort_order = Column(Integer)
    quantity = Column(String, nullable=True)
    unit = Column(String, nullable=True)
    ingredient_name = Column(String)
    notes = Column(String, nullable=True)


class RecipeSteps(Base):
    __tablename__ = "recipe_steps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer)
    step_number = Column(Integer)
    instruction = Column(String)
    image_url = Column(String, nullable=True)


class Recipes(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    author_id = Column(Integer)
    title = Column(String)
    description = Column(String, nullable=True)
    cultural_context = Column(String, nullable=True)
    prep_time_minutes = Column(Integer, nullable=True)
    cook_time_minutes = Column(Integer, nullable=True)
    servings = Column(Integer, nullable=True)
    difficulty = Column(String)
    hero_image_url = Column(String, nullable=True)
    status = Column(String)
    is_featured = Column(Integer)
    view_count = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reviews(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer)
    user_id = Column(Integer)
    rating = Column(Integer)
    comment = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserCuisinePreferences(Base):
    __tablename__ = "user_cuisine_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    cuisine_category_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserFollows(Base):
    __tablename__ = "user_follows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    follower_id = Column(Integer)
    following_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))



from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CollectionRecipes(BaseModel):
    collection_id: int
    recipe_id: int
    added_at_dt: Optional[Any]=None


class ReadCollectionRecipes(BaseModel):
    collection_id: int
    recipe_id: int
    added_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Collections(BaseModel):
    user_id: int
    name: str
    description: Optional[str]=None
    is_public: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCollections(BaseModel):
    user_id: int
    name: str
    description: Optional[str]=None
    is_public: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CuisineCategories(BaseModel):
    name: str
    slug: str
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    is_featured: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCuisineCategories(BaseModel):
    name: str
    slug: str
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    is_featured: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CuisineSpotlights(BaseModel):
    cuisine_category_id: int
    title: str
    body: Optional[str]=None
    cover_image_url: Optional[str]=None
    is_active: int
    published_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCuisineSpotlights(BaseModel):
    cuisine_category_id: int
    title: str
    body: Optional[str]=None
    cover_image_url: Optional[str]=None
    is_active: int
    published_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DietaryTags(BaseModel):
    name: str
    slug: str
    created_at_dt: Optional[Any]=None


class ReadDietaryTags(BaseModel):
    name: str
    slug: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    country_of_origin: Optional[str]=None
    role: str
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    country_of_origin: Optional[str]=None
    role: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RecipeCuisineTags(BaseModel):
    recipe_id: int
    cuisine_category_id: int


class ReadRecipeCuisineTags(BaseModel):
    recipe_id: int
    cuisine_category_id: int
    class Config:
        from_attributes = True


class RecipeDietaryTags(BaseModel):
    recipe_id: int
    dietary_tag_id: int


class ReadRecipeDietaryTags(BaseModel):
    recipe_id: int
    dietary_tag_id: int
    class Config:
        from_attributes = True


class RecipeImages(BaseModel):
    recipe_id: int
    image_url: str
    sort_order: int
    caption: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRecipeImages(BaseModel):
    recipe_id: int
    image_url: str
    sort_order: int
    caption: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RecipeIngredients(BaseModel):
    recipe_id: int
    sort_order: int
    quantity: Optional[str]=None
    unit: Optional[str]=None
    ingredient_name: str
    notes: Optional[str]=None


class ReadRecipeIngredients(BaseModel):
    recipe_id: int
    sort_order: int
    quantity: Optional[str]=None
    unit: Optional[str]=None
    ingredient_name: str
    notes: Optional[str]=None
    class Config:
        from_attributes = True


class RecipeSteps(BaseModel):
    recipe_id: int
    step_number: int
    instruction: str
    image_url: Optional[str]=None


class ReadRecipeSteps(BaseModel):
    recipe_id: int
    step_number: int
    instruction: str
    image_url: Optional[str]=None
    class Config:
        from_attributes = True


class Recipes(BaseModel):
    author_id: int
    title: str
    description: Optional[str]=None
    cultural_context: Optional[str]=None
    prep_time_minutes: Optional[Union[int, float]]=None
    cook_time_minutes: Optional[Union[int, float]]=None
    servings: Optional[Union[int, float]]=None
    difficulty: str
    hero_image_url: Optional[str]=None
    status: str
    is_featured: int
    view_count: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRecipes(BaseModel):
    author_id: int
    title: str
    description: Optional[str]=None
    cultural_context: Optional[str]=None
    prep_time_minutes: Optional[Union[int, float]]=None
    cook_time_minutes: Optional[Union[int, float]]=None
    servings: Optional[Union[int, float]]=None
    difficulty: str
    hero_image_url: Optional[str]=None
    status: str
    is_featured: int
    view_count: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    recipe_id: int
    user_id: int
    rating: int
    comment: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    recipe_id: int
    user_id: int
    rating: int
    comment: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserCuisinePreferences(BaseModel):
    user_id: int
    cuisine_category_id: int
    created_at_dt: Optional[Any]=None


class ReadUserCuisinePreferences(BaseModel):
    user_id: int
    cuisine_category_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserFollows(BaseModel):
    follower_id: int
    following_id: int
    created_at_dt: Optional[Any]=None


class ReadUserFollows(BaseModel):
    follower_id: int
    following_id: int
    created_at_dt: Optional[Any]=None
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




class PostCuisineSpotlights(BaseModel):
    cuisine_category_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    cover_image_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    published_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCuisineSpotlightsId(BaseModel):
    id: str = Field(..., max_length=100)
    cuisine_category_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    cover_image_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    published_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDietaryTags(BaseModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDietaryTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserFollows(BaseModel):
    follower_id: Union[int, float] = Field(...)
    following_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserFollowsId(BaseModel):
    id: str = Field(..., max_length=100)
    follower_id: Union[int, float] = Field(...)
    following_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecipeDietaryTags(BaseModel):
    recipe_id: Union[int, float] = Field(...)
    dietary_tag_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutRecipeDietaryTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipe_id: Union[int, float] = Field(...)
    dietary_tag_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostCuisineCategories(BaseModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    is_featured: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCuisineCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    is_featured: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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



class PostCollectionRecipes(BaseModel):
    collection_id: Union[int, float] = Field(...)
    recipe_id: Union[int, float] = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCollectionRecipesId(BaseModel):
    id: str = Field(..., max_length=100)
    collection_id: Union[int, float] = Field(...)
    recipe_id: Union[int, float] = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecipeSteps(BaseModel):
    recipe_id: Union[int, float] = Field(...)
    step_number: Union[int, float] = Field(...)
    instruction: str = Field(..., max_length=100)
    image_url: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecipeStepsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipe_id: Union[int, float] = Field(...)
    step_number: Union[int, float] = Field(...)
    instruction: str = Field(..., max_length=100)
    image_url: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecipes(BaseModel):
    author_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    cultural_context: Optional[str]=None
    prep_time_minutes: Optional[Union[int, float]]=None
    cook_time_minutes: Optional[Union[int, float]]=None
    servings: Optional[Union[int, float]]=None
    difficulty: str = Field(..., max_length=20)
    hero_image_url: Optional[str]=None
    status: str = Field(..., max_length=20)
    is_featured: Union[int, float] = Field(...)
    view_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecipesId(BaseModel):
    id: str = Field(..., max_length=100)
    author_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    cultural_context: Optional[str]=None
    prep_time_minutes: Optional[Union[int, float]]=None
    cook_time_minutes: Optional[Union[int, float]]=None
    servings: Optional[Union[int, float]]=None
    difficulty: str = Field(..., max_length=20)
    hero_image_url: Optional[str]=None
    status: str = Field(..., max_length=20)
    is_featured: Union[int, float] = Field(...)
    view_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserCuisinePreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    cuisine_category_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserCuisinePreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    cuisine_category_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    recipe_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipe_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    country_of_origin: Optional[str]=None
    role: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    country_of_origin: Optional[str]=None
    role: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCollections(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    is_public: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCollectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    is_public: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecipeIngredients(BaseModel):
    recipe_id: Union[int, float] = Field(...)
    sort_order: Union[int, float] = Field(...)
    quantity: Optional[str]=None
    unit: Optional[str]=None
    ingredient_name: str = Field(..., max_length=255)
    notes: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecipeIngredientsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipe_id: Union[int, float] = Field(...)
    sort_order: Union[int, float] = Field(...)
    quantity: Optional[str]=None
    unit: Optional[str]=None
    ingredient_name: str = Field(..., max_length=255)
    notes: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecipeCuisineTags(BaseModel):
    recipe_id: Union[int, float] = Field(...)
    cuisine_category_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutRecipeCuisineTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipe_id: Union[int, float] = Field(...)
    cuisine_category_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostRecipeImages(BaseModel):
    recipe_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Union[int, float] = Field(...)
    caption: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecipeImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    recipe_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Union[int, float] = Field(...)
    caption: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCuisineSpotlightsIdQueryParams(BaseModel):
    """Query parameter validation for get_cuisine_spotlights_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCuisineSpotlightsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cuisine_spotlights_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDietaryTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_dietary_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDietaryTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_dietary_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserFollowsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecipeDietaryTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_recipe_dietary_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCuisineCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_cuisine_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecipeDietaryTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_recipe_dietary_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCollectionRecipesIdQueryParams(BaseModel):
    """Query parameter validation for get_collection_recipes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecipeStepsIdQueryParams(BaseModel):
    """Query parameter validation for get_recipe_steps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecipeStepsIdQueryParams(BaseModel):
    """Query parameter validation for delete_recipe_steps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecipesIdQueryParams(BaseModel):
    """Query parameter validation for get_recipes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecipesIdQueryParams(BaseModel):
    """Query parameter validation for delete_recipes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserCuisinePreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_cuisine_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecipeIngredientsIdQueryParams(BaseModel):
    """Query parameter validation for get_recipe_ingredients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecipeIngredientsIdQueryParams(BaseModel):
    """Query parameter validation for delete_recipe_ingredients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecipeCuisineTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_recipe_cuisine_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecipeImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_recipe_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecipeImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_recipe_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCollectionRecipesIdQueryParams(BaseModel):
    """Query parameter validation for delete_collection_recipes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecipeCuisineTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_recipe_cuisine_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserFollowsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserCuisinePreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_cuisine_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCuisineCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_cuisine_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

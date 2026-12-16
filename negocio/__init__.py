"""Operaciones de negocio agrupadas por recurso JSONPlaceholder."""

from negocio.negocio_posts import (
    get_posts,
    get_post_by_id,
    post_posts,
    update_post,
    delete_post,
)
from negocio.negocio_comments import (
    get_comments,
    get_comment_by_id,
    post_comments,
    update_comment,
    delete_comment,
)
from negocio.negocio_albums import (
    get_albums,
    get_album_by_id,
    post_albums,
    update_album,
    delete_album,
)
from negocio.negocio_photos import (
    get_photos,
    get_photo_by_id,
    post_photos,
    update_photo,
    delete_photo,
)
from negocio.negocio_todos import (
    get_todos,
    get_todo_by_id,
    post_todos,
    update_todo,
    delete_todo,
)
from negocio.negocio_users import (
    get_users,
    get_user_by_id,
    post_users,
    update_user,
    delete_user,
)

__all__ = [
    "get_posts", "get_post_by_id", "post_posts", "update_post", "delete_post",
    "get_comments", "get_comment_by_id", "post_comments", "update_comment", "delete_comment",
    "get_albums", "get_album_by_id", "post_albums", "update_album", "delete_album",
    "get_photos", "get_photo_by_id", "post_photos", "update_photo", "delete_photo",
    "get_todos", "get_todo_by_id", "post_todos", "update_todo", "delete_todo",
    "get_users", "get_user_by_id", "post_users", "update_user", "delete_user",
]

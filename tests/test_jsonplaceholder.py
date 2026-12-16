import unittest
from unittest.mock import patch

from auxiliares.urls import (
    albums_url,
    comments_url,
    photos_url,
    posts_url,
    todos_url,
    users_url,
)
from negocio import (
    negocio_albums,
    negocio_comments,
    negocio_photos,
    negocio_posts,
    negocio_todos,
    negocio_users,
)
from negocio.cliente_api import ErrorAPI, solicitar
from presentación.presentacion_recursos import Campo, _solicitar_campo, _solicitar_id


class RespuestaFalsa:
    def __init__(self, status_code=200, datos=None, reason="OK"):
        self.status_code = status_code
        self.reason = reason
        self.content = b"{}" if datos is not None else b""
        self.datos = datos

    def json(self):
        return self.datos


class PruebasAPI(unittest.TestCase):
    def test_operaciones_crud_en_cada_recurso(self):
        recursos = (
            (
                negocio_posts.get_posts,
                negocio_posts.get_post_by_id,
                negocio_posts.post_posts,
                negocio_posts.update_post,
                negocio_posts.delete_post,
                posts_url,
                (1, "Título", "Contenido"),
                {"userId": 1, "title": "Título", "body": "Contenido"},
            ),
            (
                negocio_comments.get_comments,
                negocio_comments.get_comment_by_id,
                negocio_comments.post_comments,
                negocio_comments.update_comment,
                negocio_comments.delete_comment,
                comments_url,
                (3, "Nombre", "ana@example.com", "Comentario"),
                {
                    "postId": 3,
                    "name": "Nombre",
                    "email": "ana@example.com",
                    "body": "Comentario",
                },
            ),
            (
                negocio_albums.get_albums,
                negocio_albums.get_album_by_id,
                negocio_albums.post_albums,
                negocio_albums.update_album,
                negocio_albums.delete_album,
                albums_url,
                (2, "Vacaciones"),
                {"userId": 2, "title": "Vacaciones"},
            ),
            (
                negocio_photos.get_photos,
                negocio_photos.get_photo_by_id,
                negocio_photos.post_photos,
                negocio_photos.update_photo,
                negocio_photos.delete_photo,
                photos_url,
                (4, "Foto", "https://example.com/a.jpg", "https://example.com/b.jpg"),
                {
                    "albumId": 4,
                    "title": "Foto",
                    "url": "https://example.com/a.jpg",
                    "thumbnailUrl": "https://example.com/b.jpg",
                },
            ),
            (
                negocio_todos.get_todos,
                negocio_todos.get_todo_by_id,
                negocio_todos.post_todos,
                negocio_todos.update_todo,
                negocio_todos.delete_todo,
                todos_url,
                (5, "Estudiar", False),
                {"userId": 5, "title": "Estudiar", "completed": False},
            ),
            (
                negocio_users.get_users,
                negocio_users.get_user_by_id,
                negocio_users.post_users,
                negocio_users.update_user,
                negocio_users.delete_user,
                users_url,
                ({"name": "Ana", "email": "ana@example.com"},),
                {"name": "Ana", "email": "ana@example.com"},
            ),
        )

        for (
            get_all,
            get_by_id,
            create,
            update,
            delete,
            url,
            create_args,
            datos,
        ) in recursos:
            with self.subTest(recurso=url), patch(
                "negocio.cliente_api.requests.request",
                side_effect=[
                    RespuestaFalsa(datos=[]),
                    RespuestaFalsa(datos={"id": 7}),
                    RespuestaFalsa(datos={"id": 101}),
                    RespuestaFalsa(datos={"id": 7}),
                    RespuestaFalsa(datos={}),
                ],
            ) as solicitud_http:
                self.assertEqual(get_all(), [])
                self.assertEqual(get_by_id(7), {"id": 7})
                self.assertEqual(create(*create_args), {"id": 101})
                self.assertEqual(update(7, *create_args), {"id": 7})
                self.assertIsNone(delete(7))
                self.assertEqual(
                    [llamada.args[0] for llamada in solicitud_http.call_args_list],
                    ["GET", "GET", "POST", "PUT", "DELETE"],
                )
                self.assertEqual(
                    [llamada.args[1] for llamada in solicitud_http.call_args_list],
                    [url, f"{url}/7", url, f"{url}/7", f"{url}/7"],
                )
                self.assertEqual(
                    solicitud_http.call_args_list[2].kwargs["json"],
                    datos,
                )
                self.assertEqual(
                    solicitud_http.call_args_list[3].kwargs["json"],
                    datos,
                )

    def test_solicitud_rechaza_respuesta_http_no_exitosa(self):
        with patch(
            "negocio.cliente_api.requests.request",
            return_value=RespuestaFalsa(404, {"error": "not found"}, "Not Found"),
        ):
            with self.assertRaisesRegex(ErrorAPI, "HTTP 404"):
                solicitar("GET", "https://example.test/items/999")

    def test_id_repite_hasta_recibir_entero_positivo(self):
        with patch("builtins.input", side_effect=["", "abc", "0", "2"]):
            self.assertEqual(_solicitar_id(), 2)

    def test_valida_correo_y_url_antes_de_aceptar(self):
        with patch(
            "builtins.input",
            side_effect=["correo-invalido", "persona@example.com"],
        ):
            self.assertEqual(
                _solicitar_campo(Campo("Correo", "email", "correo")),
                "persona@example.com",
            )
        with patch(
            "builtins.input",
            side_effect=["sitio-invalido", "https://example.com/foto.jpg"],
        ):
            self.assertEqual(
                _solicitar_campo(Campo("URL", "url", "url")),
                "https://example.com/foto.jpg",
            )

    def test_valida_coordenadas_y_booleanos(self):
        with patch("builtins.input", side_effect=["no es número", "-33,45"]):
            self.assertEqual(
                _solicitar_campo(Campo("Latitud", "address.geo.lat", "decimal")),
                -33.45,
            )
        with patch("builtins.input", side_effect=["quizás", "sí"]):
            self.assertIs(
                _solicitar_campo(Campo("Completada", "completed", "booleano")),
                True,
            )

    def test_menu_navega_por_los_seis_submenus_y_regresa(self):
        from presentación.menu_api import menu_principal

        entradas = [opcion for _ in range(6) for opcion in (str(_ + 1), "6")]
        entradas.append("0")
        with patch("builtins.input", side_effect=entradas):
            with patch("builtins.print") as mostrar:
                menu_principal()
        salida = " ".join(str(llamada) for llamada in mostrar.call_args_list)
        for recurso in ("posts", "comments", "albums", "photos", "todos", "users"):
            self.assertIn(f"Operaciones de {recurso}", salida)


if __name__ == "__main__":
    unittest.main()

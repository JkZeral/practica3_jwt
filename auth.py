

from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def rol_requerido(*roles_permitidos):

    def decorador(funcion):
        @wraps(funcion)
        def envoltura(*args, **kwargs):
            verify_jwt_in_request()

            rol = get_jwt().get("rol")
            if rol not in roles_permitidos:
                return (
                    jsonify(
                        {
                            "error": "No tienes permisos para realizar esta acción.",
                            "rol_actual": rol,
                            "roles_permitidos": list(roles_permitidos),
                        }
                    ),
                    403,
                )

            return funcion(*args, **kwargs)

        return envoltura

    return decorador

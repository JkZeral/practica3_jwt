`Apellidos`: `Poma Sirpa`

`Nombre`: `Mayber`

`Paralelo`: `B`

`Ci`: `9080652`

`Fecha`: `01/12/2026`

`se reutilizo el anterior sql solo agregamos la tabla usuario`

1. `ve a la carpeta del proyecto ya descargado del github: https://github.com/JkZeral/practica3_jwt.git`
2. `source .venv/bin/activate`
3. `sudo /opt/lampp/lampp start`
4. `/opt/lampp/bin/mysql -u root academico < ../usuarios.sql`
5. `pkill -f 'python app.py'`
6. `python crear_usuario.py --username admin --password admin123 --rol admin`
7. `python crear_usuario.py --username editor --password editor123 --rol editor`
8. `python app.py`
9. Postman: `base_url=http://127.0.0.1:5000`
10. Postman: `POST {{base_url}}/api/login`
11. Postman: `Authorization: No Auth`
12. Postman: Body raw JSON `{"username":"admin","password":"admin123"}`
13. Postman: `Send`
14. Postman: copiar `access_token`
15. Postman: `token_admin=<access_token>`
16. Postman: `POST {{base_url}}/api/login`
17. Postman: Body raw JSON `{"username":"editor","password":"editor123"}`
18. Postman: `Send`
19. Postman: copiar `access_token`
20. Postman: `token_editor=<access_token>`
21. Postman: `Authorization: Bearer {{token_admin}}` o `Authorization: Bearer {{token_editor}}`

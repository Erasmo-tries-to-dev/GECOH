from src.web import create_app

app = create_app(env="testing")
client = app.test_client()


def test_ruta_principal_200():
    """
    Prueba que la ruta principal de la aplicación (/) retorna un código 200 (OK).
    """
    response = client.get("/")
    assert response.status_code == 200

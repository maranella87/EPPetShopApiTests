import allure
import jsonschema
import requests
from .schemas.pet_schema import PET_SCHEMA

BASE_URL = "http://5.181.109.28:9090/api/v3"


@allure.feature("Pet")
class TestPet:
    @allure.title("Попытка удалить несуществующего питомца")
    def test_delete_nonexistent_pet(self):
        with allure.step("Отправка запроса на удаление несуществующего питомца"):
            response = requests.delete(url=f"{BASE_URL}/pet/9999")

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 200, "Код ответа не совпал с ожидаемым"

        with allure.step("Проверка текстого содержимого ответа"):
            assert response.text == "Pet deleted", "Текст ошибки не совпал с ожидаемым"

    @allure.title("Попытка обновить несуществующего питомца")
    def test_update_nonexistent_pet(self):
        with allure.step("Отправка запроса на обновление несуществующего питомца"):
            payload = {
                "id": 9999,
                "name": "Non-existent Pet",
                "status": "available"
            }
            response = requests.put(url=f"{BASE_URL}/pet", json=payload)

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 404, "Код ответа не совпал с ожидаемым"

        with allure.step("Проверка текстого содержимого ответа"):
            assert response.text == "Pet not found", "Текст ошибки не совпал с ожидаемым"

    @allure.title("Попытка получить информацию о несуществующем питомце")
    def test_get_nonexistent_pet(self):
        with allure.step("Отправка запроса на получение информации о несуществующем питомце"):
            response = requests.get(url=f"{BASE_URL}/pet/9999")

        with allure.step("Проверка статуса ответа"):
            assert response.status_code == 404, "Код ответа не совпал с ожидаемым"

        with allure.step("Проверка текстового содержимого ответа"):
            assert response.text == "Pet not found", "Текст ошибки не совпал с ожидаемым"

    @allure.title("Добавление нового питомца")
    def test_add_pet(self):
        with allure.step("Подготовка данных для создания питомца"):
            payload = {
                "id": 1,
                "name": "Buddy",
                "status": "available"
            }
            response = requests.post(url=f"{BASE_URL}/pet", json=payload)
            response_json = response.json()

        with allure.step("Проверка статуса ответа и валидация json-схемы"):
            assert response.status_code == 200
            jsonschema.validate(response_json, PET_SCHEMA)

        with allure.step("Проверка параметров питомца в ответе"):
            assert response_json['id'] == payload['id'], "Id питомца не совпадает с желаемым"
            assert response_json['name'] == payload['name'], "Имя питомца не совпадает с желаемым"
            assert response_json['status'] == payload['status'], "Статус питомца не совпадает с желаемым"

    @allure.title("Добавление нового питомца c полными данными")
    def test_add_pet_with_full_param(self):
        with allure.step("Подготовка данных для создания питомца с полными данными"):
            payload = {
                "id": 10,
                "name": "doggie",
                "category":
                    {"id": 1, "name": "Dogs"},
                "photoUrls": ["string"],
                "tags":
                    [{"id": 0, "name": "string"}],
                "status": "available"
            }
        response = requests.post(url=f"{BASE_URL}/pet", json=payload)
        response_json = response.json()

        with allure.step("Проверка статуса ответа и валидация json-схемы"):
            assert response.status_code == 200
            jsonschema.validate(response_json, PET_SCHEMA)

        with allure.step("Проверка параметров питомца в ответе"):
            assert response_json['id'] == payload['id'], "Id питомца не совпадает с желаемым"
            assert response_json['name'] == payload['name'], "Имя питомца не совпадает с желаемым"
            assert response_json['category'] == payload['category'], "Категория питомца не совпадает с желаемым"
            assert response_json['photoUrls'] == payload['photoUrls'], "URL фото питомца не совпадает с желаемым"
            assert response_json['tags'] == payload['tags'], "Тэги питомца не совпадают с желаемыми"
            assert response_json['status'] == payload['status'], "Статус питомца не совпадает с желаемым"

    @allure.title("Получение информации о питомце по ID")
    def test_get_pet_by_id(self, create_pet):
        with allure.step("Получение информации о питомце по ID"):
            pet_id = create_pet["id"]

        with allure.step("Отправка запроса на получение информации о питомце по ID"):
            response = requests.get(url=f"{BASE_URL}/pet/{pet_id}")

        with allure.step("Проверка статуса ответа и данных питомца"):
            assert response.status_code == 200
            assert response.json()["id"] == pet_id

    @allure.title("Обновление информации о питомце")
    def test_update_pet_by_id(self, create_pet):
        with allure.step("Получение информации о питомце по ID"):
            pet_id = create_pet["id"]

        with allure.step("Отправка запроса на обновление информации о питомце по ID"):
            payload = {
                "id": pet_id,
                "name": "Buddy_Updated",
                "status": "sold"
            }
            response = requests.put(url=f"{BASE_URL}/pet", json=payload)

        with allure.step("Проверка статуса ответа и параметров обновленного питомца"):
            assert response.status_code == 200
            assert response.json()["id"] == pet_id
            assert response.json()["name"] == "Buddy_Updated"
            assert response.json()["status"] == "sold"

    @allure.title ("Удаление питомца по ID")
    def test_delete_pet_by_id(self, create_pet):
        with allure.step("Получение информации о питомце по ID"):
            pet_id = create_pet["id"]

        with allure.step("Отправка запроса на удаление питомца по ID"):
            response = requests.delete(url=f"{BASE_URL}/pet/{pet_id}")

        with allure.step("Проверка статуса ответа и текста ответа"):
            assert response.status_code == 200
            assert response.text == "Pet deleted"

        with allure.step("Отправка запроса на получение данных об удаленном питомце по ID"):
            response = requests.get(url=f"{BASE_URL}/pet/{pet_id}")

        with allure.step("Проверка статуса ответа и текста ответа"):
            assert response.status_code == 404
            assert response.text == "Pet not found"

















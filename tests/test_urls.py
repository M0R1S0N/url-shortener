import pytest

@pytest.mark.asyncio
async def test_create_short_url(client):
    response = await client.post(
        "/api/v1/urls/",
        json={"original_url": "https://example.com"}  # Убраны лишние пробелы
    )
    assert response.status_code == 201
    data = response.json()
    assert "short_code" in data
    assert data["original_url"] == "https://example.com"
    assert "full_short_url" in data

@pytest.mark.asyncio
async def test_redirect_url(client):
    # Сначала создаем короткую ссылку
    create_response = await client.post(
        "/api/v1/urls/",
        json={"original_url": "https://example.com"}  # Убраны лишние пробелы
    )
    assert create_response.status_code == 201
    short_code = create_response.json()["short_code"]
    
    # Теперь тестируем редирект
    response = await client.get(f"/api/v1/urls/{short_code}")
    assert response.status_code == 200
    data = response.json()
    assert data["original_url"] == "https://example.com"
    assert data["click_count"] == 1

@pytest.mark.asyncio
async def test_get_url_info(client):
    # Создаем короткую ссылку
    create_response = await client.post(
        "/api/v1/urls/",
        json={"original_url": "https://example.com"}  # Убраны лишние пробелы
    )
    assert create_response.status_code == 201
    short_code = create_response.json()["short_code"]
    
    # Получаем информацию
    response = await client.get(f"/api/v1/urls/{short_code}/info")
    assert response.status_code == 200
    data = response.json()
    assert data["original_url"] == "https://example.com"
    assert data["short_code"] == short_code
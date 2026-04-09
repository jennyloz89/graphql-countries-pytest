import pytest
import requests
import json


@pytest.mark.functional
class TestCountriesQuery:

    def test_get_all_countries_status_200(self, graphql_client):
        """TC01 — Query de países retorna status 200."""
        query = "{ countries { code name } }"
        response = graphql_client(query)
        assert response.status_code == 200

    def test_get_all_countries_returns_data(self, graphql_client):
        """TC02 — Query retorna lista de países no vacía."""
        query = "{ countries { code name } }"
        response = graphql_client(query)
        data = response.json()
        assert "data" in data
        assert "countries" in data["data"]
        assert len(data["data"]["countries"]) > 0

    def test_get_all_countries_count(self, graphql_client):
        """TC03 — Retorna más de 200 países."""
        query = "{ countries { code name } }"
        response = graphql_client(query)
        countries = response.json()["data"]["countries"]
        assert len(countries) >= 200

    def test_get_country_by_code(self, graphql_client):
        """TC04 — Query por código retorna país correcto."""
        query = """
            query($code: ID!) {
                country(code: $code) {
                    code
                    name
                    capital
                    currency
                }
            }
        """
        response = graphql_client(query, variables={"code": "MX"})
        data = response.json()
        country = data["data"]["country"]
        assert country["code"] == "MX"
        assert country["name"] == "Mexico"
        assert country["capital"] == "Mexico City"

    def test_get_country_has_emoji(self, graphql_client):
        """TC05 — País retorna emoji de bandera."""
        query = """
            query($code: ID!) {
                country(code: $code) {
                    code
                    name
                    emoji
                }
            }
        """
        response = graphql_client(query, variables={"code": "US"})
        country = response.json()["data"]["country"]
        assert country["emoji"] is not None
        assert len(country["emoji"]) > 0

    def test_get_continents(self, graphql_client):
        """TC06 — Query de continentes retorna 7 continentes."""
        query = "{ continents { code name } }"
        response = graphql_client(query)
        continents = response.json()["data"]["continents"]
        assert len(continents) == 7

    def test_get_continent_has_countries(self, graphql_client):
        """TC07 — Cada continente tiene países asociados."""
        query = "{ continents { code name countries { name } } }"
        response = graphql_client(query)
        continents = response.json()["data"]["continents"]
        for continent in continents:
            assert len(continent["countries"]) > 0

    def test_get_languages(self, graphql_client):
        """TC08 — Query de idiomas retorna lista no vacía."""
        query = "{ languages { code name } }"
        response = graphql_client(query)
        data = response.json()
        assert "languages" in data["data"]
        assert len(data["data"]["languages"]) > 0

    def test_country_languages_relationship(self, graphql_client):
        """TC09 — País tiene idiomas asociados."""
        query = """
            query($code: ID!) {
                country(code: $code) {
                    name
                    languages { name }
                }
            }
        """
        response = graphql_client(query, variables={"code": "MX"})
        country = response.json()["data"]["country"]
        assert len(country["languages"]) > 0
        lang_names = [l["name"] for l in country["languages"]]
        assert "Spanish" in lang_names


@pytest.mark.schema
class TestGraphQLSchema:

    def test_response_has_data_key(self, graphql_client):
        """TC10 — Respuesta siempre tiene key 'data'."""
        query = "{ countries { code } }"
        response = graphql_client(query)
        data = response.json()
        assert "data" in data
        assert "errors" not in data

    def test_country_schema_fields(self, graphql_client):
        """TC11 — Schema de país tiene todos los campos requeridos."""
        query = """
            query($code: ID!) {
                country(code: $code) {
                    code
                    name
                    capital
                    currency
                    emoji
                    continent { name }
                    languages { name }
                }
            }
        """
        response = graphql_client(query, variables={"code": "DE"})
        country = response.json()["data"]["country"]
        required_fields = ["code", "name", "capital", "currency", "emoji", "continent", "languages"]
        for field in required_fields:
            assert field in country, f"Missing field: {field}"

    def test_content_type_is_json(self, graphql_client):
        """TC12 — Content-Type de respuesta es application/json."""
        query = "{ countries { code } }"
        response = graphql_client(query)
        assert "application/json" in response.headers.get("Content-Type", "")


@pytest.mark.negative
class TestNegativeCases:

    def test_invalid_field_returns_error(self, graphql_client):
        """TC13 — Query con campo inválido retorna errors."""
        query = "{ invalidField { nonExistent } }"
        response = graphql_client(query)
        data = response.json()
        assert "errors" in data

    def test_nonexistent_country_code(self, graphql_client):
        """TC14 — Código de país inexistente retorna null."""
        query = """
            query($code: ID!) {
                country(code: $code) {
                    name
                }
            }
        """
        response = graphql_client(query, variables={"code": "XX"})
        data = response.json()
        assert data["data"]["country"] is None

    def test_missing_required_variable(self, graphql_client):
        """TC15 — Query sin variable requerida retorna error."""
        query = """
            query($code: ID!) {
                country(code: $code) {
                    name
                }
            }
        """
        response = graphql_client(query)
        data = response.json()
        assert "errors" in data

    def test_empty_query_returns_error(self, graphql_client):
        """TC16 — Query vacía retorna error."""
        response = graphql_client("")
        data = response.json()
        assert "errors" in data
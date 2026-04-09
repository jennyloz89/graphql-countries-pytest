import pytest
import requests
import os
from dotenv import load_dotenv

load_dotenv()

GRAPHQL_URL = os.getenv("GRAPHQL_URL", "https://countries.trevorblades.com/")


@pytest.fixture(scope="session")
def graphql_url():
    return GRAPHQL_URL


@pytest.fixture(scope="session")
def graphql_client(graphql_url):
    """Cliente reutilizable para queries GraphQL."""
    def execute(query: str, variables: dict = None):
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
        response = requests.post(
            graphql_url,
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        return response
    return execute
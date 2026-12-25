import pytest


@pytest.fixture(autouse=True, scope="session")
def mock_bluetooth_adapters():
    """Bluetooth wird hier nicht gebraucht und passt nicht zur Testversion."""
    yield


@pytest.fixture(autouse=True)
def frontend_ohne_paket(hass):
    """Das große Frontend-Paket fehlt im Test; die Abhängigkeit gilt als geladen."""
    hass.config.components.add("frontend")
    hass.data["frontend_extra_module_url"] = Urls()
    yield


class Urls(set):
    """Ersatz für den URL-Verwalter des Frontends."""

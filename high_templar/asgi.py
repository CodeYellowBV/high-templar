import os
import logging
from high_templar.main import create_app


class Settings:
    API_URL = os.environ.get('CY_BINDER_INTERNAL', 'http://wiremock:8080/api/')
    API_SOCKET = os.environ.get('CY_BINDER_SOCKET')
    USER_ID_PATH = ['user', 'data', 'id']
    MAX_PENDING_SENDS = int(os.environ.get('CY_WS_MAX_PENDING_SENDS', 1000))
    CONNECTION_HEADERS = {
        # 'X-Session-Token': header.Param('session_token'),
    }
    RABBITMQ = {
        'enabled': True,
        'exchange_name': 'hightemplar',
        'username': 'rabbitmq',
        'password': 'rabbitmq',
        'host': 'rabbitmq'
    }


app = create_app(Settings)
app.logger.setLevel(logging.DEBUG)

fh = logging.FileHandler('backend.log')
fh.setLevel(logging.DEBUG)
app.logger.addHandler(fh)

application = app

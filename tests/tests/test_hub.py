import asyncio
import json
import logging
from types import SimpleNamespace
from unittest import TestCase

from high_templar.authentication import Authentication, Permission
from high_templar.hub import Hub
from high_templar.subscription import Subscription


class TestHub(TestCase):
    def test_unsubscribe_forgets_subscription(self):
        app = SimpleNamespace(logger=logging.getLogger())
        hub = Hub(app)
        room = Permission({'target': 'message'})
        # A real class, as the hub uses connections as dict keys and SimpleNamespace is not hashable
        connection = type('Connection', (), {'app': app, 'ID': '1', 'authentication': Authentication([room])})()
        hub.register(connection)

        kept = Subscription(connection, 'kept', room)
        dropped = Subscription(connection, 'dropped', room)
        hub.subscribe(kept)
        hub.subscribe(dropped)
        hub.unsubscribe(dropped)

        self.assertEqual({kept}, hub.subscriptions[connection])
        self.assertEqual({kept}, hub.rooms[room.hash()].subscriptions)

        hub.deregister(connection)
        self.assertEqual({}, hub.subscriptions)
        self.assertEqual({}, hub.rooms)

    def test_drops_client_that_does_not_read(self):
        async def run():
            app = SimpleNamespace(logger=logging.getLogger(), config={'MAX_PENDING_SENDS': 2})
            app.hub = hub = Hub(app)
            room = Permission({'target': 'message'})
            blocked = asyncio.Event()
            dropped = []

            class Connection:
                authentication = Authentication([room])
                pending_sends = 0

                async def send(self, message):
                    await blocked.wait()

                def drop(self):
                    dropped.append(self)

            connection = Connection()
            connection.app = app
            hub.register(connection)
            hub.subscribe(Subscription(connection, '1', room))

            message = json.dumps({'rooms': [room], 'data': {}}, default=dict)
            sends = [asyncio.ensure_future(hub.dispatch_message(message)) for _ in range(3)]
            await asyncio.sleep(0.01)
            self.assertEqual(2, connection.pending_sends)
            self.assertEqual([connection], dropped)

            blocked.set()
            await asyncio.gather(*sends)
            self.assertEqual(0, connection.pending_sends)

        asyncio.get_event_loop().run_until_complete(run())

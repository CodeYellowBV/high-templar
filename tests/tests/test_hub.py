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

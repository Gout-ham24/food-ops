import time


class LoginThrottle:
    """Locks a username for a while after repeated wrong passwords."""

    def __init__(self, limit=5, lock_seconds=300, clock=time.monotonic):
        self.limit, self.lock_seconds, self.clock = limit, lock_seconds, clock
        self.failures = {}  # username: (count, locked_until)

    def is_locked(self, username):
        return self.failures.get(username, (0, 0))[1] > self.clock()

    def fail(self, username):
        count, until = self.failures.get(username, (0, 0))
        if until and until <= self.clock():
            count = 0  # the old lock has expired
        count += 1
        until = self.clock() + self.lock_seconds if count >= self.limit else 0
        self.failures[username] = (count, until)

    def reset(self, username):
        self.failures.pop(username, None)


throttle = LoginThrottle()

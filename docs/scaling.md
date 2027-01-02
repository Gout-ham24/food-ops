# If users grew tenfold

1. **App servers:** run several copies behind a load balancer without auto-reload. Signed cookie sessions work across copies.
2. **Database:** add indexes on production date, line and status, tune connection pooling, and take regular backups.
3. **Slow lists:** add pagination to batches, tests and audit logs.
4. **Reports:** calculate totals in SQL instead of loading every batch into Python.
5. **Imports:** run large files as background jobs with progress status.
6. **Login lockout:** move it to the database or Redis and also limit by IP address.
7. **Safety:** add database migrations (Alembic), HTTPS, secure cookies, CSRF tokens, logging and monitoring.

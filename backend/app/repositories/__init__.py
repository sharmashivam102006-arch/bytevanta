"""Data-access repositories.

Stage 1 has no repositories — there are no models to query yet.
From Stage 2, one repository per aggregate (users, problems, ...)
wraps SQLAlchemy queries so services never touch the ORM directly.
"""

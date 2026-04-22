"""Snowpark session from env (key-pair auth)."""

from __future__ import annotations

import os
from pathlib import Path

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
from dotenv import load_dotenv
from snowflake.snowpark import Session

load_dotenv()


def _load_private_key():
    path = os.environ.get("SNOWFLAKE_PRIVATE_KEY_PATH")
    if not path:
        raise RuntimeError("SNOWFLAKE_PRIVATE_KEY_PATH is not set")
    p = Path(path).expanduser()
    with open(p, "rb") as f:
        data = f.read()
    passphrase = os.environ.get("SNOWFLAKE_PRIVATE_KEY_PASSPHRASE")
    pwd = passphrase.encode() if passphrase else None
    return serialization.load_pem_private_key(data, password=pwd, backend=default_backend())


def get_session() -> Session:
    key = _load_private_key()
    private_key = key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    return Session.builder.configs(
        {
            "account": os.environ["SNOWFLAKE_ACCOUNT"],
            "user": os.environ["SNOWFLAKE_USER"],
            "role": os.environ["SNOWFLAKE_ROLE"],
            "warehouse": os.environ["SNOWFLAKE_WAREHOUSE"],
            "database": os.environ["SNOWFLAKE_DATABASE"],
            "schema": os.environ["SNOWFLAKE_SCHEMA"],
            "private_key": private_key,
        }
    ).create()

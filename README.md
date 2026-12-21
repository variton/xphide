# xphide

A lightweight Python utility package for password hashing, symmetric encryption, JWT signing and verification, and environment variable access. It provides a small interface built on `bcrypt`, `cryptography`, and `python-jose`.

## Features

| Component | Purpose |
| --- | --- |
| `Crypt` | Hash passwords with bcrypt and verify password candidates. |
| `Xcrypt` | Encrypt and decrypt text with Fernet authenticated encryption. |
| `JwtCrypt` | Sign and verify JSON Web Tokens using HS256. |
| `load` | Read values from the process environment. |

## Installation

**Requires Python 3.14 or later.** Run the following command from the repository root:

```sh
python -m pip install -e .
```

For development, install the development dependency group with uv:

```sh
uv sync --locked --group dev
```

## Usage

### Password hashing

Use `Crypt.hash` to create a salted bcrypt hash and `Crypt.is_equal` to verify a password against it. Pass the stored hash as the first argument when verifying:

```python
from xphide.crypt import Crypt

password_hash = Crypt.hash("example-password")

assert Crypt.is_equal(password_hash, "example-password")
assert not Crypt.is_equal(password_hash, "incorrect-password")
```

Both methods accept strings. Passwords must contain only ASCII characters, matching the encoding used by `Crypt`.

### Text encryption

Create an `Xcrypt` instance to encrypt and decrypt text. Encryption returns a `bytes` token; decryption returns a `str`.

```python
from xphide.xcrypt import Encoding, Xcrypt

crypt = Xcrypt(encoding=Encoding.UTF8)

token = crypt.encrypt("Café")
assert crypt.decrypt(token) == "Café"
```

The default encoding is ASCII. Select `Encoding.UTF8` for text containing non-ASCII characters. The runtime return type of `encrypt` is `bytes`, despite its current `str` annotation.

#### Reusing an encryption key

Each default `Xcrypt` instance generates an independent Fernet key. To decrypt data across instances or application restarts, retain the key securely and provide a cipher initialized with that key:

```python
from cryptography.fernet import Fernet
from xphide.xcrypt import Xcrypt

# Generate once, then store securely and retrieve for subsequent use.
key = Fernet.generate_key()

writer = Xcrypt(cipher=Fernet(key))
reader = Xcrypt(cipher=Fernet(key))

assert reader.decrypt(writer.encrypt("secret")) == "secret"
```

Invalid or tampered tokens, including tokens encrypted with a different key, raise `cryptography.fernet.InvalidToken`.

### JWT signing and verification

`JwtCrypt` signs and verifies tokens using HS256. Set the `SJWTK` environment variable **before importing `xphide.jwtcrypt`** to configure the default signing key:

```sh
export SJWTK='replace-with-your-private-signing-key'
```

```python
from xphide.jwtcrypt import JwtCrypt

token = JwtCrypt.encode({"sub": "user-123"})
payload = JwtCrypt.decode(token)

assert payload["sub"] == "user-123"
```

The default key is read at module import time. Both methods also accept an explicit, nonempty `_key` argument that overrides the default:

```python
import os

from xphide.jwtcrypt import JwtCrypt

signing_key = os.environ["APP_SIGNING_KEY"]
token = JwtCrypt.encode({"sub": "user-123"}, _key=signing_key)
payload = JwtCrypt.decode(token, _key=signing_key)
```

JWT payloads are signed, not encrypted. Invalid tokens or signatures raise `jose.exceptions.JWTError`; expired tokens raise its subclass, `jose.exceptions.ExpiredSignatureError`. Keep signing keys private and out of version control.

### Environment variables

Use `load` to read a named environment variable, or omit the argument to read `SJWTK`:

```python
from xphide.envvar_loader import load

signing_key = load()  # Reads SJWTK.
custom_value = load("MY_VARIABLE")
```

The function returns `None` when a variable is absent and an empty string when it is defined but empty. It reads the process environment and does not load `.env` files.

## Development and maintenance

Run these commands from the repository root in a POSIX shell after the development setup above. The package lives in `src/xphide/` and the tests live in `tests/`.

### Run tests and measure coverage

The JWT tests require a nonempty `SJWTK` before Python imports the module. These commands set a test-only value for each run, leaving your shell environment unchanged.

```sh
SJWTK=local-test-signing-key uv run pytest tests/
```

To collect coverage and list untested lines, run the suite under Coverage.py.

```sh
SJWTK=local-test-signing-key uv run coverage run --source=xphide -m pytest tests/
uv run coverage report -m
```

### Check code quality

Check formatting, lint the source and tests, and scan the package for security issues.

```sh
uv run black --check src/ tests/
uv run ruff check src/ tests/
uv run bandit -r src/xphide/
```

To apply formatting changes, run `uv run black src/ tests/` and review the diff.

### Build the API documentation

Run the docstring examples and build the Sphinx reference with warnings treated as errors.

```sh
uv run pytest --doctest-modules src/xphide/
uv run sphinx-build -W -b html docs docs/_build/html
```

Open `docs/_build/html/index.html` in a browser to review the result.

### Update dependencies

After editing dependencies in `pyproject.toml`, refresh the lockfile and sync the development environment.

```sh
uv lock
uv sync --locked --group dev
```

To upgrade a specific dependency within the project's constraints, use `uv lock --upgrade-package bcrypt` in place of `uv lock`, substituting the desired package name. Review the changes to `uv.lock` and rerun the tests.

### Build distributions

Check the version in `pyproject.toml` and run the tests before building the source archive and wheel in `dist/`.

```sh
uv lock --check
uv build
```

## License

Released under the [MIT License](LICENSE).

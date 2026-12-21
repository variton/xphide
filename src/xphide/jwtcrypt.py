"""Create signed tokens and verify their claims.

The signature protects the integrity of the claims. Anyone with the token
can read its payload, so keep confidential data out of it.
"""

from jose import jwt
from xphide.envvar_loader import load


class JwtCrypt:
    """Sign and verify JSON Web Tokens (JWTs) with HS256.

    The default key is read from the ``SJWTK`` environment variable when
    the module is imported. Set it before importing the module or pass
    the same explicit key to both methods.

    >>> from secrets import token_urlsafe
    >>> from xphide.jwtcrypt import JwtCrypt
    >>> key = token_urlsafe(32)
    >>> token = JwtCrypt.encode({"sub": "reader"}, _key=key)
    >>> JwtCrypt.decode(token, _key=key)
    {'sub': 'reader'}
    """

    s_cypher = load()

    @staticmethod
    def encode(_payload: dict, _key: str = None) -> str:
        """Sign a set of claims and return the serialized JWT.

        :param dict _payload: Claims to include in the token.
        :param _key: Signing key. An omitted or empty key defaults to
            the value loaded from ``SJWTK``.
        :type _key: str or None
        :returns: A JWT signed with HS256.
        :rtype: str
        """
        return jwt.encode(_payload, key=_key or JwtCrypt.s_cypher)

    @staticmethod
    def decode(_token: str, _key: str = None) -> object:
        """Verify an HS256 token and return its claims.

        :param str _token: The serialized JWT to verify.
        :param _key: Verification key. An omitted or empty key defaults
            to the value loaded from ``SJWTK``.
        :type _key: str or None
        :returns: The verified claims.
        :rtype: dict
        :raises jose.exceptions.ExpiredSignatureError: If the token has expired.
        :raises jose.exceptions.JWTError: If the token is malformed, uses
            another algorithm, or fails signature or claim validation.
        """
        return jwt.decode(
            _token, key=_key or JwtCrypt.s_cypher, algorithms=["HS256"]
        )

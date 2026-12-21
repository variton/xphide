"""Hash passwords and verify them with bcrypt.

Each call to :meth:`Crypt.hash` generates a fresh salt. Store the returned
hash and use :meth:`Crypt.is_equal` to check a candidate password against it.

>>> from xphide.crypt import Crypt
>>> stored_hash = Crypt.hash("example-password")
>>> Crypt.is_equal(stored_hash, "example-password")
True
>>> Crypt.is_equal(stored_hash, "different-password")
False
"""

import bcrypt


class Crypt:
    """Hash and verify strings using ASCII encoding by default."""

    #: Encoding used for both passwords and bcrypt hashes.
    s_encoding_ = "ascii"

    @staticmethod
    def hash(entity: str) -> str:
        """Generate a salted bcrypt hash.

        :param str entity: Password to hash.
        :returns: The bcrypt hash, including the salt and cost factor.
        :rtype: str
        :raises UnicodeEncodeError: If the password cannot be encoded with
            :attr:`s_encoding_`.
        :raises ValueError: If the encoded password exceeds 72 bytes
            with bcrypt 5.0 or later.
        """

        x_bytes = bytes(entity, Crypt.s_encoding_)
        x_hash = bcrypt.hashpw(x_bytes, bcrypt.gensalt())
        return x_hash.decode(Crypt.s_encoding_)

    @staticmethod
    def is_equal(x_hash: str, entity: str) -> bool:
        """Check a candidate password against a stored bcrypt hash.

        :param str x_hash: Stored hash returned by :meth:`hash`.
        :param str entity: Candidate password.
        :returns: ``True`` if the password matches, otherwise ``False``.
        :rtype: bool
        :raises UnicodeEncodeError: If either argument cannot be encoded
            with :attr:`s_encoding_`.
        :raises ValueError: If bcrypt rejects the stored hash as invalid.
        """

        x_bytes = bytes(entity, Crypt.s_encoding_)
        ret = bcrypt.checkpw(x_bytes, bytes(x_hash, Crypt.s_encoding_))
        return True if ret else False

"""Encrypt text and recover it from Fernet tokens.

Use :attr:`Encoding.UTF8` for text outside the default ASCII character set.

>>> from xphide.xcrypt import Encoding, Xcrypt
>>> crypt = Xcrypt(encoding=Encoding.UTF8)
>>> token = crypt.encrypt("café")
>>> crypt.decrypt(token)
'café'
"""

from enum import Enum

from cryptography.fernet import Fernet


class Encoding(Enum):
    """Character encodings for plaintext."""

    #: The default encoding for ASCII characters.
    ASCII = 1
    #: UTF-8 for Unicode text.
    UTF8 = 2


#: Map each :class:`Encoding` to its Python codec name.
ENCODINGMAPPER = { Encoding.ASCII : "ascii", Encoding.UTF8 : "utf-8" }


class Xcrypt:
    """Encrypt and decrypt strings using a single cipher and text encoding.

    Each default instance generates its own Fernet key. To decrypt tokens
    across instances, supply ciphers that use the same key and select the
    same text encoding.

    :param Encoding encoding: Plaintext encoding. Defaults to :attr:`Encoding.ASCII`.
    :param dict mappper: Unused. The implementation always uses
        :data:`ENCODINGMAPPER`.
    :param cipher: A Fernet-compatible cipher. If omitted or set to
        None, a new Fernet cipher is created.
    :raises KeyError: If the encoding is missing from :data:`ENCODINGMAPPER`.
    """

    def __init__(self,encoding:Encoding=Encoding.ASCII,
                      mappper:dict=ENCODINGMAPPER,
                      cipher:object=None):

        if cipher is None:
            key = Fernet.generate_key()
            cipher = Fernet(key)

        self.cipher_=cipher
        self.encoding_=ENCODINGMAPPER[encoding]

    def encrypt(self,data: str) -> str:
        """Encode and encrypt plaintext.

        :param str data: Text to encrypt.
        :returns: The encrypted Fernet token.
        :rtype: bytes
        :raises UnicodeEncodeError: If the encoding cannot represent the text.
        """
        return self.cipher_.encrypt(data.encode(self.encoding_))

    def decrypt(self,data: str) -> str:
        """Verify and decrypt a token, then decode the plaintext.

        :param data: A Fernet token, typically returned by :meth:`encrypt`.
        :type data: bytes or str
        :returns: The original text.
        :rtype: str
        :raises cryptography.fernet.InvalidToken: If the token is malformed,
            has been modified, or was encrypted with a different key.
        :raises UnicodeDecodeError: If the decrypted bytes cannot be decoded
            with the selected encoding.
        """
        return self.cipher_.decrypt(data).decode(self.encoding_)

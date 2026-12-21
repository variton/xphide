"""Read environment variables from the current process."""


def load(envvar:str=None) -> str|None:
    """Return the value of an environment variable.

    :param envvar: Variable name. Omitting it or passing ``None`` selects
        ``SJWTK``.
    :type envvar: str or None
    :returns: The value as stored, including an empty string, or ``None``
        if the variable is missing.
    :rtype: str or None

    To use a default only when a variable is missing:

    >>> from xphide.envvar_loader import load
    >>> mode = load("XPHIDE_MODE")
    >>> if mode is None:
    ...     mode = "local"
    """
    try:
        return __import__("os").environ["SJWTK"] if envvar is None else __import__("os").environ[envvar]
    except KeyError as e:
        return None

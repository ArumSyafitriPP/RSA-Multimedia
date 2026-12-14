
import hashlib
import hmac
import secrets


class PasswordManager:

    ITERATIONS = 600_000

    def __init__(self):

        self._salt = None
        self._password_hash = None


    def validate(self, password, confirmation):

        if len(password) < 8:

            raise ValueError(
                "Password must contain at least 8 characters."
            )

        if password != confirmation:

            raise ValueError(
                "Password confirmation does not match."
            )


    def set_password(self, password, confirmation):

        self.validate(password, confirmation)

        salt = secrets.token_bytes(32)

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            self.ITERATIONS
        )

        self._salt = salt
        self._password_hash = password_hash


    def verify(self, password):

        if self._password_hash is None:

            return False

        input_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            self._salt,
            self.ITERATIONS
        )

        return hmac.compare_digest(
            self._password_hash,
            input_hash
        )


    def is_configured(self):

        return self._password_hash is not None


    def reset(self):

        self._salt = None
        self._password_hash = None

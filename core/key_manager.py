
import activity_log
import rsa_text


class KeyManager:

    def __init__(self):

        self.reset()


    def generate(self, p, q, e):

        # Batas parameter untuk mode pembelajaran
        if not (2 <= p <= 1_000_000):
            raise ValueError(
                "Prime p must be between 2 and 1,000,000."
            )

        if not (2 <= q <= 1_000_000):
            raise ValueError(
                "Prime q must be between 2 and 1,000,000."
            )

        if p * q <= 255:
            raise ValueError(
                "RSA modulus must be greater than 255."
            )

        # Menghitung durasi pembentukan kunci
        start_time = activity_log.start_timer()

        # Menggunakan algoritma RSA sebelumnya
        public_key, private_key = rsa_text.generate_key(
            p,
            q,
            e
        )

        duration = activity_log.end_timer(
            start_time
        )

        self.p = p
        self.q = q
        self.e = e

        self.n = p * q
        self.phi = (p - 1) * (q - 1)
        self.d = private_key[0]

        self.public_key = public_key
        self.private_key = private_key

        self.duration = duration

        return public_key, private_key


    def has_key(self):

        return (
            self.public_key is not None
            and self.private_key is not None
        )


    def reset(self):

        self.p = None
        self.q = None
        self.e = None

        self.n = None
        self.phi = None
        self.d = None

        self.public_key = None
        self.private_key = None

        self.duration = None

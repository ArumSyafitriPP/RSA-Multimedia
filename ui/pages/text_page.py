
import customtkinter as ctk

from tkinter import messagebox

import rsa_text
import activity_log

from ui.theme import Colors, Fonts

from ui.components import (
    PageHeader,
    Card,
    SectionTitle,
    PrimaryButton,
    SecondaryButton,
    SuccessButton,
    TextArea,
    DurationLabel,
    StatusMessage
)


class TextPage(ctk.CTkScrollableFrame):

    def __init__(self, master, app):

        super().__init__(
            master,
            fg_color=Colors.BACKGROUND,
            corner_radius=0
        )

        self.app = app

        self.columnconfigure(0, weight=1)

        self.build_page()


    # ======================================
    # BUILD PAGE
    # ======================================

    def build_page(self):

        PageHeader(
            self,
            title="Text Encryption",
            subtitle=(
                "Encrypt and decrypt plain text "
                "using the RSA algorithm."
            )
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=24,
            pady=(24, 20)
        )


        # ==================================
        # RSA KEY STATUS
        # ==================================

        key_card = Card(self)

        key_card.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        self.key_status = StatusMessage(
            key_card,
            text="RSA Key Not Available"
        )

        self.key_status.pack(
            side="left",
            padx=20,
            pady=18
        )

        PrimaryButton(
            key_card,
            text="Manage Keys",
            width=130,
            command=lambda: self.app.show_page("keys")
        ).pack(
            side="right",
            padx=20,
            pady=12
        )


        # ==================================
        # MAIN WORKSPACE
        # ==================================

        workspace = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        workspace.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        workspace.columnconfigure(
            0, weight=1, uniform="text"
        )

        workspace.columnconfigure(
            1, weight=1, uniform="text"
        )


        # ==================================
        # ENCRYPTION CARD
        # ==================================

        encrypt_card = Card(workspace)

        encrypt_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8)
        )

        SectionTitle(
            encrypt_card,
            text="01. Encryption"
        ).pack(
            fill="x",
            padx=20,
            pady=(20, 6)
        )

        ctk.CTkLabel(
            encrypt_card,
            text="Transform plaintext into ciphertext.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        self.plaintext = TextArea(
            encrypt_card,
            label="Plaintext",
            height=140
        )

        self.plaintext.pack(
            fill="x",
            padx=20,
            pady=(0, 12)
        )

        PrimaryButton(
            encrypt_card,
            text="Encrypt Text",
            command=self.encrypt
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        self.ciphertext = TextArea(
            encrypt_card,
            label="Ciphertext Output",
            height=140,
            readonly=True
        )

        self.ciphertext.pack(
            fill="x",
            padx=20,
            pady=(0, 12)
        )

        SecondaryButton(
            encrypt_card,
            text="Copy Ciphertext",
            command=lambda: self.copy_text(
                self.ciphertext.get()
            )
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 12)
        )

        self.encryption_time = DurationLabel(
            encrypt_card,
            prefix="Encryption time"
        )

        self.encryption_time.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )


        # ==================================
        # DECRYPTION CARD
        # ==================================

        decrypt_card = Card(workspace)

        decrypt_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(8, 0)
        )

        SectionTitle(
            decrypt_card,
            text="02. Decryption"
        ).pack(
            fill="x",
            padx=20,
            pady=(20, 6)
        )

        ctk.CTkLabel(
            decrypt_card,
            text="Restore ciphertext into its original text.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        self.cipher_input = TextArea(
            decrypt_card,
            label="Ciphertext Input",
            height=140
        )

        self.cipher_input.pack(
            fill="x",
            padx=20,
            pady=(0, 12)
        )

        SuccessButton(
            decrypt_card,
            text="Decrypt Text",
            command=self.decrypt
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        self.decrypted_text = TextArea(
            decrypt_card,
            label="Decrypted Text",
            height=140,
            readonly=True
        )

        self.decrypted_text.pack(
            fill="x",
            padx=20,
            pady=(0, 12)
        )

        SecondaryButton(
            decrypt_card,
            text="Copy Decrypted Text",
            command=lambda: self.copy_text(
                self.decrypted_text.get()
            )
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 12)
        )

        self.decryption_time = DurationLabel(
            decrypt_card,
            prefix="Decryption time"
        )

        self.decryption_time.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )


        # ==================================
        # PASSWORD VERIFICATION NOTICE
        # ==================================

        security_card = Card(
            self,
            fg_color=Colors.INFO_LIGHT,
            border_color="#BAE6FD"
        )

        security_card.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        ctk.CTkLabel(
            security_card,
            text="Password Verification",
            font=Fonts.BODY_BOLD,
            text_color=Colors.INFO,
            anchor="w"
        ).pack(
            fill="x",
            padx=16,
            pady=(12, 4)
        )

        ctk.CTkLabel(
            security_card,
            text=(
                "Your session password is required "
                "before performing decryption."
            ),
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY,
            anchor="w",
            wraplength=650
        ).pack(
            fill="x",
            padx=16,
            pady=(0, 12)
        )


        # ==================================
        # FOOTER ACTIONS
        # ==================================

        footer = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        footer.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 24)
        )

        self.local_status = StatusMessage(
            footer,
            text="Ready to process text."
        )

        self.local_status.pack(
            side="left"
        )

        SecondaryButton(
            footer,
            text="Reset Workspace",
            width=150,
            command=self.reset
        ).pack(
            side="right"
        )


    # ======================================
    # ENCRYPT TEXT
    # ======================================

    def encrypt(self):

        if self.app.public_key is None:

            messagebox.showwarning(
                "Key Required",
                "Generate an RSA key pair first."
            )

            return

        plaintext = self.plaintext.get()

        start_time = None
        duration = None

        self.ciphertext.clear()
        self.cipher_input.clear()
        self.decrypted_text.clear()

        self.encryption_time.reset()
        self.decryption_time.reset()

        try:

            if not plaintext.strip():

                raise ValueError(
                    "Please enter plaintext."
                )

            # Start processing timer
            start_time = activity_log.start_timer()

            # Existing RSA algorithm
            result = rsa_text.encrypt_text(
                plaintext,
                self.app.public_key
            )

            duration = activity_log.end_timer(
                start_time
            )

            cipher = " ".join(
                map(str, result)
            )

            # Display ciphertext
            self.ciphertext.set(cipher)

            # Automatically transfer ciphertext
            self.cipher_input.set(cipher)

            self.encryption_time.set_duration(
                duration
            )

            # Record activity
            activity_log.add_log(
                activity="Enkripsi Text",
                description=(
                    f"Successfully encrypted "
                    f"{len(plaintext)} characters"
                ),
                duration=duration,
                status="Berhasil"
            )

            self.local_status.set_status(
                "Text encrypted successfully.",
                "success"
            )

            self.app.set_status(
                f"Text encryption completed | "
                f"{duration:.6f} s",
                "success"
            )

        except (ValueError, OverflowError) as error:

            if duration is None and start_time is not None:

                duration = activity_log.end_timer(
                    start_time
                )

            activity_log.add_log(
                activity="Enkripsi Text",
                description="Text encryption failed",
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                "Text encryption failed.",
                "error"
            )

            self.app.set_status(
                "Text encryption failed.",
                "error"
            )

            messagebox.showerror(
                "Encryption Failed",
                str(error)
            )


    # ======================================
    # DECRYPT TEXT
    # ======================================

    def decrypt(self):

        if self.app.private_key is None:

            messagebox.showwarning(
                "Key Required",
                "Generate an RSA key pair first."
            )

            return

        cipher = self.cipher_input.get()

        self.decrypted_text.clear()
        self.decryption_time.reset()

        if not cipher.strip():

            messagebox.showwarning(
                "Empty Ciphertext",
                "Please enter ciphertext."
            )

            return

        # Verify session password
        key_page = self.app.pages["keys"]

        if not key_page.verify_password():

            self.local_status.set_status(
                "Decryption access not authorized.",
                "warning"
            )

            return

        start_time = None
        duration = None

        try:

            ciphertext = list(
                map(int, cipher.split())
            )

            # Start processing timer
            start_time = activity_log.start_timer()

            # Existing RSA algorithm
            result = rsa_text.decrypt_text(
                ciphertext,
                self.app.private_key
            )

            duration = activity_log.end_timer(
                start_time
            )

            self.decrypted_text.set(result)

            self.decryption_time.set_duration(
                duration
            )

            activity_log.add_log(
                activity="Dekripsi Text",
                description=(
                    f"Successfully decrypted "
                    f"{len(ciphertext)} blocks"
                ),
                duration=duration,
                status="Berhasil"
            )

            self.local_status.set_status(
                "Text decrypted successfully.",
                "success"
            )

            self.app.set_status(
                f"Text decryption completed | "
                f"{duration:.6f} s",
                "success"
            )

        except (ValueError, OverflowError) as error:

            if duration is None and start_time is not None:

                duration = activity_log.end_timer(
                    start_time
                )

            activity_log.add_log(
                activity="Dekripsi Text",
                description="Text decryption failed",
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                "Text decryption failed.",
                "error"
            )

            self.app.set_status(
                "Text decryption failed.",
                "error"
            )

            messagebox.showerror(
                "Decryption Failed",
                str(error)
            )


    # ======================================
    # COPY TEXT
    # ======================================

    def copy_text(self, value):

        if not value:

            messagebox.showwarning(
                "Empty Output",
                "There is no text to copy."
            )

            return

        self.app.clipboard_clear()

        self.app.clipboard_append(value)

        self.app.set_status(
            "Text copied to clipboard.",
            "success"
        )


    # ======================================
    # RESET WORKSPACE
    # ======================================

    def reset(self):

        self.plaintext.clear()
        self.ciphertext.clear()
        self.cipher_input.clear()
        self.decrypted_text.clear()

        self.encryption_time.reset()
        self.decryption_time.reset()

        self.local_status.set_status(
            "Workspace has been reset."
        )

        self.app.set_status(
            "Text workspace reset."
        )


    # ======================================
    # REFRESH KEY STATUS
    # ======================================

    def refresh(self):

        if self.app.public_key is not None:

            self.key_status.set_status(
                f"RSA Key Available | "
                f"Public Key: {self.app.public_key}",
                "success"
            )

        else:

            self.key_status.set_status(
                "RSA Key Not Available",
                "warning"
            )

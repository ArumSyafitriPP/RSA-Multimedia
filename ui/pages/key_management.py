
import customtkinter as ctk

from tkinter import messagebox, simpledialog

import activity_log

from core.key_manager import KeyManager
from core.password_manager import PasswordManager

from ui.theme import Colors, Fonts

from ui.components import (
    PageHeader,
    Card,
    SectionTitle,
    InputField,
    PasswordField,
    PrimaryButton,
    SecondaryButton,
    InfoCard,
    DurationLabel,
    StatusMessage,
    Divider
)


class KeyManagementPage(ctk.CTkScrollableFrame):

    def __init__(self, master, app):

        super().__init__(
            master,
            fg_color=Colors.BACKGROUND,
            corner_radius=0
        )

        self.app = app

        self.key_manager = KeyManager()
        self.password_manager = PasswordManager()

        self.private_visible = False

        self.columnconfigure(0, weight=1)

        self.build_page()


    # ======================================
    # BUILD PAGE
    # ======================================

    def build_page(self):

        PageHeader(
            self,
            title="Key Management",
            subtitle=(
                "Generate and manage RSA keys "
                "for multimedia encryption."
            )
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=24,
            pady=(24, 20)
        )


        # ==================================
        # RSA PARAMETERS CARD
        # ==================================

        parameter_card = Card(self)

        parameter_card.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        SectionTitle(
            parameter_card,
            text="01. RSA Parameters"
        ).pack(
            fill="x",
            padx=20,
            pady=(20, 6)
        )

        ctk.CTkLabel(
            parameter_card,
            text="Enter two prime numbers and a public exponent.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        parameter_grid = ctk.CTkFrame(
            parameter_card,
            fg_color="transparent"
        )

        parameter_grid.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        for column in range(3):

            parameter_grid.columnconfigure(
                column,
                weight=1,
                uniform="parameters"
            )


        # Prime p
        self.input_p = InputField(
            parameter_grid,
            label="Prime Number (p)",
            placeholder="e.g. 61"
        )

        self.input_p.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8)
        )


        # Prime q
        self.input_q = InputField(
            parameter_grid,
            label="Prime Number (q)",
            placeholder="e.g. 53"
        )

        self.input_q.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=8
        )


        # Exponent e
        self.input_e = InputField(
            parameter_grid,
            label="Public Exponent (e)",
            placeholder="e.g. 17"
        )

        self.input_e.grid(
            row=0,
            column=2,
            sticky="ew",
            padx=(8, 0)
        )


        # ==================================
        # SECURITY PASSWORD
        # ==================================

        Divider(parameter_card).pack(
            fill="x",
            padx=20
        )

        SectionTitle(
            parameter_card,
            text="02. Security Password"
        ).pack(
            fill="x",
            padx=20,
            pady=(20, 6)
        )

        ctk.CTkLabel(
            parameter_card,
            text=(
                "Set a session password for "
                "private key verification."
            ),
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        password_grid = ctk.CTkFrame(
            parameter_card,
            fg_color="transparent"
        )

        password_grid.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        password_grid.columnconfigure(0, weight=1)
        password_grid.columnconfigure(1, weight=1)

        self.input_password = PasswordField(
            password_grid,
            label="Password",
            placeholder="Minimum 8 characters"
        )

        self.input_password.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8)
        )

        self.input_confirmation = PasswordField(
            password_grid,
            label="Confirm Password",
            placeholder="Repeat password"
        )

        self.input_confirmation.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(8, 0)
        )


        # ==================================
        # ACTION BUTTONS
        # ==================================

        button_frame = ctk.CTkFrame(
            parameter_card,
            fg_color="transparent"
        )

        button_frame.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        PrimaryButton(
            button_frame,
            text="Generate Key",
            width=180,
            command=self.generate_key
        ).pack(
            side="left",
            padx=(0, 10)
        )

        SecondaryButton(
            button_frame,
            text="Reset Key",
            width=120,
            command=self.reset_key
        ).pack(side="left")


        self.local_status = StatusMessage(
            parameter_card,
            text="Ready to generate RSA keys."
        )

        self.local_status.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )


        # ==================================
        # PUBLIC AND PRIVATE KEY CARDS
        # ==================================

        key_grid = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        key_grid.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        key_grid.columnconfigure(
            0,
            weight=1,
            uniform="keys"
        )

        key_grid.columnconfigure(
            1,
            weight=1,
            uniform="keys"
        )


        # Public Key
        self.public_card = InfoCard(
            key_grid,
            title="PUBLIC KEY",
            value="Not Generated",
            description="Used for encryption"
        )

        self.public_card.value_label.configure(
            font=("Consolas", 18, "bold")
        )

        self.public_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8)
        )

        PrimaryButton(
            self.public_card,
            text="Copy Public Key",
            command=self.copy_public_key
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )


        # Private Key
        self.private_card = InfoCard(
            key_grid,
            title="PRIVATE KEY",
            value="Not Generated",
            description="Used for decryption"
        )

        self.private_card.value_label.configure(
            font=("Consolas", 18, "bold")
        )

        self.private_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(8, 0)
        )

        self.reveal_button = SecondaryButton(
            self.private_card,
            text="Reveal Private Key",
            command=self.toggle_private_key
        )

        self.reveal_button.pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )


        # ==================================
        # RSA CALCULATION RESULTS
        # ==================================

        result_card = Card(self)

        result_card.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        SectionTitle(
            result_card,
            text="03. Calculation Results"
        ).pack(
            fill="x",
            padx=20,
            pady=(20, 16)
        )

        result_grid = ctk.CTkFrame(
            result_card,
            fg_color="transparent"
        )

        result_grid.pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        for column in range(3):

            result_grid.columnconfigure(
                column,
                weight=1
            )

        self.result_labels = {}

        results = [
            ("n", "Modulus (n)"),
            ("phi", "Totient (phi)"),
            ("d", "Private Exponent (d)")
        ]

        for index, (name, title) in enumerate(results):

            item = ctk.CTkFrame(
                result_grid,
                fg_color=Colors.SURFACE_HOVER,
                corner_radius=8
            )

            item.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=5
            )

            ctk.CTkLabel(
                item,
                text=title,
                font=Fonts.SMALL,
                text_color=Colors.TEXT_MUTED
            ).pack(
                pady=(12, 4)
            )

            value = ctk.CTkLabel(
                item,
                text="-",
                font=("Consolas", 18, "bold"),
                text_color=Colors.TEXT_PRIMARY
            )

            value.pack(
                pady=(0, 12)
            )

            self.result_labels[name] = value


        # ==================================
        # GENERATION DURATION
        # ==================================

        self.duration_label = DurationLabel(
            result_card,
            prefix="Key generation time"
        )

        self.duration_label.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )


        # ==================================
        # EDUCATIONAL NOTICE
        # ==================================

        ctk.CTkLabel(
            self,
            text=(
                "Educational mode: RSA without padding "
                "is not suitable for sensitive data."
            ),
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=750,
            justify="left"
        ).grid(
            row=4,
            column=0,
            sticky="w",
            padx=24,
            pady=(0, 24)
        )


    # ======================================
    # GENERATE RSA KEY
    # ======================================

    def generate_key(self):

        if self.key_manager.has_key():

            confirmed = messagebox.askyesno(
                "Replace RSA Key",
                "Replace the current RSA key pair?\n\n"
                "Previously encrypted files require "
                "their original key.",
                parent=self.winfo_toplevel()
            )

            if not confirmed:
                return

        start_time = None

        try:

            p = int(self.input_p.get())
            q = int(self.input_q.get())
            e = int(self.input_e.get())

            password = self.input_password.get()

            confirmation = self.input_confirmation.get()

            # Validate password
            self.password_manager.validate(
                password,
                confirmation
            )

            # Temporary managers
            new_key = KeyManager()
            new_password = PasswordManager()

            start_time = activity_log.start_timer()

            public_key, private_key = new_key.generate(
                p,
                q,
                e
            )

            new_password.set_password(
                password,
                confirmation
            )

            # Replace state after successful validation
            self.key_manager = new_key
            self.password_manager = new_password

            # Share key with main application
            self.app.public_key = public_key
            self.app.private_key = private_key

            self.private_visible = False

            self.public_card.set_value(public_key)

            self.private_card.set_value("********")

            self.reveal_button.configure(
                text="Reveal Private Key"
            )

            self.result_labels["n"].configure(
                text=str(self.key_manager.n)
            )

            self.result_labels["phi"].configure(
                text=str(self.key_manager.phi)
            )

            self.result_labels["d"].configure(
                text="********"
            )

            duration = self.key_manager.duration

            self.duration_label.set_duration(
                duration
            )

            # Clear password input
            self.input_password.clear()
            self.input_confirmation.clear()

            # Record activity
            activity_log.add_log(
                activity="Generate Key",
                description="RSA key pair generated successfully",
                duration=duration,
                status="Berhasil"
            )

            self.local_status.set_status(
                "RSA key pair generated successfully.",
                "success"
            )

            self.app.set_status(
                f"Key generated | {duration:.6f} s",
                "success"
            )

        except (ValueError, OverflowError) as error:

            duration = (
                activity_log.end_timer(start_time)
                if start_time is not None
                else None
            )

            activity_log.add_log(
                activity="Generate Key",
                description="RSA key generation failed",
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                str(error),
                "error"
            )

            self.app.set_status(
                "Key generation failed.",
                "error"
            )

            messagebox.showerror(
                "Key Generation Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # VERIFY PASSWORD
    # ======================================

    def verify_password(self):

        if not self.key_manager.has_key():

            messagebox.showwarning(
                "Key Required",
                "Generate an RSA key pair first.",
                parent=self.winfo_toplevel()
            )

            return False

        password = simpledialog.askstring(
            "Security Verification",
            "Enter your session password:",
            show="*",
            parent=self.winfo_toplevel()
        )

        if password is None:

            return False

        if not self.password_manager.verify(password):

            activity_log.add_log(
                activity="Password Verification",
                description="Incorrect password",
                duration=None,
                status="Gagal"
            )

            self.app.set_status(
                "Password verification failed.",
                "error"
            )

            messagebox.showerror(
                "Access Denied",
                "Incorrect password.",
                parent=self.winfo_toplevel()
            )

            return False

        return True


    # ======================================
    # SHOW / HIDE PRIVATE KEY
    # ======================================

    def toggle_private_key(self):

        if self.private_visible:

            self.hide_private_key()
            return

        if not self.verify_password():

            return

        self.private_visible = True

        self.private_card.set_value(
            self.key_manager.private_key
        )

        self.result_labels["d"].configure(
            text=str(self.key_manager.d)
        )

        self.reveal_button.configure(
            text="Hide Private Key"
        )

        activity_log.add_log(
            activity="Private Key Access",
            description="Private key revealed after verification",
            duration=None,
            status="Berhasil"
        )

        self.app.set_status(
            "Private key access authorized.",
            "success"
        )


    def hide_private_key(self):

        self.private_visible = False

        if self.key_manager.has_key():

            self.private_card.set_value("********")

            self.result_labels["d"].configure(
                text="********"
            )

        self.reveal_button.configure(
            text="Reveal Private Key"
        )


    # ======================================
    # COPY PUBLIC KEY
    # ======================================

    def copy_public_key(self):

        if not self.key_manager.has_key():

            messagebox.showwarning(
                "Key Required",
                "Generate an RSA key pair first.",
                parent=self.winfo_toplevel()
            )

            return

        self.app.clipboard_clear()

        self.app.clipboard_append(
            str(self.key_manager.public_key)
        )

        self.app.set_status(
            "Public key copied to clipboard.",
            "success"
        )


    # ======================================
    # RESET KEY
    # ======================================

    def reset_key(self):

        confirmed = messagebox.askyesno(
            "Reset Key",
            "Reset all RSA parameters, keys and password?",
            parent=self.winfo_toplevel()
        )

        if not confirmed:

            return

        self.key_manager.reset()
        self.password_manager.reset()

        self.app.public_key = None
        self.app.private_key = None

        self.private_visible = False

        self.input_p.clear()
        self.input_q.clear()
        self.input_e.clear()

        self.input_password.clear()
        self.input_confirmation.clear()

        self.public_card.set_value("Not Generated")
        self.private_card.set_value("Not Generated")

        self.reveal_button.configure(
            text="Reveal Private Key"
        )

        for label in self.result_labels.values():

            label.configure(text="-")

        self.duration_label.reset()

        self.local_status.set_status(
            "RSA parameters have been reset."
        )

        self.app.set_status(
            "RSA keys and password reset."
        )

        activity_log.add_log(
            activity="Reset Key",
            description="RSA keys and session password reset",
            duration=None,
            status="Berhasil"
        )


    def refresh(self):

        self.hide_private_key()

import customtkinter as ctk

from ui.theme import Colors, Fonts

from ui.components import (
    PageHeader,
    Card,
    InfoCard,
    PrimaryButton
)


class DashboardPage(ctk.CTkScrollableFrame):

    def __init__(self, master, app):

        super().__init__(
            master,
            fg_color=Colors.BACKGROUND,
            corner_radius=0
        )

        self.app = app

        self.columnconfigure(0, weight=1)

        self.build_page()


    def build_page(self):

        # ==================================
        # PAGE HEADER
        # ==================================

        PageHeader(
            self,
            title="Overview",
            subtitle=(
                "Welcome to your RSA "
                "cryptography workspace."
            )
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=24,
            pady=(24, 20)
        )


        # ==================================
        # HERO SECTION
        # ==================================

        hero = ctk.CTkFrame(
            self,
            fg_color=Colors.SIDEBAR,
            corner_radius=16
        )

        hero.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 20)
        )

        ctk.CTkLabel(
            hero,
            text="RSA CRYPTOGRAPHY",
            font=Fonts.SMALL,
            text_color="#93C5FD",
            anchor="w"
        ).pack(
            fill="x",
            padx=24,
            pady=(24, 5)
        )

        ctk.CTkLabel(
            hero,
            text="Explore. Encrypt. Decrypt.",
            font=("Segoe UI", 30, "bold"),
            text_color=Colors.TEXT_WHITE,
            anchor="w"
        ).pack(
            fill="x",
            padx=24
        )

        ctk.CTkLabel(
            hero,
            text=(
                "Manage RSA keys and explore multimedia "
                "encryption and decryption in one workspace."
            ),
            font=Fonts.BODY,
            text_color="#CBD5E1",
            wraplength=650,
            justify="left",
            anchor="w"
        ).pack(
            fill="x",
            padx=24,
            pady=(8, 18)
        )

        PrimaryButton(
            hero,
            text="Generate RSA Key",
            width=180,
            command=lambda: self.app.show_page("keys")
        ).pack(
            anchor="w",
            padx=24,
            pady=(0, 24)
        )


        # ==================================
        # STATISTIC CARDS
        # ==================================

        stats = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        stats.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 24)
        )

        for column in range(3):

            stats.columnconfigure(
                column,
                weight=1,
                uniform="stats"
            )

        self.key_card = InfoCard(
            stats,
            title="Key Status",
            value="Not Generated",
            description="RSA key pair"
        )

        self.key_card.value_label.configure(
            font=("Segoe UI", 18, "bold")
        )

        self.key_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 6)
        )

        self.log_card = InfoCard(
            stats,
            title="Activity Log",
            value="0",
            description="Recorded activities"
        )

        self.log_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=6
        )

        InfoCard(
            stats,
            title="Media Types",
            value="5",
            description="Supported categories"
        ).grid(
            row=0,
            column=2,
            sticky="nsew",
            padx=(6, 0)
        )


        # ==================================
        # MULTIMEDIA WORKSPACE
        # ==================================

        ctk.CTkLabel(
            self,
            text="Multimedia Workspace",
            font=Fonts.SECTION_TITLE,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).grid(
            row=3,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 12)
        )

        workspace = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        workspace.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 24)
        )

        for column in range(2):

            workspace.columnconfigure(
                column,
                weight=1,
                uniform="media"
            )

        features = [

            (
                "01",
                "Text",
                "Encrypt and decrypt plain text.",
                "text"
            ),

            (
                "02",
                "Document",
                "PDF, Word, Excel, TXT and CSV.",
                "document"
            ),

            (
                "03",
                "Image",
                "Encrypt and restore image files.",
                "image"
            ),

            (
                "04",
                "Audio",
                "Encrypt and restore audio files.",
                "audio"
            ),

            (
                "05",
                "Video",
                "Encrypt and restore video files.",
                "video"
            ),

            (
                "06",
                "Activity Log",
                "Monitor processes and duration.",
                "activity"
            )
        ]

        for index, feature in enumerate(features):

            number, title, description, page = feature

            card = Card(workspace)

            card.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=6,
                pady=6
            )

            ctk.CTkLabel(
                card,
                text=number,
                font=("Segoe UI", 22, "bold"),
                text_color=Colors.PRIMARY,
                anchor="w"
            ).pack(
                fill="x",
                padx=18,
                pady=(16, 4)
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=Fonts.SECTION_TITLE,
                text_color=Colors.TEXT_PRIMARY,
                anchor="w"
            ).pack(
                fill="x",
                padx=18
            )

            ctk.CTkLabel(
                card,
                text=description,
                font=Fonts.SMALL,
                text_color=Colors.TEXT_MUTED,
                wraplength=280,
                justify="left",
                anchor="w"
            ).pack(
                fill="x",
                padx=18,
                pady=(5, 12)
            )

            ctk.CTkButton(
                card,
                text="Open Workspace",
                height=34,
                corner_radius=8,
                fg_color=Colors.PRIMARY_LIGHT,
                hover_color="#DBEAFE",
                text_color=Colors.PRIMARY,
                font=Fonts.SMALL,
                command=lambda name=page: (
                    self.app.show_page(name)
                )
            ).pack(
                anchor="w",
                padx=18,
                pady=(0, 16)
            )


        # ==================================
        # EDUCATIONAL NOTICE
        # ==================================

        notice = Card(
            self,
            fg_color=Colors.INFO_LIGHT,
            border_color="#BAE6FD"
        )

        notice.grid(
            row=5,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 24)
        )

        ctk.CTkLabel(
            notice,
            text="Educational Mode",
            font=Fonts.BODY_BOLD,
            text_color=Colors.INFO,
            anchor="w"
        ).pack(
            fill="x",
            padx=16,
            pady=(12, 4)
        )

        ctk.CTkLabel(
            notice,
            text=(
                "This application demonstrates textbook RSA. "
                "It is not intended to protect sensitive data."
            ),
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY,
            wraplength=650,
            justify="left",
            anchor="w"
        ).pack(
            fill="x",
            padx=16,
            pady=(0, 12)
        )


    def refresh(self):

        if self.app.public_key is not None:

            self.key_card.set_value("Generated")

            self.key_card.value_label.configure(
                text_color=Colors.SUCCESS
            )

        else:

            self.key_card.set_value("Not Generated")

            self.key_card.value_label.configure(
                text_color=Colors.TEXT_PRIMARY
            )

        self.log_card.set_value(
            self.app.get_activity_count()
        )

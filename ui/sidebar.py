
import customtkinter as ctk

from ui.theme import (
    Colors,
    Fonts,
    Sizes,
    SIDEBAR_WIDTH,
    APP_VERSION
)


class Sidebar(ctk.CTkFrame):

    def __init__(self, master, on_navigate):

        super().__init__(
            master,
            width=SIDEBAR_WIDTH,
            fg_color=Colors.SIDEBAR,
            corner_radius=0
        )

        self.on_navigate = on_navigate
        self.buttons = {}

        self.pack_propagate(False)

        self.build_sidebar()


    def build_sidebar(self):

        # ==================================
        # APPLICATION BRAND
        # ==================================

        brand = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        brand.pack(
            fill="x",
            padx=20,
            pady=(28, 24)
        )

        ctk.CTkLabel(
            brand,
            text="RSA",
            font=("Segoe UI", 32, "bold"),
            text_color="#60A5FA",
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            brand,
            text="Multimedia",
            font=("Segoe UI", 22, "bold"),
            text_color=Colors.TEXT_WHITE,
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            brand,
            text="Cryptography Workspace",
            font=Fonts.SMALL,
            text_color=Colors.SIDEBAR_MUTED,
            anchor="w"
        ).pack(fill="x", pady=(4, 0))


        # ==================================
        # NAVIGATION
        # ==================================

        ctk.CTkLabel(
            self,
            text="WORKSPACE",
            font=Fonts.CAPTION,
            text_color=Colors.SIDEBAR_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=22,
            pady=(5, 10)
        )

        menus = [
            ("overview", "Overview"),
            ("keys", "Key Management"),
            ("text", "Text"),
            ("document", "Document"),
            ("image", "Image"),
            ("audio", "Audio"),
            ("video", "Video"),
            ("activity", "Activity Log")
        ]

        for page, title in menus:

            button = ctk.CTkButton(
                self,
                text=title,
                height=Sizes.SIDEBAR_BUTTON_HEIGHT,
                corner_radius=8,
                fg_color="transparent",
                hover_color=Colors.SIDEBAR_HOVER,
                text_color=Colors.SIDEBAR_TEXT,
                font=Fonts.SIDEBAR,
                anchor="w",
                command=lambda name=page: self.navigate(name)
            )

            button.pack(
                fill="x",
                padx=12,
                pady=3
            )

            self.buttons[page] = button


        # ==================================
        # SIDEBAR FOOTER
        # ==================================

        footer = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        footer.pack(
            side="bottom",
            fill="x",
            padx=20,
            pady=20
        )

        ctk.CTkFrame(
            footer,
            height=1,
            fg_color="#334155"
        ).pack(
            fill="x",
            pady=(0, 12)
        )

        ctk.CTkLabel(
            footer,
            text="Educational Edition",
            font=Fonts.SMALL,
            text_color=Colors.SIDEBAR_TEXT,
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            footer,
            text=f"Version {APP_VERSION}",
            font=Fonts.CAPTION,
            text_color=Colors.SIDEBAR_MUTED,
            anchor="w"
        ).pack(fill="x")


    def navigate(self, page):

        self.set_active(page)

        self.on_navigate(page)


    def set_active(self, page):

        for name, button in self.buttons.items():

            if name == page:

                button.configure(
                    fg_color=Colors.PRIMARY,
                    text_color=Colors.TEXT_WHITE
                )

            else:

                button.configure(
                    fg_color="transparent",
                    text_color=Colors.SIDEBAR_TEXT
                )

import customtkinter as ctk
import activity_log

from ui.theme import (
    APP_NAME,
    APP_VERSION,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    MIN_WIDTH,
    MIN_HEIGHT,
    Colors,
    Fonts,
    apply_theme
)

from ui.sidebar import Sidebar

from ui.components import (
    PageHeader,
    Card,
    PrimaryButton,
    StatusMessage
)

from ui.pages.dashboard import DashboardPage
from ui.pages.key_management import KeyManagementPage
from ui.pages.text_page import TextPage
from ui.pages.document_page import DocumentPage
from ui.pages.image_page import ImagePage
from ui.pages.audio_page import AudioPage
from ui.pages.video_page import VideoPage
from ui.pages.activity_page import ActivityPage

# ==========================================
# MAIN APPLICATION
# ==========================================

class RSAMultimediaApp(ctk.CTk):

    def __init__(self):

        apply_theme()

        super().__init__()

        self.title(
            f"{APP_NAME} | Cryptography Workspace"
        )

        self.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
        )

        self.minsize(
            MIN_WIDTH,
            MIN_HEIGHT
        )

        self.configure(
            fg_color=Colors.BACKGROUND
        )


        # ==================================
        # APPLICATION STATE
        # ==================================

        self.public_key = None
        self.private_key = None

        self.current_page = None

        self.pages = {}


        # ==================================
        # MAIN LAYOUT
        # ==================================

        self.grid_columnconfigure(
            1,
            weight=1
        )

        self.grid_rowconfigure(
            0,
            weight=1
        )

        self.build_sidebar()
        self.build_workspace()
        self.build_status_bar()
        self.register_pages()

        self.show_page("overview")


    # ======================================
    # SIDEBAR
    # ======================================

    def build_sidebar(self):

        self.sidebar = Sidebar(
            self,
            on_navigate=self.show_page
        )

        self.sidebar.grid(
            row=0,
            column=0,
            rowspan=2,
            sticky="nsew"
        )


    # ======================================
    # WORKSPACE
    # ======================================

    def build_workspace(self):

        self.workspace = ctk.CTkFrame(
            self,
            fg_color=Colors.BACKGROUND,
            corner_radius=0
        )

        self.workspace.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.workspace.grid_rowconfigure(
            0,
            weight=1
        )

        self.workspace.grid_columnconfigure(
            0,
            weight=1
        )


    # ======================================
    # STATUS BAR
    # ======================================

    def build_status_bar(self):

        self.status_bar = ctk.CTkFrame(
            self,
            height=38,
            fg_color=Colors.SURFACE,
            corner_radius=0
        )

        self.status_bar.grid(
            row=1,
            column=1,
            sticky="ew"
        )

        self.status_bar.grid_columnconfigure(
            0,
            weight=1
        )

        self.status_message = StatusMessage(
            self.status_bar,
            text="System ready"
        )

        self.status_message.grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=8
        )

        ctk.CTkLabel(
            self.status_bar,
            text=f"RSA Multimedia v{APP_VERSION}",
            font=Fonts.CAPTION,
            text_color=Colors.TEXT_MUTED
        ).grid(
            row=0,
            column=1,
            padx=20
        )


    # ======================================
    # UPDATE STATUS
    # ======================================

    def set_status(self, message, status="info"):

        self.status_message.set_status(
            message,
            status
        )


    # ======================================
    # ACTIVITY COUNT
    # ======================================

    def get_activity_count(self):

        return len(activity_log.activity_data)


    # ======================================
    # REGISTER APPLICATION PAGES
    # ======================================

    def register_pages(self):

        self.pages["overview"] = DashboardPage(
            self.workspace,
            self
        )
        self.pages["keys"] = KeyManagementPage(
            self.workspace,
            self
        )
        self.pages["text"] = TextPage(
            self.workspace,
            self
        )
        self.pages["document"] = DocumentPage(
            self.workspace,
            self
        )
        self.pages["image"] = ImagePage(
            self.workspace,
            self
        )
        self.pages["audio"] = AudioPage(
            self.workspace,
            self
        )
        self.pages["video"] = VideoPage(
            self.workspace,
            self
        )
        self.pages["activity"] = ActivityPage(
            self.workspace,
            self
        )

        page_details = {
        }

        for name, details in page_details.items():

            title, subtitle = details

            self.pages[name] = self.create_placeholder(
                title,
                subtitle
            )


    # ======================================
    # TEMPORARY PAGE
    # ======================================

    def create_placeholder(self, title, subtitle):

        page = ctk.CTkFrame(
            self.workspace,
            fg_color=Colors.BACKGROUND,
            corner_radius=0
        )

        PageHeader(
            page,
            title=title,
            subtitle=subtitle
        ).pack(
            fill="x",
            padx=24,
            pady=(24, 20)
        )

        card = Card(page)

        card.pack(
            fill="x",
            padx=24,
            pady=10
        )

        ctk.CTkLabel(
            card,
            text="Workspace Under Development",
            font=Fonts.SECTION_TITLE,
            text_color=Colors.TEXT_PRIMARY
        ).pack(
            pady=(32, 10)
        )

        ctk.CTkLabel(
            card,
            text=(
                "This page will be integrated "
                "with the existing RSA module."
            ),
            font=Fonts.BODY,
            text_color=Colors.TEXT_MUTED,
            wraplength=500
        ).pack(
            padx=20,
            pady=(0, 20)
        )

        PrimaryButton(
            card,
            text="Back to Overview",
            command=lambda: self.show_page("overview")
        ).pack(
            pady=(0, 32)
        )

        return page


    # ======================================
    # PAGE NAVIGATION
    # ======================================

    def show_page(self, page_name):

        if page_name not in self.pages:
            return

        if self.current_page is not None:
            if hasattr(self.current_page, "hide_private_key"):
                self.current_page.hide_private_key()

            if hasattr(self.current_page, "on_hide"):
                self.current_page.on_hide()

            self.current_page.grid_remove()

        page = self.pages[page_name]

        page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.current_page = page

        self.sidebar.set_active(
            page_name
        )

        if hasattr(page, "refresh"):

            page.refresh()

        self.set_status(
            f"Workspace: {page_name.title()}"
        )


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app = RSAMultimediaApp()

    app.mainloop()

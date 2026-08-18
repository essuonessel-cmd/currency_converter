import tkinter as tk
import customtkinter as ctk
import requests
import threading

from datetime import datetime
from PIL import Image
from io import BytesIO


# ============================================================
# CUSTOMTKINTER SETTINGS
# ============================================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

current_mode = "light"


# ============================================================
# COLORS
# ============================================================

LIGHT_MODE = {
    "bg": "#f5f5f5",
    "card_bg": "#ffffff",
    "primary": "#0066cc",
    "primary_dark": "#0052a3",
    "success": "#10b981",
    "text_primary": "#1a1a1a",
    "text_secondary": "#666666",
    "border": "#e0e0e0",
    "header": "#0066cc",
}

DARK_MODE = {
    "bg": "#1e1e1e",
    "card_bg": "#2d2d2d",
    "primary": "#3266A0",
    "primary_dark": "#0f1a26",
    "success": "#10b981",
    "text_primary": "#ffffff",
    "text_secondary": "#b0b0b0",
    "border": "#404040",
    "header": "#1a1a1a",
}

colors = LIGHT_MODE.copy()


# ============================================================
# API URLS
# ============================================================

COUNTRIES_API = (
    "https://raw.githubusercontent.com/"
    "mledoze/countries/master/countries.json"
)

EXCHANGE_API = (
    "https://v6.exchangerate-api.com/v6/"
    "ac0df3a49af003adc8eebaab/latest/USD"
)

FLAG_URL = "https://flagcdn.com/w320/{}.png"


# ============================================================
# GLOBAL DATA
# ============================================================

countries = {}
rates = {}

last_update_text = "Not updated"

# Cache for flags
flag_cache = {}

# Prevent multiple downloads of same flag
flag_loading = set()

# Thread lock
data_lock = threading.Lock()

# Application state
countries_loaded = False
rates_loaded = False


# ============================================================
# HELPER
# ============================================================

def safe_after(callback, delay=0):
    """
    Safely schedule a function on the Tkinter main thread.
    """
    try:
        if root.winfo_exists():
            root.after(delay, callback)
    except Exception:
        pass


# ============================================================
# THEME
# ============================================================

def toggle_theme():
    global current_mode, colors

    if current_mode == "light":
        current_mode = "dark"
        colors = DARK_MODE.copy()
        ctk.set_appearance_mode("dark")
    else:
        current_mode = "light"
        colors = LIGHT_MODE.copy()
        ctk.set_appearance_mode("light")

    update_theme_colors()

    theme_button.configure(
        text="☀️ Light" if current_mode == "dark" else "🌙 Dark"
    )


# ============================================================
# UPDATE THEME
# ============================================================

def update_theme_colors():

    root.configure(
        fg_color=colors["bg"]
    )

    header_banner.configure(
        fg_color=colors["header"]
    )

    header_content.configure(
        fg_color=colors["header"]
    )

    left_card.configure(
        fg_color=colors["card_bg"]
    )

    right_card.configure(
        fg_color=colors["card_bg"]
    )

    main_container.configure(
        fg_color=colors["bg"]
    )

    left_column.configure(
        fg_color=colors["bg"]
    )

    right_column.configure(
        fg_color=colors["bg"]
    )

    body_frame.configure(
        fg_color=colors["card_bg"]
    )

    info_details_frame.configure(
        fg_color=colors["card_bg"]
    )

    status_frame.configure(
        fg_color=(
            "#f0f9f4"
            if current_mode == "light"
            else "#1a3a2a"
        )
    )

    # Text

    conversion_title.configure(
        text_color=colors["text_primary"]
    )

    amount_label.configure(
        text_color=colors["text_primary"]
    )

    from_label.configure(
        text_color=colors["text_primary"]
    )

    to_label.configure(
        text_color=colors["text_primary"]
    )

    exchange_info_title.configure(
        text_color=colors["text_primary"]
    )

    base_label.configure(
        text_color=colors["text_secondary"]
    )

    base_value.configure(
        text_color=colors["text_primary"]
    )

    currencies_label.configure(
        text_color=colors["text_secondary"]
    )

    currencies_value.configure(
        text_color=colors["text_primary"]
    )

    update_label.configure(
        text_color=colors["text_secondary"]
    )

    update_value.configure(
        text_color=colors["text_primary"]
    )

    status_text.configure(
        text_color=colors["success"]
    )

    result_label.configure(
        text_color=colors["primary"]
    )

    info_label.configure(
        text_color=colors["text_secondary"]
    )

    status_label.configure(
        text_color=colors["text_secondary"]
    )

    last_update_label.configure(
        text_color=colors["text_secondary"]
    )

    # Buttons

    convert_button.configure(
        fg_color=colors["primary"],
        hover_color=colors["primary_dark"],
        text_color="white"
    )

    refresh_button.configure(
        fg_color=(
            colors["bg"]
            if current_mode == "light"
            else "#3a3a3a"
        ),
        text_color=colors["text_primary"],
        hover_color=(
            "#e0e0e0"
            if current_mode == "light"
            else "#4a4a4a"
        ),
        border_color=colors["border"]
    )

    swap_button.configure(
        fg_color=(
            "#f0f0f0"
            if current_mode == "light"
            else "#3a3a3a"
        ),
        text_color=colors["text_primary"],
        hover_color=(
            "#e0e0e0"
            if current_mode == "light"
            else "#4a4a4a"
        ),
        border_color=colors["border"]
    )

    refresh_info_button.configure(
        fg_color=colors["primary"],
        hover_color=colors["primary_dark"],
        text_color="white"
    )

    amount_entry.configure(
        fg_color=colors["card_bg"],
        text_color=colors["text_primary"],
        border_color=colors["border"]
    )

    theme_button.configure(
        fg_color=(
            "#ffffff"
            if current_mode == "light"
            else "#404040"
        ),
        hover_color=(
            "#e0e0e0"
            if current_mode == "light"
            else "#505050"
        )
    )

    from_menu.update_theme()

    to_menu.update_theme()


# ============================================================
# FLAG LOADING
# ============================================================

def download_flag(country_name, callback=None):

    """
    Download ONLY the requested country's flag.

    This function runs in a background thread.
    """

    if country_name not in countries:
        return

    country_code = countries[country_name].get("cca2")

    if not country_code:
        return

    country_code = country_code.lower()

    cache_key = country_code

    # Already cached
    if cache_key in flag_cache:

        if callback:
            safe_after(
                lambda: callback(flag_cache[cache_key])
            )

        return

    # Already downloading
    if cache_key in flag_loading:
        return

    flag_loading.add(cache_key)

    try:

        response = requests.get(
            FLAG_URL.format(country_code),
            timeout=5
        )

        response.raise_for_status()

        image = Image.open(
            BytesIO(response.content)
        ).convert("RGBA")

        # Create CTkImage on main thread
        def create_image():

            try:

                flag_image = ctk.CTkImage(
                    light_image=image,
                    dark_image=image,
                    size=(32, 22)
                )

                flag_cache[cache_key] = flag_image

                if callback:
                    callback(flag_image)

            except Exception as e:
                print("Flag UI error:", e)

            finally:
                flag_loading.discard(cache_key)

        safe_after(create_image)

    except Exception as e:

        flag_loading.discard(cache_key)

        print(
            f"Could not load flag for {country_name}: {e}"
        )


# ============================================================
# LOAD FLAG FOR SELECTED COUNTRY
# ============================================================

def load_selected_flag(country_name, menu):

    if not country_name:
        return

    # Already cached
    country_code = countries.get(
        country_name,
        {}
    ).get("cca2")

    if not country_code:
        return

    country_code = country_code.lower()

    if country_code in flag_cache:

        menu.set_flag(
            flag_cache[country_code]
        )

        return

    # Download asynchronously
    def worker():

        download_flag(
            country_name,
            callback=menu.set_flag
        )

    threading.Thread(
        target=worker,
        daemon=True
    ).start()


# ============================================================
# LOAD COUNTRIES
# ============================================================

def load_countries():

    status_label.configure(
        text="Loading countries..."
    )

    def worker():

        global countries
        global countries_loaded

        try:

            response = requests.get(
                COUNTRIES_API,
                timeout=15
            )

            response.raise_for_status()

            result = response.json()

            if not isinstance(result, list):
                raise ValueError(
                    "Invalid countries API response"
                )

            new_countries = {}

            for country in result:

                if not isinstance(country, dict):
                    continue

                name_info = country.get(
                    "name",
                    {}
                )

                if not isinstance(name_info, dict):
                    continue

                country_name = (
                    name_info.get("common")
                    or name_info.get("official")
                )

                if not country_name:
                    continue

                currency_map = country.get(
                    "currencies",
                    {}
                )

                if (
                    not isinstance(currency_map, dict)
                    or not currency_map
                ):
                    continue

                currency_code = next(
                    iter(currency_map)
                )

                currency_info = currency_map.get(
                    currency_code,
                    {}
                )

                if not isinstance(currency_info, dict):
                    currency_info = {}

                currency_name = currency_info.get(
                    "name",
                    currency_code
                )

                cca2 = country.get(
                    "cca2",
                    ""
                )

                new_countries[country_name] = {
                    "currency": currency_code,
                    "currency_name": currency_name,
                    "cca2": cca2
                }

            if not new_countries:
                raise ValueError(
                    "No countries received"
                )

            with data_lock:
                countries = new_countries

            countries_loaded = True

            country_names = sorted(
                countries.keys()
            )

            def update_ui():

                from_menu.configure(
                    values=country_names
                )

                to_menu.configure(
                    values=country_names
                )

                if "United States" in countries:

                    from_currency.set(
                        "United States"
                    )

                elif country_names:

                    from_currency.set(
                        country_names[0]
                    )

                if "Ghana" in countries:

                    to_currency.set(
                        "Ghana"
                    )

                elif len(country_names) > 1:

                    to_currency.set(
                        country_names[1]
                    )

                currencies_value.configure(
                    text=(
                        f"{len(countries)} "
                        f"countries loaded"
                    )
                )

                status_label.configure(
                    text=(
                        f"Loaded "
                        f"{len(countries)} countries"
                    )
                )

                # Load ONLY selected flags
                load_selected_flag(
                    from_currency.get(),
                    from_menu
                )

                load_selected_flag(
                    to_currency.get(),
                    to_menu
                )

            safe_after(update_ui)

        except requests.exceptions.RequestException as e:

            safe_after(
                lambda: status_label.configure(
                    text="Could not connect to Countries API"
                )
            )

            print(
                "Countries API error:",
                e
            )

        except Exception as e:

            safe_after(
                lambda: status_label.configure(
                    text="Failed to load countries"
                )
            )

            print(
                "Countries loading error:",
                e
            )

    threading.Thread(
        target=worker,
        daemon=True
    ).start()


# ============================================================
# REFRESH EXCHANGE RATES
# ============================================================

def refresh_rates():

    global rates
    global last_update_text
    global rates_loaded

    refresh_button.configure(
        state="disabled"
    )

    refresh_info_button.configure(
        state="disabled"
    )

    status_label.configure(
        text="Updating exchange rates..."
    )

    status_text.configure(
        text="Updating exchange rates..."
    )

    def worker():

        global rates
        global last_update_text
        global rates_loaded

        try:

            response = requests.get(
                EXCHANGE_API,
                timeout=10
            )

            response.raise_for_status()

            data = response.json()

            if data.get("result") != "success":

                raise ValueError(
                    data.get(
                        "error-type",
                        "Unknown API error"
                    )
                )

            new_rates = data.get(
                "conversion_rates"
            )

            if not new_rates:
                raise ValueError(
                    "No conversion rates received"
                )

            with data_lock:
                rates = new_rates

            last_update_text = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            rates_loaded = True

            def update_ui():

                last_update_label.configure(
                    text=(
                        f"Last update: "
                        f"{last_update_text}"
                    )
                )

                update_value.configure(
                    text=last_update_text
                )

                status_label.configure(
                    text="Exchange rates updated successfully"
                )

                status_text.configure(
                    text="Exchange rates are up to date"
                )

                refresh_button.configure(
                    state="normal"
                )

                refresh_info_button.configure(
                    state="normal"
                )

            safe_after(update_ui)

        except requests.exceptions.RequestException as e:

            print(
                "Exchange API connection error:",
                e
            )

            def connection_error():

                status_label.configure(
                    text="Could not connect to Exchange API"
                )

                status_text.configure(
                    text="Exchange rate connection failed"
                )

                refresh_button.configure(
                    state="normal"
                )

                refresh_info_button.configure(
                    state="normal"
                )

            safe_after(connection_error)

        except Exception as e:

            print(
                "Exchange API error:",
                e
            )

            def api_error():

                status_label.configure(
                    text="Failed to update exchange rates"
                )

                status_text.configure(
                    text="Exchange rate update failed"
                )

                refresh_button.configure(
                    state="normal"
                )

                refresh_info_button.configure(
                    state="normal"
                )

            safe_after(api_error)

    threading.Thread(
        target=worker,
        daemon=True
    ).start()


# ============================================================
# NORMALIZE COUNTRY NAME
# ============================================================

def normalize_country_name(value):

    if value is None:
        return value

    if value in countries:
        return value

    if (
        " (" in value
        and value.rsplit(
            " (",
            1
        )[0] in countries
    ):

        return value.rsplit(
            " (",
            1
        )[0]

    return value


# ============================================================
# GET CURRENCY
# ============================================================

def get_currency(country_name):

    normalized = normalize_country_name(
        country_name
    )

    if normalized not in countries:

        raise ValueError(
            "Country not found"
        )

    return countries[
        normalized
    ]["currency"]


# ============================================================
# CONVERT
# ============================================================

def convert_currency():

    try:

        if not rates:

            raise ValueError(
                "Rates not loaded"
            )

        raw_amount = (
            amount_entry
            .get()
            .strip()
        )

        if not raw_amount:

            raise ValueError(
                "Amount is required"
            )

        amount = float(
            raw_amount
        )

        if amount < 0:

            raise ValueError(
                "Amount cannot be negative"
            )

        from_country = normalize_country_name(
            from_currency.get()
        )

        to_country = normalize_country_name(
            to_currency.get()
        )

        from_curr = get_currency(
            from_country
        )

        to_curr = get_currency(
            to_country
        )

        if from_curr not in rates:

            raise ValueError(
                f"{from_curr} is not supported"
            )

        if to_curr not in rates:

            raise ValueError(
                f"{to_curr} is not supported"
            )

        rate = (
            rates[to_curr]
            / rates[from_curr]
        )

        result = amount * rate

        result_label.configure(
            text=(
                f"{amount:,.2f} "
                f"{from_curr} = "
                f"{result:,.2f} "
                f"{to_curr}"
            )
        )

        info_label.configure(
            text=(
                f"{from_country}: {from_curr}\n"
                f"{to_country}: {to_curr}\n"
                f"Exchange rate: "
                f"1 {from_curr} = "
                f"{rate:.4f} {to_curr}"
            )
        )

        status_label.configure(
            text="Conversion successful"
        )

    except ValueError as e:

        result_label.configure(
            text="Please enter a valid amount"
        )

        info_label.configure(
            text=""
        )

        status_label.configure(
            text=str(e)
        )

    except Exception as e:

        result_label.configure(
            text="Unable to convert"
        )

        info_label.configure(
            text=""
        )

        status_label.configure(
            text="Conversion failed"
        )

        print(
            "Conversion error:",
            e
        )


# ============================================================
# SWAP
# ============================================================

def swap_currencies():

    current_from = from_currency.get()
    current_to = to_currency.get()

    from_currency.set(
        current_to
    )

    to_currency.set(
        current_from
    )

    load_selected_flag(
        current_to,
        from_menu
    )

    load_selected_flag(
        current_from,
        to_menu
    )

    if rates:
        convert_currency()


# ============================================================
# SCROLLABLE SEARCH DROPDOWN
# ============================================================

class ScrollableDropdown:

    def __init__(
        self,
        master,
        variable,
        values=None,
        width=250,
        height=40
    ):

        self.master = master
        self.variable = variable

        self.values = values or []

        self.width = width
        self.height = height

        self.popup = None
        self.current_flag = None

        self.frame = ctk.CTkFrame(
            master,
            fg_color="transparent"
        )

        self.button = ctk.CTkButton(
            self.frame,
            text=self._display_value(
                self.variable.get()
            ),
            width=width,
            height=height,
            command=self.toggle_menu,
            fg_color=(
                "#f3f3f3",
                "#2b2b2b"
            ),
            text_color=(
                "#1a1a1a",
                "#f5f5f5"
            ),
            border_color=(
                "#d0d0d0",
                "#4d4d4d"
            ),
            hover_color=(
                "#e6e6e6",
                "#3a3a3a"
            ),
            border_width=1,
            anchor="w",
            font=ctk.CTkFont(
                size=12
            )
        )

        self.button.pack(
            fill="x"
        )

        self.variable.trace_add(
            "write",
            self._variable_changed
        )

    # --------------------------------------------------------
    # VARIABLE CHANGED
    # --------------------------------------------------------

    def _variable_changed(
        self,
        *_args
    ):

        self.update_button()

    # --------------------------------------------------------
    # NORMALIZE
    # --------------------------------------------------------

    def _normalize_value(
        self,
        value
    ):

        if value in countries:
            return value

        if (
            " (" in value
            and value.rsplit(
                " (",
                1
            )[0] in countries
        ):

            return value.rsplit(
                " (",
                1
            )[0]

        return value

    # --------------------------------------------------------
    # DISPLAY
    # --------------------------------------------------------

    def _display_value(
        self,
        value
    ):

        country_name = self._normalize_value(
            value
        )

        if country_name in countries:

            currency = countries[
                country_name
            ]["currency"]

            return (
                f"{country_name} "
                f"({currency})"
            )

        return value

    # --------------------------------------------------------
    # UPDATE BUTTON
    # --------------------------------------------------------

    def update_button(self):

        value = self.variable.get()

        country_name = self._normalize_value(
            value
        )

        display_text = self._display_value(
            value
        )

        self.button.configure(
            text=display_text
        )

        # Do NOT download flags here synchronously.
        if country_name in countries:

            load_selected_flag(
                country_name,
                self
            )

    # --------------------------------------------------------
    # SET FLAG
    # --------------------------------------------------------

    def set_flag(
        self,
        flag_image
    ):

        if flag_image is None:
            return

        self.current_flag = flag_image

        self.button.configure(
            image=flag_image,
            compound="left"
        )

        # Keep reference alive
        self.button.image = flag_image

    # --------------------------------------------------------
    # THEME
    # --------------------------------------------------------

    def update_theme(self):

        self.button.configure(
            fg_color=(
                "#f3f3f3",
                "#2b2b2b"
            ),
            text_color=(
                "#1a1a1a",
                "#f5f5f5"
            ),
            border_color=(
                "#d0d0d0",
                "#4d4d4d"
            ),
            hover_color=(
                "#e6e6e6",
                "#3a3a3a"
            )
        )

    # --------------------------------------------------------
    # GRID
    # --------------------------------------------------------

    def grid(
        self,
        **kwargs
    ):

        self.frame.grid(
            **kwargs
        )

    # --------------------------------------------------------
    # CONFIGURE
    # --------------------------------------------------------

    def configure(
        self,
        values=None
    ):

        if values is not None:

            self.values = list(
                values
            )

            current_value = self._normalize_value(
                self.variable.get()
            )

            if (
                current_value
                not in self.values
                and self.values
            ):

                self.variable.set(
                    self.values[0]
                )

            else:

                self.variable.set(
                    current_value
                )

            self.update_button()

    # --------------------------------------------------------
    # CREATE COUNTRY ROW
    # --------------------------------------------------------

    def _create_country_row(
        self,
        parent,
        country_name
    ):

        row = ctk.CTkFrame(
            parent,
            corner_radius=6,
            fg_color="transparent"
        )

        row.pack(
            fill="x",
            padx=4,
            pady=1
        )

        country_text = self._display_value(
            country_name
        )

        # IMPORTANT:
        # No image download here.
        # This makes the dropdown extremely fast.

        country_label = ctk.CTkLabel(
            row,
            text=country_text,
            anchor="w",
            font=ctk.CTkFont(
                size=11
            )
        )

        country_label.pack(
            fill="x",
            expand=True,
            padx=10,
            pady=7
        )

        def select_country(
            event=None
        ):

            self.variable.set(
                country_name
            )

            if (
                self.popup
                and self.popup.winfo_exists()
            ):

                self.popup.destroy()
                self.popup = None

        def hover_on(
            event=None
        ):

            row.configure(
                fg_color=(
                    "#e8f1ff",
                    "#34495e"
                )
            )

        def hover_off(
            event=None
        ):

            row.configure(
                fg_color="transparent"
            )

        row.bind(
            "<Button-1>",
            select_country
        )

        country_label.bind(
            "<Button-1>",
            select_country
        )

        row.bind(
            "<Enter>",
            hover_on
        )

        row.bind(
            "<Leave>",
            hover_off
        )

        country_label.bind(
            "<Enter>",
            hover_on
        )

        country_label.bind(
            "<Leave>",
            hover_off
        )

    # --------------------------------------------------------
    # FILTER
    # --------------------------------------------------------

    def _filter_items(
        self,
        container,
        query
    ):

        for widget in container.winfo_children():
            widget.destroy()

        query = (
            query
            .strip()
            .lower()
        )

        # Faster searching
        if not query:
            matching_items = self.values[:]

        else:

            matching_items = []

            for country_name in self.values:

                country_data = countries.get(
                    country_name,
                    {}
                )

                currency_code = country_data.get(
                    "currency",
                    ""
                )

                if (
                    query in country_name.lower()
                    or query in currency_code.lower()
                ):

                    matching_items.append(
                        country_name
                    )

        if not matching_items:

            no_result = ctk.CTkLabel(
                container,
                text="No matching results",
                font=ctk.CTkFont(
                    size=11
                )
            )

            no_result.pack(
                fill="x",
                padx=10,
                pady=10
            )

            return

        for country_name in matching_items:

            self._create_country_row(
                container,
                country_name
            )

    # --------------------------------------------------------
    # OPEN / CLOSE
    # --------------------------------------------------------

    def toggle_menu(self):

        if (
            self.popup
            and self.popup.winfo_exists()
        ):

            self.popup.destroy()
            self.popup = None

            return

        # ------------------------------------------
        # POPUP
        # ------------------------------------------

        self.popup = tk.Toplevel(
            self.master
        )

        self.popup.withdraw()

        self.popup.overrideredirect(
            True
        )

        self.popup.attributes(
            "-topmost",
            True
        )

        # ------------------------------------------
        # POSITION
        # ------------------------------------------

        x = self.frame.winfo_rootx()

        y = (
            self.frame.winfo_rooty()
            + self.frame.winfo_height()
        )

        popup_width = max(
            self.frame.winfo_width(),
            300
        )

        popup_height = 400

        self.popup.geometry(
            f"{popup_width}x"
            f"{popup_height}+"
            f"{x}+{y}"
        )

        # ------------------------------------------
        # POPUP FRAME
        # ------------------------------------------

        popup_frame = ctk.CTkFrame(
            self.popup,
            corner_radius=10
        )

        popup_frame.pack(
            fill="both",
            expand=True
        )

        # ------------------------------------------
        # SEARCH
        # ------------------------------------------

        search_var = tk.StringVar()

        search_entry = ctk.CTkEntry(
            popup_frame,
            textvariable=search_var,
            height=35,
            placeholder_text="Search country or currency...",
            fg_color=(
                "#f9f9f9",
                "#1f1f1f"
            ),
            border_color=(
                "#d0d0d0",
                "#4d4d4d"
            )
        )

        search_entry.pack(
            fill="x",
            padx=8,
            pady=(8, 6)
        )

        # ------------------------------------------
        # SCROLL
        # ------------------------------------------

        scroll_frame = ctk.CTkScrollableFrame(
            popup_frame,
            corner_radius=8
        )

        scroll_frame.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 8)
        )

        # ------------------------------------------
        # INITIAL ITEMS
        # ------------------------------------------

        self._filter_items(
            scroll_frame,
            ""
        )

        # ------------------------------------------
        # SEARCH
        # ------------------------------------------

        def update_search(*_):

            self._filter_items(
                scroll_frame,
                search_var.get()
            )

        search_var.trace_add(
            "write",
            update_search
        )

        # ------------------------------------------
        # CLOSE WHEN ESC PRESSED
        # ------------------------------------------

        def close_popup(
            event=None
        ):

            if (
                self.popup
                and self.popup.winfo_exists()
            ):

                self.popup.destroy()
                self.popup = None

        search_entry.bind(
            "<Escape>",
            close_popup
        )

        self.popup.deiconify()

        search_entry.focus_set()


# ============================================================
# MAIN WINDOW
# ============================================================

root = ctk.CTk()

root.title(
    "Currencies/Exchange Rates Converter"
)

root.geometry(
    "1200x850"
)

root.minsize(
    900,
    700
)

root.resizable(
    True,
    True
)

root.configure(
    fg_color=colors["bg"]
)


# ============================================================
# ICON
# ============================================================

try:

    root.iconbitmap(
        "icon.ico"
    )

except Exception:

    pass


# ============================================================
# HEADER
# ============================================================

header_banner = ctk.CTkFrame(
    root,
    fg_color=colors["header"],
    corner_radius=0
)

header_banner.pack(
    fill="x"
)


# ============================================================
# HEADER CONTENT
# ============================================================

header_content = ctk.CTkFrame(
    header_banner,
    fg_color=colors["header"]
)

header_content.pack(
    fill="x",
    padx=20,
    pady=15
)


# ============================================================
# TITLE
# ============================================================

header_title = ctk.CTkLabel(
    header_content,
    text="🔄 Currencies/Exchange Rates Converter",
    font=ctk.CTkFont(
        size=22,
        weight="bold"
    ),
    text_color="white"
)

header_title.pack(
    side="left"
)


# ============================================================
# SUBTITLE
# ============================================================

header_subtitle = ctk.CTkLabel(
    header_content,
    text=(
        "Convert between world currencies "
        "using real-time exchange rates"
    ),
    font=ctk.CTkFont(
        size=12
    ),
    text_color="#e0e7ff"
)

header_subtitle.pack(
    side="left",
    padx=20
)


# ============================================================
# THEME BUTTON
# ============================================================

theme_button = ctk.CTkButton(
    header_content,
    text="🌙 Dark",
    command=toggle_theme,
    width=80,
    height=35,
    fg_color="#ffffff",
    text_color="#1a1a1a",
    hover_color="#e0e0e0",
    font=ctk.CTkFont(
        size=10,
        weight="bold"
    )
)

theme_button.pack(
    side="right"
)


# ============================================================
# MAIN CONTAINER
# ============================================================

main_container = ctk.CTkFrame(
    root,
    fg_color=colors["bg"]
)

main_container.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=20
)


# ============================================================
# LEFT COLUMN
# ============================================================

left_column = ctk.CTkFrame(
    main_container,
    fg_color=colors["bg"]
)

left_column.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(0, 10)
)


# ============================================================
# RIGHT COLUMN
# ============================================================

right_column = ctk.CTkFrame(
    main_container,
    fg_color=colors["bg"]
)

right_column.pack(
    side="right",
    fill="both",
    expand=True,
    padx=(10, 0)
)


# ============================================================
# LEFT CARD
# ============================================================

left_card = ctk.CTkFrame(
    left_column,
    fg_color=colors["card_bg"],
    corner_radius=12
)

left_card.pack(
    fill="both",
    expand=True
)


# ============================================================
# CONVERSION TITLE
# ============================================================

conversion_title = ctk.CTkLabel(
    left_card,
    text="💱 Conversion",
    font=ctk.CTkFont(
        size=21,
        weight="bold"
    ),
    text_color=colors["text_primary"]
)

conversion_title.pack(
    pady=(20, 15),
    padx=20
)


# ============================================================
# BODY
# ============================================================

body_frame = ctk.CTkFrame(
    left_card,
    fg_color=colors["card_bg"]
)

body_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=(0, 20)
)


# ============================================================
# AMOUNT
# ============================================================

amount_label = ctk.CTkLabel(
    body_frame,
    text="Amount",
    font=ctk.CTkFont(
        size=12,
        weight="bold"
    ),
    text_color=colors["text_primary"]
)

amount_label.grid(
    row=0,
    column=0,
    columnspan=2,
    pady=(0, 8),
    sticky="w"
)


amount_entry = ctk.CTkEntry(
    body_frame,
    placeholder_text="Enter amount",
    height=45,
    fg_color=colors["card_bg"],
    text_color=colors["text_primary"],
    border_color=colors["border"],
    border_width=2
)

amount_entry.grid(
    row=1,
    column=0,
    columnspan=2,
    pady=(0, 16),
    sticky="ew"
)

amount_entry.bind(
    "<Return>",
    lambda event: convert_currency()
)


# ============================================================
# FROM
# ============================================================

from_label = ctk.CTkLabel(
    body_frame,
    text="From Currency",
    font=ctk.CTkFont(
        size=12,
        weight="bold"
    ),
    text_color=colors["text_primary"]
)

from_label.grid(
    row=2,
    column=0,
    pady=(0, 8),
    sticky="w"
)


from_currency = tk.StringVar(
    value="United States"
)


from_menu = ScrollableDropdown(
    body_frame,
    from_currency,
    values=[],
    width=250,
    height=40
)

from_menu.grid(
    row=3,
    column=0,
    padx=(0, 8),
    pady=(0, 16),
    sticky="ew"
)


# ============================================================
# TO
# ============================================================

to_label = ctk.CTkLabel(
    body_frame,
    text="To Currency",
    font=ctk.CTkFont(
        size=12,
        weight="bold"
    ),
    text_color=colors["text_primary"]
)

to_label.grid(
    row=2,
    column=1,
    padx=(8, 0),
    pady=(0, 8),
    sticky="w"
)


to_currency = tk.StringVar(
    value="Ghana"
)


to_menu = ScrollableDropdown(
    body_frame,
    to_currency,
    values=[],
    width=250,
    height=40
)

to_menu.grid(
    row=3,
    column=1,
    padx=(8, 0),
    pady=(0, 16),
    sticky="ew"
)


# ============================================================
# SWAP
# ============================================================

swap_button = ctk.CTkButton(
    body_frame,
    text="⇅ Swap",
    command=swap_currencies,
    height=40,
    fg_color="#f0f0f0",
    text_color=colors["text_primary"],
    hover_color="#e0e0e0",
    border_width=2,
    border_color=colors["border"]
)

swap_button.grid(
    row=4,
    column=0,
    columnspan=2,
    pady=8,
    sticky="ew"
)


# ============================================================
# CONVERT BUTTON
# ============================================================

convert_button = ctk.CTkButton(
    body_frame,
    text="Convert",
    command=convert_currency,
    height=45,
    font=ctk.CTkFont(
        size=14,
        weight="bold"
    ),
    fg_color=colors["primary"],
    hover_color=colors["primary_dark"],
    text_color="white"
)

convert_button.grid(
    row=5,
    column=0,
    columnspan=2,
    pady=15,
    sticky="ew"
)


# ============================================================
# RESULT
# ============================================================

result_label = ctk.CTkLabel(
    body_frame,
    text="Ready to convert",
    font=ctk.CTkFont(
        size=18,
        weight="bold"
    ),
    text_color=colors["primary"]
)

result_label.grid(
    row=6,
    column=0,
    columnspan=2,
    pady=(20, 10),
    sticky="ew"
)


# ============================================================
# INFO
# ============================================================

info_label = ctk.CTkLabel(
    body_frame,
    text="",
    font=ctk.CTkFont(
        size=11
    ),
    text_color=colors["text_secondary"]
)

info_label.grid(
    row=7,
    column=0,
    columnspan=2,
    pady=5,
    sticky="ew"
)


# ============================================================
# STATUS
# ============================================================

status_label = ctk.CTkLabel(
    body_frame,
    text="Starting...",
    font=ctk.CTkFont(
        size=11
    ),
    text_color=colors["text_secondary"]
)

status_label.grid(
    row=8,
    column=0,
    columnspan=2,
    pady=5,
    sticky="ew"
)


# ============================================================
# LAST UPDATE
# ============================================================

last_update_label = ctk.CTkLabel(
    body_frame,
    text="Last update: Not updated",
    font=ctk.CTkFont(
        size=10
    ),
    text_color=colors["text_secondary"]
)

last_update_label.grid(
    row=9,
    column=0,
    columnspan=2,
    pady=5,
    sticky="ew"
)


# ============================================================
# REFRESH
# ============================================================

refresh_button = ctk.CTkButton(
    body_frame,
    text="↻ Refresh Rates",
    command=refresh_rates,
    height=40,
    fg_color="#f0f0f0",
    text_color=colors["text_primary"],
    hover_color="#e0e0e0",
    border_width=2,
    border_color=colors["border"]
)

refresh_button.grid(
    row=10,
    column=0,
    columnspan=2,
    pady=(15, 0),
    sticky="ew"
)


body_frame.grid_columnconfigure(
    0,
    weight=1
)

body_frame.grid_columnconfigure(
    1,
    weight=1
)


# ============================================================
# RIGHT CARD
# ============================================================

right_card = ctk.CTkFrame(
    right_column,
    fg_color=colors["card_bg"],
    corner_radius=12
)

right_card.pack(
    fill="both",
    expand=True
)


# ============================================================
# EXCHANGE INFORMATION
# ============================================================

exchange_info_title = ctk.CTkLabel(
    right_card,
    text="💹 Exchange Rate Information",
    font=ctk.CTkFont(
        size=18,
        weight="bold"
    ),
    text_color=colors["text_primary"]
)

exchange_info_title.pack(
    pady=(20, 15),
    padx=20
)


# ============================================================
# STATUS FRAME
# ============================================================

status_frame = ctk.CTkFrame(
    right_card,
    fg_color="#f0f9f4",
    corner_radius=10
)

status_frame.pack(
    fill="x",
    padx=20,
    pady=(0, 15)
)


status_icon = ctk.CTkLabel(
    status_frame,
    text="✓",
    font=ctk.CTkFont(
        size=20,
        weight="bold"
    ),
    text_color=colors["success"]
)

status_icon.pack(
    side="left",
    padx=12,
    pady=12
)


status_text = ctk.CTkLabel(
    status_frame,
    text="Loading exchange rates...",
    font=ctk.CTkFont(
        size=12,
        weight="bold"
    ),
    text_color=colors["success"]
)

status_text.pack(
    side="left",
    pady=12,
    padx=(0, 12)
)


# ============================================================
# INFO DETAILS
# ============================================================

info_details_frame = ctk.CTkFrame(
    right_card,
    fg_color=colors["card_bg"]
)

info_details_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=(0, 20)
)


# ============================================================
# BASE
# ============================================================

base_label = ctk.CTkLabel(
    info_details_frame,
    text="Base Currency",
    font=ctk.CTkFont(
        size=11,
        weight="bold"
    ),
    text_color=colors["text_secondary"]
)

base_label.pack(
    anchor="w",
    pady=(0, 4)
)


base_value = ctk.CTkLabel(
    info_details_frame,
    text="USD (United States Dollar)",
    font=ctk.CTkFont(
        size=13,
        weight="bold"
    ),
    text_color=colors["text_primary"]
)

base_value.pack(
    anchor="w",
    pady=(0, 12)
)


# ============================================================
# SUPPORTED CURRENCIES
# ============================================================

currencies_label = ctk.CTkLabel(
    info_details_frame,
    text="Supported Countries",
    font=ctk.CTkFont(
        size=11,
        weight="bold"
    ),
    text_color=colors["text_secondary"]
)

currencies_label.pack(
    anchor="w",
    pady=(0, 4)
)


currencies_value = ctk.CTkLabel(
    info_details_frame,
    text="Loading countries...",
    font=ctk.CTkFont(
        size=12
    ),
    text_color=colors["text_primary"]
)

currencies_value.pack(
    anchor="w",
    pady=(0, 12)
)


# ============================================================
# LAST UPDATE TITLE
# ============================================================

update_label = ctk.CTkLabel(
    info_details_frame,
    text="Last Update",
    font=ctk.CTkFont(
        size=11,
        weight="bold"
    ),
    text_color=colors["text_secondary"]
)

update_label.pack(
    anchor="w",
    pady=(0, 4)
)


# ============================================================
# LAST UPDATE VALUE
# ============================================================

update_value = ctk.CTkLabel(
    info_details_frame,
    text="Not updated",
    font=ctk.CTkFont(
        size=12
    ),
    text_color=colors["text_primary"]
)

update_value.pack(
    anchor="w",
    pady=(0, 12)
)


# ============================================================
# REFRESH INFO
# ============================================================

refresh_info_button = ctk.CTkButton(
    right_card,
    text="🔄 Refresh Exchange Rates",
    command=refresh_rates,
    height=40,
    fg_color=colors["primary"],
    hover_color=colors["primary_dark"],
    text_color="white",
    font=ctk.CTkFont(
        size=12,
        weight="bold"
    )
)

refresh_info_button.pack(
    fill="x",
    padx=20,
    pady=(0, 20)
)


# ============================================================
# START APPLICATION
# ============================================================

# Start BOTH operations without freezing the GUI.
load_countries()
refresh_rates()

root.mainloop()
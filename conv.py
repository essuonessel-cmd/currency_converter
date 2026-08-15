import tkinter as tk
import customtkinter as ctk
import requests
from datetime import datetime


# =========================
# CUSTOMTKINTER SETTINGS
# =========================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# Global mode tracking
current_mode = "light"

# Light mode colors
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

# Dark mode colors
DARK_MODE = {
    "bg": "#1e1e1e",
    "card_bg": "#2d2d2d",
    "primary": "#4a9eff",
    "primary_dark": "#357abd",
    "success": "#10b981",
    "text_primary": "#ffffff",
    "text_secondary": "#b0b0b0",
    "border": "#404040",
    "header": "#1a1a1a",
}

# Current color palette
colors = LIGHT_MODE.copy()


# =========================
# API URLs
# =========================

COUNTRIES_API = (
    "https://raw.githubusercontent.com/mledoze/countries/master/countries.json"
)

EXCHANGE_API = (
    "https://v6.exchangerate-api.com/v6/"
    "ac0df3a49af003adc8eebaab/latest/USD"
)


# =========================
# GLOBAL VARIABLES
# =========================

countries = {}
rates = {}
last_update_text = "Not updated"


# =========================
# THEME TOGGLE FUNCTION
# =========================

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
    
    # Update all UI elements
    update_theme_colors()
    
    # Update theme button
    theme_button.configure(
        text="☀️ Light" if current_mode == "dark" else "🌙 Dark"
    )


def update_theme_colors():
    """Update all UI element colors based on current theme"""
    root.configure(fg_color=colors["bg"])
    header_banner.configure(fg_color=colors["header"])
    left_card.configure(fg_color=colors["card_bg"])
    right_card.configure(fg_color=colors["card_bg"])
    main_container.configure(fg_color=colors["bg"])
    left_column.configure(fg_color=colors["bg"])
    right_column.configure(fg_color=colors["bg"])
    body_frame.configure(fg_color=colors["card_bg"])
    info_details_frame.configure(fg_color=colors["card_bg"])
    status_frame.configure(fg_color="#f0f9f4" if current_mode == "light" else "#1a3a2a")
    
    # Update text colors
    conversion_title.configure(text_color=colors["text_primary"])
    amount_label.configure(text_color=colors["text_primary"])
    from_label.configure(text_color=colors["text_primary"])
    to_label.configure(text_color=colors["text_primary"])
    exchange_info_title.configure(text_color=colors["text_primary"])
    base_label.configure(text_color=colors["text_secondary"])
    base_value.configure(text_color=colors["text_primary"])
    currencies_label.configure(text_color=colors["text_secondary"])
    currencies_value.configure(text_color=colors["text_primary"])
    update_label.configure(text_color=colors["text_secondary"])
    update_value.configure(text_color=colors["text_primary"])
    status_text.configure(text_color=colors["success"])
    
    # Update button colors
    convert_button.configure(
        fg_color=colors["primary"],
        hover_color=colors["primary_dark"],
        text_color="white"
    )
    refresh_button.configure(
        fg_color=colors["bg"] if current_mode == "light" else "#3a3a3a",
        text_color=colors["text_primary"],
        hover_color="#e0e0e0" if current_mode == "light" else "#4a4a4a",
        border_color=colors["border"]
    )
    swap_button.configure(
        fg_color="#f0f0f0" if current_mode == "light" else "#3a3a3a",
        text_color=colors["text_primary"],
        hover_color="#e0e0e0" if current_mode == "light" else "#4a4a4a",
        border_color=colors["border"]
    )
    refresh_info_button.configure(
        fg_color=colors["primary"],
        hover_color=colors["primary_dark"],
        text_color="white"
    )
    
    # Update entry colors
    amount_entry.configure(
        fg_color=colors["card_bg"],
        text_color=colors["text_primary"],
        border_color=colors["border"]
    )
    
    # Update result label color
    result_label.configure(text_color=colors["primary"])
    info_label.configure(text_color=colors["text_secondary"])
    status_label.configure(text_color=colors["text_secondary"])
    last_update_label.configure(text_color=colors["text_secondary"])


# =========================
# LOAD COUNTRIES
# =========================

def load_countries():
    global countries

    try:
        status_label.configure(text="Loading countries...")
        root.update_idletasks()

        response = requests.get(COUNTRIES_API, timeout=20)
        response.raise_for_status()
        result = response.json()

        if not isinstance(result, list):
            raise ValueError("Invalid API response: expected a list of countries")
        if not result:
            raise ValueError("No countries received from API")

        countries = {}

        for country in result:
            if not isinstance(country, dict):
                continue

            name_info = country.get("name", {})
            if not isinstance(name_info, dict):
                continue

            country_name = name_info.get("common") or name_info.get("official")
            if not country_name:
                continue

            currency_map = country.get("currencies", {})
            if not isinstance(currency_map, dict) or not currency_map:
                continue

            currency_code, currency_info = next(iter(currency_map.items()))
            if not isinstance(currency_info, dict):
                continue

            currency_name = currency_info.get("name", currency_code)
            if not currency_code:
                continue

            countries[country_name] = {
                "currency": currency_code,
                "currency_name": currency_name,
            }

        country_names = sorted(countries.keys())

        from_menu.configure(values=country_names)
        to_menu.configure(values=country_names)

        if "United States" in countries:
            from_currency.set("United States")
        elif country_names:
            from_currency.set(country_names[0])

        if "Ghana" in countries:
            to_currency.set("Ghana")
        elif len(country_names) > 1:
            to_currency.set(country_names[1])

        status_label.configure(text=f"Loaded {len(countries)} countries")

    except requests.exceptions.HTTPError as e:
        status_label.configure(text="Countries API request failed")
        print("Countries API HTTP error:", e)
    except requests.exceptions.RequestException as e:
        status_label.configure(text="Could not connect to Countries API")
        print("Countries API connection error:", e)
    except ValueError as e:
        status_label.configure(text="Countries API configuration error")
        print("Countries API error:", e)
    except Exception as e:
        status_label.configure(text="Failed to load countries")
        print("Unexpected Countries API error:", e)
    
    # Update right card info
    try:
        currencies_value.configure(text=f"Loaded {len(countries)} countries")
    except:
        pass


# =========================
# REFRESH EXCHANGE RATES
# =========================

def refresh_rates():
    global rates, last_update_text

    try:
        status_label.configure(text="Updating exchange rates...")
        root.update_idletasks()

        response = requests.get(EXCHANGE_API, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("result") != "success":
            error_type = data.get("error-type", "Unknown API error")
            raise ValueError(f"Exchange API error: {error_type}")

        new_rates = data.get("conversion_rates")
        if not new_rates:
            raise ValueError("No conversion rates received")

        rates = new_rates
        last_update_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        last_update_label.configure(text=f"Last update: {last_update_text}")
        status_label.configure(text="Exchange rates updated successfully")
        
        # Update right card
        try:
            update_value.configure(text=last_update_text)
        except:
            pass

    except requests.exceptions.RequestException as e:
        status_label.configure(text="Could not connect to Exchange API")
        print("Exchange API connection error:", e)
    except ValueError as e:
        status_label.configure(text="Exchange API returned an error")
        print("Exchange API error:", e)
    except Exception as e:
        status_label.configure(text="Failed to update exchange rates")
        print("Unexpected exchange error:", e)


# =========================
# GET CURRENCY
# =========================

def normalize_country_name(value):
    if value is None:
        return value

    if value in countries:
        return value

    if " (" in value and value.rsplit(" (", 1)[0] in countries:
        return value.rsplit(" (", 1)[0]

    return value


def get_currency(country_name):
    normalized = normalize_country_name(country_name)
    if normalized not in countries:
        raise ValueError("Country not found")
    return countries[normalized]["currency"]


# =========================
# CONVERT CURRENCY
# =========================

def convert_currency():
    try:
        if not rates:
            raise ValueError("Rates not loaded")

        raw_amount = amount_entry.get().strip()
        if raw_amount == "":
            raise ValueError("Amount is required")

        amount = float(raw_amount)
        if amount < 0:
            raise ValueError("Amount cannot be negative")

        from_country = normalize_country_name(from_currency.get())
        to_country = normalize_country_name(to_currency.get())
        from_currency.set(from_country)
        to_currency.set(to_country)

        from_curr = get_currency(from_country)
        to_curr = get_currency(to_country)

        if from_curr not in rates:
            raise ValueError(f"{from_curr} is not supported")
        if to_curr not in rates:
            raise ValueError(f"{to_curr} is not supported")

        rate = rates[to_curr] / rates[from_curr]
        result = amount * rate

        result_label.configure(
            text=f"{amount:,.2f} {from_curr} = {result:,.2f} {to_curr}"
        )

        info_label.configure(
            text=(
                f"{from_country}: {from_curr}\n"
                f"{to_country}: {to_curr}\n"
                f"Exchange rate: 1 {from_curr} = {rate:.4f} {to_curr}"
            )
        )

        status_label.configure(text="Conversion successful")

    except ValueError:
        result_label.configure(text="Please enter a valid amount")
        info_label.configure(text="")
        status_label.configure(text="Enter a valid amount")
    except Exception as e:
        result_label.configure(text="Unable to convert")
        info_label.configure(text="")
        status_label.configure(text="Conversion failed")
        print("Conversion error:", e)


# =========================
# SWAP COUNTRIES
# =========================

def swap_currencies():
    current_from = from_currency.get()
    current_to = to_currency.get()
    from_currency.set(current_to)
    to_currency.set(current_from)
    convert_currency()


class ScrollableDropdown:
    def __init__(self, master, variable, values=None, width=250, height=40):
        self.master = master
        self.variable = variable
        self.values = values or []
        self.popup = None
        self._ignore_selection = False

        self.frame = ctk.CTkFrame(master, corner_radius=10)
        self.button = ctk.CTkButton(
            self.frame,
            text=self._display_value(self.variable.get()),
            width=width,
            height=height,
            command=self.toggle_menu,
            fg_color=("#f3f3f3", "#2b2b2b"),
            text_color=("#1a1a1a", "#f5f5f5"),
            border_color=("#d0d0d0", "#4d4d4d"),
            hover_color=("#e6e6e6", "#3a3a3a"),
            anchor="w",
        )
        self.button.pack(fill="x")

        self.variable.trace_add("write", lambda *_: self.button.configure(text=self._display_value(self.variable.get())))

    def _display_value(self, value):
        if value in countries:
            return f"{value} ({countries[value]['currency']})"
        if " (" in value and value.rsplit(" (", 1)[0] in countries:
            country_name = value.rsplit(" (", 1)[0]
            return f"{country_name} ({countries[country_name]['currency']})"
        return value

    def _normalize_value(self, value):
        if value in countries:
            return value
        if " (" in value and value.rsplit(" (", 1)[0] in countries:
            return value.rsplit(" (", 1)[0]
        return value

    def grid(self, **kwargs):
        self.frame.grid(**kwargs)

    def configure(self, values=None):
        if values is not None:
            self.values = list(values)
            current_value = self._normalize_value(self.variable.get())
            if current_value not in self.values and self.values:
                self.variable.set(self.values[0])
            else:
                self.variable.set(current_value)
            self.button.configure(text=self._display_value(self.variable.get()))

    def _filter_items(self, listbox, query):
        listbox.delete(0, tk.END)
        query = query.strip().lower()

        def matches(country_name):
            display_name = self._display_value(country_name)
            if not query:
                return True

            item_lower = display_name.lower()
            if query in item_lower:
                return True

            currency_code = countries.get(country_name, {}).get("currency", "")
            return query in currency_code.lower()

        if not query:
            items = self.values
        else:
            items = [item for item in self.values if matches(item)]

        if not items:
            listbox.insert(tk.END, "No matching results")
            listbox.configure(state="disabled")
            return

        listbox.configure(state="normal")
        listbox.selection_clear(0, tk.END)
        for item in items:
            listbox.insert(tk.END, self._display_value(item))

    def _select_item(self, listbox):
        if listbox.size() == 0:
            return

        selection = listbox.curselection()
        if not selection:
            return

        current = listbox.get(selection[0])
        if not current or current == "No matching results":
            return

        country_name = current.rsplit(" (", 1)[0]
        self.variable.set(country_name)
        self.popup.destroy()
        self.popup = None

    def toggle_menu(self):
        if self.popup and self.popup.winfo_exists():
            self.popup.destroy()
            self.popup = None
            return

        self.popup = tk.Toplevel(self.master)
        self.popup.withdraw()
        self.popup.overrideredirect(True)
        self.popup.attributes("-topmost", True)

        x = self.frame.winfo_rootx()
        y = self.frame.winfo_rooty() + self.frame.winfo_height()
        popup_width = max(self.frame.winfo_width(), 220)
        popup_height = min(260, max(150, min(18, len(self.values)) * 22 + 60))
        self.popup.geometry(f"{popup_width}x{popup_height}+{x}+{y}")

        popup_frame = ctk.CTkFrame(self.popup, corner_radius=10)
        popup_frame.pack(fill="both", expand=True, padx=0, pady=0)

        search_var = tk.StringVar()
        search_entry = ctk.CTkEntry(
            popup_frame,
            textvariable=search_var,
            height=30,
            placeholder_text="Search...",
            fg_color=("#f9f9f9", "#1f1f1f"),
            border_color=("#d0d0d0", "#4d4d4d"),
        )
        search_entry.pack(fill="x", padx=8, pady=(8, 6))

        listbox_frame = ctk.CTkFrame(popup_frame, corner_radius=8)
        listbox_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        listbox = tk.Listbox(
            listbox_frame,
            width=50,
            height=10,
            font=("Segoe UI", 11),
            exportselection=False,
            bd=0,
            highlightthickness=0,
            activestyle="none",
        )
        listbox.pack(side="left", fill="both", expand=True, padx=(6, 0), pady=6)

        scrollbar = tk.Scrollbar(
            listbox_frame,
            orient="vertical",
            command=listbox.yview,
            width=12,
        )
        scrollbar.pack(side="right", fill="y", pady=6, padx=(0, 6))
        listbox.configure(yscrollcommand=scrollbar.set)

        self._filter_items(listbox, search_var.get())

        def update_search(*_):
            self._filter_items(listbox, search_var.get())

        search_var.trace_add("write", update_search)

        def select_item(event=None):
            self._select_item(listbox)

        listbox.bind("<<ListboxSelect>>", lambda event: select_item())
        listbox.bind("<Double-Button-1>", lambda event: select_item())
        listbox.bind("<Return>", lambda event: select_item())

        search_entry.focus_set()
        self.popup.deiconify()


# =========================
# CREATE WINDOW
# =========================

root = ctk.CTk()
root.title("Currencies/Exchange Rates Converter")
root.geometry("1200x850")
root.minsize(900, 700)
root.resizable(True, True)
root._set_appearance_mode("light",)

# Set window background
root.configure(fg_color=colors["bg"])

try:
    root.iconbitmap("icon.ico")
except Exception:
    pass


# =========================
# TOP HEADER BANNER
# =========================

header_banner = ctk.CTkFrame(root, fg_color=colors["header"], corner_radius=0)
header_banner.pack(fill="x", padx=0, pady=0)

# Header content frame
header_content = ctk.CTkFrame(header_banner, fg_color=colors["header"])
header_content.pack(fill="x", padx=20, pady=15)

header_title = ctk.CTkLabel(
    header_content,
    text="🔄 Currencies/Exchange Rates Converter",
    font=ctk.CTkFont(size=22, weight="bold"),
    text_color="white",
)
header_title.pack(side="left", pady=0)

# Theme toggle button in header
theme_button = ctk.CTkButton(
    header_content,
    text="🌙 Dark",
    command=toggle_theme,
    width=80,
    height=35,
    fg_color="#ffffff" if current_mode == "light" else "#404040",
    text_color=colors["text_primary"],
    hover_color="#e0e0e0" if current_mode == "light" else "#505050",
    font=ctk.CTkFont(size=10, weight="bold"),
)
theme_button.pack(side="right", padx=0)

header_subtitle = ctk.CTkLabel(
    header_content,
    text="Convert between world currencies using real-time exchange rates",
    font=ctk.CTkFont(size=12),
    text_color="#e0e7ff",
)
header_subtitle.pack(side="left", padx=0)


# =========================
# MAIN CONTAINER
# =========================

main_container = ctk.CTkFrame(root, fg_color=colors["bg"])
main_container.pack(fill="both", expand=True, padx=20, pady=20)

# Create two-column layout
left_column = ctk.CTkFrame(main_container, fg_color=colors["bg"])
left_column.pack(side="left", fill="both", expand=True, padx=(0, 10))

right_column = ctk.CTkFrame(main_container, fg_color=colors["bg"])
right_column.pack(side="right", fill="both", expand=True, padx=(10, 0))

# =========================
# LEFT CARD: CONVERSION
# =========================

left_card = ctk.CTkFrame(left_column, fg_color=colors["card_bg"], corner_radius=12)
left_card.pack(fill="both", expand=True)

conversion_title = ctk.CTkLabel(
    left_card,
    text="💱 Conversion",
    font=ctk.CTkFont(size=21, weight="bold"),
    text_color=colors["text_primary"],
)
conversion_title.pack(pady=(20, 15), padx=20)


# =========================
# BODY FRAME (inside left card)
# =========================

body_frame = ctk.CTkFrame(left_card, fg_color=colors["card_bg"])
body_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))


# =========================
# AMOUNT LABEL
# =========================

amount_label = ctk.CTkLabel(
    body_frame,
    text="Amount",
    font=ctk.CTkFont(size=12, weight="bold"),
    text_color=colors["text_primary"],
)
amount_label.grid(row=0, column=0, columnspan=2, padx=0, pady=(0, 8), sticky="w")


# =========================
# AMOUNT ENTRY
# =========================

amount_entry = ctk.CTkEntry(
    body_frame,
    placeholder_text="Enter amount",
    height=45,
    fg_color=colors["card_bg"],
    text_color=colors["text_primary"],
    border_color=colors["border"],
    border_width=2,
)
amount_entry.grid(row=1, column=0, columnspan=2, padx=0, pady=(0, 16), sticky="ew")
amount_entry.bind("<Return>", lambda event: convert_currency())


# =========================
# FROM CURRENCY
# =========================

from_label = ctk.CTkLabel(
    body_frame,
    text="From Currency",
    font=ctk.CTkFont(size=12, weight="bold"),
    text_color=colors["text_primary"],
)
from_label.grid(row=2, column=0, padx=0, pady=(0, 8), sticky="w")

from_currency = tk.StringVar(value="United States")
from_menu = ScrollableDropdown(
    body_frame,
    from_currency,
    values=["Loading countries..."],
    width=250,
    height=40,
)
from_menu.grid(row=3, column=0, padx=0, pady=(0, 16), sticky="ew")


# =========================
# TO CURRENCY
# =========================

to_label = ctk.CTkLabel(
    body_frame,
    text="To Currency",
    font=ctk.CTkFont(size=12, weight="bold"),
    text_color=colors["text_primary"],
)
to_label.grid(row=2, column=1, padx=8, pady=(0, 8), sticky="w")

to_currency = tk.StringVar(value="Ghana")
to_menu = ScrollableDropdown(
    body_frame,
    to_currency,
    values=["Loading countries..."],
    width=250,
    height=40,
)
to_menu.grid(row=3, column=1, padx=8, pady=(0, 16), sticky="ew")


# =========================
# SWAP BUTTON
# =========================

swap_button = ctk.CTkButton(
    body_frame,
    text="⇅ Swap",
    command=swap_currencies,
    height=40,
    fg_color="#f0f0f0" if current_mode == "light" else "#3a3a3a",
    text_color=colors["text_primary"],
    hover_color="#e0e0e0" if current_mode == "light" else "#4a4a4a",
    border_width=2,
    border_color=colors["border"],
)
swap_button.grid(row=4, column=0, columnspan=2, pady=8, sticky="ew")


# =========================
# CONVERT BUTTON
# =========================

convert_button = ctk.CTkButton(
    body_frame,
    text="Convert",
    command=convert_currency,
    height=45,
    font=ctk.CTkFont(size=14, weight="bold"),
    fg_color=colors["primary"],
    hover_color=colors["primary_dark"],
    text_color="white",
)
convert_button.grid(row=5, column=0, columnspan=2, padx=0, pady=15, sticky="ew")


# =========================
# RESULT
# =========================

result_label = ctk.CTkLabel(
    body_frame,
    text="Ready to convert",
    font=ctk.CTkFont(size=18, weight="bold"),
    text_color=colors["primary"],
)
result_label.grid(row=6, column=0, columnspan=2, padx=0, pady=(20, 10), sticky="ew")


# =========================
# CURRENCY INFORMATION
# =========================

info_label = ctk.CTkLabel(
    body_frame,
    text="",
    font=ctk.CTkFont(size=11),
    text_color=colors["text_secondary"],
)
info_label.grid(row=7, column=0, columnspan=2, padx=0, pady=5, sticky="ew")


# =========================
# STATUS
# =========================

status_label = ctk.CTkLabel(
    body_frame,
    text="Loading...",
    font=ctk.CTkFont(size=11),
    text_color=colors["text_secondary"],
)
status_label.grid(row=8, column=0, columnspan=2, pady=5, sticky="ew")


# =========================
# LAST UPDATE
# =========================

last_update_label = ctk.CTkLabel(
    body_frame,
    text="Last update: Not updated",
    font=ctk.CTkFont(size=10),
    text_color=colors["text_secondary"],
)
last_update_label.grid(row=9, column=0, columnspan=2, pady=5, sticky="ew")


# =========================
# REFRESH BUTTON
# =========================

refresh_button = ctk.CTkButton(
    body_frame,
    text="↻ Refresh Rates",
    command=refresh_rates,
    height=40,
    fg_color="#f0f0f0" if current_mode == "light" else "#3a3a3a",
    text_color=colors["text_primary"],
    hover_color="#e0e0e0" if current_mode == "light" else "#4a4a4a",
    border_width=2,
    border_color=colors["border"],
)
refresh_button.grid(row=10, column=0, columnspan=2, padx=0, pady=(15, 0), sticky="ew")


# GRID CONFIGURATION

body_frame.grid_columnconfigure(0, weight=1)
body_frame.grid_columnconfigure(1, weight=1)


# =========================
# RIGHT CARD: EXCHANGE RATE INFORMATION
# =========================

right_card = ctk.CTkFrame(right_column, fg_color=colors["card_bg"], corner_radius=12)
right_card.pack(fill="both", expand=True)

exchange_info_title = ctk.CTkLabel(
    right_card,
    text="💹 Exchange Rate Information",
    font=ctk.CTkFont(size=18, weight="bold"),
    text_color=colors["text_primary"],
)
exchange_info_title.pack(pady=(20, 15), padx=20)

# Status frame
status_frame = ctk.CTkFrame(right_card, fg_color="#f0f9f4" if current_mode == "light" else "#1a3a2a", corner_radius=10)
status_frame.pack(fill="x", padx=20, pady=(0, 15))

status_icon = ctk.CTkLabel(
    status_frame,
    text="✓",
    font=ctk.CTkFont(size=20, weight="bold"),
    text_color=colors["success"],
)
status_icon.pack(side="left", padx=12, pady=12)

status_text = ctk.CTkLabel(
    status_frame,
    text="Exchange rates are up to date",
    font=ctk.CTkFont(size=12, weight="bold"),
    text_color=colors["success"],
)
status_text.pack(side="left", pady=12, padx=(0, 12))

# Info details frame
info_details_frame = ctk.CTkFrame(right_card, fg_color=colors["card_bg"])
info_details_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

# Base currency
base_label = ctk.CTkLabel(
    info_details_frame,
    text="Base Currency",
    font=ctk.CTkFont(size=11, weight="bold"),
    text_color=colors["text_secondary"],
)
base_label.pack(anchor="w", pady=(0, 4))

base_value = ctk.CTkLabel(
    info_details_frame,
    text="USD (United States Dollar)",
    font=ctk.CTkFont(size=13, weight="bold"),
    text_color=colors["text_primary"],
)
base_value.pack(anchor="w", pady=(0, 12))

# Supported currencies
currencies_label = ctk.CTkLabel(
    info_details_frame,
    text="Supported Currencies",
    font=ctk.CTkFont(size=11, weight="bold"),
    text_color=colors["text_secondary"],
)
currencies_label.pack(anchor="w", pady=(0, 4))

currencies_value = ctk.CTkLabel(
    info_details_frame,
    text="Loaded {countries} countries",
    font=ctk.CTkFont(size=12),
    text_color=colors["text_primary"],
)
currencies_value.pack(anchor="w", pady=(0, 12))

# Last update
update_label = ctk.CTkLabel(
    info_details_frame,
    text="Last Update",
    font=ctk.CTkFont(size=11, weight="bold"),
    text_color=colors["text_secondary"],
)
update_label.pack(anchor="w", pady=(0, 4))

update_value = ctk.CTkLabel(
    info_details_frame,
    text="May 23, 2025 12:45:30",
    font=ctk.CTkFont(size=12),
    text_color=colors["text_primary"],
)
update_value.pack(anchor="w", pady=(0, 12))

# Refresh info button
refresh_info_button = ctk.CTkButton(
    right_card,
    text="🔄 Refresh Exchange Rates",
    command=refresh_rates,
    height=40,
    fg_color=colors["primary"],
    hover_color=colors["primary_dark"],
    text_color="white",
    font=ctk.CTkFont(size=12, weight="bold"),
)
refresh_info_button.pack(fill="x", padx=20, pady=(0, 20))


# STARTUP

load_countries()
refresh_rates()

# RUN APPLICATION

root.mainloop()
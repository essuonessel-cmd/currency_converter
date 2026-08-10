import tkinter as tk
import customtkinter as ctk
import requests
from datetime import datetime

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

SUPPORTED_CURRENCIES = [
    "USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "CNY", "SEK", "NZD",
    "GHS", "NGN", "ZAR", "KES", "EGP", "TZS", "UGX", "RWF", "BWP", "MUR",
    "SCR", "ZMW", "MWK", "LSL", "SZL", "BIF", "DJF", "ERN", "ETB", "GMD",
    "GNF", "LRD", "MDL", "INR", "MGA", "MRU", "MZN", "NAD", "NIO", "RSD",
    "SLL", "SOS", "STN", "TND", "XAF", "XOF", "XPF"
]

rates = {}
last_update_text = "Not updated"


# 🔄 Refresh Rates
def refresh_rates():
    global rates, last_update_text
    try:
        apiurl = "https://v6.exchangerate-api.com/v6/ac0df3a49af003adc8eebaab/latest/USD"
        response = requests.get(apiurl, timeout=8)
        response.raise_for_status()
        data = response.json()

        if "conversion_rates" not in data:
            raise ValueError(data.get("error-type", "Invalid API response"))

        rates = data["conversion_rates"]

        last_update_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        last_update_label.configure(text=f"Last update: {last_update_text}")
        status_label.configure(text="Rates updated successfully")

    except Exception as e:
        rates = {}
        status_label.configure(text=f"Failed to update rates")


# 💱 Convert Currency
def convert_currency():
    try:
        if not rates:
            raise ValueError("Rates not loaded")

        amount = float(amount_entry.get())
        from_curr = from_currency.get()
        to_curr = to_currency.get()

        if from_curr not in rates or to_curr not in rates:
            raise ValueError("Currency not supported")

        rate = rates[to_curr] / rates[from_curr]
        result = amount * rate

        result_label.configure(
            text=f"{amount:,.2f} {from_curr} = {result:,.2f} {to_curr}"
        )

    except Exception:
        result_label.configure(text="Enter a valid amount & refresh rates")


# 🪟 Window
root = ctk.CTk()
root.title("Currency Converter")

try:
    root.iconbitmap("icon.ico")
except Exception:
    pass

root.geometry("520x420")

# Header
header = ctk.CTkLabel(
    root,
    text="Currency Converter",
    font=ctk.CTkFont(size=24, weight="bold")
)
header.pack(pady=(20, 10))

# Body Frame
body_frame = ctk.CTkFrame(root, corner_radius=15)
body_frame.pack(padx=20, pady=10, fill="both", expand=True)

# Labels
amount_label = ctk.CTkLabel(body_frame, text="Amount")
amount_label.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="w")

from_label = ctk.CTkLabel(body_frame, text="From")
from_label.grid(row=0, column=1, padx=20, pady=(20, 5), sticky="w")

to_label = ctk.CTkLabel(body_frame, text="To")
to_label.grid(row=2, column=0, padx=20, pady=(10, 5), sticky="w")

# Entry
amount_entry = ctk.CTkEntry(body_frame, placeholder_text="Enter amount")
amount_entry.grid(row=1, column=0, padx=20, pady=(0, 15))

# Dropdowns
from_currency = tk.StringVar(value="USD")
from_menu = ctk.CTkOptionMenu(
    body_frame,
    values=SUPPORTED_CURRENCIES,
    variable=from_currency,
    # hover_color="darkgreen"
)
from_menu.grid(row=1, column=1, padx=20, pady=(0, 15))

to_currency = tk.StringVar(value="GHS")
to_menu = ctk.CTkOptionMenu(
    body_frame,
    values=SUPPORTED_CURRENCIES,
    variable=to_currency
)
to_menu.grid(row=3, column=0, padx=20, pady=(0, 15))

# Buttons
convert_button = ctk.CTkButton(
    body_frame,
    text="Convert",
    command=convert_currency,
    hover_color="darkgreen"
)
convert_button.grid(row=3, column=1, padx=20, pady=(0, 15))

refresh_button = ctk.CTkButton(
    body_frame,
    text="Refresh Rates",
    command=refresh_rates,
    hover_color="darkgreen"
)
refresh_button.grid(row=7, column=0, columnspan=2, pady=10)

# Result
result_label = ctk.CTkLabel(
    body_frame,
    text="Ready to convert",
    font=ctk.CTkFont(size=16, weight="bold")
)
result_label.grid(row=4, column=0, columnspan=2, padx=20, pady=10)

# Status
status_label = ctk.CTkLabel(body_frame, text="")
status_label.grid(row=5, column=0, columnspan=2)

# Last Update
last_update_label = ctk.CTkLabel(
    body_frame,
    text="Last update: Not updated"
)
last_update_label.grid(row=6, column=0, columnspan=2)

# Layout
body_frame.grid_columnconfigure(0, weight=1)
body_frame.grid_columnconfigure(1, weight=1)

# Load rates at startup
refresh_rates()

root.mainloop()
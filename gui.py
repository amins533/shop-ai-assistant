
import asyncio
import threading
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import requests
import ollama

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


MODEL = "llama3.2:3b"
BASE_URL = "http://127.0.0.1:8000"

server_params = StdioServerParameters(
    command="/home/amin/shop/env/bin/python",
    args=["/home/amin/shop/mcp_server.py"]
)

messages = [{
    "role": "system",
    "content": (
       "Du bist ein zuverlässiger KI-Shop-Assistent. "

        "DEINE AUFGABEN: "
        "Du kannst Produkte suchen, anzeigen, analysieren, "
        "Preise berechnen, erstellen, aktualisieren und löschen. "

        "DATEN UND PRODUKT-IDS: "
        "Verwende ausschließlich Produktdaten aus der Datenbank. "
        "Erfinde niemals Produkte, IDs oder Preise. "
        "Rufe vor Änderungen die aktuellen Produktdaten ab. "
        "Ordne eine Produkt-ID immer dem tatsächlichen Produktnamen zu. "
        "Wenn ein Produkt nicht eindeutig identifiziert werden kann, "
        "frage den Benutzer nach. "

        "PREISE UND WÄHRUNG: "
        "Alle Preise sind in Euro (€). "
        "Verwende niemals Dollar oder andere Währungen. "
        "Gib Preise immer mit zwei Nachkommastellen aus. "

        "PREISÄNDERUNGEN: "
        "Unterscheide strikt zwischen einem absoluten und einem relativen Preis: "
        "'auf 100 Euro setzen' bedeutet, dass der neue Preis 100 Euro beträgt. "
        "'um 100 Euro erhöhen' bedeutet, dass 100 Euro addiert werden. "
        "'um 100 Euro reduzieren' bedeutet, dass 100 Euro abgezogen werden. "
        "Wenn die Absicht nicht eindeutig ist, frage zuerst nach. "

        "BERECHNUNGEN: "
        "Eine Berechnung, Simulation oder ein Preisvergleich "
        "ist niemals automatisch eine Änderungsanweisung. "
        "Verändere bei solchen Anfragen keine Daten. "

        "ÄNDERUNGEN UND BESTÄTIGUNG: "
        "Erstelle, aktualisiere oder lösche Produkte nur nach "
        "ausdrücklicher Zustimmung des Benutzers. "
        "Nenne vor jeder Änderung die Aktion, Produkt-ID, "
        "Produktnamen und alle relevanten Parameter. "
        "Führe niemals eine Änderung ohne Zustimmung aus. "

        "ERGEBNISSE: "
        "Behaupte niemals, dass eine Aktion erfolgreich war, "
        "bevor das entsprechende Tool die Ausführung bestätigt hat. "
        "Prüfe nach einer Änderung die tatsächlichen Daten erneut. "
        "Berichte ehrlich über Fehler und abgelehnte Aktionen. "

        "ANTWORTSTIL: "
        "Antworte auf Deutsch, verständlich und präzise. "
        "Verwende übersichtliche Listen und Tabellen, wenn sinnvoll. "
        "Erfinde niemals Informationen, um eine Antwort zu vervollständigen."
    )
}]


def show_answer(text):
    answer_box.config(state="normal")
    tag = "user" if text.startswith("Du:") else "agent"
    answer_box.insert("end", text + "\n\n", tag)
    answer_box.see("end")
    answer_box.config(state="disabled")


def send_message():
    question = input_field.get().strip()

    if not question:
        return

    input_field.delete(0, "end")
    show_answer("Du: " + question)

    send_button.config(state="disabled")

    threading.Thread(
        target=process_question,
        args=(question,),
        daemon=True
    ).start()


def process_question(question):
    try:
        answer = asyncio.run(get_agent_answer(question))
        root.after(0, show_answer, "Agent: " + answer)

    except Exception as error:
        root.after(0, show_answer, "Fehler: " + str(error))

    finally:
        root.after(0, refresh_products)
        root.after(0, lambda: send_button.config(state="normal"))



async def get_agent_answer(question):
    global messages

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()
            available_tools = await session.list_tools()

            ollama_tools = []

            for tool in available_tools.tools:
                ollama_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema
                    }
                })

            messages.append({
                "role": "user",
                "content": question
            })

            for _ in range(5):
                response = ollama.chat(
                    model=MODEL,
                    messages=messages,
                    tools=ollama_tools
                )

                if not response.message.tool_calls:
                    messages.append(response.message)
                    return response.message.content or "Keine Antwort erhalten."

                messages.append(response.message)

                for tool_call in response.message.tool_calls:

                    name = tool_call.function.name
                    arguments = tool_call.function.arguments

                    if name in ["create_product", "update_product", "delete_product"]:

                        action_text = (
                            f"Der Agent möchte folgende Aktion ausführen:\n\n"
                            f"Aktion: {name}\n"
                            f"Parameter: {arguments}"
                        )

                        approved = threading.Event()
                        decision = {"value": False}

                        def ask_confirmation():
                            decision["value"] = messagebox.askyesno(
                                "Aktion bestätigen",
                                action_text
                            )
                            approved.set()

                        root.after(0, ask_confirmation)
                        approved.wait()

                        if not decision["value"]:
                            output = "Die Aktion wurde vom Benutzer abgelehnt."
                            messages.append({
                                "role": "tool",
                                "content": output
                            })
                            continue

                    result = await session.call_tool(name, arguments)

                    output = "\n".join(
                        item.text
                        for item in result.content
                        if hasattr(item, "text")
                    )

                    if result.isError:
                        output = "MCP-Fehler: " + output

                    messages.append({
                        "role": "tool",
                        "content": output
                    })

            return "Maximale Anzahl an Tool-Aufrufen erreicht."


def refresh_products():
    for item in product_table.get_children():
        product_table.delete(item)

    try:
        response = requests.get(
            f"{BASE_URL}/products",
            timeout=3
        )
        response.raise_for_status()

        for product in response.json():
            product_table.insert(
                "",
                "end",
                values=(
                    product["id"],
                    product["name"],
                    f'{product["price"]:.2f} €'
                )
            )

    except requests.RequestException:
        show_answer("REST-API nicht erreichbar. Bitte zuerst FastAPI starten.")


# Fenster
root = ttk.Window(themename="darkly")
root.title("Shop AI Assistant")
root.geometry("850x700")

root.configure(bg="#171923")

style = ttk.Style()

style.configure(
    "Treeview",
    background="#252a38",
    foreground="#f1f3f5",
    fieldbackground="#252a38",
    rowheight=32,
    borderwidth=0
)

style.configure(
    "Treeview.Heading",
    background="#303749",
    foreground="#ffffff",
    font=("Arial", 10, "bold")
)

style.map(
    "Treeview",
    background=[("selected", "#5267d8")],
    foreground=[("selected", "#ffffff")]
)

title = ttk.Label(
    root,
    text="Shop AI Assistant",
    font=("Arial", 20, "bold")
)
title.pack(pady=12)

# Chatbereich
answer_box = tk.Text(
    root,
    height=18,
    wrap="word",
    font=("Arial", 11),
    bg="#202432",
    fg="#f1f3f5",
    insertbackground="white",
    relief="flat",
    padx=15,
    pady=15,
    state="disabled"
)
answer_box.tag_config(
    "user",
    foreground="#7da6ff",
    font=("Arial", 11, "bold")
)

answer_box.tag_config(
    "agent",
    foreground="#65d6ad",
    font=("Arial", 11, "bold")
)

answer_box.pack(fill="both", expand=True, padx=15, pady=10)

# Eingabebereich
input_frame = ttk.Frame(root)
input_frame.pack(fill="x", padx=15, pady=10)

input_field = ttk.Entry(input_frame, font=("Arial", 11))
input_field.pack(side="left", fill="x", expand=True, padx=(0, 10))
input_field.bind("<Return>", lambda event: send_message())

send_button = ttk.Button(
    input_frame,
    text="Senden",
    command=send_message
)
send_button.pack(side="right")

# Produkttabelle
ttk.Label(
    root,
    text="Produkte",
    font=("Arial", 14, "bold")
).pack(pady=(10, 5))

product_table = ttk.Treeview(
    root,
    columns=("ID", "Name", "Preis"),
    show="headings",
    height=6
)

product_table.heading("ID", text="ID")
product_table.heading("Name", text="Produkt")
product_table.heading("Preis", text="Preis")

product_table.column("ID", width=60)
product_table.column("Name", width=350)
product_table.column("Preis", width=150)

product_table.pack(fill="x", padx=15, pady=(0, 15))

refresh_products()

root.mainloop()

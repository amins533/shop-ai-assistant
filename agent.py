
import asyncio
import json
import ollama

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


server_params = StdioServerParameters(
    command="/home/amin/shop/env/bin/python",
    args=["/home/amin/shop/mcp_server.py"]
)

MODEL = "llama3.2:3b"

MUTATING_TOOLS = [
    "create_product",
    "update_product",
    "delete_product"
]


async def main():

    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:

                await session.initialize()

                mcp_tools = await session.list_tools()

                ollama_tools = []

                for tool in mcp_tools.tools:
                    ollama_tools.append({
                        "type": "function",
                        "function": {
                            "name": tool.name,
                            "description": tool.description or "",
                            "parameters": tool.inputSchema
                        }
                    })

                print("KI-Agent gestartet!")
                print("Verfügbare Tools:", [
                    tool.name for tool in mcp_tools.tools
                ])

                messages = [{
                    "role": "system",
                    "content": (
                        "Du bist ein Shop-Assistent. "
                        "Du kannst Produktdaten abrufen, analysieren und Berechnungen durchführen. "
                        "Eine Berechnung oder Simulation ist KEINE Änderungsanweisung. "
                        "Wenn der Benutzer fragt, was ein Preis nach einer Reduzierung, "
                        "Erhöhung oder anderen Berechnung wäre, darfst du ausschließlich "
                        "die Produkte abrufen und selbst rechnen. "
                        "Du darfst dabei NIEMALS update_product aufrufen. "
                        "Du darfst create_product, update_product oder delete_product "
                        "nur aufrufen, wenn der Benutzer ausdrücklich verlangt, "
                        "die entsprechende Änderung tatsächlich durchzuführen. "
                        "Bei unklaren Anfragen musst du nachfragen. "
                        "Erfinde niemals Produktdaten."
                    )
                }]

                while True:

                    user_input = input("\nDu: ").strip()

                    if user_input.lower() in ["exit", "quit"]:
                        print("Agent beendet.")
                        break

                    if not user_input:
                        continue

                    lower_input = user_input.lower()
                    if (
                        "teuerste" in lower_input
                        and (
                            "10%" in lower_input
                            or "10 prozent" in lower_input
                            or "zehn prozent" in lower_input
                        )
                        and any(word in lower_input for word in [
                            "berechne",
                            "berechnen",
                            "kosten würde",
                            "simuliere"
                        ])
                    ):
                        await preview_discount(session, 10)
                        continue

                    messages.append({
                        "role": "user",
                        "content": user_input
                    })

                    try:
                        response = ollama.chat(
                            model=MODEL,
                            messages=messages,
                            tools=ollama_tools
                        )

                        tool_rounds = 0

                        while response.message.tool_calls:

                            tool_rounds += 1

                            if tool_rounds > 5:
                                print("Maximale Anzahl an Tool-Runden erreicht.")
                                break

                            messages.append(response.message)

                            for tool_call in response.message.tool_calls:

                                name = tool_call.function.name
                                arguments = tool_call.function.arguments

                                print(f"\nAgent ruft Tool auf: {name}")

                                if name in MUTATING_TOOLS:

                                    print("\nGeplante Aktion:", name)
                                    print("Parameter:", json.dumps(
                                        arguments,
                                        indent=2,
                                        ensure_ascii=False
                                    ))

                                    confirmation = input(
                                        "\nSoll diese Aktion ausgeführt werden? "
                                        "Bitte mit 'ja' bestätigen: "
                                    )

                                    if confirmation.strip().lower() != "ja":

                                        tool_output = (
                                            "Die Aktion wurde vom Benutzer "
                                            "abgelehnt und NICHT ausgeführt."
                                        )

                                        print("Aktion abgebrochen.")

                                        messages.append({
                                            "role": "tool",
                                            "content": tool_output
                                        })

                                        continue

                                result = await session.call_tool(
                                    name,
                                    arguments
                                )

                                tool_output = "\n".join(
                                    item.text
                                    for item in result.content
                                    if hasattr(item, "text")
                                )

                                if result.isError:
                                    print("MCP-Fehler:", tool_output)

                                messages.append({
                                    "role": "tool",
                                    "content": tool_output
                                })

                            response = ollama.chat(
                                model=MODEL,
                                messages=messages,
                                tools=ollama_tools
                            )

                        messages.append(response.message)

                        print("\nAgent:", response.message.content)

                    except Exception as error:
                        print("Fehler beim Verarbeiten der Anfrage:", error)

    except Exception as error:
        print("Verbindungsfehler:", error)


async def preview_discount(session, percentage=10):

    print("\nSuche nach allen Produkten...")

    result = await session.call_tool("search_products", {})

    if result.isError:
        print("Fehler beim Abrufen der Produkte.")
        return

    tool_output = "\n".join(
        item.text
        for item in result.content
        if hasattr(item, "text")
    )

    try:
        decoder = json.JSONDecoder()
        products = []
        position = 0

        while position < len(tool_output):
            while position < len(tool_output) and tool_output[position].isspace():
                position += 1

            if position >= len(tool_output):
                break

            value, position = decoder.raw_decode(tool_output, position)

            if isinstance(value, list):
                products.extend(value)
            else:
                products.append(value)

        if isinstance(products, dict) and "error" in products:
            print("API-Fehler:", products["error"])
            return

        if not isinstance(products, list) or not products:
            print("Keine Produkte gefunden.")
            return

        most_expensive = max(
            products,
            key=lambda product: float(product["price"])
        )

        old_price = float(most_expensive["price"])

        new_price = round(
            old_price * (1 - percentage / 100),
            2
        )

        print("\n--- Preisberechnung ---")
        print("Produkt:", most_expensive["name"])
        print("Produkt-ID:", most_expensive["id"])
        print(f"Alter Preis: {old_price:.2f} Euro")
        print(f"Reduzierung: {percentage}%")
        print(f"Neuer Preis: {new_price:.2f} Euro")
        print("\nEs wurden KEINE Produktdaten verändert.")

    except (ValueError, KeyError, TypeError) as error:
        print("Fehler bei der Verarbeitung der Produktdaten:", error)


if __name__ == "__main__":
    asyncio.run(main())

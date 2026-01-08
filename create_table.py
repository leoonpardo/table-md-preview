
#npm install -g markserv
#markserv info.md
import json

# Leer el archivo JSON
with open("info.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Extraer los valores
top_values = data["top_values"]
filaa = data["filaa"]
filab = data["filab"]

# Construir la tabla en formato Markdown
# Encabezados (con celda vacía al inicio)
table = "|   | " + " | ".join(top_values) + " |\n"
table += "| " + " | ".join(["---"] * (len(top_values) + 1)) + " |\n"

# Filas (sin corrimiento)
table += "| " + " | ".join(filaa) + " |\n"
table += "| " + " | ".join(filab) + " |\n"

# Guardar en info.md
with open("info.md", "w", encoding="utf-8") as f:
    f.write(table)

print("Tabla Markdown creada en info.md")


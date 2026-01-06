import re

# Lis ton script.py
with open("script.py", "r", encoding="utf-8") as f:
    content = f.read()

# Nettoie les caractères parasites
content = content.replace("\u2026", "...")   # remplace … par ...
content = content.replace("“", "\"").replace("”", "\"")  # guillemets
content = content.replace("’", "'")  # apostrophes
content = re.sub(r"[^\x00-\x7F]+", " ", content)  # supprime les caractères non-ASCII

# Réécrit ton script propre
with open("script.py", "w", encoding="utf-8") as f:
    f.write(content)

print("✅ Nettoyage terminé : script.py est propre")

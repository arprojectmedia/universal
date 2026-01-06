import requests

r = requests.get("http://127.0.0.1:8002/api/admin/modes/modules-status")
print("mode =", r.json().get("mode"))

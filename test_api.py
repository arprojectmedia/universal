from dotenv import load_dotenv
import os

load_dotenv()
_k = os.getenv('OPENAI_API_KEY')
def _mask(k):
	if not k:
		return None
	ks = str(k)
	return '********' + ks[-6:] if len(ks) > 8 else '********'

print("Clé détectée :", bool(_k), "->", _mask(_k))

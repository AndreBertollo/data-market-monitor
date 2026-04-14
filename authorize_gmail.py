"""
Rode este script UMA VEZ no seu computador para autorizar o Gmail.
Ele gera o token.json que você vai colar como secret no GitHub.

Pré-requisito: credentials.json na mesma pasta.
"""

from google_auth_oauthlib.flow import InstalledAppFlow
import json

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
creds = flow.run_local_server(port=0)

with open("token.json", "w") as f:
    f.write(creds.to_json())

print("\n✅ token.json gerado com sucesso!")
print("Próximo passo: copie o conteúdo abaixo e salve como secret GMAIL_TOKEN_JSON no GitHub:\n")
print(creds.to_json())

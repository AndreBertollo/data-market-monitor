"""
Data Market Monitor — Engenheiro de Dados
Versão GitHub Actions: roda uma vez, envia o e-mail e encerra.
"""

import os
import base64
import json
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import anthropic
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# ─── CONFIG ────────────────────────────────────────────────────────────────────

RECIPIENT_EMAIL   = "andre.r.bertollo@gmail.com"
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
SCOPES            = ["https://www.googleapis.com/auth/gmail.send"]

# ─── GMAIL AUTH ─────────────────────────────────────────────────────────────────

def get_gmail_service():
    """
    Lê o token do Gmail a partir da variável de ambiente GMAIL_TOKEN_JSON.
    Essa variável contém o conteúdo completo do token.json gerado localmente.
    """
    token_json = os.environ["GMAIL_TOKEN_JSON"]
    creds_data = json.loads(token_json)
    creds = Credentials.from_authorized_user_info(creds_data, SCOPES)

    if creds.expired and creds.refresh_token:
        creds.refresh(Request())

    return build("gmail", "v1", credentials=creds)


def send_email(service, to: str, subject: str, html_body: str):
    msg = MIMEMultipart("alternative")
    msg["To"]      = to
    msg["From"]    = "me"
    msg["Subject"] = subject
    msg.attach(MIMEText(html_body, "html", "utf-8"))
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()
    print(f"✅ E-mail enviado para {to}")

# ─── PROMPT DO AGENTE ───────────────────────────────────────────────────────────

SYSTEM_PROMPT = """Você é um agente especialista em mercado de trabalho de tecnologia, focado em Engenharia de Dados.
Gere um relatório diário completo em português (Brasil) para um Engenheiro de Dados sênior.

Use web search para buscar dados REAIS e ATUALIZADOS antes de escrever cada seção.
Queries sugeridas: "tech layoffs 2026", "data engineer jobs 2026 demand",
"engenheiro de dados vagas brasil 2026", "data engineering certifications 2026 trending".

O relatório deve ter exatamente estas seções em HTML inline (sem DOCTYPE/html/head/body):

1. PANORAMA DE LAYOFFS — números reais (global, EUA, Brasil), empresas afetadas
2. GRÁFICO — tabela HTML com barras visuais comparando oportunidades | contratações | demissões
3. VAGAS ABERTAS — cargos Data Eng no Brasil e EUA, salários, skills, empresas
4. PROJEÇÕES — análise atual + card "próximos 6 meses" + card "próximos 2 anos"
5. SETORES EM CRESCIMENTO — áreas adjacentes (MLOps, AI Architect, Data Security, Analytics Eng...)
6. RECOMENDAÇÕES — top certificações (nome, custo, tempo, ROI), o que o mercado exige agora
7. ALERTA DO DIA — 1 insight urgente e acionável

Use apenas estilos inline. Retorne SOMENTE o HTML interno, pronto para ser inserido no body do e-mail."""

EMAIL_TEMPLATE = """\
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
</head>
<body style="margin:0;padding:20px;background:#f0f2f5;font-family:Arial,sans-serif;">
<div style="max-width:660px;margin:0 auto;background:#fff;border-radius:12px;overflow:hidden;">

  <div style="background:#0f2744;padding:24px 32px;">
    <h1 style="margin:0;color:#fff;font-size:22px;font-weight:700;">📊 Data Market Monitor</h1>
    <p style="margin:6px 0 0;color:#90afd4;font-size:12px;">
      Relatório diário · {date} · 07:00 BRT
    </p>
  </div>

  <div style="padding:28px 32px;">
    {content}
  </div>

  <div style="background:#f7f9fc;padding:16px 32px;font-size:11px;color:#999;
              text-align:center;border-top:1px solid #eee;">
    Data Market Monitor · Gerado automaticamente às 07:00 BRT · {date}<br>
    Fontes: TrueUp · CAGED/MTE · State of Data Brazil · Layoffs.fyi · LinkedIn Jobs
  </div>

</div>
</body>
</html>"""

# ─── GERAÇÃO DO RELATÓRIO ───────────────────────────────────────────────────────

def generate_report() -> str:
    today = datetime.now().strftime("%d de %B de %Y")
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    print("🔍 Buscando dados e gerando relatório...")

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        tools=[{"type": "web_search_20250305", "name": "web_search"}],
        messages=[{
            "role": "user",
            "content": (
                f"Gere o relatório completo de mercado para Engenheiro de Dados — {today}. "
                "Busque dados reais: layoffs tech 2026, vagas data engineer abertas agora, "
                "tendências Brasil e EUA, certificações mais valorizadas, setores em alta para dados e IA."
            )
        }]
    )

    return "".join(b.text for b in response.content if b.type == "text")


# ─── MAIN ───────────────────────────────────────────────────────────────────────

def main():
    today = datetime.now().strftime("%d de %B de %Y")
    subject = f"📊 [Data Market Monitor] Relatório Diário — {today}"

    print(f"🚀 Iniciando Data Market Monitor — {today}")

    service     = get_gmail_service()
    content     = generate_report()
    full_html   = EMAIL_TEMPLATE.format(date=today, content=content)

    send_email(service, RECIPIENT_EMAIL, subject, full_html)
    print("✅ Concluído.")


if __name__ == "__main__":
    main()

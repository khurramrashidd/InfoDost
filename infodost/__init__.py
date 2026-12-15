"""InfoDost: your friendly guide to Wikipedia in 13 languages, with real MCP
tools for AI agents and free AI to explain, quiz and compare. A product of
Ibtidaa Tech."""

from pathlib import Path

APP_NAME = "InfoDost"
APP_VERSION = "1.0.0"
REPO_URL = "https://github.com/khurramrashidd/InfoDost"
APP_URL = "https://infodost.streamlit.app"
PREVIOUS_REPO_URL = "https://github.com/khurramrashidd/mcp-wikipedia-agent"
PREVIOUS_APP_URL = "https://mcp-wikipedia-agent.onrender.com"

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = ASSETS / "fonts"

COMPANY = {
    "name": "Ibtidaa Tech",
    "tagline": "From Beginning to Impact",
    "mission": "Ibtidaa Tech builds sustainable, AI-powered products as a service, "
    "turning meaningful ideas into real-world impact.",
    "website": "https://ibtidaatech.com",
    "email": "ibtidaatech@gmail.com",
    "linkedin": "https://www.linkedin.com/company/ibtidaatech/",
    "youtube": "https://www.youtube.com/@IbtidaaTech",
    "instagram": "https://www.instagram.com/ibtidaatech/",
    "whatsapp": "https://whatsapp.com/channel/0029Vb6R2Pq0wajovObeUw1d",
}

AUTHOR = {
    "name": "Khurram Rashid",
    "github": "https://github.com/khurramrashidd",
    "linkedin": "https://www.linkedin.com/in/khurramrashidd",
}

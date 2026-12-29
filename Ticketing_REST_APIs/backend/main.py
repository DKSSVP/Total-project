import logging
import os
import re
from pathlib import Path

import pymysql
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(exist_ok=True)
load_dotenv(BASE_DIR / ".env")

OSTICKET_URL = os.getenv("OSTICKET_BASE_URL", "").strip().rstrip("/")
API_KEY = os.getenv("OSTICKET_API_KEY", "").strip()
API_ENDPOINT = f"{OSTICKET_URL}/api/tickets.json"

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3307"))
DB_NAME = os.getenv("DB_NAME", "osticket_db")
DB_USER = os.getenv("DB_USER", "osticket_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
TABLE_PREFIX = os.getenv("OSTICKET_TABLE_PREFIX", "ost_")

if not re.fullmatch(r"[A-Za-z0-9_]+", TABLE_PREFIX):
    raise ValueError("Invalid osTicket table prefix.")

logging.basicConfig(
    filename=LOG_DIR / "day38.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Craftechco Ticketing System")


class TicketRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    subject: str = Field(min_length=3, max_length=200)
    message: str = Field(min_length=5, max_length=5000)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip()
        if "@" not in value or "." not in value.rsplit("@", 1)[-1]:
            raise ValueError("Invalid email address")
        return value

    @field_validator("name", "subject", "message")
    @classmethod
    def clean_text(cls, value):
        return value.strip()


@app.get("/api/health")
def health_check():
    return {
        "status": "running",
        "service": "Craftechco Ticketing API",
        "osticket_configured": bool(OSTICKET_URL and API_KEY)
    }


@app.post("/api/tickets", status_code=201)
def create_ticket(ticket: TicketRequest):
    if not OSTICKET_URL or not API_KEY:
        raise HTTPException(
            status_code=500,
            detail="osTicket configuration missing. Check .env"
        )

    payload = {
        "name": ticket.name,
        "email": ticket.email,
        "subject": ticket.subject,
        "message": ticket.message,
        "ip": "127.0.0.1",
        "source": "API",
        "alert": True,
        "autorespond": True
    }

    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            API_ENDPOINT,
            json=payload,
            headers=headers,
            timeout=30
        )

        if response.status_code != 201:
            logger.error(
                "osTicket API failure: HTTP %s | %s",
                response.status_code,
                response.text[:1000]
            )
            raise HTTPException(
                status_code=502,
                detail=f"osTicket returned HTTP {response.status_code}."
            )

        ticket_id = response.text.strip().strip('"')

        if not ticket_id:
            raise HTTPException(
                status_code=502,
                detail="osTicket returned an empty ticket ID."
            )

        logger.info("Ticket created successfully: %s", ticket_id)

        return {
            "success": True,
            "message": "Support ticket created successfully.",
            "ticket_id": ticket_id
        }

    except requests.RequestException as error:
        logger.exception("osTicket connection failed")
        raise HTTPException(
            status_code=502,
            detail=f"Could not connect to osTicket: {error}"
        )


@app.get("/api/tickets/{ticket_id}/status")
def get_ticket_status(ticket_id: str):
    if not ticket_id.isdigit():
        raise HTTPException(
            status_code=400,
            detail="Enter a valid numeric Ticket ID."
        )

    if not DB_PASSWORD:
        raise HTTPException(
            status_code=500,
            detail="Database password is missing from .env."
        )

    query = f"""
        SELECT t.number, s.name AS status
        FROM `{TABLE_PREFIX}ticket` AS t
        INNER JOIN `{TABLE_PREFIX}ticket_status` AS s
            ON t.status_id = s.id
        WHERE t.number = %s
        LIMIT 1
    """

    connection = None

    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            connect_timeout=5,
            cursorclass=pymysql.cursors.DictCursor,
        )

        with connection.cursor() as cursor:
            cursor.execute(query, (ticket_id,))
            ticket = cursor.fetchone()

        if not ticket:
            raise HTTPException(
                status_code=404,
                detail="Ticket ID not found. Please check the ID."
            )

        logger.info("Status checked for ticket: %s", ticket_id)

        return {
            "success": True,
            "ticket_id": ticket["number"],
            "status": ticket["status"]
        }

    except HTTPException:
        raise

    except pymysql.MySQLError:
        logger.exception("Database status lookup failed")
        raise HTTPException(
            status_code=503,
            detail="Could not retrieve ticket status. Check database configuration."
        )

    finally:
        if connection:
            connection.close()


app.mount(
    "/",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend"
)
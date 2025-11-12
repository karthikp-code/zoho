# # Python 3.8+
# # Run with: uvicorn main:app --host 0.0.0.0 --port 8000

# import os
# import json 
# import requests
# import urllib3
# from fastapi import FastAPI, HTTPException
# from pydantic import BaseModel
# from dotenv import load_dotenv

# # Load .env if present
# load_dotenv()

# # Optional: suppress warnings because we're using verify=False below
# urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# app = FastAPI()

# # ----- CONFIG -----
# ZOHODESK_URL = "https://srvdesk.wavecorp.in/api/v3/requests"
# ZSD_AUTHTOKEN = os.getenv("ZSD_AUTHTOKEN")
#   # set this in your .env or environment
# ZOHODESK_HEADERS = {
#     "authtoken": "5B6F41C9-12C0-4AE0-8AB1-8052FFBE5ABF",
#     "Accept": "application/x-www-form-urlencoded"
# }

# # Orchestrate input model (what Orchestrate will send)
# class OrchestrateRequest(BaseModel):
#     content: str  # e.g. "Test purpose"

# @app.post("/middleware/raise_ticket")
# def raise_ticket(req: OrchestrateRequest):
#     # Safety: ensure token exists
#     if not ZOHODESK_HEADERS["authtoken"]:
#         raise HTTPException(status_code=500, detail="Missing ZSD_AUTHTOKEN (set it in .env or environment).")

#     # Build Zoho payload (you can tweak fixed fields if needed)
#     payload = {
#         "request": {
#             "subject": (req.content or "New Request")[:60],
#             "description": req.content,
#             "requester": {"id": "103803", "name": "IBM TEST USER"},
#             "resolution": {"content": req.content},
#             "site": {"name": "None7", "id": "42"},
#             "account": {"name": "Wave Infratech", "id": "3"},
#             "status": {"name": "Open"}
#         }
#     }

#     # ManageEngine/Zoho expects form-data with input_data JSON string
#     form_data = {"input_data": json.dumps(payload)}

#     try:
#         resp = requests.post(
#             ZOHODESK_URL,
#             headers=ZOHODESK_HEADERS,
#             data=form_data,
#             timeout=30,
#             verify=False  # NOTE: for production, set verify=True and use a valid cert/CA bundle
#         )
#     except requests.RequestException as e:
#         raise HTTPException(status_code=502, detail=f"Network error calling Zoho: {e}")

#     # Return Zoho's response (pass-through)
#     # 201 is typical for created
#     if resp.status_code in (200, 201):
#         try:
#             return resp.json()
#         except ValueError:
#             return {"status": "ok", "raw": resp.text}

#     # Bubble up Zoho errors to caller
#     try:
#         err = resp.json()
#     except ValueError:
#         err = {"error": resp.text}

#     raise HTTPException(status_code=resp.status_code, detail=err)



















# Python 3.8+
# Run with: uvicorn manageengine:app --host 0.0.0.0 --port 8000

import json
import requests
import urllib3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# ---------------- CONFIGURATION ----------------

# Disable SSL warnings (only for development!)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Initialize FastAPI
app = FastAPI(title="Zoho ManageEngine Middleware", version="1.0.0")

# ----- HARDCODED CONFIG -----
ZOHODESK_URL = "https://srvdesk.wavecorp.in/api/v3/requests"
ZSD_AUTHTOKEN = "5B6F41C9-12C0-4AE0-8AB1-8052FFBE5ABF"

# Zoho Desk request headers
ZOHODESK_HEADERS = {
    "authtoken": ZSD_AUTHTOKEN,
    "Accept": "application/x-www-form-urlencoded"
}

# ---------------- REQUEST MODEL ----------------

class OrchestrateRequest(BaseModel):
    """Incoming request model from Orchestrate."""
    content: str  # e.g., "Server downtime in Plant 2"


# ---------------- ROUTES ----------------

@app.post("/middleware/raise_ticket")
def raise_ticket(req: OrchestrateRequest):
    """
    Middleware endpoint that raises a Zoho ServiceDesk ticket.
    """

    if not ZSD_AUTHTOKEN:
        raise HTTPException(status_code=500, detail="Missing Zoho Auth Token")

    # Build Zoho payload
    payload = {
        "request": {
            "subject": (req.content or "New Request")[:60],
            "description": req.content,
            "requester": {"id": "103803", "name": "IBM TEST USER"},
            "resolution": {"content": req.content},
            "site": {"name": "None7", "id": "42"},
            "account": {"name": "Wave Infratech", "id": "3"},
            "status": {"name": "Open"}
        }
    }

    # Zoho expects form-data with input_data JSON
    form_data = {"input_data": json.dumps(payload)}

    try:
        response = requests.post(
            ZOHODESK_URL,
            headers=ZOHODESK_HEADERS,
            data=form_data,
            timeout=30,
            verify=False  # disable SSL verification for internal use
        )
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Network error calling Zoho: {str(e)}")

    # Handle successful responses
    if response.status_code in (200, 201):
        try:
            return response.json()
        except ValueError:
            return {"status": "ok", "raw": response.text}

    # Handle error responses
    try:
        err = response.json()
    except ValueError:
        err = {"error": response.text}

    raise HTTPException(status_code=response.status_code, detail=err)


# ---------------- HEALTH CHECK ----------------

@app.get("/")
def health_check():
    """Simple health check to confirm service is running."""
    return {"status": "running", "service": "Zoho Middleware", "version": "1.0.0"}

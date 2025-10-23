from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx, os


app = FastAPI()
BIGO_URL = os.getenv("BIGO_URL")
REC_URL= os.getenv("RECURRENCE_URL")
PRES_URL = os.getenv("PRESENTER_URL")

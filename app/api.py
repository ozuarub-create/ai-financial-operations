from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
import shutil, tempfile
from .invoice_ingestion import ingest

app=FastAPI(title='AI Financial Operations Assistant - Week 1')

@app.get('/health')
def health(): return {'status':'ok'}

@app.post('/invoices')
async def upload_invoice(file: UploadFile=File(...)):
    suffix=Path(file.filename or '').suffix
    with tempfile.NamedTemporaryFile(delete=False,suffix=suffix) as tmp:
        shutil.copyfileobj(file.file,tmp); path=tmp.name
    try: return ingest(path)
    except Exception as e: raise HTTPException(400,str(e))

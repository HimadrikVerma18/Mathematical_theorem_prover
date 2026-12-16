from pathlib import Path
from time import perf_counter
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .processor import classify_theorem
from .generator import generate_candidate
from .storage import HistoryStore

ROOT=Path(__file__).resolve().parent.parent
app=FastAPI(title="TheoremLab AI",version="4.0.0")
app.mount("/static",StaticFiles(directory=ROOT/"frontend"),name="static")
store=HistoryStore()
class AuthRequest(BaseModel): username:str=Field(min_length=3,max_length=40,pattern=r"^[A-Za-z0-9_.-]+$"); password:str=Field(min_length=8,max_length=128)
class ProveRequest(BaseModel): theorem:str=Field(min_length=5,max_length=2000); mode:str="explain"; language:str="Lean 4"
class SaveProofRequest(BaseModel): theorem:str; category:str; status:str; summary:str=""; explanation:str=""; algorithm_steps:str=""; language:str="Lean 4"; source_code:str=""; verification_detail:str=""
def current_user(request:Request):
    user=store.user_for_token(request.cookies.get("theoremlab_session"))
    if not user: raise HTTPException(status_code=401,detail="Please log in to access your proof library.")
    return user
@app.get("/",response_class=HTMLResponse)
def home(): return (ROOT/"frontend"/"index.html").read_text(encoding="utf-8")
@app.get("/api/health")
def health(): return {"status":"ok","languages":["Lean 4","Java","Python","C++"],"default_language":"Lean 4","database":"sqlite"}
@app.post("/api/register")
def register(req:AuthRequest):
    uid=store.register(req.username,req.password)
    if not uid: raise HTTPException(status_code=409,detail="That username is already taken.")
    result=store.login(req.username,req.password); token,user=result
    out=Response(content='{"registered":true,"user":'+__import__('json').dumps(user)+'}',media_type="application/json"); out.set_cookie("theoremlab_session",token,httponly=True,samesite="lax",max_age=604800); return out
@app.post("/api/login")
def login(req:AuthRequest):
    result=store.login(req.username,req.password)
    if not result: raise HTTPException(status_code=401,detail="Incorrect username or password.")
    token,user=result
    out=Response(content='{"logged_in":true,"user":'+__import__('json').dumps(user)+'}',media_type="application/json"); out.set_cookie("theoremlab_session",token,httponly=True,samesite="lax",max_age=604800); return out
@app.post("/api/logout")
def logout(request:Request):
    token=request.cookies.get("theoremlab_session"); store.logout(token)
    out=Response(content='{"logged_out":true}',media_type="application/json"); out.delete_cookie("theoremlab_session"); return out
@app.get("/api/me")
def me(request:Request): return {"user":store.user_for_token(request.cookies.get("theoremlab_session"))}
@app.post("/api/prove")
def prove(req:ProveRequest):
    if req.language not in ["Lean 4","Java","Python","C++"]: raise HTTPException(status_code=400,detail="Unsupported language")
    started=perf_counter()
    category=classify_theorem(req.theorem); result=generate_candidate(req.theorem,category,req.mode,req.language)
    duration=(perf_counter()-started)*1000
    store.record_generation(req.language,category,duration)
    verification={"verified":False,"label":"NOT FORMALLY VERIFIED","detail":"A Lean 4 script was generated, but this application does not currently invoke the Lean compiler/kernel. Treat all outputs as generated proof candidates until checked with Lean."}
    result.update({"category":category,"verification":verification,"verified":False,"generation_ms":round(duration,2)}); return result
@app.post("/api/proofs")
def save_proof(req:SaveProofRequest,request:Request):
    user=current_user(request); return {"saved":True,"proof":store.add(req.model_dump(),user['id'])}
@app.get("/api/proofs")
def list_proofs(request:Request): return store.all(current_user(request)['id'])
@app.get("/api/proofs/{proof_id}")
def get_proof(proof_id:int,request:Request):
    item=store.get(proof_id,current_user(request)['id'])
    if not item: raise HTTPException(status_code=404,detail="Saved proof not found")
    return item
@app.delete("/api/proofs/{proof_id}")
def delete_proof(proof_id:int,request:Request):
    if not store.delete(proof_id,current_user(request)['id']): raise HTTPException(status_code=404,detail="Saved proof not found")
    return {"deleted":True,"id":proof_id}
@app.get("/api/history")
def history(request:Request): return store.all(current_user(request)['id'])


@app.get("/api/performance")
def performance():
    return store.performance()

from datetime import datetime, timezone
from bson import ObjectId
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.database import db
from app.schemas import Register, Login, ResearchRequest, SummaryRequest, NoteRequest, NoteEdit
from app.security import hash_password, verify_password, make_token, read_token
from app.ai import research, summarize
from app.core.config import settings

app=FastAPI(title="Smart Research AI",version="1.0")
app.add_middleware(CORSMiddleware,allow_origins=[settings.frontend_origin,"http://localhost:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
auth=HTTPBearer(auto_error=False)
def current_user(credentials: HTTPAuthorizationCredentials=Depends(auth)):
    if not credentials: raise HTTPException(401,"Please log in.")
    try: user=db.users.find_one({"_id":ObjectId(read_token(credentials.credentials))})
    except Exception: user=None
    if not user: raise HTTPException(401,"Invalid or expired login.")
    return user
def public_user(u): return {"id":str(u["_id"]),"name":u["name"],"email":u["email"]}
def clean(doc):
    return {"id":str(doc["_id"]),"topic":doc.get("topic"),"research_type":doc.get("research_type"),"generated_content":doc.get("generated_content"),"title":doc.get("title"),"content":doc.get("content"),"created_at":doc["created_at"].isoformat(),"updated_at":doc.get("updated_at",doc["created_at"]).isoformat()}

@app.get("/")
def home(): return {"message":"Smart Research AI API is running","docs":"/docs"}
@app.get("/health")
def health():
    try: db.command("ping"); return {"status":"ok","database":"connected"}
    except Exception: return {"status":"degraded","database":"unavailable"}

@app.post("/api/auth/register",status_code=201)
def register(data:Register):
    email=data.email.lower()
    if db.users.find_one({"email":email}): raise HTTPException(409,"Email already registered.")
    user={"name":data.name.strip(),"email":email,"hashed_password":hash_password(data.password),"created_at":datetime.now(timezone.utc)}
    result=db.users.insert_one(user); user["_id"]=result.inserted_id
    return {"user":public_user(user)}
@app.post("/api/auth/login")
def login(data:Login):
    user=db.users.find_one({"email":data.email.lower()})
    if not user or not verify_password(data.password,user["hashed_password"]): raise HTTPException(401,"Email or password is incorrect.")
    return {"access_token":make_token(str(user["_id"])),"token_type":"bearer","user":public_user(user)}
@app.get("/api/auth/me")
def me(user=Depends(current_user)): return public_user(user)

@app.post("/api/research",status_code=201)
def create_research(data:ResearchRequest,user=Depends(current_user)):
    doc={"user_id":user["_id"],"topic":data.topic.strip(),"research_type":data.research_type,"generated_content":research(data.topic,data.research_type),"created_at":datetime.now(timezone.utc)}
    doc["_id"]=db.research.insert_one(doc).inserted_id
    return clean(doc)
@app.get("/api/research")
def list_research(search:str="",research_type:str="",sort:str="newest",user=Depends(current_user)):
    q={"user_id":user["_id"]}
    if search:q["topic"]={"$regex":search,"$options":"i"}
    if research_type:q["research_type"]=research_type
    return [clean(d) for d in db.research.find(q).sort("created_at",1 if sort=="oldest" else -1).limit(100)]
@app.get("/api/research/{item_id}")
def get_research(item_id:str,user=Depends(current_user)):
    if not ObjectId.is_valid(item_id): raise HTTPException(404,"Research not found.")
    d=db.research.find_one({"_id":ObjectId(item_id),"user_id":user["_id"]})
    if not d: raise HTTPException(404,"Research not found.")
    return clean(d)
@app.delete("/api/research/{item_id}")
def delete_research(item_id:str,user=Depends(current_user)):
    if not ObjectId.is_valid(item_id): raise HTTPException(404,"Research not found.")
    r=db.research.delete_one({"_id":ObjectId(item_id),"user_id":user["_id"]})
    if not r.deleted_count: raise HTTPException(404,"Research not found.")
    return {"message":"Research deleted."}
@app.post("/api/summarize")
def do_summarize(data:SummaryRequest,user=Depends(current_user)): return summarize(data.text,data.summary_type)

@app.post("/api/notes",status_code=201)
def create_note(data:NoteRequest,user=Depends(current_user)):
    now=datetime.now(timezone.utc); d={"user_id":user["_id"],"title":data.title.strip(),"content":data.content.strip(),"created_at":now,"updated_at":now}
    d["_id"]=db.notes.insert_one(d).inserted_id; return clean(d)
@app.get("/api/notes")
def list_notes(search:str="",user=Depends(current_user)):
    q={"user_id":user["_id"]}
    if search:q["$or"]=[{"title":{"$regex":search,"$options":"i"}},{"content":{"$regex":search,"$options":"i"}}]
    return [clean(d) for d in db.notes.find(q).sort("updated_at",-1).limit(200)]
@app.put("/api/notes/{note_id}")
def edit_note(note_id:str,data:NoteEdit,user=Depends(current_user)):
    if not ObjectId.is_valid(note_id): raise HTTPException(404,"Note not found.")
    changes={k:v.strip() for k,v in data.model_dump(exclude_unset=True).items() if v is not None}
    if not changes: raise HTTPException(400,"Nothing to update.")
    changes["updated_at"]=datetime.now(timezone.utc)
    d=db.notes.find_one_and_update({"_id":ObjectId(note_id),"user_id":user["_id"]},{"$set":changes},return_document=True)
    if not d: raise HTTPException(404,"Note not found.")
    return clean(d)
@app.delete("/api/notes/{note_id}")
def delete_note(note_id:str,user=Depends(current_user)):
    if not ObjectId.is_valid(note_id): raise HTTPException(404,"Note not found.")
    r=db.notes.delete_one({"_id":ObjectId(note_id),"user_id":user["_id"]})
    if not r.deleted_count: raise HTTPException(404,"Note not found.")
    return {"message":"Note deleted."}
@app.get("/api/dashboard/stats")
def stats(user=Depends(current_user)):
    q={"user_id":user["_id"]}; recent=db.research.find(q).sort("created_at",-1).limit(5)
    return {"research_count":db.research.count_documents(q),"notes_count":db.notes.count_documents(q),"recent_research":[{"id":str(x["_id"]),"topic":x["topic"],"research_type":x["research_type"],"created_at":x["created_at"].isoformat()} for x in recent]}

import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()
@dataclass(frozen=True)
class Settings:
    app_name:str=os.getenv('APP_NAME','Research Vista AI')
    frontend_origins:tuple=tuple(x.strip() for x in os.getenv('FRONTEND_ORIGINS','http://localhost:5173,http://127.0.0.1:5173').split(',') if x.strip())
    gemini_api_key:str=os.getenv('GEMINI_API_KEY','')
    gemini_model:str=os.getenv('GEMINI_MODEL','gemini-3.5-flash-lite')
    gemini_fallback_model:str=os.getenv('GEMINI_FALLBACK_MODEL','')
    database_url:str=os.getenv('DATABASE_URL','').strip()
    database_path:str=os.getenv('DATABASE_PATH','backend/data/research_vista.db')
    token_secret:str=os.getenv('TOKEN_SECRET','')
    token_hours:int=int(os.getenv('TOKEN_HOURS','72'))
settings=Settings()

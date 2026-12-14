from pydantic import BaseModel,Field
class ResearchRequest(BaseModel): question:str=Field(min_length=5,max_length=2000)
class ResearchResponse(BaseModel):
 id:int|None=None; question:str; model:str; report:str; verification_status:str; limitations:str; agents:list[dict]=[]; sources:list[dict]=[]
class Credentials(BaseModel): email:str=Field(min_length=5,max_length=254); password:str=Field(min_length=10,max_length=128)

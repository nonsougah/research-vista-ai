export const API_BASE_URL=(import.meta.env.VITE_API_BASE_URL?.trim()||'http://127.0.0.1:8001').replace(/\/+$/,'');
export type Agent={name:string;status:string;task:string};
export type Source={title:string;authors:string;year:number|null;publication:string;doi:string|null;url:string|null;provider:string};
export type Research={id:number|null;question:string;model:string;report:string;verification_status:string;limitations:string;agents:Agent[];sources:Source[]};
export type HistoryItem={id:number;question:string;model:string;verification_status:string;created_at:number};
let token=localStorage.getItem('rv_token')||'';
export function setToken(v:string){token=v;if(v)localStorage.setItem('rv_token',v);else localStorage.removeItem('rv_token')}
async function request<T>(path:string,init:RequestInit={}):Promise<T>{
 let response:Response;
 try{response=await fetch(API_BASE_URL+path,{...init,headers:{'Content-Type':'application/json',...(token?{Authorization:`Bearer ${token}`} :{})},signal:init.signal||AbortSignal.timeout(path==='/api/research'?480000:20000)})}
 catch(e){throw new Error(e instanceof DOMException&&e.name==='TimeoutError'?'The request took too long. Please retry; no incomplete report is saved.':'The workspace server cannot be reached. Start the backend or check its deployment address.')}
 const data=await response.json().catch(()=>({}));if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:`Request failed (${response.status}).`);return data as T;
}
export const health=()=>request<{status:string;service:string;version:string}>('/api/health',{signal:AbortSignal.timeout(8000)});
export const auth=(mode:'login'|'register',email:string,password:string)=>request<{token:string;email:string}>(`/api/auth/${mode}`,{method:'POST',body:JSON.stringify({email,password})});
export const me=()=>request<{email:string}>('/api/auth/me');
export const runResearch=(question:string)=>request<Research>('/api/research',{method:'POST',body:JSON.stringify({question})});
export const getHistory=()=>request<HistoryItem[]>('/api/research');
export const getReport=(id:number)=>request<Research>(`/api/research/${id}`);
export const deleteReport=(id:number)=>request<{status:string}>(`/api/research/${id}`,{method:'DELETE'});
export const renameReport=(id:number,title:string)=>request<{status:string}>(`/api/research/${id}`,{method:'PATCH',body:JSON.stringify({title})});

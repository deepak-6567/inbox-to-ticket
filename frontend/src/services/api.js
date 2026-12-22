const BASE=import.meta.env.VITE_API_URL||'http://127.0.0.1:5000/api';
export async function api(path,options={}){const r=await fetch(BASE+path,{headers:{'Content-Type':'application/json',...(options.headers||{})},...options});const data=await r.json().catch(()=>({}));if(!r.ok)throw new Error(data.error||data.message||'Request failed');return data}

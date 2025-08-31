
import { useState } from 'react';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

export default function Setup({onStart}){
  const [date,setDate]=useState('');
  const [apiUrl,setApiUrl]=useState(API_BASE_URL);
  const [mapsKey,setMapsKey]=useState('');
  const [openai,setOpenai]=useState('');
  const start = ()=>{
    onStart({apiUrl, date, mapsKey, openai});
  }
  return (
    <div>
      <h1 className="text-2xl mb-4">Agent Setup</h1>
      <div className="space-y-2 max-w-lg">
        <label>Backend URL</label>
        <input value={apiUrl} onChange={e=>setApiUrl(e.target.value)} className="w-full p-2 border" />
        <label>Visit Date (YYYY-MM-DD)</label>
        <input value={date} onChange={e=>setDate(e.target.value)} className="w-full p-2 border" placeholder="2025-08-15" />
        <label>Google Maps API Key (optional)</label>
        <input value={mapsKey} onChange={e=>setMapsKey(e.target.value)} className="w-full p-2 border" />
        <label>OpenAI API Key (optional)</label>
        <input value={openai} onChange={e=>setOpenai(e.target.value)} className="w-full p-2 border" />
        <div className="pt-4">
          <button className="px-4 py-2 bg-blue-600 text-white rounded" onClick={start}>Fetch Drafts</button>
        </div>
      </div>
    </div>
  )
}

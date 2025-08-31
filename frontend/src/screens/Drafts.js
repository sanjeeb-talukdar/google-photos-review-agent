
import axios from 'axios';
import { useEffect, useState } from 'react';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

export default function Drafts({config,onReady,onBack}){
  const [loading,setLoading]=useState(false);
  const [places,setPlaces]=useState([]);
  const fetch = async ()=>{
    setLoading(true);
    try{
      const apiUrl = config.apiUrl || API_BASE_URL;
      const res = await axios.get(`${apiUrl}/review/by-date`, { params: { date: config.date } });
      if(res.data && res.data.places){
        setPlaces(res.data.places.map(p=>({...p, editedReview: p.draft_review})));
      }
    }catch(e){
      alert("Fetch failed: "+e);
    }finally{
      setLoading(false);
    }
  }
  useEffect(()=>{ fetch(); },[]);
  return (
    <div>
      <h1 className="text-2xl mb-4">Drafts for {config.date}</h1>
      <button className="mb-4" onClick={onBack}>Back</button>
      {loading && <div>Loading...</div>}
      {places.map((p,idx)=>(
        <div key={idx} className="border p-3 my-2 max-w-2xl">
          <h2 className="font-bold">{p.place_name || 'Unknown Place'}</h2>
          <div className="text-sm text-gray-600">Photos: {p.photo_count}</div>
          <textarea className="w-full border mt-2 p-2" rows="4" value={p.editedReview} onChange={e=>{
            const newPlaces=[...places]; newPlaces[idx].editedReview=e.target.value; setPlaces(newPlaces);
          }} />
        </div>
      ))}
      <div className="pt-4">
        <button className="px-4 py-2 bg-green-600 text-white rounded" onClick={()=>onReady(places)}>Preview & Post</button>
      </div>
    </div>
  )
}


import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

export default function Preview({places,onBack}){
  const post = async (p)=>{
    const body = { place_name: p.place_name, review_text: p.editedReview, headless: true };
    try{
      const res = await axios.post(`${API_BASE_URL}/review/post`, body);
      alert("Posted: " + JSON.stringify(res.data));
    }catch(e){
      alert("Post failed: " + e);
    }
  }
  return (
    <div>
      <h1 className="text-2xl mb-4">Preview & Post</h1>
      <button onClick={onBack} className="mb-4">Back to drafts</button>
      {places.map((p,idx)=>(
        <div key={idx} className="border p-3 my-2 max-w-2xl">
          <h2 className="font-bold">{p.place_name || 'Unknown Place'}</h2>
          <div className="text-sm text-gray-600">Photos: {p.photo_count}</div>
          <pre className="whitespace-pre-wrap mt-2">{p.editedReview}</pre>
          <div className="pt-2">
            <button className="px-3 py-1 bg-blue-600 text-white rounded" onClick={()=>post(p)}>Post to Maps</button>
          </div>
        </div>
      ))}
    </div>
  )
}

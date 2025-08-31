
import React, {useState} from 'react';
import Setup from './screens/Setup';
import Drafts from './screens/Drafts';
import Preview from './screens/Preview';

export default function App(){
  const [config, setConfig] = useState(null);
  const [places, setPlaces] = useState([]);

  return (
    <div className="p-6 font-sans">
      {!config && <Setup onStart={(c)=>setConfig(c)} />}
      {config && places.length===0 && <Drafts config={config} onBack={()=>setConfig(null)} onReady={(p)=>setPlaces(p)} />}
      {places.length>0 && <Preview places={places} onBack={()=>setPlaces([])} />}
    </div>
  )
}

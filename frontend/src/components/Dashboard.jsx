import React, {useEffect, useState} from 'react';
import { Line } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from 'chart.js';
ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

export default function Dashboard(){
  const [recs,setRecs]=useState([]); const [query,setQuery]=useState('DBMS'); const [weeks,setWeeks]=useState([]);
  useEffect(()=>{ fetch(`http://localhost:5000/api/recommend?q=${encodeURIComponent(query)}`).then(r=>r.json()).then(setRecs); fetch('http://localhost:5000/api/analytics/progress/1').then(r=>r.json()).then(setWeeks); }, [query]);
  const labels = weeks.map(w => new Date(w.start).toLocaleDateString());
  const data = { labels, datasets: [{ label: 'Avg score', data: weeks.map(w=>w.avg_score), tension: 0.4 }] };
  return (<div><h2>Dashboard</h2><input value={query} onChange={e=>setQuery(e.target.value)}/><h3>Recommendations</h3><ul>{recs.map(r=><li key={r.id}><a href={r.url} target='_blank' rel='noreferrer'>{r.title}</a> — {r.subject}</li>)}</ul><h3>Weekly Progress (last 8 weeks)</h3>{weeks.length>0 ? <Line data={data}/> : <div>No progress data</div>}</div>);
}

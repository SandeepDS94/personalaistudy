import React, {useEffect, useState, useRef} from 'react';
export default function Quiz({userId}){
  const [questions,setQuestions]=useState([]); const [answers,setAnswers]=useState({}); const [score,setScore]=useState(null);
  const startRef = useRef(null);
  useEffect(()=>{ fetch(`http://localhost:5000/api/quiz/${userId}`).then(r=>r.json()).then(qs=>{ setQuestions(qs); startRef.current = Date.now(); }); }, [userId]);
  function toggleAnswer(qid, choice){
    setAnswers(prev=>{ const cur = prev[qid]||[]; if(cur.includes(choice)) return {...prev, [qid]: cur.filter(x=>x!==choice)}; else return {...prev, [qid]: [...cur, choice]}; });
  }
  async function submit(){
    const duration_seconds = (Date.now() - (startRef.current||Date.now()))/1000;
    const submissions = Object.entries(answers).map(([id,selected])=>({question_id:Number(id), selected}));
    const res = await fetch(`http://localhost:5000/api/quiz/submit/${userId}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({submissions, duration_seconds})});
    const data = await res.json(); setScore(data.score);
  }
  return (<div><h3>Adaptive Quiz</h3>{questions.map(q=>(<div key={q.id}><p>{q.question}</p>{JSON.parse(q.choices).map((c,i)=>(<label key={i} style={{display:'block'}}><input type='checkbox' onChange={()=>toggleAnswer(q.id, c)}/> {c}</label>))}</div>))}<button onClick={submit}>Submit</button>{score!==null && <div>Your score: {score.toFixed(2)}%</div>}</div>);
}

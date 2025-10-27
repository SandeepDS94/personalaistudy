import React, {useState} from 'react';
export default function Upload({token}){
  const [file,setFile]=useState(null); const [title,setTitle]=useState(''); const [subject,setSubject]=useState(''); const [msg,setMsg]=useState(null);
  async function submit(e){ e.preventDefault(); if(!token){ setMsg('Login required'); return;} const form=new FormData(); form.append('file', file); form.append('title', title); form.append('subject', subject); const res=await fetch('http://localhost:5000/api/upload',{method:'POST',headers:{'Authorization':'Bearer '+token}, body: form}); const data=await res.json(); if(res.ok) setMsg('Uploaded: '+data.title+' Tags: '+data.tags); else setMsg('Upload failed'); }
  return (<form onSubmit={submit}><h3>Upload Content (PDF)</h3><input type='file' onChange={e=>setFile(e.target.files[0])}/><br/><input placeholder='title' value={title} onChange={e=>setTitle(e.target.value)}/><br/><input placeholder='subject' value={subject} onChange={e=>setSubject(e.target.value)}/><br/><button type='submit'>Upload</button><div>{msg}</div></form>);
}

import React, {useState} from 'react';
export default function Login({onLogin}){
  const [email,setEmail]=useState(''); const [password,setPassword]=useState(''); const [msg,setMsg]=useState(null);
  async function submit(e){ e.preventDefault(); const res=await fetch('http://localhost:5000/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email,password})}); const data=await res.json(); if(res.ok){ onLogin(data.access_token);} else setMsg(data.msg||'Login failed'); }
  return (<form onSubmit={submit}><h3>Login</h3><input value={email} onChange={e=>setEmail(e.target.value)} placeholder='email'/><br/><input type='password' value={password} onChange={e=>setPassword(e.target.value)} placeholder='password'/><br/><button type='submit'>Login</button>{msg && <div>{msg}</div>}</form>);
}

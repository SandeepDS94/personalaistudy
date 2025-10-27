import React, { useState } from 'react';
import Dashboard from './components/Dashboard';
import Quiz from './components/Quiz';
import Admin from './components/Admin';
import Login from './components/Login';
import Profile from './components/Profile';
import Upload from './components/Upload';

export default function App(){
  const [view,setView]=useState('dashboard');
  const [token,setToken]=useState(localStorage.getItem('token')||null);
  function onLogin(token){ localStorage.setItem('token', token); setToken(token); setView('dashboard'); }
  function logout(){ localStorage.removeItem('token'); setToken(null); setView('dashboard'); }
  return (
    <div style={{padding:20,fontFamily:'Arial'}}>
      <h1>AI Personal Study Assistant</h1>
      <nav>
        <button onClick={()=>setView('dashboard')}>Dashboard</button>
        <button onClick={()=>setView('quiz')}>Quiz</button>
        <button onClick={()=>setView('upload')}>Upload</button>
        <button onClick={()=>setView('profile')}>Profile</button>
        <button onClick={()=>setView('admin')}>Admin</button>
        {!token ? <button onClick={()=>setView('login')}>Login</button> : <button onClick={logout}>Logout</button>}
      </nav>
      {view==='dashboard' && <Dashboard/>}
      {view==='quiz' && <Quiz userId={1}/>}
      {view==='upload' && <Upload token={token}/>}
      {view==='profile' && <Profile token={token}/>}
      {view==='admin' && <Admin token={token}/>}
      {view==='login' && <Login onLogin={onLogin}/>}
    </div>
  );
}

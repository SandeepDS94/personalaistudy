import React, {useEffect, useState} from 'react';
export default function Profile({token}){
  const [profile,setProfile]=useState(null);
  useEffect(()=>{ if(!token) return; fetch('http://localhost:5000/api/auth/me',{headers:{'Authorization':'Bearer '+token}}).then(r=>r.json()).then(setProfile); },[token]);
  if(!token) return <div>Please login to view profile.</div>;
  if(!profile) return <div>Loading...</div>;
  return (<div><h3>Profile</h3><div>Name: {profile.name}</div><div>Email: {profile.email}</div><div>Learning style: {profile.learning_style}</div></div>);
}

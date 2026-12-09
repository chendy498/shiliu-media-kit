"use client";
import Link from "next/link";
import { useEffect, useState } from "react";

export function AdminPanel(){
 const [me,setMe]=useState<any>(null),[stats,setStats]=useState<any>(null),[users,setUsers]=useState<any[]>([]),[tasks,setTasks]=useState<any[]>([]),[error,setError]=useState("");
 const load=async()=>{
  const who=await fetch("/api/v1/auth/me");if(!who.ok){location.href="/login";return}
  const user=await who.json();if(user.role!=="admin"){location.href="/account";return}setMe(user);
  const [a,b,c]=await Promise.all([fetch("/api/v1/admin/overview"),fetch("/api/v1/admin/users"),fetch("/api/v1/admin/tasks")]);
  if(!a.ok||!b.ok||!c.ok)throw new Error("管理员数据加载失败");
  setStats(await a.json());setUsers(await b.json());setTasks(await c.json());
 };
 useEffect(()=>{load().catch(e=>setError(e.message||"加载失败"))},[]);
 const updateUser=async(u:any)=>{
  const res=await fetch(`/api/v1/admin/users/${u.id}`,{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({is_active:!u.is_active})});
  if(!res.ok){const d=await res.json();setError(d.detail||"更新失败");return}
  const updated=await res.json();setUsers(prev=>prev.map(x=>x.id===u.id?updated:x));
 };
 const logout=async()=>{await fetch("/api/v1/auth/logout",{method:"POST"});location.href="/login"};
 return <main className="admin-shell"><header><Link href="/" className="auth-brand"><span className="brand-mark">拾</span><b>拾流 · 管理后台</b></Link><div><span>{me?.email}</span><button onClick={logout}>退出</button></div></header>
  <div className="admin-heading"><div><span className="account-kicker">ADMINISTRATION</span><h1>系统概览</h1><p>用户、任务和服务运行情况</p></div><Link href="/account">个人中心</Link></div>
  {error&&<div className="auth-error">{error}</div>}
  <section className="stats-grid">{[["用户总数",stats?.users],["活跃用户",stats?.active_users],["任务总数",stats?.tasks],["排队任务",stats?.queued_tasks],["失败任务",stats?.failed_tasks]].map(([k,v])=><div className="stat-card" key={String(k)}><span>{k}</span><b>{v??"—"}</b></div>)}</section>
  <section className="admin-table-card"><h2>用户管理</h2><div className="admin-table">{users.map(u=><div className="admin-row" key={u.id}><div><b>{u.email}</b><small>{u.role} · {new Date(u.created_at).toLocaleDateString()}</small></div><span className={u.is_active?"status-on":"status-off"}>{u.is_active?"正常":"已停用"}</span><button disabled={u.id===me?.id} onClick={()=>updateUser(u)}>{u.is_active?"停用":"启用"}</button></div>)}</div></section>
  <section className="admin-table-card"><h2>最近任务</h2><div className="admin-table">{tasks.slice(0,30).map(t=><div className="admin-row" key={t.id}><div><b>{t.result?.title||t.source_url}</b><small>{t.id}</small></div><span>{t.status}</span><span>{t.download_status}</span></div>)}</div></section>
 </main>
}

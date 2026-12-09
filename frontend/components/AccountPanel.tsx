"use client";
import Link from "next/link";
import { useEffect, useState } from "react";

export function AccountPanel(){
 const [me,setMe]=useState<any>(null),[tasks,setTasks]=useState<any[]>([]),[error,setError]=useState("");
 useEffect(()=>{(async()=>{
  const r=await fetch("/api/v1/auth/me");if(!r.ok){location.href="/login";return}
  const u=await r.json();setMe(u);
  const t=await fetch("/api/v1/tasks");if(t.ok)setTasks(await t.json());
 })().catch(()=>setError("无法加载账户信息"))},[]);
 const logout=async()=>{await fetch("/api/v1/auth/logout",{method:"POST"});location.href="/login"};
 return <main className="account-shell"><header><Link href="/" className="auth-brand"><span className="brand-mark">拾</span><b>拾流</b></Link><button onClick={logout}>退出登录</button></header>
  <section className="account-card"><div><span className="account-kicker">ACCOUNT</span><h1>个人中心</h1><p>{me?.email||"正在加载账户…"}</p></div><span className="role-pill">{me?.role==="admin"?"管理员":"普通用户"}</span></section>
  <section className="account-card"><h2>最近任务</h2>{error&&<p className="auth-error">{error}</p>}
   {!tasks.length?<p className="muted">暂无任务记录。<Link href="/">开始提取</Link></p>:<div className="account-task-list">{tasks.map(t=><div className="account-task" key={t.id}><div><b>{t.result?.title||t.source_url}</b><small>{t.status} · {new Date(t.created_at).toLocaleString()}</small></div><span>{t.download_status}</span></div>)}</div>}
  </section>
  {me?.role==="admin"&&<Link className="admin-shortcut" href="/admin">进入管理后台 →</Link>}
 </main>
}

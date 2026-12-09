"use client";
import Link from "next/link";
import { useState } from "react";
import { useRouter } from "next/navigation";

export function AuthPortal(){
 const [mode,setMode]=useState<"login"|"register">("login");
 const [email,setEmail]=useState(""); const [password,setPassword]=useState("");
 const [error,setError]=useState(""); const [busy,setBusy]=useState(false);
 const router=useRouter();
 const submit=async()=>{
  setBusy(true);setError("");
  try{
   if(mode==="register"){
    const reg=await fetch("/api/v1/auth/register",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({email,password})});
    const data=await reg.json();if(!reg.ok)throw new Error(data.detail||"注册失败");
   }
   const res=await fetch("/api/v1/auth/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({email,password})});
   const data=await res.json();if(!res.ok)throw new Error(data.detail||"登录失败");
   router.push(data.role==="admin"?"/admin":"/account");router.refresh();
  }catch(e){setError(e instanceof Error?e.message:"请求失败")}
  finally{setBusy(false)}
 };
 return <main className="auth-shell"><section className="auth-card">
  <Link href="/" className="auth-brand"><span className="brand-mark">拾</span><b>拾流 · 账户中心</b></Link>
  <h1>{mode==="login"?"登录账户":"创建账户"}</h1><p>登录后可管理解析任务和下载记录</p>
  <label>邮箱地址<input type="email" autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="name@example.com"/></label>
  <label>密码<input type="password" autoComplete={mode==="login"?"current-password":"new-password"} value={password} onChange={e=>setPassword(e.target.value)} placeholder="至少 12 位字符"/></label>
  {error&&<div className="auth-error">{error}</div>}
  <button className="primary auth-submit" disabled={busy||!email||!password} onClick={submit}>{busy?"请稍候…":mode==="login"?"登录":"注册并登录"}</button>
  <button className="auth-switch" onClick={()=>{setMode(mode==="login"?"register":"login");setError("")}}>{mode==="login"?"没有账户？立即注册":"已有账户？返回登录"}</button>
  <small>使用强密码；请勿在公共设备上保持登录。</small>
 </section></main>
}

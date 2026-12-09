"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Search, Menu, X, ChevronDown, Download, Video, Images, Music2, ListVideo, Layers, Scissors, FileVideo, AudioLines, WandSparkles, Globe2, ShieldCheck, Zap, CircleHelp, ArrowUpRight, Copy, Check } from "lucide-react";

const tools = [
  {name:"全网视频 / 图集提取",desc:"粘贴分享链接，提取视频、图片和音乐",href:"/",icon:Download,tag:"热门"},
  {name:"主页批量提取",desc:"批量解析作者主页、频道与播放列表",href:"/playlist-downloader",icon:ListVideo},
  {name:"多链接提取",desc:"一次提交多条链接，批量创建任务",href:"/bulk-downloader",icon:Layers},
  {name:"万能音视频嗅探",desc:"识别网页中可访问的媒体资源",href:"/universal-media-downloader",icon:AudioLines},
  {name:"音视频文案提取",desc:"提取字幕或将音视频转为文字",href:"/transcribe",icon:FileVideo},
  {name:"批量剪辑",desc:"裁剪、调整画幅和批量处理视频",href:"/batch-edit",icon:Scissors},
  {name:"批量格式转换",desc:"转换视频、音频与图片格式",href:"/batch-media-converter",icon:Video},
  {name:"批量修改 MD5",desc:"计算文件哈希并处理本地文件",href:"/md5-hash-changer",icon:ShieldCheck},
  {name:"视频转音频",desc:"从视频中提取音轨并导出音频",href:"/video-to-audio",icon:Music2},
  {name:"在线提词器",desc:"滚动提词、字号和速度控制",href:"/teleprompter",icon:Images}
];
const API_BASE = "";
const platforms = ["YouTube","TikTok","Instagram","X / Twitter","Facebook","Threads","Bilibili","小红书","Pinterest","Reddit","Twitch","Vimeo","SoundCloud","Telegram","微博","视频号","AcFun","网易云音乐","Suno","更多平台"];
const faqs = [
["电脑浏览器点击下载后跳转到播放页面，如何保存？","可以在下载链接上点击鼠标右键，选择“链接另存为”；也可以在播放页面右键视频，选择“视频另存为”。"],
["一次可以提取多少条链接？","登录后可提交多条链接，系统按配置限制单次任务数量，并分别记录每条任务状态。"],
["支持哪些平台？","当前通过 yt-dlp 适配器处理其支持且可公开访问的资源；不同平台的可用性会随平台策略变化。"],
["移动设备可以使用吗？","页面采用响应式布局，可在桌面、平板和手机浏览器中使用。"],
["为什么会解析失败？","可能是平台暂未适配、链接不可公开访问、资源已删除或平台策略发生变化。请确认你有权访问和保存该资源。"]
];
export function Site({active="home",toolTitle}:{active?:string,toolTitle?:string}) {
 const [mobile,setMobile]=useState(false),[url,setUrl]=useState(""),[result,setResult]=useState(false),[faq,setFaq]=useState<number|null>(0),[copied,setCopied]=useState(false);
 const [taskId,setTaskId]=useState<string|null>(null),[task,setTask]=useState<any>(null),[tasks,setTasks]=useState<any[]>([]),[taskIds,setTaskIds]=useState<string[]>([]),[busy,setBusy]=useState(false),[taskError,setTaskError]=useState("");
 const [maxHeight,setMaxHeight]=useState("1080"),[downloadBusy,setDownloadBusy]=useState<string|null>(null);
 const selected=tools.find(t=>t.href===active);
 const submit=async()=>{
  const urls=url.split(/\r?\n+/).map(x=>x.trim()).filter(Boolean);
  if(!urls.length)return;
  setBusy(true);setTaskError("");setTask(null);setTasks([]);setTaskIds([]);setTaskId(null);setResult(false);
  try{
   const bulk=urls.length>1;
   const response=await fetch(`${API_BASE}/api/v1/parse${bulk?"/bulk":""}`,{
    method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify(bulk?{urls}:{url:urls[0]})
   });
   const payload=await response.json();
   if(!response.ok)throw new Error(payload.detail||"提交任务失败");
   const first=Array.isArray(payload)?payload[0]:payload;
   const list=Array.isArray(payload)?payload:[payload];setTasks(list);setTask(first);setTaskId(first.id);setTaskIds(list.map((x:any)=>x.id));setResult(true);
  }catch(e){setTaskError(e instanceof Error?e.message:"无法连接解析服务");setResult(true)}
  finally{setBusy(false)}
 };
 const taskIdsKey=taskIds.join(",");
 useEffect(()=>{
  if(!taskIdsKey)return;
  let stopped=false;
  const poll=async()=>{
   const ids=taskIdsKey.split(",").filter(Boolean);
   const updated=await Promise.all(ids.map(async id=>{
    try{const r=await fetch(`${API_BASE}/api/v1/tasks/${id}`);return r.ok?await r.json():null}catch{return null}
   }));
   if(!stopped){
    const valid=updated.filter(Boolean);
    if(valid.length){setTasks(valid);setTask(valid[0]);}
   }
  };
  poll();
  const timer=setInterval(poll,2500);
  return()=>{stopped=true;clearInterval(timer)};
 },[taskIdsKey]);
 const requestDownload=async(id:string,audioOnly=false)=>{
  setDownloadBusy(id);setTaskError("");
  try{
   const r=await fetch(`${API_BASE}/api/v1/tasks/${id}/download`,{
    method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({max_height:audioOnly?null:Number(maxHeight),audio_only:audioOnly})
   });
   const data=await r.json();if(!r.ok)throw new Error(data.detail||"无法创建下载任务");
   setTasks(prev=>prev.map(x=>x.id===id?data:x));setTask(data);
  }catch(e){setTaskError(e instanceof Error?e.message:"下载任务失败")}
  finally{setDownloadBusy(null)}
 };
 const copy=async()=>{await navigator.clipboard?.writeText(url);setCopied(true);setTimeout(()=>setCopied(false),1200)};
 return <div className="site">
  <div className="announcement"><span>NEW</span> 新版在线工具平台正在持续更新 <Link href="/transcribe">了解更多 <ArrowUpRight size={13}/></Link><button onClick={(e)=>{(e.currentTarget.parentElement as HTMLElement).style.display="none"}}>×</button></div>
  <header className="header wrap">
   <Link className="brand" href="/"><span className="brand-mark">拾</span><span>拾流<span className="brand-sub">媒体工具</span></span></Link>
   <nav className={mobile?"nav open":"nav"}>
    <Link className={active==="home"?"nav-active":""} href="/">全网提取</Link>
    <div className="nav-drop"><span>音视频工具 <ChevronDown size={14}/></span><div className="dropdown">{tools.slice(1,9).map(t=><Link href={t.href} key={t.href}>{t.name}</Link>)}</div></div>
    <Link href="/image">AI 图片工具</Link><Link href="/video">AI 视频工具</Link><Link href="/app">客户端</Link>
   </nav>
   <div className="header-actions"><Link className="api-link" href="/developer">API 文档</Link><Link className="api-link" href="/account">个人中心</Link><button className="support">联系客服</button><Link className="login" href="/login">登录 / 注册</Link></div>
   <button className="mobile-menu" onClick={()=>setMobile(!mobile)}>{mobile?<X/>:<Menu/>}</button>
  </header>
  <main>
   {active==="home"?<>
    <section className="hero wrap">
     <div className="eyebrow"><span className="pulse"/> 在线媒体工具箱 · 简单高效</div>
     <h1>全网视频 / 图集提取</h1>
     <p className="hero-desc">支持从众多公开网站提取视频、图片和音乐<br/>粘贴分享链接，即可开始处理</p>
     <div className="extract-card">
      <div className="tabs"><span className="tab-on"><Download size={16}/> 全网视频 / 图集提取</span><Link href="/playlist-downloader"><ListVideo size={16}/> 主页批量提取</Link><Link href="/bulk-downloader"><Layers size={16}/> 多链接提取</Link></div>
      <div className="input-row"><input value={url} onChange={e=>{setUrl(e.target.value);setResult(false)}} onKeyDown={e=>e.key==="Enter"&&submit()} placeholder="粘贴视频 / 图集分享链接，例如 https://..." /><button className="paste" onClick={async()=>{try{setUrl(await navigator.clipboard.readText())}catch{}}}>粘贴</button><button className="primary" disabled={busy} onClick={submit}>{busy?"提交中…":"单个链接提取"} <ArrowUpRight size={16}/></button></div>
      <div className="hint"><span><ShieldCheck size={14}/> 无需安装软件</span><span><Zap size={14}/> 快速识别链接</span><span><Globe2 size={14}/> 多平台适配</span></div>
      {result&&<TaskResults tasks={tasks} error={taskError} maxHeight={maxHeight} setMaxHeight={setMaxHeight} downloadBusy={downloadBusy} onDownload={requestDownload}/>}
     </div>
     <div className="quick-links">{tools.slice(1,5).map(t=><Link href={t.href} key={t.href}>{t.name}<ArrowUpRight size={13}/></Link>)}</div>
    </section>
    <section className="section wrap">
     <div className="section-head"><div><div className="kicker">FEATURES</div><h2>不止于提取，更是完整的媒体工具箱</h2><p>常用功能集中在一个地方，处理流程简单直观</p></div></div>
     <div className="tool-grid">{tools.slice(1).map((t,i)=><Link href={t.href} className="tool-card" key={t.href}><div className="tool-icon"><t.icon size={21}/></div><div className="tool-title">{t.name}{i===0&&<em>热门</em>}</div><p>{t.desc}</p><ArrowUpRight className="card-arrow" size={17}/></Link>)}</div>
    </section>
    <section className="client-band"><div className="wrap client-inner"><div><div className="kicker">DESKTOP APP</div><h2>安装客户端，畅享高效批量处理</h2><p>为批量下载、资源管理和音视频处理提供更完整的桌面体验。</p><Link className="outline-btn" href="/app">了解客户端 <ArrowUpRight size={15}/></Link></div><div className="desktop-visual"><div className="window-top"><i/><i/><i/></div><div className="window-body"><div className="mock-sidebar"/><div className="mock-content"><div/><div/><div/><div/></div></div></div></div></section>
    <section className="section wrap"><div className="section-head"><div><div className="kicker">SUPPORTED PLATFORMS</div><h2>覆盖常见内容平台</h2><p>逐步扩展平台适配器，具体支持情况以实际解析能力为准</p></div></div><div className="platform-grid">{platforms.map((p,i)=><div className="platform" key={p}><span className={"platform-dot dot-"+(i%6)}>{p.slice(0,1)}</span>{p}</div>)}</div></section>
    <section className="section faq-section"><div className="wrap faq-wrap"><div><div className="kicker">FAQ</div><h2>常见问题</h2><p>关于链接提取和工具使用的常见疑问</p></div><div className="faq-list">{faqs.map(([q,a],i)=><div className="faq-item" key={q}><button onClick={()=>setFaq(faq===i?null:i)}>{q}<span>{faq===i?"−":"+"}</span></button>{faq===i&&<p>{a}</p>}</div>)}</div></div></section>
   </>:<ToolPage title={toolTitle||selected?.name||"在线工具"} desc={selected?.desc||"在线媒体处理工具"} active={active} url={url} setUrl={setUrl} submit={submit} result={result} tasks={tasks} taskError={taskError} maxHeight={maxHeight} setMaxHeight={setMaxHeight} downloadBusy={downloadBusy} onDownload={requestDownload}/>}
  </main>
  <footer className="footer"><div className="wrap footer-top"><div className="brand footer-brand"><span className="brand-mark">拾</span><span>拾流<span className="brand-sub">媒体工具</span></span></div><p>让媒体资源处理更简单</p><div className="footer-cols"><div><b>工具</b>{tools.slice(0,6).map(t=><Link href={t.href} key={t.href}>{t.name}</Link>)}</div><div><b>更多工具</b><Link href="/batch-edit">批量剪辑</Link><Link href="/batch-media-converter">格式转换</Link><Link href="/video-to-audio">视频转音频</Link><Link href="/teleprompter">在线提词器</Link></div><div><b>支持</b><Link href="/help">帮助中心</Link><Link href="/developer">开发者文档</Link><Link href="/privacy">隐私政策</Link><Link href="/terms">服务条款</Link></div></div></div><div className="wrap copyright">© 2026 拾流 · 独立开发的演示项目 <span>请仅处理你有权访问和保存的内容</span></div></footer>
 </div>
}
function TaskResults({tasks,error,maxHeight,setMaxHeight,downloadBusy,onDownload}:{tasks:any[],error:string,maxHeight:string,setMaxHeight:(s:string)=>void,downloadBusy:string|null,onDownload:(id:string,audioOnly?:boolean)=>void}) {
 if(error)return <div className="demo-result"><b>操作失败</b><span>{error}</span></div>;
 if(!tasks.length)return <div className="demo-result"><b>任务已提交</b><span>正在等待任务信息…</span></div>;
 return <div className="task-results">
  <div className="quality-row"><label>目标清晰度 <select value={maxHeight} onChange={e=>setMaxHeight(e.target.value)}><option value="480">480P</option><option value="720">720P</option><option value="1080">1080P</option><option value="1440">2K</option><option value="2160">4K</option><option value="4320">8K</option></select></label><span>{tasks.length} 个任务</span></div>
  {tasks.map((t:any)=><div className="task-card" key={t.id}>
   {t.result?.thumbnail?<img src={t.result.thumbnail} alt="媒体封面"/>:<div className="task-placeholder"><Video size={24}/></div>}
   <div className="task-main"><b>{t.result?.title||"媒体解析任务"}</b><small>{t.result?.uploader||t.platform||"等待解析"} {t.result?.duration?`· ${Math.floor(t.result.duration/60)}:${String(t.result.duration%60).padStart(2,"0")}`:""}</small>
    <div className="task-status">{t.status==="succeeded"?"解析完成":t.status==="failed"?"解析失败":t.status==="processing"?"正在解析":"等待处理"}{t.error?`：${t.error}`:""}</div>
    {t.status==="succeeded"&&<div className="task-actions">
     {t.download_status==="succeeded"?<a className="download-ready" href={`/api/v1/tasks/${t.id}/file`}>下载文件</a>:<><button className="primary" disabled={downloadBusy===t.id||t.download_status==="processing"||t.download_status==="queued"} onClick={()=>onDownload(t.id,false)}>{downloadBusy===t.id||t.download_status==="processing"||t.download_status==="queued"?"准备中…":"下载视频"}</button><button className="secondary-action" disabled={downloadBusy===t.id} onClick={()=>onDownload(t.id,true)}>仅提取音频</button></>}
     {t.download_error&&<small className="error-text">{t.download_error}</small>}
    </div>}
   </div>
  </div>)}
 </div>
}
function ToolPage({title,desc,active,url,setUrl,submit,result,tasks,taskError,maxHeight,setMaxHeight,downloadBusy,onDownload}:{title:string,desc:string,active:string,url:string,setUrl:(s:string)=>void,submit:()=>void,result:boolean,tasks:any[],taskError:string,maxHeight:string,setMaxHeight:(s:string)=>void,downloadBusy:string|null,onDownload:(id:string,audioOnly?:boolean)=>void}) {
 const isBulk=active.includes("bulk"),isList=active.includes("playlist");
 return <section className="tool-page wrap"><div className="breadcrumb"><Link href="/">首页</Link> / {title}</div><div className="tool-hero"><div className="eyebrow"><span className="pulse"/> 在线工具</div><h1>{title}</h1><p>{desc}</p><div className="extract-card tool-input"><div className="input-row">{isBulk?<textarea value={url} onChange={e=>setUrl(e.target.value)} placeholder="每行粘贴一条链接，支持批量提交"/>:<input value={url} onChange={e=>setUrl(e.target.value)} placeholder={isList?"粘贴作者主页、频道或播放列表链接":"粘贴网页地址或媒体页面链接"}/>}<button className="primary" onClick={submit}>开始提取 <ArrowUpRight size={16}/></button></div><div className="hint"><span><ShieldCheck size={14}/> 仅处理可访问资源</span><span><Zap size={14}/> 异步任务架构</span></div>{result&&<TaskResults tasks={tasks} error={taskError} maxHeight={maxHeight} setMaxHeight={setMaxHeight} downloadBusy={downloadBusy} onDownload={onDownload}/ >}</div><div className="tool-info-grid"><div><h3>使用说明</h3><ol><li>复制公开内容页面或媒体资源链接</li><li>粘贴到上方输入框</li><li>等待解析服务返回可用资源</li></ol></div><div><h3>功能说明</h3><p>{isBulk?"支持多条链接批量提交与任务状态管理。":isList?"支持主页、频道、播放列表等集合型链接的分页任务。":"识别可访问的媒体资源并展示格式、时长和下载选项。"}</p></div></div><Link className="back-link" href="/">← 返回首页</Link></div></section>
}

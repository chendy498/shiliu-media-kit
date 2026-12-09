import { Site } from "../../components/Site";
const pages:Record<string,string>={
 "playlist-downloader":"主页批量提取","bulk-downloader":"多链接提取",
 "universal-media-downloader":"万能音视频嗅探","transcribe":"音视频文案提取",
 "batch-edit":"批量剪辑","batch-media-converter":"批量格式转换",
 "md5-hash-changer":"批量修改 MD5","video-to-audio":"视频转音频",
 "teleprompter":"在线提词器","image":"AI 图片工具","video":"AI 视频工具",
 "app":"客户端","developer":"开发者 API","help":"帮助中心",
 "privacy":"隐私政策","terms":"服务条款"
};
export function generateStaticParams(){return Object.keys(pages).map(slug=>({slug}))}
export default async function Page({params}:{params:Promise<{slug:string}>}) {
 const {slug}=await params;
 return <Site active={"/"+slug} toolTitle={pages[slug]||"在线工具"}/>;
}

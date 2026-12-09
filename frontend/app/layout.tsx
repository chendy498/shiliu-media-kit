import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "拾流 · 多平台媒体工具箱", description: "统一的媒体解析、下载与处理工作台" };
export default function RootLayout({children}:{children:React.ReactNode}) {
  return <html lang="zh-CN"><body>{children}</body></html>;
}

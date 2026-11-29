"use client";
import {useEffect,useState} from "react";
import {usePathname} from "next/navigation";
import Link from "next/link";
import Image from "next/image";
import {Search,Wifi,WifiOff,ChevronRight} from "lucide-react";
import Sidebar from "@/components/layout/Sidebar";
import Footer from "@/components/layout/Footer";
import {fetchApi} from "@/lib/api";
import {AuthUser,getUser} from "@/lib/auth";
const routes:Record<string,[string,string]>={"/dashboard":["Workspace","Plant overview"],"/stand-area":["Operations","Stand preparation"],"/operations":["Operations","Stand change"],"/runtime":["Operations","Mill runtime"],"/pm-schedule":["Operations","Maintenance activities"],"/inventory":["Reliability","Spares"],"/components":["Reliability","Component identities"],"/intelligence":["Reliability","Maintenance assistant"],"/investigation":["Reliability","Position investigation"],"/value":["Reliability","Maintenance value"],"/dependability":["Administration","Dependability"],"/feedback":["Support","Bugs and suggestions"],"/activity":["Records","Activity history"],"/reports":["Records","Reports"],"/login":["Account","Sign in"]};
export default function AppShell({children}:{children:React.ReactNode}){
 const pathname=usePathname(),[connection,setConnection]=useState("connecting"),[user,setUser]=useState<AuthUser|null>(null),[environment,setEnvironment]=useState(process.env.NEXT_PUBLIC_APP_ENV||"production");
 const [group,title]=routes[pathname.replace(/\/+$/, "") || "/"]||["Administration",pathname.split("/").filter(Boolean).join(" ").replaceAll("-"," ")||"Plant overview"];
 useEffect(()=>{
  let active=true;
  const sync=()=>setUser(getUser()),offline=()=>setConnection("offline"),state=(event:Event)=>setConnection((event as CustomEvent).detail);
  const reconnect=()=>{setConnection("connecting");fetchApi("/plant/environment").then(value=>{if(active){setEnvironment(value.name);setConnection("online");}}).catch(()=>{if(active)setConnection(navigator.onLine?"reconnecting":"offline");});};
  sync();if(!navigator.onLine)offline();else reconnect();
  window.addEventListener("offline",offline);window.addEventListener("online",reconnect);window.addEventListener("dsr-reconnect",reconnect);window.addEventListener("dsr-api-state",state);window.addEventListener("dsr-auth-change",sync);window.addEventListener("storage",sync);
  return()=>{active=false;window.removeEventListener("offline",offline);window.removeEventListener("online",reconnect);window.removeEventListener("dsr-reconnect",reconnect);window.removeEventListener("dsr-api-state",state);window.removeEventListener("dsr-auth-change",sync);window.removeEventListener("storage",sync);};
 },[]);

 return <div className="application-shell"><a className="skip-link" href="#workspace-content">Skip to workspace</a><Sidebar/><div className="shell-workspace"><header className="shell-topbar"><div><nav aria-label="Breadcrumb" className="shell-breadcrumb"><Link href="/dashboard">Cast House</Link><ChevronRight size={12}/><span>{group}</span></nav><h1>{title}</h1></div><form className="shell-search" action="/dashboard/"><Search size={16}/><input name="q" aria-label="Find an installed stand or position" placeholder="Find installed stand or position…"/></form><div className="shell-account"><span className={`connection-state ${connection}`} role="status">{connection==="online"?<Wifi size={14}/>:<WifiOff size={14}/>} {connection==="online"?"API connected":connection==="offline"?"Offline · saved views":connection==="reconnecting"?"API waking · retrying":"Connecting to API"}</span>{(connection==="reconnecting"||connection==="offline")&&<button className="text-xs text-sky-300 text-left" onClick={()=>window.dispatchEvent(new Event("dsr-reconnect"))}>Retry connection</button>}<span className="shell-role">{user?`${user.username} · ${user.role==="ADMIN"?"Admin":"Operator"}`:"Viewer"}</span></div><div className="shell-logos"><Image src="/vaaman.webp" alt="Vaaman Engineers" width={90} height={24}/><Image src="/vedanta.webp" alt="Vedanta" width={90} height={24}/></div></header>{environment==="staging"&&<div className="environment-banner" role="status">STAGING · Synthetic demonstration data · Read-only · Separate database</div>}<div id="workspace-content" className="shell-content" tabIndex={-1}>{children}</div><Footer/></div></div>;
}

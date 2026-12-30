import type {LiveSnapshot} from "../../types/live";
import type {SnapshotRow} from "../../lib/api";

export const CHECKS = [
 "Market structure and planned setup reviewed",
 "Economic calendar and firm news rules checked",
 "Entry, stop loss and take profit planned",
 "Position size and risk limits checked",
 "No revenge trading or impulsive entry",
] as const;
export function localDay(now:Date) {
 return [now.getFullYear(),String(now.getMonth()+1).padStart(2,"0"),String(now.getDate()).padStart(2,"0")].join("-");
}
export function matchingMt5(row:SnapshotRow|null,live:LiveSnapshot|null,backendError:string|null,now:number) {
 if(!row||!live||backendError||!live.connected||live.simulated||!live.account||!live.active_account)return false;
 const age=now-Date.parse(live.server_time);
 return live.active_account.id===row.account.id && live.active_account.login===live.account.login &&
 live.active_account.server.toLowerCase()===live.account.server.toLowerCase() && Number.isFinite(age)&&age>=-5000&&age<30000;
}
export function readingFresh(row:SnapshotRow|null,now:number) {
 if(!row?.live||row.status!=="live"||!row.last_live_at)return false;
 const age=now-Date.parse(row.last_live_at);
 return Number.isFinite(age)&&age>=-5000&&age<=(row.provider==="matchtrader"?180000:30000);
}
export const sessions=[
 {name:"Sydney",zone:"Australia/Sydney",from:8,to:17},
 {name:"Tokyo",zone:"Asia/Tokyo",from:9,to:18},
 {name:"London",zone:"Europe/London",from:8,to:17},
 {name:"New York",zone:"America/New_York",from:8,to:17}
] as const;
export function sessionClock(now:Date,s:typeof sessions[number]) {
 const p=new Intl.DateTimeFormat("en-US",{timeZone:s.zone,weekday:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).formatToParts(now);
 const get=(key:string)=>p.find(x=>x.type===key)?.value??"";
 const hour=Number(get("hour"));
 return {time:get("hour")+":"+get("minute"),open:!["Sat","Sun"].includes(get("weekday"))&&hour>=s.from&&hour<s.to};
}
export function remaining(limit:number|null|undefined,current:number|null|undefined) {
 return typeof limit==="number"&&Number.isFinite(limit)&&typeof current==="number"&&Number.isFinite(current)?Math.max(0,limit-current):null;
}

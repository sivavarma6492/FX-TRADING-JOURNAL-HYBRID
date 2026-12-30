import { createContext, useContext, useState, useEffect } from "react";
import {request} from "./api";

/** True when the app is opened from another device (a phone): read-only, no editing pages. */
export const RemoteContext = createContext(false);
export const useRemote = () => useContext(RemoteContext);

/** Who is signed in (only when the app login is turned on). */
export interface AuthInfo { enabled: boolean; username: string | null; signOut: () => void; refresh: () => void }
export const AuthContext = createContext<AuthInfo>({ enabled: false, username: null, signOut: () => undefined, refresh: () => undefined });
export const useAuth = () => useContext(AuthContext);

/** Hosted user may configure funded tracking through an authenticated, origin-checked API. */
export function useFundedRemote() {
  const remote=useRemote();
  const [hosted,setHosted]=useState(false);
  useEffect(()=>{if(remote)request<{hosted:boolean;can_manage:boolean}>("/api/matchtrader/mode").then(x=>setHosted(x.hosted&&x.can_manage)).catch(()=>{});},[remote]);
  return remote&&!hosted;
}

import { supabase, usernameToEmail, currentUser } from "./supabase-client.js?v=study-20261212";

const $ = id => document.getElementById(id);
const msg = (text, kind="") => {
  $("message").textContent = text;
  $("message").dataset.kind = kind;
};

// Only allow known local destinations, never arbitrary redirect URLs.
const requestedNext = new URLSearchParams(location.search).get("next") || "";
const destination = /^(?:tests|index)\.html(?:\?[^#]*)?$/.test(requestedNext) ? "./"+requestedNext : "./";
if(destination.startsWith("./tests.html")) $("subtitle").textContent="Sign in to open the Test Centre.";
async function redirectIfSignedIn(){
  try { if(await currentUser()) location.replace(destination); }
  catch(e) { msg(e.message || "Unable to check your sign-in. Please try again.","error"); }
}

function maskPassword(){
  $("password").type="password";
  $("showPassword").checked=false;
}
$("showPassword").addEventListener("change",()=>{
  $("password").type=$("showPassword").checked?"text":"password";
});
document.addEventListener("visibilitychange",()=>{if(document.hidden)maskPassword()});
window.addEventListener("pagehide",maskPassword);
async function signIn(){
  const username=$("loginName").value.trim();
  const password=$("password").value;
  if(!username || !password) throw new Error("Enter your login name and PIN / password.");
  const email=usernameToEmail(username);
  const { error }=await supabase.auth.signInWithPassword({email,password});
  if(error) throw error;
}

$("learnerSignIn").addEventListener("submit",async event=>{
  event.preventDefault();
  if($("signIn").disabled)return;
  try{
    $("signIn").disabled=true;
    maskPassword();
    msg("Signing in…");
    await signIn();
    location.replace(destination === "./" ? "./welcome.html?from=login" : destination);
  }catch(e){
    if(e.code==="invalid_credentials" || e.message==="Invalid login credentials"){
      msg("Check your login name and PIN or password, then try again.","error");
      $("password").focus();
      $("password").select();
    }else if(!navigator.onLine || e instanceof TypeError || e.name==="AuthRetryableFetchError"){
      msg("Unable to reach the sign-in service. Check your connection or open the offline lesson reader below.","error");
    }else msg(e.message || "Sign in failed.","error");
  }finally{
    $("signIn").disabled=false;
  }
});
$("signIn").disabled=false;

redirectIfSignedIn().finally(()=>window.SummitLoader?.ready());

if("serviceWorker" in navigator){navigator.serviceWorker.register("./sw.js").catch(()=>{});}


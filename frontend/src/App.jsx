import {useState,useEffect,useRef} from "react";
import "./App.css";

function App(){

const rounds=["HR","TECH","CODE"];

const [roundIndex,setRoundIndex]=useState(0);
const [question,setQuestion]=useState("Loading interview...");
const [answer,setAnswer]=useState("");
const [result,setResult]=useState(null);
const [time,setTime]=useState(60);
const [talk,setTalk]=useState(false);
const [confidence,setConfidence]=useState(50);
const [warning,setWarning]=useState(null);
const [fullscreen,setFullscreen]=useState(false);

/* ✅ FINAL STATES */
const [confidenceHistory,setConfidenceHistory]=useState([]);
const [finalResult,setFinalResult]=useState(null);

const recRef=useRef(null);
const videoRef=useRef(null);
const canvasRef=useRef(null);


// 🎤 SPEAK WITH ANIMATION
function speak(text){
const msg=new SpeechSynthesisUtterance(text);
speechSynthesis.cancel();
setTalk(true);
msg.onend=()=>setTalk(false);
speechSynthesis.speak(msg);
}


// 🧠 LOAD QUESTION
async function loadQuestion(){
try{
let round=rounds[roundIndex];
let r=await fetch(`http://127.0.0.1:5000/adaptive-question/${round}`);
let d=await r.json();

setQuestion(d.question);
setAnswer("");
setResult(null);
setFinalResult(null);   // reset final result each question
setTime(60);

speak(d.question);

}catch{
setQuestion("Backend not reachable");
}
}

useEffect(()=>{loadQuestion()},[roundIndex]);


// ⏱ TIMER
useEffect(()=>{
if(time<=0){ submit(); return;}
let t=setTimeout(()=>setTime(time-1),1000);
return ()=>clearTimeout(t);
},[time]);


// 🎙 VOICE INPUT
function startVoice(){

const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
if(!SR){alert("Speech not supported");return;}

const rec=new SR();
rec.continuous=true;

rec.onresult=e=>{
let txt=e.results[e.results.length-1][0].transcript;
setAnswer(prev=>prev+" "+txt);
};

rec.start();
recRef.current=rec;
}

function stopVoice(){
if(recRef.current) recRef.current.stop();
}


// 🧾 SUBMIT ANSWER
async function submit(){

stopVoice();

let r=await fetch("http://127.0.0.1:5000/evaluate",{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({answer})
});

let d=await r.json();

setResult(d);
setFinalResult(null);   // reset old final result

speak("Your score is "+d.score);
}


// ▶ NEXT ROUND
function nextRound(){
if(roundIndex<rounds.length-1)
setRoundIndex(roundIndex+1);
else alert("Interview Completed");
}


// 📷 CAMERA START
useEffect(()=>{
navigator.mediaDevices.getUserMedia({video:true})
.then(s=>videoRef.current.srcObject=s);
},[]);


// 📡 SEND FRAME → GET CONFIDENCE
useEffect(()=>{

const i=setInterval(async()=>{

if(!videoRef.current||!canvasRef.current)return;

let ctx=canvasRef.current.getContext("2d");
canvasRef.current.width=videoRef.current.videoWidth;
canvasRef.current.height=videoRef.current.videoHeight;
ctx.drawImage(videoRef.current,0,0);

let img=canvasRef.current.toDataURL("image/jpeg");

try{

let r=await fetch("http://127.0.0.1:5000/monitor",{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({image:img})
});

let d=await r.json();

let conf=d.confidence||50;

setConfidence(conf);

/* SAVE HISTORY */
setConfidenceHistory(prev=>[...prev,conf]);

setWarning(d.warning||null);

}catch{}

},2500);

return()=>clearInterval(i);

},[]);



/* 🏆 FINAL RECRUITER DECISION (SUPER SAFE VERSION) */
function showFinalDecision(){

// allow if typed answer OR API result exists
if(!answer.trim() && !result){
alert("Please submit answer first");
return;
}

// safe score fallback
let score = result?.score ?? Math.min(answer.split(" ").length*3,100);

let avgConf = confidenceHistory.length
? Math.round(confidenceHistory.reduce((a,b)=>a+b,0)/confidenceHistory.length)
: confidence;

let finalScore=Math.round((score+avgConf)/2);

let status=finalScore>=60?"SELECTED ✅":"REJECTED ❌";

setFinalResult({
status,
finalScore,
avgConf
});

}



// 🎬 UI
return(

<div className={`screen ${fullscreen?"fullscreen":""}`}>

{warning && <div className="overlay">{warning}</div>}

<div className={`avatar ${talk?"talk":""}`}>
<div className="eye"/>
<div className="eye"/>
<div className="mouth"/>
</div>

<h1>AI Interview Simulator</h1>

<h2>{rounds[roundIndex]} Round</h2>
<h3>{question}</h3>

<div className="timer">⏱ {time}</div>

{/* CONFIDENCE BAR */}
<div className="confBox">
<div className="confBar" style={{width:confidence+"%"}}/>
</div>
<p>Confidence {confidence}%</p>

<textarea
value={answer}
onChange={e=>setAnswer(e.target.value)}
placeholder="Speak or type your answer..."
/>

<div className="btns">

<button onClick={startVoice}>🎤 Speak</button>
<button onClick={submit}>Submit</button>
<button onClick={nextRound}>Next</button>
<button onClick={()=>setFullscreen(!fullscreen)}>🎬 Mode</button>

{/* FINAL RESULT BUTTON */}
<button onClick={showFinalDecision}>🏆 Final Result</button>

</div>

<video ref={videoRef} autoPlay muted className="cam"/>
<canvas ref={canvasRef} style={{display:"none"}}/>

{result &&
<div className="result">
<h2>Score {result.score}</h2>
<p>{result.feedback}</p>
<p>Fillers: {result.fillers}</p>
</div>
}

{/* FINAL DECISION BOX */}
{finalResult && (

<div className="finalBox">

<h1>{finalResult.status}</h1>

<p>Final Score: {finalResult.finalScore}</p>

<p>Avg Confidence: {finalResult.avgConf}%</p>

</div>

)}

</div>
);
}

export default App;
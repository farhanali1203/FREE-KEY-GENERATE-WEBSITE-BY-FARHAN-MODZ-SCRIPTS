from flask import Flask, request, jsonify
from flask_cors import CORS
import random
from datetime import datetime, timedelta, timezone

app = Flask(__name__)
CORS(app)

generated_keys = {}
current_active_key = None

def generate_free_key():
    random_numbers = ''.join([str(random.randint(0, 9)) for _ in range(10)])
    return f"FREE_{random_numbers}"

def get_current_time():
    return datetime.now(timezone.utc)

def cleanup_expired_keys():
    global current_active_key
    current_time = get_current_time()
    expired_keys = []
    for key, data in generated_keys.items():
        if current_time > data['expires_at']:
            expired_keys.append(key)
    for key in expired_keys:
        del generated_keys[key]
        if current_active_key == key:
            current_active_key = None

def has_active_key():
    if current_active_key and current_active_key in generated_keys:
        return get_current_time() <= generated_keys[current_active_key]['expires_at']
    return False

@app.route('/')
def index():
    return '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FREE Key Generator | Farhan Modz</title>
    <style>
        *{margin:0;padding:0;box-sizing:border-box}
        body{font-family:'Poppins',sans-serif;background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);min-height:100vh;display:flex;justify-content:center;align-items:center;padding:20px}
        .container{background:rgba(255,255,255,0.95);border-radius:20px;padding:40px;max-width:550px;width:100%;animation:fadeIn 0.5s}
        @keyframes fadeIn{from{opacity:0;transform:translateY(-20px)}to{opacity:1;transform:translateY(0)}}
        h1{text-align:center;margin-bottom:10px;background:linear-gradient(135deg,#667eea,#764ba2);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
        .subtitle{text-align:center;color:#666;margin-bottom:30px}
        .timer-section{background:linear-gradient(135deg,#ffecd2,#fcb69f);border-radius:15px;padding:15px;margin-bottom:20px;text-align:center}
        .timer-label{font-size:0.85em;color:#d63031;font-weight:bold;margin-bottom:5px}
        .timer-value{font-size:1.8em;font-weight:bold;color:#d63031;font-family:'Courier New',monospace}
        .key-display{background:linear-gradient(135deg,#667eea,#764ba2);border-radius:15px;padding:25px;margin-bottom:25px;text-align:center}
        .key-label{color:rgba(255,255,255,0.9);font-size:0.85em;text-transform:uppercase;letter-spacing:2px;margin-bottom:10px}
        .key-value{color:white;font-size:1.4em;font-weight:bold;font-family:'Courier New',monospace;word-break:break-all;background:rgba(0,0,0,0.2);padding:12px;border-radius:10px}
        .expiry-info{font-size:0.75em;color:rgba(255,255,255,0.8);margin-top:10px}
        .warning-text{color:#ff6b6b;font-size:0.8em;margin-top:5px}
        .btn{background:linear-gradient(135deg,#667eea,#764ba2);color:white;border:none;padding:14px 28px;font-size:1em;border-radius:50px;cursor:pointer;width:100%;font-weight:600;margin-bottom:12px;transition:transform 0.2s}
        .btn:hover{transform:translateY(-2px);box-shadow:0 5px 15px rgba(0,0,0,0.3)}
        .btn:disabled{opacity:0.6;cursor:not-allowed}
        .copy-btn{background:linear-gradient(135deg,#4facfe,#00f2fe)}
        .message{padding:12px;border-radius:10px;margin-top:15px;display:none;animation:slideIn 0.3s}
        @keyframes slideIn{from{opacity:0;transform:translateY(-10px)}to{opacity:1;transform:translateY(0)}}
        .message.success{background:#d4edda;color:#155724}
        .message.error{background:#f8d7da;color:#721c24}
        .message.warning{background:#fff3cd;color:#856404}
        .loading{display:inline-block;width:20px;height:20px;border:3px solid rgba(255,255,255,0.3);border-radius:50%;border-top-color:white;animation:spin 0.6s linear infinite;margin-right:8px}
        @keyframes spin{to{transform:rotate(360deg)}}
        .footer{text-align:center;margin-top:25px;padding-top:20px;border-top:1px solid #e0e0e0;color:#666;font-size:0.85em}
        .stats{background:#f8f9fa;padding:12px;border-radius:10px;margin-top:20px;text-align:center}
        .key-counter{font-weight:bold;color:#764ba2;font-size:1.2em}
        .info-box{background:#e3f2fd;border-left:4px solid #2196f3;padding:12px;margin-bottom:20px;border-radius:8px;font-size:0.85em}
        @media(max-width:600px){.container{padding:25px}.key-value{font-size:1em}h1{font-size:1.8em}.timer-value{font-size:1.4em}}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔑 FREE Key Generator</h1>
        <div class="subtitle">Generate your unique license key (Valid for 1 Hour)</div>
        <div class="info-box">
            📋 <strong>How it works:</strong><br>
            • Only <strong>ONE active key</strong> allowed at a time<br>
            • Each key is valid for <strong>1 hour</strong><br>
            • Wait for key to expire before generating a new one<br>
            • Press <strong>Ctrl+G</strong> for quick generation
        </div>
        <div class="timer-section" id="timerSection" style="display:none">
            <div class="timer-label">⏰ Key Expires In</div>
            <div class="timer-value" id="countdownTimer">--:--:--</div>
        </div>
        <div class="key-display">
            <div class="key-label">YOUR GENERATED KEY</div>
            <div class="key-value" id="generatedKey">✨ Click Generate Key ✨</div>
            <div class="expiry-info" id="expiryInfo"></div>
            <div class="warning-text" id="warningText"></div>
        </div>
        <button class="btn" id="generateBtn" onclick="generateKey()">✨ Generate New Key</button>
        <button class="btn copy-btn" id="copyBtn" onclick="copyToClipboard()" style="display:none">📋 Copy Key to Clipboard</button>
        <div class="stats" id="stats" style="display:none">🎯 Total Keys Generated: <span id="keyCount" class="key-counter">0</span></div>
        <div id="message" class="message"></div>
        <div class="footer">Copyright © 2026 By Farhan Modz<br>Made By Farhan Modz</div>
    </div>
    <script>
        let currentKey='',keyCount=0,countdownInterval=null,currentExpiryTime=null,canGenerateNewKey=true;
        async function generateKey(){
            const generateBtn=document.getElementById('generateBtn'),copyBtn=document.getElementById('copyBtn');
            if(!canGenerateNewKey){showMessage('⚠️ Please wait! Current key must expire before generating a new one.','warning');return}
            generateBtn.innerHTML='<span class="loading"></span> Generating...';generateBtn.disabled=true;
            try{
                const response=await fetch('/api/generate-key',{method:'GET',headers:{'Content-Type':'application/json'}});
                if(!response.ok){const errorData=await response.json();throw new Error(errorData.error||`HTTP error! status:${response.status}`);}
                const data=await response.json();
                if(data.success){
                    currentKey=data.key;currentExpiryTime=new Date(data.expires_at);
                    document.getElementById('generatedKey').innerHTML=currentKey;
                    document.getElementById('expiryInfo').innerHTML=`⏰ Valid until: ${new Date(data.expires_at).toLocaleTimeString()}`;
                    document.getElementById('warningText').innerHTML='⚠️ Cannot generate new key until this one expires!';
                    copyBtn.style.display='block';canGenerateNewKey=false;generateBtn.disabled=true;generateBtn.style.opacity='0.6';
                    startCountdown(currentExpiryTime);document.getElementById('timerSection').style.display='block';
                    keyCount++;document.getElementById('keyCount').textContent=keyCount;document.getElementById('stats').style.display='block';
                    showMessage('✅ '+data.message,'success');
                    localStorage.setItem('currentKey',currentKey);localStorage.setItem('keyExpiry',currentExpiryTime.toISOString());localStorage.setItem('canGenerate','false');
                }
            }catch(error){console.error('Error:',error);showMessage('❌ '+error.message,'error');generateBtn.innerHTML='✨ Generate New Key';generateBtn.disabled=false;}
        }
        function startCountdown(expiryTime){
            if(countdownInterval)clearInterval(countdownInterval);
            function updateCountdown(){
                const now=new Date(),timeLeft=expiryTime-now;
                if(timeLeft<=0){
                    clearInterval(countdownInterval);
                    document.getElementById('countdownTimer').innerHTML='00:00:00';
                    document.getElementById('generatedKey').innerHTML='✅ Ready for New Key ✅';
                    document.getElementById('expiryInfo').innerHTML='✨ Key expired! You can generate a new key now.';
                    document.getElementById('warningText').innerHTML='';document.getElementById('copyBtn').style.display='none';
                    canGenerateNewKey=true;const generateBtn=document.getElementById('generateBtn');generateBtn.disabled=false;generateBtn.style.opacity='1';
                    showMessage('✅ Key expired! You can now generate a new key.','success');
                    localStorage.removeItem('currentKey');localStorage.removeItem('keyExpiry');localStorage.removeItem('canGenerate');
                    setTimeout(()=>{document.getElementById('timerSection').style.display='none';},3000);
                }else{
                    const hours=Math.floor(timeLeft/(1000*60*60));
                    const minutes=Math.floor((timeLeft%(3600000))/60000);
                    const seconds=Math.floor((timeLeft%60000)/1000);
                    const formattedTime=`${hours.toString().padStart(2,'0')}:${minutes.toString().padStart(2,'0')}:${seconds.toString().padStart(2,'0')}`;
                    document.getElementById('countdownTimer').innerHTML=formattedTime;
                    if(timeLeft<300000){document.getElementById('countdownTimer').style.color='#e74c3c';}
                    else if(timeLeft<1800000){document.getElementById('countdownTimer').style.color='#f39c12';}
                    else{document.getElementById('countdownTimer').style.color='#d63031';}
                }
            }
            updateCountdown();countdownInterval=setInterval(updateCountdown,1000);
        }
        async function copyToClipboard(){
            if(!currentKey){showMessage('⚠️ No key to copy!','error');return;}
            if(currentExpiryTime&&new Date()>currentExpiryTime){showMessage('⚠️ This key has expired!','warning');return;}
            try{await navigator.clipboard.writeText(currentKey);showMessage('✅ Key copied to clipboard!','success');
                const copyBtn=document.getElementById('copyBtn'),originalText=copyBtn.innerHTML;copyBtn.innerHTML='✓ Copied!';
                setTimeout(()=>{copyBtn.innerHTML=originalText;},2000);
            }catch(err){const textArea=document.createElement('textarea');textArea.value=currentKey;document.body.appendChild(textArea);textArea.select();document.execCommand('copy');document.body.removeChild(textArea);showMessage('✅ Key copied to clipboard!','success');}
        }
        function showMessage(text,type){const messageDiv=document.getElementById('message');messageDiv.textContent=text;messageDiv.className=`message ${type}`;messageDiv.style.display='block';setTimeout(()=>{messageDiv.style.display='none';},4000);}
        async function checkCurrentKey(){
            try{const response=await fetch('/api/active-key');const data=await response.json();
                if(data.has_active_key&&data.key){
                    currentKey=data.key;currentExpiryTime=new Date(data.expires_at);
                    document.getElementById('generatedKey').innerHTML=currentKey;
                    document.getElementById('expiryInfo').innerHTML=`⏰ Valid until: ${new Date(data.expires_at).toLocaleTimeString()}`;
                    document.getElementById('warningText').innerHTML='⚠️ Cannot generate new key until this one expires!';
                    document.getElementById('copyBtn').style.display='block';document.getElementById('timerSection').style.display='block';
                    canGenerateNewKey=false;const generateBtn=document.getElementById('generateBtn');generateBtn.disabled=true;generateBtn.style.opacity='0.6';
                    keyCount=data.total_generated||1;document.getElementById('keyCount').textContent=keyCount;document.getElementById('stats').style.display='block';
                    startCountdown(currentExpiryTime);
                }else{canGenerateNewKey=true;}
            }catch(error){console.error('Error:',error);canGenerateNewKey=true;}
        }
        window.addEventListener('load',()=>{checkCurrentKey();});
        document.addEventListener('keydown',(e)=>{if((e.ctrlKey||e.metaKey)&&e.key==='g'){e.preventDefault();canGenerateNewKey?generateKey():showMessage('⚠️ Wait for current key to expire!','warning');}});
    </script>
</body>
</html>
    '''

@app.route('/api/generate-key')
def generate_key():
    cleanup_expired_keys()
    if has_active_key():
        return jsonify({'success': False, 'error': 'Active key exists! Wait for it to expire.'}), 403
    key = generate_free_key()
    expires_at = get_current_time() + timedelta(hours=1)
    global current_active_key
    generated_keys[key] = {'generated_at': get_current_time().isoformat(), 'expires_at': expires_at}
    current_active_key = key
    return jsonify({'success': True, 'key': key, 'expires_at': expires_at.isoformat(), 'message': 'Key generated successfully! Valid for 1 hour.'})

@app.route('/api/active-key')
def get_active_key():
    cleanup_expired_keys()
    if has_active_key():
        data = generated_keys[current_active_key]
        return jsonify({'has_active_key': True, 'key': current_active_key, 'expires_at': data['expires_at'].isoformat(), 'total_generated': len(generated_keys)})
    return jsonify({'has_active_key': False, 'total_generated': len(generated_keys)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000)
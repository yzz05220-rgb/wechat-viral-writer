import os
import json
import time
import datetime
import hashlib
import hmac
import requests
from dotenv import load_dotenv

load_dotenv()

ACCESS_KEY = os.getenv("VOLC_ACCESS_KEY")
SECRET_KEY = os.getenv("VOLC_SECRET_KEY")
HOST = "visual.volcengineapi.com"
REQ_KEY = "jimeng_t2i_v40"
REGION = "cn-north-1"
SERVICE = "cv"

def sign(key, msg):
    return hmac.new(key, msg.encode('utf-8'), hashlib.sha256).digest()

def get_signature_key(key, dateStamp, regionName, serviceName):
    kDate = sign(key.encode('utf-8'), dateStamp)
    kRegion = sign(kDate, regionName)
    kService = sign(kRegion, serviceName)
    kSigning = sign(kService, "request")
    return kSigning

def make_request(action, body_json):
    t = datetime.datetime.utcnow()
    amz_date = t.strftime('%Y%m%dT%H%M%SZ')
    date_stamp = t.strftime('%Y%m%d')
    
    body_str = json.dumps(body_json)
    path = "/"
    query = f"Action={action}&Version=2022-08-31"
    
    body_hash = hashlib.sha256(body_str.encode('utf-8')).hexdigest()
    canonical_headers = f"content-type:application/json\nhost:{HOST}\nx-date:{amz_date}\n"
    signed_headers = "content-type;host;x-date"
    canonical_request = f"POST\n{path}\n{query}\n{canonical_headers}\n{signed_headers}\n{body_hash}"
    credential_scope = f"{date_stamp}/{REGION}/{SERVICE}/request"
    string_to_sign = f"HMAC-SHA256\n{amz_date}\n{credential_scope}\n{hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()}"
    signing_key = get_signature_key(SECRET_KEY, date_stamp, REGION, SERVICE)
    signature = hmac.new(signing_key, string_to_sign.encode('utf-8'), hashlib.sha256).hexdigest()
    
    headers = {
        'Content-Type': 'application/json',
        'X-Date': amz_date,
        'Authorization': f"HMAC-SHA256 Credential={ACCESS_KEY}/{credential_scope}, SignedHeaders={signed_headers}, Signature={signature}",
        'Host': HOST
    }
    
    print(f"📡 Request: {action}")
    try:
        resp = requests.post(f"https://{HOST}?{query}", headers=headers, data=body_str, timeout=30)
        return resp.json()
    except Exception as e:
        print(f"❌ Network Error: {e}")
        return None

# Test Logic
prompt = "A cute cat"
print(f"🧪 Testing prompt: {prompt}")

# Submit
payload = {
    "req_key": REQ_KEY,
    "prompt": prompt,
    "req_json": json.dumps({"return_url": True})
}
res = make_request("CVSync2AsyncSubmitTask", payload)
print(f"Submit Response: {res}")

if res and res.get("code") == 10000:
    task_id = res["data"]["task_id"]
    print(f"Task ID: {task_id}")
    
    # Poll
    for i in range(10):
        time.sleep(3)
        poll_res = make_request("CVSync2AsyncGetResult", {"req_key": REQ_KEY, "task_id": task_id})
        print(f"Poll {i}: {poll_res}")
        
        status = poll_res.get("data", {}).get("status")
        if status == "done":
            urls = poll_res["data"]["image_urls"]
            print(f"✅ URLs: {urls}")
            break
else:
    print("❌ Submit failed")

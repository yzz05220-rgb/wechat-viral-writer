"""
即梦 AI 图片生成脚本（备用方案）

⚠️ 注意：此脚本仅作为备用方案使用
推荐优先使用 Antigravity 内置的图片生成工具（自动调用，无需配置）

仅在以下情况考虑使用此脚本：
1. 内置图片生成工具不可用
2. 需要特定的即梦 AI 风格
3. 批量生成大量图片

使用前需要配置：
- 在项目根目录创建 .env 文件
- 设置 VOLC_ACCESS_KEY 和 VOLC_SECRET_KEY
"""

import os
import json
import time
import datetime
import hashlib
import hmac
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# 配置
ACCESS_KEY = os.getenv("VOLC_ACCESS_KEY")
SECRET_KEY = os.getenv("VOLC_SECRET_KEY")
REGION = "cn-north-1"
SERVICE = "cv"
HOST = "visual.volcengineapi.com"
REQ_KEY = "jimeng_t2i_v40"

# ----------------- 签名算法实现 -----------------
def sign(key, msg):
    return hmac.new(key, msg.encode('utf-8'), hashlib.sha256).digest()

def get_signature_key(key, dateStamp, regionName, serviceName):
    kDate = sign(key.encode('utf-8'), dateStamp)
    kRegion = sign(kDate, regionName)
    kService = sign(kRegion, serviceName)
    kSigning = sign(kService, "request")
    return kSigning

def make_request(action, body_json):
    if not ACCESS_KEY or not SECRET_KEY:
        raise ValueError("❌ 缺少 API Key，请在 .env 中配置 VOLC_ACCESS_KEY 和 VOLC_SECRET_KEY")

    # 1. 准备请求基础信息
    method = "POST"
    path = "/"
    query = f"Action={action}&Version=2022-08-31"
    
    # 时间戳
    t = datetime.datetime.utcnow()
    amz_date = t.strftime('%Y%m%dT%H%M%SZ')
    date_stamp = t.strftime('%Y%m%d')

    # Body 处理
    body_str = json.dumps(body_json)
    body_hash = hashlib.sha256(body_str.encode('utf-8')).hexdigest()

    # 2. 构造 Canonical Request
    canonical_headers = f"content-type:application/json\nhost:{HOST}\nx-date:{amz_date}\n"
    signed_headers = "content-type;host;x-date"
    canonical_request = f"{method}\n{path}\n{query}\n{canonical_headers}\n{signed_headers}\n{body_hash}"

    # 3. 构造 String to Sign
    algorithm = "HMAC-SHA256"
    credential_scope = f"{date_stamp}/{REGION}/{SERVICE}/request"
    string_to_sign = f"{algorithm}\n{amz_date}\n{credential_scope}\n{hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()}"

    # 4. 计算签名
    signing_key = get_signature_key(SECRET_KEY, date_stamp, REGION, SERVICE)
    signature = hmac.new(signing_key, string_to_sign.encode('utf-8'), hashlib.sha256).hexdigest()

    # 5. 构造 Header
    authorization_header = f"{algorithm} Credential={ACCESS_KEY}/{credential_scope}, SignedHeaders={signed_headers}, Signature={signature}"
    
    headers = {
        'Content-Type': 'application/json',
        'X-Date': amz_date,
        'Authorization': authorization_header,
        'Host': HOST
    }

    url = f"https://{HOST}?{query}"
    
    # 6. 发送请求
    resp = requests.post(url, headers=headers, data=body_str, timeout=30)
    return resp.json()

# ----------------- 业务逻辑 -----------------

def submit_task(prompt):
    print(f"🚀 提交任务: {prompt[:30]}...")
    payload = {
        "req_key": REQ_KEY,
        "prompt": prompt,
        "image_urls": [],
        "scale": 3.5, # 调整相关度
        "size": 2048 * 2048, # 2K
        "width": 2560, # 16:9
        "height": 1440,
        "req_json": json.dumps({"return_url": True, "logo_info": {"add_logo": False}})
    }
    
    res = make_request("CVSync2AsyncSubmitTask", payload)
    
    if res.get("code") == 10000:
        task_id = res["data"]["task_id"]
        print(f"✅ 任务已提交 (ID: {task_id})")
        return task_id
    else:
        print(f"❌ 提交失败: {res}")
        return None

import base64

def poll_result(task_id, max_retries=60):
    print("⏳ 等待生成中...", end="", flush=True)
    for _ in range(max_retries):
        payload = {
            "req_key": REQ_KEY,
            "task_id": task_id,
             # 确保请求返回 URL，但也准备接收 base64
            "req_json": json.dumps({"return_url": True, "logo_info": {"add_logo": False}})
        }
        res = make_request("CVSync2AsyncGetResult", payload)
        
        data = res.get("data", {})
        status = data.get("status")
        
        if status == "done":
            print("\n✅ 生成完成！")
            
            # 优先检查 URL
            if data.get("image_urls") and len(data["image_urls"]) > 0:
                print("🔗 获取到 Image URLs")
                return {"type": "url", "data": data["image_urls"]}
                
            # 检查 Base64
            if data.get("binary_data_base64") and len(data["binary_data_base64"]) > 0:
                print("📦 获取到 Base64 Data")
                return {"type": "base64", "data": data["binary_data_base64"]}
                
            print(f"\n⚠️ 任务完成但无图片数据: {data}")
            return None
            
        elif status in ["not_found", "expired"]:
            print(f"\n❌ 任务无效: {status}")
            return None
        elif status in ["failed", "error"]:
             print(f"\n❌ 任务失败: {res}")
             return None
        
        print(".", end="", flush=True)
        time.sleep(2)
        
    print("\n❌ 轮询超时")
    return None

def save_image(result_data, save_path):
    try:
        if result_data["type"] == "url":
            url = result_data["data"][0]
            content = requests.get(url).content
            with open(save_path, "wb") as f:
                f.write(content)
        elif result_data["type"] == "base64":
            b64_str = result_data["data"][0]
            img_data = base64.b64decode(b64_str)
            with open(save_path, "wb") as f:
                f.write(img_data)
                
        print(f"💾 已保存: {save_path}")
        return True
    except Exception as e:
        print(f"❌ 保存失败: {e}")
        return False

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Call Jimeng AI to generate images")
    parser.add_argument("--input", "-i", type=str, help="Path to input JSON file containing prompts")
    parser.add_argument("--output-dir", "-o", type=str, help="Directory to save generated images")
    args = parser.parse_args()

    # 获取脚本所在目录的父目录 (即 skill 根目录)
    skill_root = Path(__file__).resolve().parent.parent
    
    if args.input:
        input_file = Path(args.input)
    else:
        input_file = skill_root / "inputs/image_prompts.json"
        
    if args.output_dir:
        output_dir = Path(args.output_dir)
    else:
        output_dir = skill_root / "outputs/images"
    
    if not input_file.exists():
        print(f"⚠️ 未找到提示词文件: {input_file}")
        print("💡 请使用 --input 指定正确的 JSON 文件路径")
        return

    # Check keys
    if not ACCESS_KEY or not SECRET_KEY:
        print("❌ 错误: 未在 .env 中设置 VOLC_ACCESS_KEY 或 VOLC_SECRET_KEY")
        return

    with open(input_file, "r", encoding="utf-8") as f:
        prompts = json.load(f)

    output_dir.mkdir(parents=True, exist_ok=True)
    results = []

    print(f"📂 输入文件: {input_file}")
    print(f"📂 输出目录: {output_dir}")

    for i, item in enumerate(prompts):
        prompt = item.get("prompt")
        task_id = submit_task(prompt)
        
        if task_id:
            result_data = poll_result(task_id)
            if result_data:
                filename = f"jimeng_{int(time.time())}_{i}.png"
                save_path = output_dir / filename
                
                if save_image(result_data, save_path):
                    results.append({
                        "type": item.get("type"),
                        "position_hint": item.get("position_hint"),
                        "local_path": f"images/{filename}" # 相对 HTML 的路径
                    })

    # 输出结果映射文件 (保存在输出目录的上级，即项目目录)
    # 例如：outputs/task_xx/02b_image_map.json
    map_file = output_dir.parent / "02b_image_map.json"
    
    print(f"Writing map file to: {map_file}")
    with open(map_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()

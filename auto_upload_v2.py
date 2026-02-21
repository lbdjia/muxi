import os
import time
import re
import shutil
import sys
from datetime import datetime
from openmind_hub import upload_folder, create_repo

# ================= 配置区域 =================
# 监控的目标目录
WATCH_DIR = "./workdir/vl_1119/20260220235423"

# 【新增】日志文件路径
# 根据描述，它在 WATCH_DIR 下的 logs 文件夹内
LOG_FILE_SOURCE = os.path.join(WATCH_DIR, "logs/rank0.log")

# ⚠️ 你的 OpenMind Token
User_Token = "4268eda7d922ee433204c300f33174c2ef93474f"

# 目标仓库的基础名称
REPO_BASE_ID = "muxilibo"

# 版本标签
VERSION_TAG = "libo_third_try"

# 步数范围
MIN_STEP = 200
MAX_STEP = 1200

# 检查间隔 (20分钟)
CHECK_INTERVAL = 20 * 60 

# 上传成功后是否删除本地文件？
DELETE_AFTER_UPLOAD = False 
# ===========================================

def log(msg):
    """打印带时间戳的日志"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}")

def get_step_from_folder(folder_name):
    """从 hf-1200 这种名字中提取数字 1200"""
    match = re.match(r"hf-(\d+)", folder_name)
    if match:
        return int(match.group(1))
    return None

def countdown(seconds):
    """显示倒计时"""
    total_mins = int(seconds // 60)
    for remaining_min in range(total_mins, 0, -1):
        sys.stdout.write(f"\r⏳ 下次检查倒计时: 还有 {remaining_min} 分钟...   ")
        sys.stdout.flush()
        time.sleep(60)
    sys.stdout.write("\r" + " " * 40 + "\r")
    sys.stdout.flush()

def main():
    uploaded_steps = set()

    log(f"🚀 开始监控目录: {WATCH_DIR}")
    log(f"📋 当前实验版本标签: [{VERSION_TAG}]")
    log(f"🎯 目标步数范围: {MIN_STEP} - {MAX_STEP}")
    log(f"📝 待同步日志路径: {LOG_FILE_SOURCE}")

    while True:
        try:
            if not os.path.exists(WATCH_DIR):
                log(f"警告: 目录 {WATCH_DIR} 不存在，等待下一次检查...")
            else:
                items = os.listdir(WATCH_DIR)
                
                for item in items:
                    full_path = os.path.join(WATCH_DIR, item)
                    
                    if not os.path.isdir(full_path) or item == "logs":
                        continue

                    step = get_step_from_folder(item)
                    
                    if step is not None and MIN_STEP <= step <= MAX_STEP:
                        if step in uploaded_steps:
                            continue 

                        # 构造远程仓库的名字
                        remote_repo_name = f"{VERSION_TAG}-{item}" if VERSION_TAG else item
                        repo_id = f"{REPO_BASE_ID}/{remote_repo_name}"

                        log(f"🔍 发现模型: {item} (步数: {step})")

                        try:
                            # --- 【新增逻辑】复制日志文件 ---
                            if os.path.exists(LOG_FILE_SOURCE):
                                log(f"📄 正在同步日志文件到: {item}/")
                                # 使用 copy2 可以保留元数据（如时间戳）
                                shutil.copy2(LOG_FILE_SOURCE, os.path.join(full_path, "rank0.log"))
                            else:
                                log(f"⚠️ 未找到日志文件 {LOG_FILE_SOURCE}，将跳过日志直接上传模型。")
                            # ------------------------------

                            # 1. 创建仓库
                            create_repo(
                                repo_id=repo_id,
                                token=User_Token,
                                private=True,
                                exist_ok=True,
                                license="apache-2.0"
                            )
                            
                            # 2. 上传文件夹
                            log(f"☁️ 正在上传到魔乐社区: {repo_id}")
                            upload_folder(
                                token=User_Token,
                                folder_path=full_path,
                                repo_id=repo_id,
                            )
                            
                            log(f"✅ 上传成功: {remote_repo_name}")
                            uploaded_steps.add(step)

                            if DELETE_AFTER_UPLOAD:
                                log(f"正在删除本地文件: {full_path}")
                                shutil.rmtree(full_path) 
                                log(f"🗑️ 已删除本地文件: {item}")

                        except Exception as e:
                            log(f"❌ 处理 {item} 时发生错误: {str(e)}")

        except Exception as e:
            log(f"主循环发生未知错误: {str(e)}")

        log(f"本轮检查结束，进入休眠...")
        countdown(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
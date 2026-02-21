cd /tmp/code
# 安装 git
apt update && apt install -y git
apt install tmux -y
git clone https://github.com/InternLM/xtuner.git
cd xtuner
git checkout 4990d05c5a5416fbfd51fee9e6cf502c66947099
pip install -e . -i https://pypi.mirrors.ustc.edu.cn/simple/
pip install modelscope -i https://pypi.mirrors.ustc.edu.cn/simple/

#上传所需包
python3.10 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install openmind_hub[all]
pip install "openmind[pt]" --extra-index-url https://download.pytorch.org/whl/cpu
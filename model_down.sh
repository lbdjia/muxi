modelscope download --model OpenGVLab/InternVL3_5-1B-HF --local_dir /tmp/code/model/InternVL3_5-1B-HF
modelscope download --dataset JimmyMa99/VLM-formula-recognition-dataset_intern_camp --local_dir  /tmp/code/dataset/VLM-formula-recognition-dataset_intern_camp

cd xtuner
git checkout 4990d05c5a5416fbfd51fee9e6cf502c66947099 
cd /tmp/code
git clone https://gh.llkk.cc/https://github.com/fak111/VLM-formula-recognition-dataset.git
cd VLM-formula-recognition-dataset
python fix.py #将数据集改造成 xtuner 格式
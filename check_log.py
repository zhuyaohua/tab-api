import re

# 读取日志文件
log_file = "d:\\WorkSpace\\Python\\智能文本\\logs\\FasAPIStarter_other_2026-03-20.log"
with open(log_file, "r", encoding="utf-8") as f:
    logs = f.read()

# 查找所有包含multipart/form-data的日志记录
pattern = r'(2026-03-20 \d+:\d+:\d+\.\d+.*?multipart/form-data.*?)(?=2026-03-20|$)'
matches = re.findall(pattern, logs, re.DOTALL)

# 输出所有匹配的记录
for match in matches[-5:]:
    print(match)
    print("=" * 50)

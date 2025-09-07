import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime

# 1. 初始化 Flask 应用
app = Flask(__name__)

# 2. 配置 CORS，允许来自任何源的请求，这对于本地文件打开的HTML至关重要
CORS(app)

# 3. 定义存储历史记录文件的根目录
DATA_DIR = "D:\Desktop\history-backend-py"
# 在服务器启动时确保这个目录存在
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
    print(f"已创建数据存储目录: {DATA_DIR}")

def get_user_filepath(phone_number):
    """
    根据电话号码生成一个安全的文件路径。
    文件名是电话号码，后缀是 .txt。
    """
    # 安全性检查：确保电话号码只包含数字和字母，防止恶意路径输入
    if not phone_number or not phone_number.isalnum():
        return None
    return os.path.join(DATA_DIR, f"{phone_number}.txt")

@app.route('/login', methods=['POST'])
def login():
    """
    处理用户登录。查找或创建用户的 .txt 文件，并返回其全部内容。
    """
    data = request.get_json()
    phone_number = data.get('phoneNumber')

    if not phone_number:
        return jsonify({"error": "未提供电话号码"}), 400

    filepath = get_user_filepath(phone_number)
    if not filepath:
        return jsonify({"error": "无效的电话号码格式"}), 400

    print(f"收到登录请求，用户: {phone_number}，查找文件: {filepath}")

    # 如果对应的 .txt 文件不存在，则创建一个
    if not os.path.exists(filepath):
        print(f"文件不存在，为用户 {phone_number} 创建新文件。")
        # 写入一个初始标记
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"--- 用户 {phone_number} 的历史记录 ---\n\n")
    
    # 读取文件的全部内容并返回
    with open(filepath, 'r', encoding='utf-8') as f:
        history_content = f.read()
    
    # 将文件内容包装在 JSON 中返回给前端
    return jsonify({"history": history_content})

@app.route('/add_history', methods=['POST'])
def add_history():
    """
    向指定用户的 .txt 文件中追加一条新的历史记录。
    """
    data = request.get_json()
    phone_number = data.get('phoneNumber')
    entry_text = data.get('entryText') # 前端将格式化好的文本发送过来

    if not phone_number or not entry_text:
        return jsonify({"error": "缺少电话号码或记录内容"}), 400

    filepath = get_user_filepath(phone_number)
    if not filepath or not os.path.exists(filepath):
        return jsonify({"error": "找不到用户文件，请重新登录"}), 404

    print(f"为用户 {phone_number} 添加新记录。")

    # 使用追加模式 ('a') 在文件末尾添加新内容
    with open(filepath, 'a', encoding='utf-8') as f:
        f.write(entry_text + "\n" + "="*50 + "\n\n") # 用等号作为清晰的分割线

    return jsonify({"success": True})

# 4. 启动服务器的主入口
if __name__ == '__main__':
    print("服务器正在启动...")
    # host='0.0.0.0' 表示监听所有可用的网络接口
    # port=8000 是监听的端口号
    # debug=True 使得修改代码后服务器会自动重启，方便开发
    app.run(host='0.0.0.0', port=8000, debug=True)


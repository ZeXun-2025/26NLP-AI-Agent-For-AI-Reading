#!/usr/bin/env python3
"""
AI Agent For AI Reading - 一键启动脚本
=========================================
用户只需运行此文件即可自动完成所有环境配置和项目启动。

使用方式：
    python run.py
    或双击 run.py（Windows）

工作流程：
    1. 检测 Python 和 Node.js 环境
    2. 自动安装 Python 后端依赖
    3. 自动安装前端依赖并构建
    4. 启动 FastAPI 后端服务，托管静态前端页面
    5. 服务启动成功自动打开浏览器
    6. 按 Ctrl+C 优雅退出
"""

import os
import sys
import subprocess
import time
import webbrowser
import json
import socket
import struct

# 加载 .env 文件
_env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
if os.path.exists(_env_path):
    try:
        # 手动解析 .env，避免依赖 python-dotenv
        with open(_env_path, encoding="utf-8") as _f:
            for _line in _f:
                _line = _line.strip()
                if not _line or _line.startswith("#") or "=" not in _line:
                    continue
                _k, _v = _line.split("=", 1)
                _k, _v = _k.strip(), _v.strip().strip("\"'").strip("'")
                os.environ.setdefault(_k, _v)
        _key = os.getenv("DEEPSEEK_API_KEY", "")
        if _key:
            print(f"\033[92m✓ 已加载 API Key: {_key[:4]}...{_key[-4:] if len(_key) > 8 else ''}\033[0m")
    except Exception:
        pass  # .env 加载失败不影响启动

# ============================================================
# 配置常量
# ============================================================
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(PROJECT_ROOT, "backend")
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")
REQUIREMENTS_FILE = os.path.join(BACKEND_DIR, "requirements.txt")
STATIC_DIR = os.path.join(BACKEND_DIR, "app", "static")
HOST = "0.0.0.0"          # 服务端绑定地址（允许其他设备访问）
ACCESS_HOST = "127.0.0.1"  # 本机访问地址（用于浏览器和等待检测）
PORT = 8000
URL = f"http://{ACCESS_HOST}:{PORT}"  # 本机访问用 127.0.0.1

# 颜色输出
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


def print_step(step: int, total: int, message: str):
    print(f"\n{CYAN}{'='*60}{RESET}")
    print(f"{BOLD}[{step}/{total}] {message}{RESET}")
    print(f"{CYAN}{'='*60}{RESET}")


def print_success(message: str):
    print(f"{GREEN}✓ {message}{RESET}")


def print_warning(message: str):
    print(f"{YELLOW}⚠ {message}{RESET}")


def print_error(message: str):
    print(f"{RED}✗ {message}{RESET}")


def check_python_version() -> bool:
    """检查 Python 版本 >= 3.10"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print_error(f"需要 Python >= 3.10，当前版本: {sys.version}")
        print("请从 https://www.python.org/downloads/ 下载最新版本")
        return False
    print_success(f"Python 版本检测通过: {sys.version.split()[0]}")
    return True


def check_nodejs() -> bool:
    """检查 Node.js 是否安装"""
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print_success(f"Node.js 检测通过: {result.stdout.strip()}")
            return True
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    print_error("未检测到 Node.js，请从 https://nodejs.org/ 下载安装")
    return False


def check_npm() -> bool:
    """检查 npm 是否可用"""
    try:
        result = subprocess.run(
            ["npm", "--version"], capture_output=True, text=True, timeout=10,
            shell=True, encoding='utf-8', errors='ignore'
        )
        if result.returncode == 0:
            print_success(f"npm 检测通过: {result.stdout.strip()}")
            return True
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    print_error("未检测到 npm")
    return False


def install_python_deps() -> bool:
    """安装 Python 后端依赖"""
    if not os.path.exists(REQUIREMENTS_FILE):
        print_warning(f"未找到 {REQUIREMENTS_FILE}，跳过")
        return True

    print("正在安装 Python 依赖...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", REQUIREMENTS_FILE],
            capture_output=True, text=True, timeout=300
        )
        if result.returncode == 0:
            print_success("Python 依赖安装完成")
            return True
        else:
            # 显示具体错误
            err = result.stderr[-500:] if result.stderr else ""
            print_warning(f"pip install 输出: {err}")
            # 尝试逐条安装
            return install_python_deps_one_by_one()
    except Exception as e:
        print_warning(f"pip install 异常: {e}")
        return install_python_deps_one_by_one()


def install_python_deps_one_by_one() -> bool:
    """逐条安装 Python 依赖"""
    print("逐条安装 Python 依赖...")
    with open(REQUIREMENTS_FILE, "r", encoding="utf-8") as f:
        packages = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    success_count = 0
    for pkg in packages:
        try:
            r = subprocess.run(
                [sys.executable, "-m", "pip", "install", pkg],
                capture_output=True, text=True, timeout=120
            )
            if r.returncode == 0:
                success_count += 1
        except Exception:
            pass

    if success_count == len(packages):
        print_success("所有 Python 依赖安装完成")
    else:
        print_warning(f"已安装 {success_count}/{len(packages)} 个依赖")
    return success_count > 0


def install_frontend_deps() -> bool:
    """安装前端依赖"""
    node_modules_dir = os.path.join(FRONTEND_DIR, "node_modules")
    if not os.path.exists(os.path.join(FRONTEND_DIR, "package.json")):
        return False
    if os.path.exists(node_modules_dir):
        print_success("前端依赖已存在，跳过安装")
        return True

    print("正在安装前端依赖 (npm install)...")
    try:
        result = subprocess.run(
            ["npm", "install"], cwd=FRONTEND_DIR,
            capture_output=True, text=True, timeout=300,
            shell=True, encoding='utf-8', errors='ignore'
        )
        if result.returncode == 0:
            print_success("前端依赖安装完成")
            return True
        else:
            print_warning(f"npm install 警告: {result.stderr[-200:]}")
            return False
    except subprocess.TimeoutExpired:
        print_error("前端依赖安装超时")
        return False


def build_frontend() -> bool:
    """构建前端"""
    if not os.path.exists(os.path.join(FRONTEND_DIR, "package.json")):
        return False

    print("正在构建前端 (npm run build)...")
    try:
        result = subprocess.run(
            ["npm", "run", "build"], cwd=FRONTEND_DIR,
            capture_output=True, text=True, timeout=300,
            shell=True, encoding='utf-8', errors='ignore'
        )
        if result.returncode == 0:
            print_success("前端构建完成")
            return True
        else:
            err = result.stderr[:500] if result.stderr else ""
            print_warning(f"npm run build 警告: {err}")
            if os.path.exists(os.path.join(STATIC_DIR, "index.html")):
                print_success("构建产物已存在")
                return True
            return False
    except subprocess.TimeoutExpired:
        print_error("前端构建超时")
        return False


def create_fallback_index():
    """创建回退首页"""
    html = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AI Agent For AI Reading</title>
  <style>
    * { margin:0; padding:0; box-sizing:border-box; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: linear-gradient(135deg, #f0f4ff, #e8f0fe);
      min-height: 100vh; display: flex; align-items: center; justify-content: center;
    }
    .card {
      background: white; border-radius: 20px; padding: 48px; max-width: 560px; width: 90%;
      text-align: center; box-shadow: 0 20px 60px rgba(0,0,0,0.1);
    }
    .emoji { font-size: 64px; margin-bottom: 16px; }
    h1 { font-size: 28px; color: #1e293b; margin-bottom: 8px; }
    p { color: #64748b; line-height: 1.6; margin-bottom: 8px; }
    .status { display: inline-flex; align-items: center; gap: 8px; margin-top: 24px;
      padding: 12px 24px; background: #ecfdf5; border-radius: 12px; color: #059669; font-weight: 600; }
    .dot { width: 8px; height: 8px; background: #10b981; border-radius: 50%; animation: pulse 2s infinite; }
    @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.4} }
    .links { margin-top: 24px; font-size: 14px; }
    .links a { color: #3b82f6; text-decoration: none; margin: 0 8px; }
    .links a:hover { text-decoration: underline; }
    .info { margin-top: 20px; font-size: 12px; color: #94a3b8; }
  </style>
</head>
<body>
  <div class="card">
    <div class="emoji">🤖</div>
    <h1>AI Agent For AI Reading</h1>
    <p>后端服务已启动！</p>
    <p style="font-size:14px;color:#94a3b8;">构建前端后可获得更好体验</p>
    <div class="status"><span class="dot"></span> API 服务运行中</div>
    <div class="links">
      <a href="/docs">📚 API 文档</a>
      <a href="/api/health">💓 健康检查</a>
    </div>
    <div class="info">FastAPI + React + Tailwind CSS</div>
  </div>
</body>
</html>"""
    os.makedirs(STATIC_DIR, exist_ok=True)
    with open(os.path.join(STATIC_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print_success("已创建回退首页")


def free_port(port: int):
    """尝试释放指定端口（杀掉占用进程）"""
    try:
        if sys.platform == "win32":
            # Windows: 用 netstat 找到占用端口的 PID 并杀掉
            result = subprocess.run(
                f'netstat -ano | findstr ":{port}" | findstr LISTENING',
                capture_output=True, text=True, timeout=5, shell=True
            )
            for line in result.stdout.strip().split("\n"):
                parts = line.strip().split()
                if len(parts) >= 5:
                    pid = parts[-1]
                    if pid.isdigit():
                        subprocess.run(f"taskkill /F /PID {pid} 2>nul", shell=True, timeout=3)
                        print_success(f"已释放端口 {port} (PID {pid})")
        else:
            # Linux/macOS
            result = subprocess.run(
                f"lsof -ti:{port} 2>/dev/null",
                capture_output=True, text=True, timeout=5, shell=True
            )
            if result.stdout.strip():
                pid = result.stdout.strip()
                subprocess.run(f"kill -9 {pid} 2>/dev/null", shell=True, timeout=3)
                print_success(f"已释放端口 {port} (PID {pid})")
    except Exception:
        pass  # 释放失败不影响后续


def is_port_in_use(port: int) -> bool:
    """检查端口是否被占用"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(('127.0.0.1', port)) == 0
    except Exception:
        return False


def wait_for_server(url: str = None, timeout: int = 30) -> bool:
    """等待服务器就绪"""
    import urllib.request
    import urllib.error

    url = url or URL  # 默认使用全局 URL
    print(f"\n等待服务器启动 (超时 {timeout} 秒)...")
    start = time.time()
    while time.time() - start < timeout:
        try:
            resp = urllib.request.urlopen(f"{url}/api/health", timeout=2)
            if resp.status == 200:
                data = json.loads(resp.read().decode())
                print_success(f"服务器已就绪！LLM 模式: {data.get('llm_mode', 'unknown')}")
                return True
        except Exception:
            pass
        elapsed = int(time.time() - start)
        print(f"\r  等待中... {elapsed}s", end="", flush=True)
        time.sleep(1)
    print()
    return False


def print_banner():
    """打印启动横幅"""
    print(f"""
{CYAN}{'='*60}{RESET}
{BOLD}{CYAN}  AI Agent For AI Reading{RESET}
{CYAN}  智能体学术论文阅读助手{RESET}
{CYAN}{'='*60}{RESET}

{GREEN}  🚀 系统启动中...{RESET}

参考论文（EMNLP 2025）：
  {YELLOW}• MA-RAG{RESET}    Multi-Agent RAG for Academic Literature
  {YELLOW}• DocAgent{RESET}   Interactive Document Reading
  {YELLOW}• GraphAgent{RESET}  Graph-based Multi-Agent Planning

智能体：
  {CYAN}🔍 Query Agent{RESET}      → 论文检索与意图分解
  {CYAN}📖 Reading Agent{RESET}    → 深度阅读与交叉验证
  {CYAN}📊 Summary Agent{RESET}    → 摘要生成与对比分析
  {CYAN}🧠 Orchestrator{RESET}     → 任务调度与状态监控

{CYAN}{'='*60}{RESET}
""")


def main():
    """主流程"""
    total_steps = 7
    print_banner()

    # ----------------------------------------------------------
    # Step 1: 检查 Python 版本
    # ----------------------------------------------------------
    print_step(1, total_steps, "检查 Python 环境")
    if not check_python_version():
        input("\n按 Enter 键退出...")
        sys.exit(1)

    # ----------------------------------------------------------
    # Step 2: 检查 Node.js 和 npm
    # ----------------------------------------------------------
    print_step(2, total_steps, "检查 Node.js 环境")
    node_ok = check_nodejs()
    npm_ok = check_npm() if node_ok else False
    frontend_available = node_ok and npm_ok

    # ----------------------------------------------------------
    # Step 3: 安装 Python 依赖
    # ----------------------------------------------------------
    print_step(3, total_steps, "安装 Python 依赖")
    deps_ok = install_python_deps()
    if not deps_ok:
        print_warning("部分 Python 依赖可能缺失，尝试继续...")

    # ----------------------------------------------------------
    # Step 4: 安装前端依赖
    # ----------------------------------------------------------
    if frontend_available:
        print_step(4, total_steps, "安装前端依赖")
        frontend_deps_ok = install_frontend_deps()
        if frontend_deps_ok:
            # ----------------------------------------------------------
            # Step 5: 构建前端
            # ----------------------------------------------------------
            print_step(5, total_steps, "构建前端")
            build_frontend()
        else:
            print_warning("前端依赖安装失败，跳过构建")
    else:
        print_step(4, total_steps, "安装前端依赖（跳过 - Node.js 未就绪）")

    # ----------------------------------------------------------
    # 确保静态目录包含 index.html
    # ----------------------------------------------------------
    os.makedirs(STATIC_DIR, exist_ok=True)
    if not os.path.exists(os.path.join(STATIC_DIR, "index.html")):
        create_fallback_index()

    # ----------------------------------------------------------
    # Step 6: 启动后端（直接在当前进程运行 uvicorn）
    # ----------------------------------------------------------
    print_step(6, total_steps, "启动后端服务")

    # 先预检查模块导入
    sys.path.insert(0, PROJECT_ROOT)
    try:
        # 验证关键模块是否可导入
        import backend.app.main  # noqa: F401
        # 验证 LLM 服务能初始化（但不阻塞）
        from backend.app.services.llm_service import get_llm_service
        llm = get_llm_service()
        mode = llm.mode
        print_success(f"后端模块验证通过 (LLM 模式: {mode})")
    except Exception as e:
        print_error(f"后端模块导入失败: {e}")
        print(f"\n{YELLOW}请尝试手动安装依赖后重试:{RESET}")
        print(f"  cd {PROJECT_ROOT}")
        print(f"  pip install -r {REQUIREMENTS_FILE}")
        input("\n按 Enter 键退出...")
        sys.exit(1)

    # ----------------------------------------------------------
    # Step 7: 在后台启动 uvicorn，然后打开浏览器
    # ----------------------------------------------------------
    print_step(7, total_steps, "启动服务器并打开浏览器")

    # 检查端口占用，如被占用则自动尝试其他端口
    import uvicorn
    import threading

    port = PORT
    if is_port_in_use(port):
        print_warning(f"端口 {port} 已被占用，尝试释放...")
        free_port(port)
        time.sleep(1)

    # 如果释放后端口还被占（系统僵尸状态），找可用端口
    actual_port = port
    if is_port_in_use(port):
        for try_port in range(PORT + 1, PORT + 20):
            if not is_port_in_use(try_port):
                actual_port = try_port
                print_warning(f"端口 {port} 不可用，自动切换至端口 {actual_port}")
                break
        else:
            print_warning(f"端口 {port}~{PORT+19} 均被占用，仍尝试 {port}")

    actual_url = f"http://{ACCESS_HOST}:{actual_port}"

    # 在单独的线程中启动 uvicorn
    server_thread = threading.Thread(
        target=uvicorn.run,
        args=(),
        kwargs={
            "app": "backend.app.main:app",
            "host": HOST,
            "port": actual_port,
            "log_level": "info",
            "reload": False,
        },
        daemon=True,
    )
    server_thread.start()

    # 等待服务器就绪
    if wait_for_server(actual_url, timeout=30):
        open_browser(actual_url)
        print(f"\n{GREEN}{'='*60}{RESET}")
        print(f"{GREEN}{BOLD}  ✅ 启动成功！{RESET}")
        print(f"{GREEN}  访问地址: {BOLD}{actual_url}{RESET}")
        print(f"{GREEN}  API 文档: {BOLD}{actual_url}/docs{RESET}")
        print(f"{GREEN}{'='*60}{RESET}")
    else:
        print_warning(f"服务器未及时响应，请手动访问: {actual_url}")

    print(f"\n  {YELLOW}按 Ctrl+C 停止服务{RESET}\n")

    # 保持主线程存活
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print(f"\n{YELLOW}正在优雅退出...{RESET}")
        print(f"{GREEN}服务已停止。再见！👋{RESET}")


def open_browser(url: str):
    try:
        webbrowser.open(url)
        print_success("浏览器已打开")
    except Exception:
        print_warning(f"请手动访问: {url}")


if __name__ == "__main__":
    main()

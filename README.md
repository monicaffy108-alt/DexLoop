# DexLoop Studio v0.3

独立网页产品原型 / 无真实电机控制。

## 运行
直接双击 index.html 即可运行离线模拟界面（浏览器本地存储行为可能因文件模式而异）。推荐在目录内执行 `python server.py`，访问 http://127.0.0.1:8765 。无需 Node 或 Python 第三方包。

## 演示
选择 Precision Pinch / 中尺寸 / 接触不足 / Adaptive Agent，点击 Run episode。观察第一次失败、第二次策略改变与模拟通过；Reset 后同任务同物体复用历史技能。切换 Fixed baseline、Repeat baseline 或持续接触失败查看失败记录。滑落、遮挡要求人工确认复位；不属于全自主恢复。可单步、导出 JSON 和 CSV，技能和实验记录保存在浏览器 localStorage。

## GPT
在服务端环境设置 OPENAI_API_KEY，可选 OPENAI_MODEL（默认 gpt-6.2-astra；需账号有对应模型权限）。macOS/Linux: `export OPENAI_API_KEY='your-key'`；PowerShell: `$env:OPENAI_API_KEY='your-key'`。再运行 `python server.py`。工作台选 GPT API planner 并注入接触故障，失败后实际调用 Responses API 的 select_profile 工具；失败时中止，不伪装为模型成功。API 单独计费。不要把 key 写进 HTML 或提交到 Git。

## ArUco
`python -m pip install -r requirements.txt`，`python vision_probe.py --marker` 生成 ID 0 标记，打印贴在方块上，保留白边。`python vision_probe.py --camera 0` 检测标记并输出图像二维中心、图像角度，q 退出。浏览器摄像头预览独立，不向模拟 Verifier 提供数据；运行探测时关闭浏览器摄像头以避免设备占用。

## 边界
场景、接触、保持时间、关节状态和任务成功条件均是离散模拟，非物理仿真。GPT 只选择白名单模拟策略。真实 L20、触觉流、ROS2、MuJoCo、人类示范均未连接。模拟急停不能替代硬件急停。不得把实验统计用于真实机器人性能声明。后续需校准真实传感器、关节映射、安全限制与物理验证器，并明确人工复位与自主恢复的区别。

# 运行与验收手册

## 本地验证
要求 Python 3.11+、FFmpeg（含 drawtext/libx264）、中文字体（真实中文内容）。
- python -m unittest discover -s tests -v
- python zimeiti.py demo
- python zimeiti.py status
- 查看 data/jobs/<id>/video.mp4、cover.jpg、draft.json、source.json。
- demo 不消耗模型 API、无网络依赖、不可发布；示例素材是技术解释卡片而非成熟成片。

## 真实生产
复制 config.example.json 为 config.json，配置 github_query / rss_urls / x_query（按需）、OpenAI-compatible base_url 和 model、中文 font；在环境变量配置 LLM_API_KEY、可选 GITHUB_TOKEN、X_BEARER_TOKEN。所有凭据仅保存在运行环境。
python zimeiti.py run 每轮最多生产 max_jobs_per_run 个新选题；配置 scheduler/cron 可定时运行，单实例运行；当前 RSS 仅支持 RSS item 格式，GitHub 基于仓库描述、X 基于官方 API 返回，不代表完整热点或完成事实核查。LLM 输出需要人工核验，AI 标签必须在平台端按要求设置。
可选 TTS bridge：配置固定命令数组，接收 narration.txt 和 voice.wav 两个路径。当前为固定时长卡片，长配音需进一步分镜对齐。

## 抖音发布
官方规范 2026-12-02 生效。只从官方渠道获取安装包。尚未核实官方 CLI 实际二进制命令，绝不把第三方同名 CLI 当作官方。
在授权环境实现 publisher bridge；命令固定由运营者配置，传参为 video.mp4、draft.json、job_id。bridge 必须验证账号、权限、AI 标识、合规、回执，stdout 仅输出 JSON {"status":"submitted","platform_id":"真实ID"}；submitted 不等于审核通过。未收到明确回执时停止，去创作者中心核对，不自动重试。不得通过非官方协议、绕过风控、群发评论/私信。
审核具体稿件和素材后 python zimeiti.py approve ID；显式配置 live_publish=true 与 publisher_command 后 python zimeiti.py publish ID。每日尝试数默认 1，UTC 日期。首次实发由用户授权确认。自动发布尚未启用。

## 指标与归档
metrics_command 接收 platform_id，返回官方来源指标 JSON；python zimeiti.py metrics ID。未配置或数据不可用不造数。completion_rate 取 0..1。当前只是采集存储，尚未实现指标驱动选题学习。
rclone 配置到 Google Drive 项目成品目录，设置 drive_remote 后 python zimeiti.py archive ID；原始证据、成品、回执和指标归档，不同步数据库及密钥。
Notion 作为控制台，运行期自动同步待开发；当前通过项目台账追踪验收。

## 上线条件
官方 CLI 安装、账号登录、授权范围核对、配置明确的发布/指标 bridge、单条测试作品审核结果核对、撤权和停止机制测试、中文 TTS 与分镜效果验收、真实素材与引用核验。发布结果未知的任务人工核对，不重放；generating/failed 的任务尚无自动恢复，需运维检查后处理。所有账号、选题及收益策略以实际运营要求为准。

## 周期运行（v0.1.1）
python autopilot.py --demo 是隔离的无网络演示；真实周期 python autopilot.py 自动生成候选并处理已批准任务、采集指标、归档。配置 auto_publish_approved=true 才消费已批准队列；仍需 live_publish 和授权 bridge。Linux/macOS 通过 flock 防止周期重叠；cron 示例：0 9,18 * * * cd /path/to/zimeiti && /path/to/python autopilot.py。日限额仍由 UTC 日计算。真实反馈只用每个已发布作品的最后一条观测，播放量至少100且有完播率，至少3个作品才对同来源增加小幅权重；不是因果或收益预测。Notion 同步仅在配置明确的现有段落块 ID 与 NOTION_TOKEN 后启用，替换指定段落为本轮摘要，不能写整个页面。Drive 仍需授权。错误记录在 data/cycle.json，周期退出非零。内容批准与事实核验仍由人工负责，待真实上线验收后再扩展低风险自动审核。

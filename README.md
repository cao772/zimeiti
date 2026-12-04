# Zimeiti | AI 自媒体运营系统 v0.1

Python 3.11+、SQLite、FFmpeg。本项目是原创内容自动化引擎，默认不向社交平台发送任何内容。

## Quick start
    python zimeiti.py demo
    python zimeiti.py status
    python -m unittest discover -s tests -v

真实采集：复制 config.example.json 为 config.json，配置关键词、模型和环境变量，执行 python zimeiti.py run。成品保存在 data/jobs/，审批后方可调用经实测的授权发布适配器。详见 docs/RUNBOOK.md。

不使用浏览器绕过平台频控或身份验证，不刷量、不批量营销、不搬运。仅采集授权公开信息和自身账号数据；遵循 AI 内容标识、版权、平台规则。公开仓库不含账号凭据、私人素材、运行记录。

参考： [抖音 CLI 官方说明](https://lf3-cdn-tos.draftstatic.com/obj/ies-hotsoon-draft/microapp/86028a46-aa98-44d8-96eb-7b6add11cbe9.html)、[MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo)、[Postiz](https://github.com/gitroomhq/postiz-app)。独立实现，未复制第三方项目代码。

## 自动运行周期（Linux/macOS）
    python autopilot.py --demo
    python autopilot.py

真实周期可通过 cron 定时触发；默认仍不发布。已批准队列可在授权配置后自动消费；真实指标达到门槛后对选题来源进行小幅加权。

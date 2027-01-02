<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero.svg" />
  <img alt="Hi there, I'm f62t6gz9mr" src="./assets/hero.svg" width="100%" />
</picture>

<p align="left">
  <a href="https://github.com/f62t6gz9mr"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-f62t6gz9mr-dbeafe?style=flat&logo=github&logoColor=1e3a8a&labelColor=eff6ff" /></a>
  <a href="https://github.com/f62t6gz9mr/muse-tp2"><img alt="muse-tp2" src="https://img.shields.io/badge/muse--tp2-CUDA%20%C2%B7%20TP%3D2-dbeafe?style=flat&logo=nvidia&logoColor=1e3a8a&labelColor=eff6ff" /></a>
  <a href="https://github.com/f62t6gz9mr/cosyvoice3-coreml-ane"><img alt="cosyvoice3-coreml-ane" src="https://img.shields.io/badge/cosyvoice3--ane-CoreML%20%C2%B7%20ANE-dbeafe?style=flat&logo=apple&logoColor=1e3a8a&labelColor=eff6ff" /></a>
  <a href="https://github.com/f62t6gz9mr/py-llm-relay"><img alt="py-llm-relay" src="https://img.shields.io/badge/py--llm--relay-LLM%20Gateway-dbeafe?style=flat&logo=python&logoColor=1e3a8a&labelColor=eff6ff" /></a>
  <a href="https://github.com/f62t6gz9mr/gemini-ax-t3"><img alt="gemini-ax-t3" src="https://img.shields.io/badge/gemini--ax--t3-Swift%20%C2%B7%20MCP-dbeafe?style=flat&logo=swift&logoColor=1e3a8a&labelColor=eff6ff" /></a>
  <a href="https://github.com/f62t6gz9mr/abb-virtual-lab"><img alt="abb-virtual-lab" src="https://img.shields.io/badge/abb--virtual--lab-Three.js%20%C2%B7%20TS-dbeafe?style=flat&logo=typescript&logoColor=1e3a8a&labelColor=eff6ff" /></a>
</p>

### Currently building

**[muse-tp2](https://github.com/f62t6gz9mr/muse-tp2)** — 面向双 RTX 2080 Ti 22G（SM75 / NVLink）的 Zero-NCCL True TP=2 + DFlash2 CUDA 推理引擎与 OpenAI 兼容服务。

支持 `Muse-Glimmer-1.5-30B`（Q4_K_XL）262K 上下文、原生 SM75 Tensor-Core FlashAttention（17 KiB 共享内存）、PCIe 8 槽会话 KV 银行与约 10 秒热启动。

### AI Infrastructure

- **[muse-tp2](https://github.com/f62t6gz9mr/muse-tp2)** — 双 RTX 2080 Ti 22G 上的 Zero-NCCL True TP=2 + DFlash2 CUDA 推理引擎（CUDA / Python）。
- **[cosyvoice3-coreml-ane](https://github.com/f62t6gz9mr/cosyvoice3-coreml-ane)** — 将 CosyVoice3 flow（DiT）导出为 Core ML fp16 在 Apple Neural Engine 上推理的工程脚本、动态 shape 工具、transformers 补丁与压测（仅代码，不含权重）（Python / Core ML）。
- **[vllm-2080ti-service](https://github.com/f62t6gz9mr/vllm-2080ti-service)** — 双 2080 Ti 本地推理服务整套部署：Docker vLLM TP2 启动脚本、局域网别名网关、KV 分层缓存补丁与 systemd 单元（Python / Shell）。
- **[py-llm-relay](https://github.com/f62t6gz9mr/py-llm-relay)** — 零外部依赖的纯标准库 LLM 统一中转网关：多上游故障转移、KV 感知排队、多 Key 限流、循环熔断、日志轮转与实时监控面板（Python）。
- **[lazysvc-mac](https://github.com/f62t6gz9mr/lazysvc-mac)** — macOS 本地模型服务懒加载网关：用时按需拉起、闲置自动回收，省下 GB 级常驻内存（Python / launchd）。

### Agent Engineering

- **[gemini-ax-t3](https://github.com/f62t6gz9mr/gemini-ax-t3)** — 将 macOS 原生桌面版 Gemini.app 通过无障碍接口（Swift AX IPC）、ACP Provider 与 MCP Server 接入编码 Agent 工具链，含端到端 Mock 测试（Swift / Node.js）。
- **[hermes-voice-room](https://github.com/f62t6gz9mr/hermes-voice-room)** — 多人实时网页语音会议室，接入本地 AI Agent：流式 STT/TTS、WebSocket 房间管理与 PWA 前端（Python / Swift / JS）。
- **[privacy-agent-kit](https://github.com/f62t6gz9mr/privacy-agent-kit)** — 隐私优先的个人 Agent 工程套件：`AGENTS.md` 上下文规范、三层本地知识库、stdio MCP Server 与多客户端接入指南（Python / MCP）。

### Full-Stack & Security

- **[abb-virtual-lab](https://github.com/f62t6gz9mr/abb-virtual-lab)** — 纯浏览器端 ABB IRB 120 虚拟仿真实验平台：6 轴正/逆运动学、RAPID 子集解释器、拟真示教器与 AI 助教（TypeScript / Three.js）。
- **[neon-tank-arena](https://github.com/f62t6gz9mr/neon-tank-arena)** — 零外部依赖实时多人联机坦克大战：Node.js WebSocket 服务端、Canvas Web 客户端与原生 Android APK 打包（Node.js / Java）。
- **[party-box](https://github.com/f62t6gz9mr/party-box)** — 6–12 人实时多人联机桌游派对盒：零依赖 Node.js WebSocket 服务端 + 5 款内置游戏 + 移动优先 Web 前端（Node.js / JS）。
- **[honeypot-lab](https://github.com/f62t6gz9mr/honeypot-lab)** — 本地隔离 SSH 蜜罐实验台（Cowrie + Docker）与零依赖中文观测看板，含本地模拟攻击脚本（Python / Docker）。

### Utilities

- **[pi-roundcorner](https://github.com/f62t6gz9mr/pi-roundcorner)** — Windows 屏幕圆角遮罩，双击开关，文件名数字即半径（PowerShell / WPF）。
- **[macLike](https://github.com/f62t6gz9mr/macLike)** — Windows 11 上的 macOS 键位映射：Cmd 复制粘贴、终端防误伤、托盘开关、零系统改动（AutoHotkey v2）。

### GitHub at a glance

<p align="left">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/stats-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/stats.svg" />
    <img alt="f62t6gz9mr's GitHub Stats" src="./assets/stats.svg" width="49%" />
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/langs-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/langs.svg" />
    <img alt="Most used languages" src="./assets/langs.svg" width="49%" />
  </picture>
</p>

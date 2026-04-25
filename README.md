# arXiv CL Monitor - 持续学习论文自动监控工具

## 功能特性

- **自动抓取**: 从 arXiv cs.CV 分类中抓取持续学习方向最新论文
- **四大方向覆盖**:
  - Continual Learning
  - Lifelong Learning
  - Incremental Learning
  - Class/Domain/Task Incremental
- **深度分析**:
  - 研究方向分布统计
  - 方法类别自动分类 (Replay, Regularization, Architecture-based 等)
  - 关键词频率统计
  - 每日发布趋势
  - 作者合作网络分析
  - 方向-方法交叉分析
- **Web 界面**: 基于 Flask + Chart.js 的交互式可视化仪表盘
- **数据持久化**: 自动缓存抓取结果，重启不丢失

## 快速启动

```bash
cd arxiv-monitor
chmod +x start.sh
./start.sh
```

然后打开浏览器访问: http://localhost:5000

## 手动启动

```bash
pip install -r requirements.txt
python app.py
```

## 使用说明

1. 打开 Web 界面后，点击 **「抓取最新论文」** 按钮
2. 等待抓取完成（首次约 30-60 秒）
3. 通过顶部标签页浏览:
   - **总览**: 统计摘要和图表
   - **论文列表**: 全部论文，支持搜索和筛选
   - **趋势分析**: 各方向发布趋势
   - **方法分类**: 按方法类别浏览
   - **作者分析**: 高产作者和合作网络
4. 点击 **「导出数据」** 可下载 JSON 格式的完整数据

## 项目结构

```
arxiv-monitor/
├── app.py              # Flask Web 服务主程序
├── fetcher.py          # arXiv 论文抓取模块
├── analyzer.py         # 论文深度分析模块
├── requirements.txt    # Python 依赖
├── start.sh            # 一键启动脚本
├── templates/
│   └── index.html      # Web 可视化界面
├── static/             # 静态资源
└── data/               # 数据缓存目录
    └── papers.json     # 缓存的论文数据
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/status` | GET | 获取当前状态和缓存数据 |
| `/api/fetch` | POST | 触发论文抓取 |
| `/api/search?q=xxx` | GET | 搜索论文 |
| `/api/filter` | GET | 按方向/方法/日期筛选 |
| `/api/export` | GET | 导出全部数据 |

## 注意事项

- arXiv API 有速率限制，请勿频繁抓取
- 默认抓取最近 30 天的论文
- 数据自动缓存在 `data/papers.json` 中

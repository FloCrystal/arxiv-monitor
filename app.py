"""
arXiv CL Monitor - 持续学习论文监控 Web 服务
"""

import json
import logging
import os
from datetime import datetime

from flask import Flask, render_template, jsonify, request

from analyzer import PaperAnalyzer
from fetcher import ArxivFetcher

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# 数据存储路径
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)
PAPERS_FILE = os.path.join(DATA_DIR, "papers.json")

# 全局状态
papers_cache = []
analysis_cache = {}
last_fetch_time = None


def load_cache():
    """从文件加载缓存数据"""
    global papers_cache, analysis_cache, last_fetch_time
    if os.path.exists(PAPERS_FILE):
        try:
            with open(PAPERS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                papers_cache = data.get("papers", [])
                last_fetch_time = data.get("fetch_time")
                if papers_cache:
                    analyzer = PaperAnalyzer(papers_cache)
                    analysis_cache = {
                        "summary": analyzer.get_summary(),
                        "keywords": analyzer.get_keyword_stats(),
                        "trends": analyzer.get_trend_analysis(),
                        "methods": analyzer.get_method_analysis(),
                        "author_collab": analyzer.get_author_collaboration(),
                        "direction_breakdown": analyzer.get_direction_breakdown(),
                    }
                logger.info(f"从缓存加载 {len(papers_cache)} 篇论文")
        except Exception as e:
            logger.error(f"加载缓存失败: {e}")


def save_cache():
    """保存数据到文件"""
    global papers_cache, last_fetch_time
    data = {
        "papers": papers_cache,
        "fetch_time": last_fetch_time,
    }
    try:
        with open(PAPERS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"缓存已保存 ({len(papers_cache)} 篇论文)")
    except Exception as e:
        logger.error(f"保存缓存失败: {e}")


def serialize_papers(papers):
    """序列化论文数据（确保 JSON 兼容）"""
    result = []
    for p in papers:
        result.append({
            "id": p["id"],
            "title": p["title"],
            "authors": p["authors"],
            "abstract": p["abstract"],
            "published": p["published"],
            "updated": p["updated"],
            "categories": p["categories"],
            "pdf_url": p["pdf_url"],
            "entry_url": p["entry_url"],
            "directions": p["directions"],
            "methods": p["methods"],
            "keywords_found": p["keywords_found"],
        })
    return result


# ========== 路由 ==========

@app.route("/")
def index():
    """主页"""
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    """获取当前状态"""
    return jsonify({
        "has_data": len(papers_cache) > 0,
        "total_papers": len(papers_cache),
        "last_fetch": last_fetch_time,
        "papers": serialize_papers(papers_cache) if papers_cache else [],
        "analysis": analysis_cache,
    })


@app.route("/api/fetch", methods=["POST"])
def api_fetch():
    """抓取最新论文"""
    global papers_cache, analysis_cache, last_fetch_time

    try:
        days_back = request.json.get("days_back", 30) if request.is_json else 30
        max_results = request.json.get("max_results", 100) if request.is_json else 100

        logger.info(f"开始抓取论文 (最近 {days_back} 天, 每方向最多 {max_results} 篇)...")

        fetcher = ArxivFetcher(max_results_per_query=max_results)
        papers = fetcher.fetch_papers(days_back=days_back)

        if not papers:
            return jsonify({"error": "未找到匹配的论文", "papers": [], "analysis": {}})

        # 序列化
        papers_cache = serialize_papers(papers)
        last_fetch_time = datetime.now().isoformat()

        # 分析
        analyzer = PaperAnalyzer(papers_cache)
        analysis_cache = {
            "summary": analyzer.get_summary(),
            "keywords": analyzer.get_keyword_stats(),
            "trends": analyzer.get_trend_analysis(),
            "methods": analyzer.get_method_analysis(),
            "author_collab": analyzer.get_author_collaboration(),
            "direction_breakdown": analyzer.get_direction_breakdown(),
        }

        # 保存缓存
        save_cache()

        logger.info(f"抓取完成: {len(papers_cache)} 篇论文")
        return jsonify({
            "papers": papers_cache,
            "analysis": analysis_cache,
            "fetch_time": last_fetch_time,
        })

    except Exception as e:
        logger.error(f"抓取失败: {e}", exc_info=True)
        return jsonify({"error": str(e), "papers": [], "analysis": {}}), 500


@app.route("/api/search")
def api_search():
    """搜索论文"""
    query = request.args.get("q", "")
    if not query or not papers_cache:
        return jsonify({"results": []})

    analyzer = PaperAnalyzer(papers_cache)
    results = analyzer.search_papers(query)
    return jsonify({"results": serialize_papers(results)})


@app.route("/api/filter")
def api_filter():
    """筛选论文"""
    direction = request.args.get("direction")
    method = request.args.get("method")
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    if not papers_cache:
        return jsonify({"results": []})

    analyzer = PaperAnalyzer(papers_cache)
    results = analyzer.filter_papers(
        direction=direction,
        method=method,
        date_from=date_from,
        date_to=date_to,
    )
    return jsonify({"results": serialize_papers(results)})


@app.route("/api/export")
def api_export():
    """导出数据"""
    return jsonify({
        "papers": papers_cache,
        "analysis": analysis_cache,
        "fetch_time": last_fetch_time,
    })


# ========== 启动 ==========

if __name__ == "__main__":
    load_cache()
    logger.info("启动 arXiv CL Monitor Web 服务...")
    app.run(host="0.0.0.0", port=5000, debug=True)

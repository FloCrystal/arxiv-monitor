"""
论文深度分析模块
提供关键词统计、方法分布、趋势分析、作者网络等功能
"""

import logging
from collections import Counter, defaultdict
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class PaperAnalyzer:
    """论文分析器"""

    def __init__(self, papers: List[Dict]):
        self.papers = papers

    def get_summary(self) -> Dict[str, Any]:
        """获取整体统计摘要"""
        total = len(self.papers)
        if total == 0:
            return {"total": 0}

        # 方向分布
        direction_counter = Counter()
        for p in self.papers:
            for d in p["directions"]:
                direction_counter[d] += 1

        # 方法分布
        method_counter = Counter()
        for p in self.papers:
            for m in p["methods"]:
                method_counter[m] += 1

        # 日期范围
        dates = [p["published"] for p in self.papers]
        date_range = {
            "earliest": min(dates),
            "latest": max(dates),
        }

        # 作者统计
        author_counter = Counter()
        for p in self.papers:
            for a in p["authors"]:
                author_counter[a] += 1

        return {
            "total": total,
            "direction_distribution": dict(direction_counter.most_common()),
            "method_distribution": dict(method_counter.most_common()),
            "date_range": date_range,
            "top_authors": dict(author_counter.most_common(20)),
        }

    def get_keyword_stats(self) -> Dict[str, Any]:
        """关键词频率统计"""
        keyword_counter = Counter()
        for p in self.papers:
            for kw in p["keywords_found"]:
                keyword_counter[kw] += 1

        return {
            "total_keywords": sum(keyword_counter.values()),
            "unique_keywords": len(keyword_counter),
            "top_keywords": dict(keyword_counter.most_common(30)),
        }

    def get_trend_analysis(self) -> Dict[str, Any]:
        """按日期的趋势分析"""
        daily_counts = defaultdict(int)
        direction_daily = defaultdict(lambda: defaultdict(int))

        for p in self.papers:
            date = p["published"][:10]  # YYYY-MM-DD
            daily_counts[date] += 1
            for d in p["directions"]:
                direction_daily[d][date] += 1

        # 转换为列表格式便于绘图
        dates_sorted = sorted(daily_counts.keys())
        daily_series = [
            {"date": d, "count": daily_counts[d]}
            for d in dates_sorted
        ]

        direction_series = {}
        for direction, date_counts in direction_daily.items():
            direction_series[direction] = [
                {"date": d, "count": date_counts.get(d, 0)}
                for d in dates_sorted
            ]

        return {
            "daily_counts": daily_series,
            "direction_trends": direction_series,
        }

    def get_method_analysis(self) -> Dict[str, Any]:
        """方法类别深度分析"""
        method_papers = defaultdict(list)
        for p in self.papers:
            for m in p["methods"]:
                method_papers[m].append(p["id"])

        method_stats = {}
        for method, paper_ids in method_papers.items():
            method_stats[method] = {
                "count": len(paper_ids),
                "papers": paper_ids[:10],  # 最多展示10篇
            }

        # 方法交叉分析：哪些方法经常一起出现
        cooccurrence = defaultdict(int)
        for p in self.papers:
            methods = sorted(p["methods"])
            for i in range(len(methods)):
                for j in range(i + 1, len(methods)):
                    key = f"{methods[i]} <-> {methods[j]}"
                    cooccurrence[key] += 1

        return {
            "method_stats": method_stats,
            "cooccurrence": dict(sorted(cooccurrence.items(), key=lambda x: -x[1])[:20]),
        }

    def get_author_collaboration(self) -> Dict[str, Any]:
        """作者合作网络分析"""
        collab_count = defaultdict(int)
        author_papers = defaultdict(list)

        for p in self.papers:
            authors = p["authors"]
            author_papers[p["id"]] = authors
            for i in range(len(authors)):
                for j in range(i + 1, len(authors)):
                    key = tuple(sorted([authors[i], authors[j]]))
                    collab_count[key] += 1

        # 最频繁的合作对
        top_collabs = sorted(collab_count.items(), key=lambda x: -x[1])[:20]

        # 高产作者
        author_counter = Counter()
        for p in self.papers:
            for a in p["authors"]:
                author_counter[a] += 1

        return {
            "top_collaborations": [
                {"authors": list(pair), "count": count}
                for pair, count in top_collabs
            ],
            "prolific_authors": dict(author_counter.most_common(15)),
        }

    def get_direction_breakdown(self) -> Dict[str, Any]:
        """各方向的详细分析"""
        breakdown = {}
        for p in self.papers:
            for d in p["directions"]:
                if d not in breakdown:
                    breakdown[d] = {
                        "count": 0,
                        "papers": [],
                        "methods": Counter(),
                    }
                breakdown[d]["count"] += 1
                breakdown[d]["papers"].append({
                    "id": p["id"],
                    "title": p["title"],
                    "published": p["published"],
                    "authors": p["authors"][:3],
                })
                for m in p["methods"]:
                    breakdown[d]["methods"][m] += 1

        # 整理输出
        result = {}
        for direction, data in breakdown.items():
            result[direction] = {
                "count": data["count"],
                "papers": data["papers"][:20],
                "top_methods": dict(data["methods"].most_common(10)),
            }

        return result

    def search_papers(self, query: str) -> List[Dict]:
        """在已抓取的论文中搜索"""
        query_lower = query.lower()
        results = []
        for p in self.papers:
            if (query_lower in p["title"].lower() or
                query_lower in p["abstract"].lower() or
                query_lower in " ".join(p["authors"]).lower()):
                results.append(p)
        return results

    def filter_papers(self, direction: str = None, method: str = None,
                      date_from: str = None, date_to: str = None) -> List[Dict]:
        """按条件筛选论文"""
        results = self.papers
        if direction:
            results = [p for p in results if direction in p["directions"]]
        if method:
            results = [p for p in results if method in p["methods"]]
        if date_from:
            results = [p for p in results if p["published"] >= date_from]
        if date_to:
            results = [p for p in results if p["published"] <= date_to]
        return results

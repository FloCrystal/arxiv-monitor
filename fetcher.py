"""
arXiv 论文抓取模块
支持从 cs.CV 分类中抓取 Continual/Lifelong/Incremental Learning 相关论文
"""

import arxiv
import time
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

# 搜索方向定义
SEARCH_DIRECTIONS = {
    "Continual Learning": [
        "continual learning", "continual-learning",
        "continuous learning",
    ],
    "Lifelong Learning": [
        "lifelong learning", "lifelong-learning",
    ],
    "Incremental Learning": [
        "incremental learning", "incremental-learning",
    ],
    "Class/Domain/Task Incremental": [
        "class-incremental", "class incremental",
        "domain-incremental", "domain incremental",
        "task-incremental", "task incremental",
    ],
}

# 方法分类关键词
METHOD_CATEGORIES = {
    "Replay / Rehearsal": [
        "replay", "rehearsal", "exemplar", "memory buffer",
        "experience replay", "gradient replay", "pseudo-rehearsal",
    ],
    "Regularization": [
        "regularization", "elastic weight", "ewc", "l2", "distillation",
        "knowledge distillation", "lwf", "learning without forgetting",
        "si ", "synaptic intelligence", "mas", "memory aware synapses",
    ],
    "Architecture-based": [
        "progressive neural", "dynamic architecture", "expandable",
        "adapter", "prompt", "prefix", "lora", "parameter isolation",
        "packnet", "piggyback", "hard attention", "mask",
        "neural adapter", "der", "dynamically expandable",
    ],
    "Self-Supervised / Contrastive": [
        "self-supervised", "contrastive", "simclr", "moco", "byol",
        "pretext task", "rotation prediction",
    ],
    "Meta-Learning": [
        "meta-learning", "meta-learning", "maml", "reptile",
        "learn to learn", "gradient-based",
    ],
    "Generative": [
        "generative", "vae", "gan", "diffusion", "generative replay",
        "conditional generation",
    ],
    "Compositional / Modular": [
        "compositional", "modular", "mixture of experts", "moe",
        "slot attention", "object-centric", "compositionality",
    ],
    "Evaluation / Benchmark": [
        "benchmark", "evaluation", "protocol", "metrics",
        "comprehensive evaluation", "survey", "review",
    ],
}


class ArxivFetcher:
    """arXiv 论文抓取器"""

    def __init__(self, max_results_per_query: int = 100):
        self.client = arxiv.Client()
        self.max_results = max_results_per_query

    def _build_query(self, direction_name: str, keywords: List[str]) -> str:
        """构建搜索查询字符串"""
        # 基础: cs.CV 分类
        parts = [f"cat:cs.CV"]
        # 添加关键词 (OR 逻辑)
        kw_parts = []
        for kw in keywords:
            kw_parts.append(f'all:"{kw}"')
        if kw_parts:
            parts.append(f'({" OR ".join(kw_parts)})')
        return " AND ".join(parts)

    def fetch_papers(self, days_back: int = 30) -> List[Dict]:
        """
        抓取指定天数内的论文
        返回论文列表，每篇论文包含:
        - id, title, authors, abstract, published, updated
        - categories, pdf_url, entry_url
        - directions: 匹配到的搜索方向
        - methods: 匹配到的方法类别
        """
        all_papers = []
        seen_ids = set()

        cutoff_date = datetime.now() - timedelta(days=days_back)

        for direction_name, keywords in SEARCH_DIRECTIONS.items():
            query = self._build_query(direction_name, keywords)
            logger.info(f"搜索方向 [{direction_name}]: {query}")

            search = arxiv.Search(
                query=query,
                max_results=self.max_results,
                sort_by=arxiv.SortCriterion.SubmittedDate,
                sort_order=arxiv.SortOrder.Descending,
            )

            try:
                results = self.client.results(search)
                count = 0
                for result in results:
                    # 超出时间范围则跳过
                    pub_date = result.published.replace(tzinfo=None)
                    if pub_date < cutoff_date:
                        break

                    paper_id = result.entry_id.split("/abs/")[-1]
                    if paper_id in seen_ids:
                        continue

                    seen_ids.add(paper_id)

                    paper = {
                        "id": paper_id,
                        "title": result.title.replace("\n", " ").strip(),
                        "authors": [a.name for a in result.authors],
                        "abstract": result.summary.replace("\n", " ").strip(),
                        "published": pub_date.strftime("%Y-%m-%d"),
                        "updated": result.updated.replace(tzinfo=None).strftime("%Y-%m-%d"),
                        "categories": result.categories,
                        "pdf_url": result.pdf_url,
                        "entry_url": result.entry_id,
                        "directions": [direction_name],
                        "methods": [],
                        "keywords_found": [],
                    }

                    # 分类方法
                    self._classify_methods(paper)
                    all_papers.append(paper)
                    count += 1

                logger.info(f"[{direction_name}] 获取 {count} 篇论文")
            except Exception as e:
                logger.error(f"搜索 [{direction_name}] 失败: {e}")

            # 遵守 arXiv API 速率限制
            time.sleep(3)

        # 合并同一篇论文的多个方向标签
        self._merge_directions(all_papers)

        # 按发布日期排序
        all_papers.sort(key=lambda x: x["published"], reverse=True)

        logger.info(f"共获取 {len(all_papers)} 篇不重复论文")
        return all_papers

    def _classify_methods(self, paper: Dict):
        """对论文进行方法分类"""
        text = (paper["title"] + " " + paper["abstract"]).lower()
        for method_name, keywords in METHOD_CATEGORIES.items():
            for kw in keywords:
                if kw.lower() in text:
                    if method_name not in paper["methods"]:
                        paper["methods"].append(method_name)
                    if kw.lower() not in paper["keywords_found"]:
                        paper["keywords_found"].append(kw.lower())
                    break

    def _merge_directions(self, papers: List[Dict]):
        """合并重复论文的方向标签"""
        id_to_paper = {}
        for paper in papers:
            pid = paper["id"]
            if pid in id_to_paper:
                existing = id_to_paper[pid]
                for d in paper["directions"]:
                    if d not in existing["directions"]:
                        existing["directions"].append(d)
                for m in paper["methods"]:
                    if m not in existing["methods"]:
                        existing["methods"].append(m)
                for kw in paper["keywords_found"]:
                    if kw not in existing["keywords_found"]:
                        existing["keywords_found"].append(kw)
            else:
                id_to_paper[pid] = paper

        papers.clear()
        papers.extend(id_to_paper.values())

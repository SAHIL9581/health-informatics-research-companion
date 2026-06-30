import logging
from utils.file_utils import safe_read_json

logger = logging.getLogger(__name__)


class InsightService:
    def __init__(self, papers_path):
        self.papers_path = papers_path
        self._papers = None

    def _load_papers(self):
        if self._papers is None:
            self._papers = safe_read_json(self.papers_path)
        return self._papers

    def get_trend_analysis(self):
        papers = self._load_papers()
        years = sorted(set(p.get("year", 0) for p in papers))
        trend = {}
        for y in years:
            trend[y] = {
                "total": sum(1 for p in papers if p.get("year") == y),
                "domains": {},
                "methods": {},
            }
            for p in papers:
                if p.get("year") == y:
                    d = p.get("domain", "Unknown")
                    trend[y]["domains"][d] = trend[y]["domains"].get(d, 0) + 1
                    m = p.get("ai_method", "Unknown")
                    trend[y]["methods"][m] = trend[y]["methods"].get(m, 0) + 1
        return trend

    def get_domain_analysis(self):
        papers = self._load_papers()
        domains = {}
        for p in papers:
            d = p.get("domain", "Unknown")
            if d not in domains:
                domains[d] = {"count": 0, "papers": [], "methods": set()}
            domains[d]["count"] += 1
            domains[d]["papers"].append(p.get("title", ""))
            domains[d]["methods"].add(p.get("ai_method", "Unknown"))
        result = []
        for d, info in sorted(domains.items(), key=lambda x: -x[1]["count"]):
            result.append({
                "domain": d,
                "count": info["count"],
                "papers": info["papers"],
                "methods": sorted(info["methods"]),
            })
        return result

    def get_method_analysis(self):
        papers = self._load_papers()
        methods = {}
        for p in papers:
            m = p.get("ai_method", "Unknown")
            if m not in methods:
                methods[m] = {"count": 0, "papers": [], "domains": set()}
            methods[m]["count"] += 1
            methods[m]["papers"].append(p.get("title", ""))
            methods[m]["domains"].add(p.get("domain", "Unknown"))
        result = []
        for m, info in sorted(methods.items(), key=lambda x: -x[1]["count"]):
            result.append({
                "method": m,
                "count": info["count"],
                "papers": info["papers"],
                "domains": sorted(info["domains"]),
            })
        return result

    def get_challenge_analysis(self):
        papers = self._load_papers()
        challenge_keywords = [
            "privacy", "interpretability", "bias", "data quality", "regulatory",
            "scalability", "validation", "integration", "ethics", "clinical adoption",
            "generalization", "fairness", "safety", "cost", "workflow"
        ]
        challenges = {}
        for ck in challenge_keywords:
            count = 0
            examples = []
            for p in papers:
                abstract = p.get("abstract", "").lower()
                challenges_text = p.get("challenges", "").lower()
                combined = abstract + " " + challenges_text
                if ck.lower() in combined:
                    count += 1
                    if len(examples) < 3:
                        examples.append(p.get("title", ""))
            if count > 0:
                challenges[ck.title()] = {"count": count, "examples": examples}
        return dict(sorted(challenges.items(), key=lambda x: -x[1]["count"]))

    def get_future_direction_analysis(self):
        papers = self._load_papers()
        direction_keywords = [
            "explainable ai", "federated learning", "generative ai", "multimodal",
            "continual learning", "llm", "synthetic data", "transfer learning",
            "digital twin", "clinical trial", "real-world", "personalized",
            "edge ai", "fairness", "equity", "global health"
        ]
        directions = {}
        for dk in direction_keywords:
            count = 0
            examples = []
            for p in papers:
                future = p.get("future_scope", "").lower()
                abstract = p.get("abstract", "").lower()
                combined = abstract + " " + future
                if dk.lower() in combined:
                    count += 1
                    if len(examples) < 3:
                        examples.append(p.get("title", ""))
            if count > 0:
                directions[dk.title()] = {"count": count, "examples": examples}
        return dict(sorted(directions.items(), key=lambda x: -x[1]["count"]))

    def get_summary_statistics(self):
        papers = self._load_papers()
        total = len(papers)
        domains = {}
        methods = {}
        years = {}
        for p in papers:
            d = p.get("domain", "Unknown")
            domains[d] = domains.get(d, 0) + 1
            m = p.get("ai_method", "Unknown")
            methods[m] = methods.get(m, 0) + 1
            y = p.get("year", 0)
            years[y] = years.get(y, 0) + 1
        return {
            "total_papers": total,
            "total_domains": len(domains),
            "total_methods": len(methods),
            "year_range": f"{min(years.keys())}-{max(years.keys())}" if years else "N/A",
            "domains": domains,
            "methods": methods,
            "years": years,
        }

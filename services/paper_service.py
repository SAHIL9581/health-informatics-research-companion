import logging
from utils.file_utils import safe_read_json

logger = logging.getLogger(__name__)


class PaperService:
    def __init__(self, papers_path):
        self.papers_path = papers_path
        self._papers = None

    def _load_papers(self):
        if self._papers is None:
            self._papers = safe_read_json(self.papers_path)
        return self._papers

    def get_all(self):
        return self._load_papers()

    def get_by_id(self, paper_id):
        papers = self._load_papers()
        for p in papers:
            if p.get("id") == paper_id:
                return p
        return None

    def search(self, query=None, domain=None, year_range=None, ai_method=None, sort_by="year", sort_order="desc", page=1, per_page=10):
        papers = self._load_papers()
        filtered = list(papers)

        if query:
            q = query.lower().strip()
            filtered = [
                p for p in filtered
                if q in p.get("title", "").lower()
                or q in p.get("abstract", "").lower()
            ]

        if domain:
            filtered = [p for p in filtered if p.get("domain", "").lower() == domain.lower()]

        if ai_method:
            filtered = [p for p in filtered if ai_method.lower() in p.get("ai_method", "").lower()]

        if year_range:
            parts = year_range.split("-")
            if len(parts) == 2:
                try:
                    y_min, y_max = int(parts[0]), int(parts[1])
                    filtered = [p for p in filtered if y_min <= p.get("year", 0) <= y_max]
                except ValueError:
                    pass

        reverse = sort_order == "desc"
        if sort_by == "year":
            filtered.sort(key=lambda p: p.get("year", 0), reverse=reverse)
        elif sort_by == "title":
            filtered.sort(key=lambda p: p.get("title", "").lower(), reverse=reverse)
        elif sort_by == "id":
            filtered.sort(key=lambda p: p.get("id", 0), reverse=reverse)

        total = len(filtered)
        total_pages = max(1, (total + per_page - 1) // per_page)
        page = max(1, min(page, total_pages))
        start = (page - 1) * per_page
        end = start + per_page
        page_items = filtered[start:end]

        domains = sorted(set(p.get("domain", "Unknown") for p in papers))
        methods = sorted(set(p.get("ai_method", "Unknown") for p in papers))
        years = sorted(set(p.get("year", 0) for p in papers), reverse=True)

        return {
            "papers": page_items,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
            "domains": domains,
            "methods": methods,
            "years": years,
        }

    def get_domains(self):
        papers = self._load_papers()
        return sorted(set(p.get("domain", "Unknown") for p in papers))

    def get_methods(self):
        papers = self._load_papers()
        return sorted(set(p.get("ai_method", "Unknown") for p in papers))

    def get_years(self):
        papers = self._load_papers()
        return sorted(set(p.get("year", 0) for p in papers), reverse=True)

    def get_statistics(self):
        papers = self._load_papers()
        total = len(papers)
        domains = {}
        methods = {}
        year_counts = {}
        for p in papers:
            d = p.get("domain", "Unknown")
            domains[d] = domains.get(d, 0) + 1
            m = p.get("ai_method", "Unknown")
            methods[m] = methods.get(m, 0) + 1
            y = p.get("year", 0)
            year_counts[y] = year_counts.get(y, 0) + 1
        return {
            "total": total,
            "domains": dict(sorted(domains.items())),
            "methods": dict(sorted(methods.items())),
            "years": dict(sorted(year_counts.items())),
        }

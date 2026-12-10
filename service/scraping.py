import os
import re
import shutil
from urllib.parse import urljoin, urldefrag, urlparse

from firecrawl import FirecrawlApp
from service.paths import get_collection_path, sanitize_collection_name


def _get(obj, name, default=None):
    """Lê um campo de dict ou de objeto."""
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _to_url(link):
    if isinstance(link, str):
        return link
    return _get(link, "url")


class ScrapingService:
    # Extensões que não são páginas de documentação
    SKIP_EXT = re.compile(
        r"\.(png|jpe?g|gif|svg|ico|webp|css|js|json|xml|zip|gz|tar|pdf|woff2?|ttf|mp4|mp3)$",
        re.I,
    )

    def __init__(self):
        self.api_key = os.getenv("FIRECRAWL_API_KEY")
        if not self.api_key:
            raise ValueError("FIRECRAWL_API_KEY não configurada no arquivo .env.")
        self.api_url = os.getenv("FIRECRAWL_API_URL")
        self.app = FirecrawlApp(api_key=self.api_key, api_url=self.api_url)

    def _normalize(self, base_url, href):
        """Resolve links relativos, remove #âncora e barra final."""
        if not href:
            return None
        href = urljoin(base_url, href.strip())
        href, _ = urldefrag(href)
        parsed = urlparse(href)
        if parsed.scheme not in ("http", "https"):
            return None
        if self.SKIP_EXT.search(parsed.path):
            return None
        return href.rstrip("/")

    def _extract_links(self, url):
        """Abre a página principal e devolve (markdown, links filhos)."""
        page = self.app.scrape(url, formats=["markdown", "links"])
        raw_links = _get(page, "links", []) or []
        markdown = _get(page, "markdown", "") or ""

        # Fallback: se a página não expôs links, usa o mapa do site
        if not raw_links:
            mapped = self.app.map(url)
            raw_links = _get(mapped, "links", []) or []

        main = self._normalize(url, url)
        main_host = urlparse(main).netloc
        links, seen = [], {main}
        for link in raw_links:
            norm = self._normalize(url, _to_url(link))
            # só links do mesmo domínio, sem repetir
            if norm and norm not in seen and urlparse(norm).netloc == main_host:
                seen.add(norm)
                links.append(norm)
        return markdown, links

    def scrape_website(self, url, collection_name, max_pages=None):
        """Captura todos os links da página principal e baixa as páginas filhas."""
        try:
            safe_name = sanitize_collection_name(collection_name)
            collection_path = get_collection_path(safe_name)

            main_markdown, links = self._extract_links(url)
            if max_pages:
                links = links[:max_pages]
            print(f"Encontrados {len(links)} links filhos")

            pages = []  # lista de (url, markdown)
            if main_markdown:
                pages.append((url, main_markdown))

            if links:
                result = self.app.batch_scrape(links, formats=["markdown"])
                for doc in _get(result, "data", []) or []:
                    md = _get(doc, "markdown")
                    meta = _get(doc, "metadata")
                    src = _get(meta, "source_url") or _get(meta, "url") or ""
                    if md:
                        pages.append((src, md))

            if not pages:
                raise Exception("Nenhuma página foi baixada!")

            os.makedirs(collection_path, exist_ok=True)
            # Limpa arquivos e índice antigos somente após baixar as novas páginas
            shutil.rmtree(os.path.join(collection_path, ".faiss_index"), ignore_errors=True)
            for entry in os.listdir(collection_path):
                if entry.endswith(".md"):
                    os.remove(os.path.join(collection_path, entry))

            for i, (src, md) in enumerate(pages, 1):
                file_path = os.path.join(collection_path, f"{i}.md")
                with open(file_path, "w", encoding="utf-8") as f:
                    if src:
                        f.write(f"<!-- source: {src} -->\n\n")
                    f.write(md)

            return {
                "success": True,
                "files": len(pages),
                "links": len(links),
                "collection": safe_name,
            }

        except Exception as e:
            print(f"Erro no scraping: {str(e)}")
            return {"success": False, "error": str(e)}

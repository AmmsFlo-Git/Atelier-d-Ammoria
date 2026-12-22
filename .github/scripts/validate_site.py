#!/usr/bin/env python3

from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qs, quote, unquote, urlsplit
from urllib.request import urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_PAGES = {
    "index.html",
    "services.html",
    "realisations.html",
    "atelier.html",
    "contact.html",
}
EXTERNAL_SCHEMES = {"http", "https", "mailto", "tel", "data"}


class PageParser(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.ids = []
        self.references = []
        self.labels = set()
        self.fields = []
        self.aria_controls = []
        self.service_options = set()
        self.errors = []
        self.lang = None
        self.title_count = 0
        self.h1_count = 0
        self.has_viewport = False
        self.has_main = False
        self.in_service_select = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        element_id = attributes.get("id")
        if element_id:
            self.ids.append(element_id)
        if tag == "html":
            self.lang = attributes.get("lang")
        elif tag == "title":
            self.title_count += 1
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "meta" and attributes.get("name") == "viewport":
            self.has_viewport = True
        elif tag == "main" and element_id == "contenu":
            self.has_main = True
        elif tag == "label" and attributes.get("for"):
            self.labels.add(attributes["for"])
        elif tag == "select" and "data-service-select" in attributes:
            self.in_service_select = True
        elif tag == "option" and self.in_service_select:
            self.service_options.add(attributes.get("value", ""))

        if tag in {"a", "link"} and attributes.get("href"):
            self.references.append(attributes["href"])
        if tag in {"img", "script", "source"} and attributes.get("src"):
            self.references.append(attributes["src"])
        if tag == "img":
            if "alt" not in attributes:
                self.errors.append(f"{self.source}: image sans attribut alt: {attributes.get('src', '')}")
            for dimension in ("width", "height"):
                if not attributes.get(dimension):
                    self.errors.append(f"{self.source}: image sans {dimension}: {attributes.get('src', '')}")
        if tag in {"input", "select", "textarea"} and attributes.get("type") != "hidden":
            self.fields.append((attributes.get("id"), attributes.get("name", "")))
        if tag == "button" and attributes.get("type") not in {"button", "submit", "reset"}:
            self.errors.append(f"{self.source}: bouton sans type valide")
        if attributes.get("aria-controls"):
            self.aria_controls.append(attributes["aria-controls"])

    def handle_endtag(self, tag):
        if tag == "select":
            self.in_service_select = False


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        return


def main():
    errors = []
    pages = sorted(ROOT.glob("*.html"))
    page_names = {page.name for page in pages}
    for missing in sorted(REQUIRED_PAGES - page_names):
        errors.append(f"Page requise absente: {missing}")

    cache = {}
    validated = set()
    local_resources = set()
    request_urls = set()

    def get_page(path):
        path = path.resolve()
        if path not in cache:
            parser = PageParser(str(path.relative_to(ROOT)))
            parser.feed(path.read_text(encoding="utf-8"))
            parser.close()
            cache[path] = parser
        return cache[path]

    def validate_page(path):
        path = path.resolve()
        if path in validated:
            return
        validated.add(path)
        parser = get_page(path)
        source = str(path.relative_to(ROOT))
        errors.extend(parser.errors)
        duplicates = sorted({value for value in parser.ids if parser.ids.count(value) > 1})
        if duplicates:
            errors.append(f"{source}: IDs dupliqués: {', '.join(duplicates)}")
        if parser.lang != "fr":
            errors.append(f"{source}: attribut lang=fr manquant")
        if parser.title_count != 1:
            errors.append(f"{source}: {parser.title_count} éléments title")
        if parser.h1_count != 1:
            errors.append(f"{source}: {parser.h1_count} titres h1")
        if not parser.has_viewport:
            errors.append(f"{source}: meta viewport absente")
        if not parser.has_main:
            errors.append(f"{source}: main#contenu absent")
        for field_id, field_name in parser.fields:
            if not field_id or field_id not in parser.labels:
                errors.append(f"{source}: champ sans label: {field_name}")
        for control in parser.aria_controls:
            if control not in parser.ids:
                errors.append(f"{source}: aria-controls inconnu: {control}")

    for page in pages:
        validate_page(page)
        local_resources.add(page.resolve())
        request_urls.add(quote(page.name))

    for page in pages:
        parser = get_page(page)
        for raw_reference in parser.references:
            if not raw_reference or raw_reference.startswith("//"):
                continue
            parsed = urlsplit(raw_reference)
            if parsed.scheme in EXTERNAL_SCHEMES:
                continue
            if parsed.scheme:
                errors.append(f"{page.name}: schéma non pris en charge: {raw_reference}")
                continue
            if parsed.path:
                if parsed.path.startswith("/"):
                    target = ROOT / unquote(parsed.path).lstrip("/")
                else:
                    target = page.parent / unquote(parsed.path)
            else:
                target = page
            target = target.resolve()
            try:
                relative_target = target.relative_to(ROOT)
            except ValueError:
                errors.append(f"{page.name}: ressource hors du dépôt: {raw_reference}")
                continue
            if target.is_dir():
                target = target / "index.html"
                relative_target = target.relative_to(ROOT)
            if not target.is_file():
                errors.append(f"{page.name}: ressource absente: {raw_reference}")
                continue
            local_resources.add(target)
            request_url = quote(relative_target.as_posix())
            if parsed.query:
                request_url += f"?{parsed.query}"
            request_urls.add(request_url)
            if target.suffix != ".html":
                continue
            validate_page(target)
            target_parser = get_page(target)
            if parsed.fragment and unquote(parsed.fragment) not in target_parser.ids:
                errors.append(f"{page.name}: ancre absente: {raw_reference}")
            services = parse_qs(parsed.query).get("service", [])
            for service in services:
                if service not in target_parser.service_options:
                    errors.append(f"{page.name}: service inconnu: {service}")

    svg_files = sorted((ROOT / "assets/img").glob("*.svg"))
    for svg in svg_files:
        try:
            ET.parse(svg)
        except ET.ParseError as error:
            errors.append(f"{svg.name}: XML invalide: {error}")

    if not errors:
        handler = partial(QuietHandler, directory=str(ROOT))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        port = server.server_address[1]
        try:
            for resource in sorted(local_resources):
                request_urls.add(quote(resource.relative_to(ROOT).as_posix()))
            for request_url in sorted(request_urls):
                try:
                    with urlopen(f"http://127.0.0.1:{port}/{request_url}", timeout=5) as response:
                        body = response.read()
                        if response.status != 200 or not body:
                            errors.append(f"{request_url}: HTTP {response.status}, {len(body)} octets")
                except OSError as error:
                    errors.append(f"{request_url}: échec HTTP: {error}")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

    if errors:
        for error in errors:
            print(f"ERREUR: {error}")
        return 1

    print(f"OK: {len(pages)} pages, {len(svg_files)} SVG et {len(request_urls)} URLs locales validés.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

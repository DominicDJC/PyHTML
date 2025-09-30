from __future__ import annotations
from typing import Any
from types import FunctionType
from http.server import BaseHTTPRequestHandler, HTTPServer
from functools import partial
import math

class PyHTMLElementBase:
    def __init__(self, tag: str, **kwargs) -> None:
        self.tag: str = tag
        self.kwargs: dict[str, Any] = kwargs
    
    def compile(self) -> str:
        compiled: str = f"<{self.tag}"
        for key, value in self.kwargs.items():
            compiled += f" {key}=\"{value}\""
        compiled += ">"
        return compiled


class PyHTMLElement(PyHTMLElementBase):
    def __init__(self, tag: str, innerHtml: str | PyHTMLElementBase | list[PyHTMLElementBase] | None = None, **kwargs) -> None:
        super().__init__(tag, **kwargs)
        self.innerHtml: str | PyHTMLElementBase | list[PyHTMLElementBase] | None = innerHtml
    
    def get_inner_elements(self) -> list[PyHTMLElementBase]:
        if self.innerHtml == None or type(self.innerHtml) == str:
            return []
        if type(self.innerHtml) == list:
            return self.innerHtml
        return [self.innerHtml]
    
    def compile(self) -> str:
        compiled: str = super().compile()
        if self.innerHtml != None:
            innerType: type = type(self.innerHtml)
            if innerType == str:
                compiled += self.innerHtml
            else:
                for element in self.get_inner_elements():
                    compiled += element.compile()
        compiled += f"</{self.tag}>"
        return compiled


class PyHTMLPage:
    def __init__(self, elements: list[PyHTMLElementBase]) -> None:
        self.elements: list[PyHTMLElementBase] = elements
    
    def compile(self) -> str:
        complied: str = "<!DOCTYPE html><html>"
        for element in self.elements:
            complied += element.compile()
        return complied + "</html>"


class PyHTMLRoute:
    def __init__(self, sub: str, page: PyHTMLPage) -> None:
        self.sub: str = sub
        self.page: PyHTMLPage = page
        self.routes: list[PyHTMLRoute] = []
    
    def add_route(self, route: PyHTMLRoute) -> None:
        self.routes.append(route)
    
    def compile(self) -> str:
        return self.page.compile()


class PyHTMLFunctionRegistry:
    def __init__(self) -> None:
        self.index: int = 0
        self.registry: dict[str, Any] = {}
    
    def register_function(self, function: FunctionType) -> str:
        for key, value in self.registry.items():
            if value == function:
                return key
        key: str = to_base10(self.index)
        self.registry[key] = function
        self.index += 1
        return key
    
    def run(self, function: str) -> Any:
        if function not in self.registry:
            print("Function not found")
            raise Exception("Function not found")
        return self.registry[function]()
    
    def compile(self) -> str:
        compiled: str = "<script>"
        for key in self.registry.keys():
            compiled += "function " + key + "() { fetch(\"http://localhost:8080/pyfunc/" + key + "\", { method: \"POST\" }); }"
        compiled += "</script>"
        return compiled


class PyHTMLSite:
    def __init__(self, title: str, routes: list[PyHTMLRoute]) -> None:
        self.title: str = title
        self.routes: list[PyHTMLRoute] = routes
        self.function_registry: PyHTMLFunctionRegistry = PyHTMLFunctionRegistry()
        build_function_registry_from_routes(self.routes, self.function_registry)
        print(self.function_registry.registry)
    
    def run(self, function: str) -> Any:
        return self.function_registry.run(function)
    
    def compile(self, path: str) -> str:
        route: PyHTMLRoute | None = navigate_routes(self.routes, path)
        if route == None:
            print("Route not found")
            raise Exception("Not found")
        compiled: str = "<!DOCTYPE html><html>"
        compiled += f"<head><title>{self.title}</title>{self.function_registry.compile()}</head>"
        compiled += f"<body>{route.page.compile()}</body>"
        return compiled + "</html>"


class PyHTMLServer(BaseHTTPRequestHandler):
    def __init__(self, site: PyHTMLSite, *args, **kwargs) -> None:
        self.site: PyHTMLSite = site
        super().__init__(*args, **kwargs)
    
    def do_OPTIONS(self):
        self.send_response(200, "ok")
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header("Access-Control-Allow-Headers", "X-Requested-With")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        try:
            content: str = self.site.compile(self.path)
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(bytes(content, "utf-8"))
        except:
            self.send_response(404)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(bytes("<html><head><title>NOT FOUND</title></head>", "utf-8"))
            self.wfile.write(bytes("<body>", "utf-8"))
            self.wfile.write(bytes("<p>Page not found</p>", "utf-8"))
            self.wfile.write(bytes("</body></html>", "utf-8"))

    def do_POST(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        if self.path.startswith("/pyfunc/"):
            function: str = self.path.removeprefix("/pyfunc/")
            self.site.run(function)


def create_server(ip: str, port: int, route: PyHTMLRoute) -> HTTPServer:
    server = partial(PyHTMLServer, route)
    return HTTPServer((ip, port), server)

def navigate_routes(routes: list[PyHTMLRoute], path: str) -> PyHTMLRoute | None:
    subs: list[str] = path.removeprefix("/").removesuffix("/").split("/")
    selected_route: PyHTMLRoute
    available_routes: list[PyHTMLRoute] = routes
    for sub in subs:
        found_route: bool = False
        for route in available_routes:
            if route.sub == sub:
                found_route = True
                selected_route = route
                available_routes = route.routes
                break
        if not found_route:
            return None
    return selected_route

def build_function_registry_from_elements(elements: list[PyHTMLElementBase], registry: PyHTMLFunctionRegistry) -> None:
    for element in elements:
        for key, value in element.kwargs.items():
            if type(value) == FunctionType:
                element.kwargs[key] = registry.register_function(value) + "()"
        if issubclass(type(element), PyHTMLElement):
            innerElement: PyHTMLElement = element
            build_function_registry_from_elements(innerElement.get_inner_elements(), registry)

def build_function_registry_from_routes(routes: list[PyHTMLRoute], registry: PyHTMLFunctionRegistry) -> None:
    for route in routes:
        build_function_registry_from_elements(route.page.elements, registry)
        build_function_registry_from_routes(route.routes, registry)

def to_base10(num: int) -> str:
    result: str = ""
    while True:
        remainder = num % 26
        num = math.floor(num / 26)
        result = chr(remainder + 97) + result
        if num == 0:
            break
    return result
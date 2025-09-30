from py_html import PyHTMLElement, PyHTMLPage, PyHTMLRoute, PyHTMLSite, create_server


# Define python functions
def test_function_one() -> None:
    print("Called test function one!")

def test_function_two() -> None:
    print("Called test function two!")

def test_function_three() -> None:
    print("Called test function three!")


# Create pages
# Home Page
home_page: PyHTMLPage = PyHTMLPage([
    PyHTMLElement("h2", "Welcome to my PyHTML site!"),
    PyHTMLElement("a", "Other Page", href="http://localhost:8080/other"),
    PyHTMLElement("button", "Call Python Function <b>test_function_one()</b>", onclick=test_function_one)
])
home_route: PyHTMLRoute = PyHTMLRoute("home", home_page)

# Other Page
other_page: PyHTMLPage = PyHTMLPage([
    PyHTMLElement("h3", "This is the other page"),
    PyHTMLElement("p", "Hover over me! I'll call the python function <b>test_function_two()</b>", onmouseover=test_function_two),
    PyHTMLElement("a", "Third Page", href="http://localhost:8080/other/third"),
])
other_route: PyHTMLRoute = PyHTMLRoute("other", other_page)

# Third Page
third_page: PyHTMLPage = PyHTMLPage([
    PyHTMLElement("h4", "This is the third and final page"),
    PyHTMLElement("button", "Click me to call <b>test_function_one()</b>", onclick=test_function_one),
    PyHTMLElement("button", "Click me to call <b>test_function_three()</b>", onclick=test_function_three)
])
third_route: PyHTMLRoute = PyHTMLRoute("third", third_page)
other_route.add_route(third_route)


# Create Site
site: PyHTMLSite = PyHTMLSite("My PyHTML Site", [home_route, other_route])


# Start server
web_server = create_server("localhost", 8080, site)
print("Server started at http://localhost:8080")
try:
    web_server.serve_forever()
except KeyboardInterrupt:
    pass
web_server.server_close()
print("Server stopped.")
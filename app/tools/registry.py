from app.tools.calculator import calculate
from app.tools.pdf_document import query_pdf_document
from app.tools.web_search import search_web


TOOLS = {
    "calculator": calculate,
    "pdf_document": query_pdf_document,
    "web_search": search_web,
}


def get_tool(tool_name):
    return TOOLS.get(tool_name)

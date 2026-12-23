from langchain_core.documents import Document

from langchain_core.documents import Document


def build_context(documents: list[Document]) -> str:

    context_parts = []

    for index, document in enumerate(documents, start=1):

        metadata = document.metadata

        source_type = metadata.get(
            "source_type", "knowledge_base"
        )

        # Handle web search results
        if source_type == "web":

            title = metadata.get("title") or "Web Result"
            url = metadata.get("source", "Unknown")

            source = f"[{index}] Source: {title}\nURL: {url}"

        # Handle internal documents
        else:

            file_name = metadata.get("file_name", "Unknown")
            page = metadata.get("page")

            source = f"[{index}] Source: {file_name}"

            if page is not None:
                source += f", Page: {int(page) + 1}"

        context_part = (
            f"{source}\n"
            f"{document.page_content}"
        )

        context_parts.append(context_part)

    return "\n\n".join(context_parts)
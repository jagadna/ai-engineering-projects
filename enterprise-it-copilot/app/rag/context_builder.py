from langchain_core.documents import Document


def build_context(documents: list[Document]) -> str:

    context_parts = []

    for index, document in enumerate(documents, start=1):

        metadata = document.metadata

        file_name = metadata.get("file_name", "Unknown")
        page = metadata.get("page")

        # Prepare source reference
        source = f"[{index}] Source: {file_name}"

        if page is not None:
            source += f", Page: {int(page) + 1}"

        # Combine source and document content
        context_part = (
            f"{source}\n"
            f"{document.page_content}"
        )

        context_parts.append(context_part)

    return "\n\n".join(context_parts)
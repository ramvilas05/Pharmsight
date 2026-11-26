
import os
import json
import shutil

from pathlib import Path
from tempfile import TemporaryDirectory

from dotenv import load_dotenv
from markitdown import MarkItDown

from langchain_community.document_loaders import (
    UnstructuredMarkdownLoader,
)

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from langchain_groq import ChatGroq

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage,
)


# ============================================================
# 1. CONFIGURATION
# ============================================================

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

DOCUMENTS_DIR = BASE_DIR / "documents"
CHROMA_DIR = BASE_DIR / "chroma_db"
CHAT_HISTORY_DIR = BASE_DIR / "chat_history"

COLLECTION_NAME = "document_collection"

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".md",
}

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

TOP_K = 4
MAX_DISTANCE = 0.40

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)


# Create directories
DOCUMENTS_DIR.mkdir(exist_ok=True)
CHROMA_DIR.mkdir(exist_ok=True)
CHAT_HISTORY_DIR.mkdir(exist_ok=True)


# ============================================================
# 2. INITIALIZE MODELS AND DATABASE
# ============================================================

print("Initializing MarkItDown...")

converter = MarkItDown()


print("Initializing embedding model...")

embeddings = HuggingFaceEmbeddings(
    model_name=EMBEDDING_MODEL
)


print("Initializing ChromaDB...")

vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings,
    persist_directory=str(CHROMA_DIR),
)


print("Initializing Groq LLM...")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")

llm = ChatGroq(
    model=GROQ_MODEL,
    temperature=0.2,
    api_key=GROQ_API_KEY,
)


# ============================================================
# 3. TEXT SPLITTER
# ============================================================

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=[
        "\n\n",
        "\n",
        ". ",
        " ",
        ""
    ],
)


# ============================================================
# 4. UNIFIED DOCUMENT LOADER
# ============================================================

def load_document(file_path: Path):
    """
    Convert supported documents into Markdown using
    MarkItDown and load them using one Markdown loader.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {file_path.suffix}"
        )

    print(f"Converting {file_path.name} into Markdown...")

    # Step 1: Convert document into Markdown
    result = converter.convert(str(file_path))

    markdown_content = result.text_content

    if not markdown_content.strip():
        raise ValueError(
            f"No readable content in {file_path.name}"
        )

    # Step 2: Save converted Markdown temporarily
    with TemporaryDirectory() as temp_dir:

        markdown_path = Path(temp_dir) / "converted.md"

        markdown_path.write_text(
            markdown_content,
            encoding="utf-8"
        )

        # Step 3: Use a single Markdown loader
        loader = UnstructuredMarkdownLoader(
            str(markdown_path),
            mode="single"
        )

        documents = loader.load()

    # Step 4: Preserve original document metadata
    for document in documents:

        document.metadata["source"] = str(file_path)

        document.metadata["file_name"] = file_path.name

        document.metadata["file_type"] = (
            file_path.suffix.lower()
        )

    print(f"Successfully loaded {file_path.name}")

    return documents


# ============================================================
# 5. DOCUMENT CHUNKING
# ============================================================

def split_documents(documents):

    chunks = text_splitter.split_documents(documents)

    print(f"Generated {len(chunks)} chunks")

    return chunks


# ============================================================
# 6. DOCUMENT INGESTION
# ============================================================

def ingest_document(file_path: Path):
    """
    Complete ingestion pipeline:

    Document -> Markdown -> Loader -> Chunks -> ChromaDB
    """

    file_path = Path(file_path)

    print(f"\nIngesting: {file_path.name}")

    # Load document
    documents = load_document(file_path)

    # Split document
    chunks = split_documents(documents)

    if not chunks:
        raise ValueError("No chunks generated")

    # Remove previous indexed version, if any
    vector_store.delete(
        where={
            "file_name": file_path.name
        }
    )

    # Add new chunks to ChromaDB
    vector_store.add_documents(chunks)

    print(
        f"Successfully indexed {file_path.name}"
    )

    return len(chunks)


# ============================================================
# 7. ADD DOCUMENT
# ============================================================

def add_document(source_path: str):

    source_path = Path(source_path).expanduser().resolve()

    if not source_path.exists() or not source_path.is_file():
        print("File does not exist.")
        return

    if source_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        print("Unsupported document format.")
        return

    destination = DOCUMENTS_DIR / source_path.name

    if destination.exists():
        print(
            "Document already exists. "
            "Use update_document() to re-index it."
        )
        return

    try:

        # Copy original document into documents directory
        shutil.copy2(source_path, destination)

        ingest_document(destination)

        print("Document added successfully.")

    except Exception as error:

        if destination.exists():
            destination.unlink()

        print(f"Error adding document: {error}")


# ============================================================
# 8. UPDATE DOCUMENT
# ============================================================

def update_document(file_name: str):

    file_path = DOCUMENTS_DIR / file_name

    if not file_path.exists():
        print("Document not found.")
        return

    try:

        # Re-convert and re-index the existing document
        ingest_document(file_path)

        print("Document updated successfully.")

    except Exception as error:

        print(f"Error updating document: {error}")


# ============================================================
# 9. DELETE DOCUMENT
# ============================================================

def delete_document(file_name: str):

    file_path = DOCUMENTS_DIR / file_name

    if not file_path.exists():
        print("Document not found.")
        return

    try:

        # Delete corresponding chunks from ChromaDB
        vector_store.delete(
            where={
                "file_name": file_name
            }
        )

        # Delete original document
        file_path.unlink()

        print("Document deleted successfully.")

    except Exception as error:

        print(f"Error deleting document: {error}")


# ============================================================
# 10. LIST DOCUMENTS
# ============================================================

def list_documents():

    files = [
        file
        for file in DOCUMENTS_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in SUPPORTED_EXTENSIONS
    ]

    results = vector_store.get(
        include=["metadatas"]
    )

    metadata_list = results.get("metadatas") or []

    # Count chunks for every document
    chunk_counts = {}

    for metadata in metadata_list:

        if not metadata:
            continue

        file_name = metadata.get("file_name")

        if file_name:
            chunk_counts[file_name] = (
                chunk_counts.get(file_name, 0) + 1
            )

    print("\n========== DOCUMENT LIST ==========")

    if not files:
        print("No documents found.")
        return

    for index, file in enumerate(files, start=1):

        print(f"\n{index}. {file.name}")

        print(f"   Type: {file.suffix.lower()}")

        print(
            f"   Chunks: {chunk_counts.get(file.name, 0)}"
        )

    print("\n===================================")


# ============================================================
# 11. RETRIEVAL
# ============================================================

def retrieve_documents(
    question: str,
    file_name: str = None
):
    """
    Retrieve relevant chunks from ChromaDB.
    """

    search_filter = None

    if file_name:

        search_filter = {
            "file_name": file_name
        }

    results = vector_store.similarity_search_with_score(
        question,
        k=TOP_K,
        filter=search_filter
    )

    # Apply maximum distance threshold
    relevant_documents = [
        document
        for document, distance in results
        if distance <= MAX_DISTANCE
    ]

    return relevant_documents


# ============================================================
# 12. CHAT HISTORY
# ============================================================

def get_history_path(session_id: str):

    return CHAT_HISTORY_DIR / f"{session_id}.json"


def load_chat_history(session_id: str):

    history_path = get_history_path(session_id)

    if not history_path.exists():
        return []

    try:

        with open(history_path, "r", encoding="utf-8") as file:

            return json.load(file)

    except (json.JSONDecodeError, OSError):

        return []


def save_chat_history(session_id: str, history: list):

    history_path = get_history_path(session_id)

    with open(history_path, "w", encoding="utf-8") as file:

        json.dump(
            history,
            file,
            indent=4,
            ensure_ascii=False
        )


def show_chat_history(session_id: str):

    history = load_chat_history(session_id)

    if not history:
        print("No chat history found.")
        return

    print("\n========== CHAT HISTORY ==========")

    for message in history:

        role = message["role"].upper()

        print(f"\n{role}:")
        print(message["content"])

    print("\n==================================")


# ============================================================
# 13. RAG QUESTION ANSWERING
# ============================================================

def ask_question(
    question: str,
    session_id: str = "default",
    file_name: str = None
):
    """
    Retrieve relevant chunks and generate
    an answer using Groq.
    """

    print("\nSearching relevant documents...")

    # Step 1: Retrieve relevant chunks
    documents = retrieve_documents(
        question,
        file_name
    )

    if not documents:

        print("No relevant documents found.")

        return (
            "I couldn't find relevant information "
            "in the indexed documents."
        )

    # Step 2: Build context
    context_parts = []

    for document in documents:

        source = document.metadata.get(
            "file_name",
            "Unknown"
        )

        context_parts.append(
            f"Source: {source}\n"
            f"Content:\n{document.page_content}"
        )

    context = "\n\n---\n\n".join(context_parts)

    # Step 3: Load previous conversation
    history = load_chat_history(session_id)

    messages = [
        SystemMessage(
            content=(
                "You are a document assistant. "
                "Answer questions using the provided "
                "document context. "
                "Do not invent information. "
                "If the answer is unavailable in the "
                "context, clearly say so. "
                "Mention the source document when possible."
            )
        )
    ]

    # Include recent conversation
    for item in history[-6:]:

        if item["role"] == "user":

            messages.append(
                HumanMessage(content=item["content"])
            )

        elif item["role"] == "assistant":

            messages.append(
                AIMessage(content=item["content"])
            )

    # Step 4: Add current question and context
    messages.append(
        HumanMessage(
            content=(
                f"Document Context:\n\n{context}\n\n"
                f"User Question:\n{question}"
            )
        )
    )

    # Step 5: Generate answer
    response = llm.invoke(messages)

    answer = response.content

    # Step 6: Save conversation
    history.append({
        "role": "user",
        "content": question
    })

    history.append({
        "role": "assistant",
        "content": answer
    })

    save_chat_history(session_id, history)

    return answer


# ============================================================
# 14. MAIN APPLICATION
# ============================================================

def main():

    print("\n====================================")
    print("       DOCUMENT RAG ASSISTANT")
    print("====================================")

    session_id = input(
        "\nEnter chat session ID (default): "
    ).strip() or "default"

    while True:

        print("\n========== MAIN MENU ==========")

        print("1. Add Document")
        print("2. Update Document")
        print("3. Delete Document")
        print("4. List Documents")
        print("5. Ask Question")
        print("6. View Chat History")
        print("7. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            path = input(
                "Enter document path: "
            ).strip().strip('"').strip("'")

            add_document(path)

        elif choice == "2":

            list_documents()

            file_name = input(
                "\nEnter document name to update: "
            ).strip()

            update_document(file_name)

        elif choice == "3":

            list_documents()

            file_name = input(
                "\nEnter document name to delete: "
            ).strip()

            delete_document(file_name)

        elif choice == "4":

            list_documents()

        elif choice == "5":

            question = input(
                "\nEnter your question: "
            ).strip()

            if question:

                answer = ask_question(
                    question,
                    session_id
                )

                print("\n========== ANSWER ==========")
                print(answer)
                print("============================")

        elif choice == "6":

            show_chat_history(session_id)

        elif choice == "7":

            print("Exiting Document Assistant...")
            break

        else:

            print("Invalid choice. Try again.")


if __name__ == "__main__":

    main()

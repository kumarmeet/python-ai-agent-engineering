from pathlib import Path


def load_document():
    document = dict()
    folder = Path("../knowledge")
    for file in folder.glob("*.txt"):
        document[file.name] = file.read_text(encoding="utf-8")

    return document


def retrieve(question: str):
    documents = load_document()
    question = question.lower()

    for filename, content in documents.items():
        if question in content.lower():
            return filename, content

    return None, None


for file, text in load_document().items():
    print(file)
    print(text)
    print("*" * 40)


filename, content = retrieve("algorithm")
print(content)

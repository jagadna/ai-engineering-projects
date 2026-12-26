from pydantic import BaseModel, Field
import json
from pathlib import Path

class EvaluationSample(BaseModel):

    id: str = Field(min_length=1)

    question: str = Field(min_length=1)

    department: str = Field(min_length=1)

    expected_answer: str = Field(min_length=1)

    relevant_documents: list[str] = Field(min_length=1)


def load_evaluation_dataset() -> list[EvaluationSample]:

    dataset_path = (
        Path(__file__).resolve().parent
        / "datasets"
        / "golden_dataset.json"
    )

    with dataset_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list) or not data:
        raise ValueError("Dataset must be a non-empty list")

    samples = []

    for record in data:

        sample = EvaluationSample.model_validate(record)

        samples.append(sample)

    return samples

if __name__ == "__main__":

    samples = load_evaluation_dataset()

    print("Total evaluation samples:", len(samples))

    for sample in samples:

        print("-" * 60)
        print("ID:", sample.id)
        print("Question:", sample.question)
        print("Department:", sample.department)
        print("Expected Answer:", sample.expected_answer)
        print("Relevant Documents:", sample.relevant_documents)